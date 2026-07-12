from frame2prompt.database import create_database_engine, create_session_factory, upgrade_database
from frame2prompt.store import SqlStore


def test_prompt_versions_are_returned_newest_first(tmp_path) -> None:
    url = f"sqlite:///{tmp_path / 'store.db'}"
    upgrade_database(url)
    store = SqlStore(create_session_factory(create_database_engine(url)))
    project = store.create_project("Prompt history")
    media = store.put_media(
        {
            "project_id": project["id"],
            "original_path": "original.mp4",
            "content_hash": "a" * 64,
            "metadata": {},
            "proxy_path": None,
            "stages": {"ingestion": "succeeded"},
        }
    )
    scene = store.put_scenes(
        media["id"],
        [
            {
                "start_seconds": 0,
                "end_seconds": 1,
                "keyframe_path": "frame.jpg",
                "scene_spec": {},
                "stage": "keyframe-selection:succeeded",
            }
        ],
    )[0]
    store.put_prompt(scene["id"], {"primary_prompt": "first"})
    store.put_prompt(scene["id"], {"primary_prompt": "second"})
    assert [prompt["primary_prompt"] for prompt in store.prompt_versions(scene["id"])] == [
        "second",
        "first",
    ]
    exported = store.scene_export(scene["id"])
    assert exported["scene"]["id"] == scene["id"]
    assert len(exported["prompt_versions"]) == 2
    attached = store.set_reference_image(scene["id"], "references/scene/reference.png")
    assert attached["reference_image_path"] == "references/scene/reference.png"
