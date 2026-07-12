from frame2prompt.domain import ObservationStatus
from frame2prompt.main import measured_scene_spec
from frame2prompt.pipeline import DetectedScene, VisualMeasurements


def test_measured_scene_spec_marks_values_as_observed(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(
        "frame2prompt.main.measure_keyframe",
        lambda _: VisualMeasurements(
            "average palette #ff0000; contrast 0", "high-key", "low visual texture", 1.0
        ),
    )
    spec = measured_scene_spec(DetectedScene(1.0, 2.0, tmp_path / "frame.jpg"))
    assert spec.palette.status is ObservationStatus.OBSERVED
    assert spec.palette.source == "opencv-local"
    assert spec.palette.evidence[0].timestamp_start_seconds == 1.0
