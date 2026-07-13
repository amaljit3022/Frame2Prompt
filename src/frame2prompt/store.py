from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from frame2prompt.models import MediaAsset, ProcessingJob, Project, PromptVersion, Scene


class SqlStore:
    """Transactional persistence for the currently implemented vertical slice."""

    def __init__(self, sessions: sessionmaker[Session]):
        self.sessions = sessions

    def create_project(self, name: str) -> dict[str, Any]:
        project = Project(id=uuid.uuid4().hex, name=name)
        with self.sessions.begin() as session:
            session.add(project)
        return {"id": project.id, "name": project.name}

    def project_exists(self, project_id: str) -> bool:
        with self.sessions() as session:
            return session.get(Project, project_id) is not None

    def media_by_project_hash(self, project_id: str, content_hash: str) -> dict[str, Any] | None:
        with self.sessions() as session:
            media = session.scalar(
                select(MediaAsset).where(
                    MediaAsset.project_id == project_id, MediaAsset.content_hash == content_hash
                )
            )
            if not media:
                return None
            scenes = session.scalars(select(Scene).where(Scene.media_id == media.id)).all()
            return {
                "media": self._media_record(media),
                "scenes": [self._scene_record(scene) for scene in scenes],
            }

    def put_media(self, record: dict[str, Any]) -> dict[str, Any]:
        media = MediaAsset(
            id=uuid.uuid4().hex,
            project_id=record["project_id"],
            original_path=record["original_path"],
            content_hash=record["content_hash"],
            metadata_json=record["metadata"],
            proxy_path=record["proxy_path"],
            stages_json=record["stages"],
        )
        with self.sessions.begin() as session:
            session.add(media)
            for stage, status in record["stages"].items():
                session.add(
                    ProcessingJob(
                        id=uuid.uuid4().hex, media_id=media.id, stage=stage, status=status
                    )
                )
        return {**record, "id": media.id}

    def put_scenes(self, media_id: str, scenes: list[dict[str, Any]]) -> list[dict[str, Any]]:
        with self.sessions.begin() as session:
            for record in scenes:
                record["id"] = uuid.uuid4().hex
                record["media_id"] = media_id
                session.add(
                    Scene(
                        id=record["id"],
                        media_id=media_id,
                        start_seconds=record["start_seconds"],
                        end_seconds=record["end_seconds"],
                        keyframe_path=record["keyframe_path"],
                        reference_image_path=None,
                        scene_spec_json=record["scene_spec"],
                        stage=record["stage"],
                    )
                )
        return [
            {key: value for key, value in record.items() if key != "keyframe_path"}
            for record in scenes
        ]

    def scene(self, scene_id: str) -> dict[str, Any]:
        with self.sessions() as session:
            scene = session.get(Scene, scene_id)
            if not scene:
                raise KeyError(scene_id)
            return self._scene_record(scene)

    def scene_keyframe_path(self, scene_id: str) -> str:
        with self.sessions() as session:
            scene = session.get(Scene, scene_id)
            if not scene:
                raise KeyError(scene_id)
            return scene.keyframe_path

    def update_scene(self, scene_id: str, values: dict[str, Any]) -> dict[str, Any]:
        with self.sessions.begin() as session:
            scene = session.get(Scene, scene_id)
            if not scene:
                raise KeyError(scene_id)
            scene.scene_spec_json = values["scene_spec"]
            scene.stage = values["stage"]
            session.flush()
            return self._scene_record(scene)

    def set_reference_image(self, scene_id: str, reference_image_path: str) -> dict[str, Any]:
        with self.sessions.begin() as session:
            scene = session.get(Scene, scene_id)
            if not scene:
                raise KeyError(scene_id)
            scene.reference_image_path = reference_image_path
            session.flush()
            return self._scene_record(scene)

    def put_prompt(self, scene_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        with self.sessions.begin() as session:
            if not session.get(Scene, scene_id):
                raise KeyError(scene_id)
            latest_version = session.scalar(
                select(func.max(PromptVersion.version)).where(PromptVersion.scene_id == scene_id)
            )
            version = (latest_version or 0) + 1
            prompt = PromptVersion(
                id=uuid.uuid4().hex, scene_id=scene_id, version=version, payload_json=payload
            )
            session.add(prompt)
        return {**payload, "id": prompt.id, "scene_id": scene_id, "version": version}

    def prompt_versions(self, scene_id: str) -> list[dict[str, Any]]:
        with self.sessions() as session:
            if not session.get(Scene, scene_id):
                raise KeyError(scene_id)
            prompts = session.scalars(
                select(PromptVersion)
                .where(PromptVersion.scene_id == scene_id)
                .order_by(PromptVersion.version.desc())
            ).all()
            return [
                {
                    **prompt.payload_json,
                    "id": prompt.id,
                    "scene_id": scene_id,
                    "version": prompt.version,
                }
                for prompt in prompts
            ]

    def scene_export(self, scene_id: str) -> dict[str, Any]:
        return {"scene": self.scene(scene_id), "prompt_versions": self.prompt_versions(scene_id)}

    @staticmethod
    def _media_record(media: MediaAsset) -> dict[str, Any]:
        return {
            "id": media.id,
            "project_id": media.project_id,
            "original_path": media.original_path,
            "content_hash": media.content_hash,
            "metadata": media.metadata_json,
            "proxy_path": media.proxy_path,
            "stages": media.stages_json,
        }

    @staticmethod
    def _scene_record(scene: Scene) -> dict[str, Any]:
        return {
            "id": scene.id,
            "media_id": scene.media_id,
            "start_seconds": scene.start_seconds,
            "end_seconds": scene.end_seconds,
            "reference_image_path": scene.reference_image_path,
            "scene_spec": scene.scene_spec_json,
            "stage": scene.stage,
        }
