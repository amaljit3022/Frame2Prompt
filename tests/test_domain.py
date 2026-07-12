import pytest
from pydantic import ValidationError

from frame2prompt.domain import Evidence, Observation, ObservationStatus, SceneSpec


def test_unknown_scene_spec_has_all_canonical_fields() -> None:
    spec = SceneSpec.unknown()
    assert spec.camera_movement.status is ObservationStatus.UNKNOWN
    assert spec.schema_version == "1.0"


def test_evidence_rejects_reversed_timestamp_and_frame_ranges() -> None:
    with pytest.raises(ValidationError):
        Evidence(timestamp_start_seconds=3, timestamp_end_seconds=2)
    with pytest.raises(ValidationError):
        Evidence(frame_start=8, frame_end=7)


def test_user_override_can_retain_prior_machine_observation() -> None:
    observed = Observation(
        value="low-key", source="opencv-local", status=ObservationStatus.OBSERVED
    )
    override = Observation(
        value="high-key",
        source="user",
        status=ObservationStatus.USER_SPECIFIED,
        history=[observed],
    )
    assert override.history[0].value == "low-key"
    assert override.history[0].status is ObservationStatus.OBSERVED
