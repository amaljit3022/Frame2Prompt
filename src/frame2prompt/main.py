from __future__ import annotations

import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
from pydantic import BaseModel, Field

from frame2prompt.compiler import compile_prompt
from frame2prompt.database import create_database_engine, create_session_factory, upgrade_database
from frame2prompt.domain import CompileRequest, Evidence, Observation, ObservationStatus, SceneSpec
from frame2prompt.logging import configure_logging, event
from frame2prompt.pipeline import (
    PipelineError,
    detect_scenes,
    ffprobe,
    generate_proxy,
    measure_keyframe,
    write_reference_image,
    write_upload,
)
from frame2prompt.settings import Settings
from frame2prompt.store import SqlStore

logger = logging.getLogger(__name__)


class ProjectInput(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class SceneSpecInput(BaseModel):
    scene_spec: SceneSpec


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()
    configure_logging(config.log_level)
    engine = create_database_engine(config.resolved_database_url)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        config.storage_root.mkdir(parents=True, exist_ok=True)
        upgrade_database(config.resolved_database_url)
        app.state.store = SqlStore(create_session_factory(engine))
        event(logger, "application_started", local_only=config.local_only)
        yield
        engine.dispose()
        event(logger, "application_stopped")

    app = FastAPI(title="Frame2Prompt", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "OPTIONS"],
        allow_headers=["Content-Type"],
    )

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok", "local_only": config.local_only}

    @app.post("/projects")
    def create_project(payload: ProjectInput) -> dict:
        project = app.state.store.create_project(payload.name)
        event(logger, "project_created", project_id=project["id"])
        return project

    @app.post("/projects/{project_id}/media")
    def upload_media(
        project_id: str, file: UploadFile = File(...), cloud_transfer_confirmed: bool = Form(False)
    ) -> dict:
        if config.enable_cloud_vlm and not cloud_transfer_confirmed:
            event(logger, "cloud_transfer_rejected", project_id=project_id)
            raise HTTPException(400, "Cloud analysis requires explicit transfer confirmation")
        if not file.filename:
            raise HTTPException(400, "A filename is required")
        if not app.state.store.project_exists(project_id):
            raise HTTPException(404, "Project not found")
        try:
            original, content_hash = write_upload(file.file, file.filename, project_id, config)
            existing = app.state.store.media_by_project_hash(project_id, content_hash)
            if existing:
                event(
                    logger,
                    "pipeline_deduplicated",
                    project_id=project_id,
                    content_hash=content_hash,
                    media_id=existing["media"]["id"],
                )
                return existing
            event(logger, "pipeline_stage_succeeded", stage="ingestion", content_hash=content_hash)
            metadata = ffprobe(original, config)
            event(logger, "pipeline_stage_succeeded", stage="metadata", content_hash=content_hash)
            proxy = generate_proxy(original, project_id, content_hash, config)
            event(
                logger,
                "pipeline_stage_completed",
                stage="proxy",
                content_hash=content_hash,
                status="succeeded" if proxy else "skipped",
            )
            media = app.state.store.put_media(
                {
                    "project_id": project_id,
                    "original_path": str(original),
                    "content_hash": content_hash,
                    "metadata": metadata,
                    "proxy_path": str(proxy) if proxy else None,
                    "stages": {
                        "ingestion": "succeeded",
                        "metadata": "succeeded",
                        "proxy": "succeeded" if proxy else "skipped",
                    },
                }
            )
            scenes = detect_scenes(original, project_id, content_hash, config)
            event(
                logger,
                "pipeline_stage_succeeded",
                stage="scene_detection_and_keyframes",
                content_hash=content_hash,
                scene_count=len(scenes),
            )
            scene_records = app.state.store.put_scenes(
                media["id"],
                [
                    {
                        "start_seconds": item.start_seconds,
                        "end_seconds": item.end_seconds,
                        "keyframe_path": str(item.keyframe_path),
                        "scene_spec": measured_scene_spec(item).model_dump(mode="json"),
                        "stage": "keyframe-selection:succeeded",
                    }
                    for item in scenes
                ],
            )
            return {"media": media, "scenes": scene_records}
        except PipelineError as exc:
            event(logger, "pipeline_stage_failed", project_id=project_id, reason=str(exc))
            raise HTTPException(400, str(exc)) from exc

    @app.get("/scenes/{scene_id}")
    def get_scene(scene_id: str) -> dict:
        try:
            return app.state.store.scene(scene_id)
        except KeyError as exc:
            raise HTTPException(404, "Scene not found") from exc

    @app.get("/scenes/{scene_id}/keyframe")
    def get_scene_keyframe(scene_id: str) -> FileResponse:
        try:
            keyframe = Path(app.state.store.scene_keyframe_path(scene_id)).resolve()
        except KeyError as exc:
            raise HTTPException(404, "Scene not found") from exc
        derived_root = config.derived_root.resolve()
        if (
            not keyframe.is_relative_to(derived_root)
            or keyframe.suffix.lower() not in {".jpg", ".jpeg"}
            or not keyframe.is_file()
        ):
            event(logger, "keyframe_unavailable", scene_id=scene_id)
            raise HTTPException(404, "Keyframe not found")
        event(logger, "keyframe_served", scene_id=scene_id)
        return FileResponse(keyframe, media_type="image/jpeg", filename=f"{scene_id}.jpg")

    @app.put("/scenes/{scene_id}/scene-spec")
    def save_scene_spec(scene_id: str, payload: SceneSpecInput) -> dict:
        try:
            return app.state.store.update_scene(
                scene_id,
                {
                    "scene_spec": payload.scene_spec.model_dump(mode="json"),
                    "stage": "human-correction:succeeded",
                },
            )
        except KeyError as exc:
            raise HTTPException(404, "Scene not found") from exc

    @app.post("/scenes/{scene_id}/reference-image")
    def attach_reference_image(scene_id: str, file: UploadFile = File(...)) -> dict:
        if not file.filename:
            raise HTTPException(400, "A filename is required")
        try:
            path, content_hash = write_reference_image(file.file, file.filename, scene_id, config)
            scene = app.state.store.set_reference_image(scene_id, str(path))
            event(logger, "reference_image_attached", scene_id=scene_id, content_hash=content_hash)
            return scene
        except PipelineError as exc:
            raise HTTPException(400, str(exc)) from exc
        except KeyError as exc:
            raise HTTPException(404, "Scene not found") from exc

    @app.post("/scenes/{scene_id}/prompts")
    def create_prompt(scene_id: str, request: CompileRequest) -> dict:
        try:
            scene = app.state.store.scene(scene_id)
        except KeyError as exc:
            raise HTTPException(404, "Scene not found") from exc
        compiled = compile_prompt(SceneSpec.model_validate(scene["scene_spec"]), request)
        if scene["reference_image_path"]:
            compiled = compiled.model_copy(
                update={
                    "first_frame_guidance": (
                        "A user-owned reference photo is attached locally. Add it manually as the "
                        "first-frame/image input in the generation tool; Frame2Prompt has not "
                        "sent it to any provider."
                    ),
                    "unsupported_feature_warnings": [
                        *compiled.unsupported_feature_warnings,
                        (
                            "Reference photo remains local and must be attached manually to a "
                            "generator."
                        ),
                    ],
                }
            )
        prompt = app.state.store.put_prompt(scene_id, compiled.model_dump(mode="json"))
        event(logger, "prompt_compiled", scene_id=scene_id, version=prompt["version"])
        return prompt

    @app.get("/scenes/{scene_id}/prompts")
    def list_prompts(scene_id: str) -> list[dict]:
        try:
            return app.state.store.prompt_versions(scene_id)
        except KeyError as exc:
            raise HTTPException(404, "Scene not found") from exc

    @app.get("/scenes/{scene_id}/export.json")
    def export_json(scene_id: str) -> dict:
        try:
            export = app.state.store.scene_export(scene_id)
            event(logger, "scene_exported", scene_id=scene_id, format="json")
            return export
        except KeyError as exc:
            raise HTTPException(404, "Scene not found") from exc

    @app.get("/scenes/{scene_id}/export.md", response_class=PlainTextResponse)
    def export_markdown(scene_id: str) -> str:
        try:
            export = app.state.store.scene_export(scene_id)
        except KeyError as exc:
            raise HTTPException(404, "Scene not found") from exc
        event(logger, "scene_exported", scene_id=scene_id, format="markdown")
        prompts = export["prompt_versions"]
        prompt_markdown = (
            "\n\n".join(
                f"## Prompt v{prompt['version']}\n\n{prompt['primary_prompt']}"
                for prompt in prompts
            )
            or "## Prompt versions\n\nNo prompt versions have been compiled."
        )
        return (
            f"# Scene {scene_id}\n\n## SceneSpec\n\n```json\n"
            f"{json.dumps(export['scene'], indent=2)}\n```\n\n{prompt_markdown}\n"
        )

    return app


def measured_scene_spec(scene) -> SceneSpec:
    measurements = measure_keyframe(scene.keyframe_path)
    evidence = [
        Evidence(
            timestamp_start_seconds=scene.start_seconds,
            timestamp_end_seconds=scene.end_seconds,
        )
    ]
    observed = {
        "confidence": measurements.confidence,
        "source": "opencv-local",
        "status": ObservationStatus.OBSERVED,
        "evidence": evidence,
    }
    return SceneSpec.unknown().model_copy(
        update={
            "palette": Observation(value=measurements.palette, **observed),
            "lighting": Observation(value=measurements.lighting, **observed),
            "texture": Observation(value=measurements.texture, **observed),
        }
    )


app = create_app()
