import subprocess
from pathlib import Path

import pytest

from frame2prompt.pipeline import PipelineError, detect_scenes, ffprobe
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
    scenes = detect_scenes(tiny_video, "fixture-hash", settings)
    assert any(stream["codec_type"] == "video" for stream in metadata["streams"])
    assert scenes and scenes[0].keyframe_path.exists()
    assert tiny_video.read_bytes() == before


def test_unavailable_ffprobe_is_reported(tiny_video: Path, tmp_path: Path) -> None:
    with pytest.raises(PipelineError, match="unavailable"):
        ffprobe(tiny_video, Settings(storage_root=tmp_path, ffprobe_binary="missing-ffprobe"))
