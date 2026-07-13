from pathlib import Path

from fastapi.testclient import TestClient

from frame2prompt.main import create_app
from frame2prompt.settings import Settings


def test_project_and_corrupt_upload_are_handled(tmp_path) -> None:
    with TestClient(create_app(Settings(storage_root=tmp_path))) as client:
        project = client.post("/projects", json={"name": "Test"}).json()
        response = client.post(
            f"/projects/{project['id']}/media",
            files={"file": ("bad.mp4", b"not a video", "video/mp4")},
        )
    assert response.status_code == 400
    assert "FFprobe" in response.json()["detail"]


def test_cloud_requires_explicit_confirmation(tmp_path) -> None:
    settings = Settings(storage_root=tmp_path, enable_cloud_vlm=True)
    with TestClient(create_app(settings)) as client:
        response = client.post(
            "/projects/x/media", files={"file": ("video.mp4", b"x", "video/mp4")}
        )
    assert response.status_code == 400
    assert "confirmation" in response.json()["detail"]


def test_project_is_persisted_in_sqlite(tmp_path) -> None:
    settings = Settings(storage_root=tmp_path)
    with TestClient(create_app(settings)) as client:
        project = client.post("/projects", json={"name": "Durable"}).json()
    with TestClient(create_app(settings)) as client:
        duplicate = client.post("/projects", json={"name": "Second"}).json()
    assert project["id"] != duplicate["id"]
    assert (tmp_path / "frame2prompt.db").exists()


def test_browser_origin_is_limited_to_local_web_app(tmp_path) -> None:
    with TestClient(create_app(Settings(storage_root=tmp_path))) as client:
        allowed = client.options(
            "/projects",
            headers={
                "Origin": "http://127.0.0.1:3000",
                "Access-Control-Request-Method": "POST",
            },
        )
        rejected = client.options(
            "/projects",
            headers={
                "Origin": "https://untrusted.example",
                "Access-Control-Request-Method": "POST",
            },
        )
    assert allowed.headers["access-control-allow-origin"] == "http://127.0.0.1:3000"
    assert rejected.status_code == 400


def test_scene_keyframe_is_previewable_without_exposing_its_local_path(tmp_path) -> None:
    fixture = Path(__file__).parent / "fixtures" / "scene-cut.mp4"
    with TestClient(create_app(Settings(storage_root=tmp_path))) as client:
        project = client.post("/projects", json={"name": "Keyframe preview"}).json()
        upload = client.post(
            f"/projects/{project['id']}/media",
            files={"file": ("scene-cut.mp4", fixture.read_bytes(), "video/mp4")},
        )
        assert upload.status_code == 200
        scene = upload.json()["scenes"][0]
        assert "keyframe_path" not in scene
        preview = client.get(f"/scenes/{scene['id']}/keyframe")
    assert preview.status_code == 200
    assert preview.headers["content-type"] == "image/jpeg"
    assert preview.content.startswith(b"\xff\xd8")
