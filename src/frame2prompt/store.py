from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any


class LocalStore:
    """Small development repository; replace with SQLAlchemy implementation before production."""

    def __init__(self, root: Path):
        self.path = root.resolve() / "state.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write({"projects": {}, "media": {}, "scenes": {}, "prompts": {}})

    def _read(self) -> dict[str, Any]:
        return json.loads(self.path.read_text())

    def _write(self, state: dict[str, Any]) -> None:
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(state, indent=2))
        temporary.replace(self.path)

    def create_project(self, name: str) -> dict[str, Any]:
        state = self._read()
        project = {"id": uuid.uuid4().hex, "name": name}
        state["projects"][project["id"]] = project
        self._write(state)
        return project

    def put_media(self, record: dict[str, Any]) -> dict[str, Any]:
        state = self._read()
        record["id"] = uuid.uuid4().hex
        state["media"][record["id"]] = record
        self._write(state)
        return record

    def put_scenes(self, media_id: str, scenes: list[dict[str, Any]]) -> list[dict[str, Any]]:
        state = self._read()
        for scene in scenes:
            scene["id"] = uuid.uuid4().hex
            scene["media_id"] = media_id
            state["scenes"][scene["id"]] = scene
        self._write(state)
        return scenes

    def scene(self, scene_id: str) -> dict[str, Any]:
        return self._read()["scenes"][scene_id]

    def update_scene(self, scene_id: str, values: dict[str, Any]) -> dict[str, Any]:
        state = self._read()
        state["scenes"][scene_id].update(values)
        self._write(state)
        return state["scenes"][scene_id]

    def put_prompt(self, scene_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        state = self._read()
        versions = [p for p in state["prompts"].values() if p["scene_id"] == scene_id]
        payload.update({"id": uuid.uuid4().hex, "scene_id": scene_id, "version": len(versions) + 1})
        state["prompts"][payload["id"]] = payload
        self._write(state)
        return payload
