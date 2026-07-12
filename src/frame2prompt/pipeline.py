from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import uuid
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from frame2prompt.settings import Settings

ALLOWED_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm"}
ALLOWED_REFERENCE_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


class PipelineError(RuntimeError):
    pass


@dataclass(frozen=True)
class DetectedScene:
    start_seconds: float
    end_seconds: float
    keyframe_path: Path


@dataclass(frozen=True)
class VisualMeasurements:
    palette: str
    lighting: str
    texture: str
    confidence: float


def safe_name(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise PipelineError("Unsupported video file type")
    return f"{uuid.uuid4().hex}{suffix}"


def safe_project_id(project_id: str) -> str:
    if len(project_id) != 32 or not project_id.isalnum():
        raise PipelineError("Invalid project identifier")
    return project_id


def safe_scene_id(scene_id: str) -> str:
    if len(scene_id) != 32 or not scene_id.isalnum():
        raise PipelineError("Invalid scene identifier")
    return scene_id


def require_binary(binary: str) -> None:
    if shutil.which(binary) is None:
        raise PipelineError(f"Required binary is unavailable: {binary}")


def ffprobe(path: Path, settings: Settings) -> dict:
    require_binary(settings.ffprobe_binary)
    result = subprocess.run(
        [
            settings.ffprobe_binary,
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            str(path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise PipelineError("FFprobe could not read the uploaded video")
    payload = json.loads(result.stdout)
    if not any(stream.get("codec_type") == "video" for stream in payload.get("streams", [])):
        raise PipelineError("Uploaded file does not contain a video stream")
    return payload


def write_upload(source, filename: str, project_id: str, settings: Settings) -> tuple[Path, str]:
    project_id = safe_project_id(project_id)
    suffix = Path(safe_name(filename)).suffix
    incoming_dir = settings.media_root / ".incoming"
    incoming_dir.mkdir(parents=True, exist_ok=True)
    temporary = incoming_dir / f"{uuid.uuid4().hex}{suffix}"
    hasher = hashlib.sha256()
    total = 0
    with temporary.open("xb") as output:
        while chunk := source.read(1024 * 1024):
            total += len(chunk)
            if total > settings.max_upload_bytes:
                output.close()
                temporary.unlink(missing_ok=True)
                raise PipelineError("Upload exceeds configured size limit")
            hasher.update(chunk)
            output.write(chunk)
    content_hash = hasher.hexdigest()
    destination = settings.media_root / project_id / content_hash / f"original{suffix}"
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        temporary.unlink(missing_ok=True)
    else:
        temporary.replace(destination)
    return destination, content_hash


def write_reference_image(
    source, filename: str, scene_id: str, settings: Settings
) -> tuple[Path, str]:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_REFERENCE_IMAGE_EXTENSIONS:
        raise PipelineError("Unsupported reference image type")
    scene_id = safe_scene_id(scene_id)
    incoming_dir = settings.reference_root / ".incoming"
    incoming_dir.mkdir(parents=True, exist_ok=True)
    temporary = incoming_dir / f"{uuid.uuid4().hex}{suffix}"
    hasher = hashlib.sha256()
    total = 0
    with temporary.open("xb") as output:
        while chunk := source.read(1024 * 1024):
            total += len(chunk)
            if total > settings.max_reference_image_bytes:
                output.close()
                temporary.unlink(missing_ok=True)
                raise PipelineError("Reference image exceeds configured size limit")
            hasher.update(chunk)
            output.write(chunk)
    if cv2.imread(str(temporary), cv2.IMREAD_COLOR) is None:
        temporary.unlink(missing_ok=True)
        raise PipelineError("Reference image could not be decoded")
    content_hash = hasher.hexdigest()
    destination = settings.reference_root / scene_id / content_hash / f"reference{suffix}"
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        temporary.unlink(missing_ok=True)
    else:
        temporary.replace(destination)
    return destination, content_hash


def generate_proxy(
    source: Path, project_id: str, content_hash: str, settings: Settings
) -> Path | None:
    require_binary(settings.ffmpeg_binary)
    destination = settings.derived_root / safe_project_id(project_id) / content_hash / "proxy.mp4"
    if destination.exists():
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    command = [
        settings.ffmpeg_binary,
        "-y",
        "-i",
        str(source),
        "-vf",
        "scale='min(854,iw)':-2",
        "-c:v",
        "libx264",
        "-crf",
        "28",
        "-an",
        str(destination),
    ]
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    if result.returncode:
        destination.unlink(missing_ok=True)
        return None
    return destination


def detect_scenes(
    source: Path, project_id: str, content_hash: str, settings: Settings
) -> list[DetectedScene]:
    require_binary(settings.ffmpeg_binary)
    metadata = ffprobe(source, settings)
    duration = float(metadata["format"].get("duration", 0))
    if duration <= 0:
        raise PipelineError("Video duration is not available")
    cuts: list[tuple[float, float]] = []
    try:
        from scenedetect import ContentDetector, detect

        raw = detect(str(source), ContentDetector())
        cuts = [(start.get_seconds(), end.get_seconds()) for start, end in raw]
    except Exception:  # Detector failures preserve a usable single-scene workflow.
        cuts = []
    if not cuts:
        cuts = [(0.0, duration)]
    result: list[DetectedScene] = []
    for number, (start, end) in enumerate(cuts):
        timestamp = start + ((end - start) / 2)
        frame = (
            settings.derived_root
            / safe_project_id(project_id)
            / content_hash
            / "frames"
            / f"scene-{number:04d}.jpg"
        )
        if not frame.exists():
            frame.parent.mkdir(parents=True, exist_ok=True)
            extract = subprocess.run(
                [
                    settings.ffmpeg_binary,
                    "-y",
                    "-ss",
                    f"{timestamp:.3f}",
                    "-i",
                    str(source),
                    "-frames:v",
                    "1",
                    "-q:v",
                    "2",
                    str(frame),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            if extract.returncode:
                raise PipelineError("FFmpeg could not extract a representative keyframe")
        result.append(DetectedScene(start, end, frame))
    return result


def measure_keyframe(path: Path) -> VisualMeasurements:
    """Measure broad visual properties locally; classifications are not model inferences."""
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if image is None:
        raise PipelineError("OpenCV could not read the representative keyframe")
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    mean_rgb = np.mean(rgb, axis=(0, 1)).round().astype(int)
    red, green, blue = (int(channel) for channel in mean_rgb)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    luminance = float(np.mean(gray))
    contrast = float(np.std(gray))
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    lighting = "low-key" if luminance < 85 else "high-key" if luminance > 170 else "mid-key"
    texture = "low visual texture" if sharpness < 20 else "detailed visual texture"
    palette = f"average palette #{red:02x}{green:02x}{blue:02x}; contrast {contrast:.0f}"
    return VisualMeasurements(
        palette=palette,
        lighting=lighting,
        texture=texture,
        confidence=1.0,
    )
