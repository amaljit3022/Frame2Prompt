import subprocess
from pathlib import Path

import pytest

from frame2prompt.pipeline import (
    PipelineError,
    detect_scenes,
    ffprobe,
    measure_keyframe,
    write_reference_image,
    write_upload,
)
from frame2prompt.settings import Settings


@pytest.fixture
def tiny_video(tmp_path: Path) -> Path:
    video = tmp_path / "fixture.mp4"
    result = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "color=c=blue:s=64x64:d=0.5",
            "-f",
            "lavfi",
            "-i",
            "color=c=red:s=64x64:d=0.5",
            "-filter_complex",
            "[0:v][1:v]concat=n=2:v=1:a=0",
            "-pix_fmt",
            "yuv420p",
            str(video),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    return video


def test_probe_detects_and_extracts_without_changing_original(
    tiny_video: Path, tmp_path: Path
) -> None:
    before = tiny_video.read_bytes()
    settings = Settings(storage_root=tmp_path / "storage")
    metadata = ffprobe(tiny_video, settings)
    scenes = detect_scenes(tiny_video, "a" * 32, "fixture-hash", settings)
    assert any(stream["codec_type"] == "video" for stream in metadata["streams"])
    assert scenes and scenes[0].keyframe_path.exists()
    assert tiny_video.read_bytes() == before


def test_unavailable_ffprobe_is_reported(tiny_video: Path, tmp_path: Path) -> None:
    with pytest.raises(PipelineError, match="unavailable"):
        ffprobe(tiny_video, Settings(storage_root=tmp_path, ffprobe_binary="missing-ffprobe"))


def test_keyframe_measurements_are_local_and_descriptive(tiny_video: Path, tmp_path: Path) -> None:
    settings = Settings(storage_root=tmp_path / "storage")
    frame = detect_scenes(tiny_video, "a" * 32, "fixture-hash", settings)[0].keyframe_path
    measurements = measure_keyframe(frame)
    assert measurements.palette.startswith("average palette #")
    assert measurements.lighting in {"low-key", "mid-key", "high-key"}
    assert measurements.texture in {"low visual texture", "detailed visual texture"}
    assert measurements.confidence == 1.0


def test_uploads_use_project_hash_paths_and_deduplicate_files(tmp_path: Path) -> None:
    project_id = "a" * 32
    source = tmp_path / "source.mp4"
    source.write_bytes(b"same-video-content")
    settings = Settings(storage_root=tmp_path / "storage")
    with source.open("rb") as first:
        original, content_hash = write_upload(first, "reference.mp4", project_id, settings)
    with source.open("rb") as second:
        duplicate, duplicate_hash = write_upload(second, "renamed.mp4", project_id, settings)
    assert content_hash == duplicate_hash
    assert original == duplicate
    assert original.parent == settings.media_root / project_id / content_hash
    assert original.read_bytes() == b"same-video-content"


def test_reference_image_is_validated_and_stored_locally(tmp_path: Path) -> None:
    fixture = Path(__file__).parent / "fixtures" / "reference-blue.png"
    settings = Settings(storage_root=tmp_path / "storage")
    with fixture.open("rb") as image:
        path, content_hash = write_reference_image(image, fixture.name, "b" * 32, settings)
    assert path.exists()
    assert path.parent == settings.reference_root / ("b" * 32) / content_hash
    assert path.suffix == ".png"
