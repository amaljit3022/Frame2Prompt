from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ObservationStatus(StrEnum):
    OBSERVED = "observed"
    ESTIMATED = "estimated"
    MODEL_INFERRED = "model-inferred"
    USER_SPECIFIED = "user-specified"
    UNKNOWN = "unknown"


class Evidence(BaseModel):
    timestamp_start_seconds: float | None = Field(default=None, ge=0)
    timestamp_end_seconds: float | None = Field(default=None, ge=0)
    frame_start: int | None = Field(default=None, ge=0)
    frame_end: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def ranges_are_ordered(self) -> Evidence:
        if self.timestamp_end_seconds is not None and self.timestamp_start_seconds is None:
            raise ValueError("timestamp_end_seconds requires timestamp_start_seconds")
        if self.frame_end is not None and self.frame_start is None:
            raise ValueError("frame_end requires frame_start")
        if (
            self.timestamp_start_seconds is not None
            and self.timestamp_end_seconds is not None
            and self.timestamp_end_seconds < self.timestamp_start_seconds
        ):
            raise ValueError("timestamp range must be ordered")
        if (
            self.frame_start is not None
            and self.frame_end is not None
            and self.frame_end < self.frame_start
        ):
            raise ValueError("frame range must be ordered")
        return self


class Observation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    value: Any = None
    confidence: float | None = Field(default=None, ge=0, le=1)
    source: str = "system"
    status: ObservationStatus = ObservationStatus.UNKNOWN
    evidence: list[Evidence] = Field(default_factory=list)
    history: list[Observation] = Field(default_factory=list)


Obs = Annotated[Observation, Field(default_factory=Observation)]


class SceneSpec(BaseModel):
    """Versioned canonical description; every derived field retains provenance."""

    model_config = ConfigDict(extra="forbid")
    schema_version: str = "1.0"
    scene_summary: Obs
    subjects: Obs
    environment: Obs
    props: Obs
    composition: Obs
    shot_size: Obs
    camera_angle: Obs
    camera_movement: Obs
    estimated_lens_class: Obs
    depth_of_field: Obs
    lighting: Obs
    palette: Obs
    texture: Obs
    grading: Obs
    subject_motion: Obs
    environmental_motion: Obs
    temporal_sequence: Obs
    audio_observations: Obs
    must_preserve: Obs
    must_avoid: Obs
    uncertain_observations: Obs

    @classmethod
    def unknown(cls) -> SceneSpec:
        return cls()


class CompileRequest(BaseModel):
    mode: str = "generic-cinematic-video"
    duration_seconds: float | None = Field(default=None, gt=0)
    aspect_ratio: str = "16:9"
    user_constraints: list[str] = Field(default_factory=list)


class CompiledPrompt(BaseModel):
    profile_id: str
    profile_version: str
    primary_prompt: str
    concise_prompt: str
    structured: dict[str, Any]
    negative_constraints: list[str]
    first_frame_guidance: str | None
    last_frame_guidance: str | None
    continuity_guidance: str | None
    unsupported_feature_warnings: list[str]
    uncertainty_warnings: list[str]
