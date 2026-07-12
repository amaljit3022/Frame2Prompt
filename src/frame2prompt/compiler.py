from __future__ import annotations

from importlib.resources import files
from typing import Any

import yaml

from frame2prompt.domain import CompiledPrompt, CompileRequest, ObservationStatus, SceneSpec


def profile_for(mode: str) -> dict[str, Any]:
    profiles = yaml.safe_load(files("frame2prompt").joinpath("profiles.yml").read_text())
    try:
        return profiles[mode]
    except KeyError as exc:
        raise ValueError(f"Unknown prompt profile: {mode}") from exc


def _text(spec: SceneSpec, name: str) -> str:
    value = getattr(spec, name).value
    if value is None or value == "":
        return ""
    return ", ".join(value) if isinstance(value, list) else str(value)


def compile_prompt(spec: SceneSpec, request: CompileRequest) -> CompiledPrompt:
    profile = profile_for(request.mode)
    ordered = [_text(spec, field) for field in profile["field_order"] if _text(spec, field)]
    ordered.extend(request.user_constraints)
    primary = ", ".join(ordered) or "Cinematic scene; preserve observed reference details."
    uncertainty = [
        field
        for field in profile["field_order"]
        if getattr(spec, field).status
        in {
            ObservationStatus.UNKNOWN,
            ObservationStatus.ESTIMATED,
            ObservationStatus.MODEL_INFERRED,
        }
    ]
    negative = [str(item) for item in spec.must_avoid.value or []]
    structured = {
        "scene_spec_version": spec.schema_version,
        "mode": request.mode,
        "duration_seconds": request.duration_seconds,
        "aspect_ratio": request.aspect_ratio,
        "fields": {field: getattr(spec, field).value for field in profile["field_order"]},
        "constraints": request.user_constraints,
    }
    return CompiledPrompt(
        profile_id=profile["id"],
        profile_version=profile["version"],
        primary_prompt=primary,
        concise_prompt=", ".join(ordered[:4]) or primary,
        structured=structured,
        negative_constraints=negative,
        first_frame_guidance=_text(spec, "temporal_sequence") or None,
        last_frame_guidance=None,
        continuity_guidance=_text(spec, "subject_motion") or None,
        unsupported_feature_warnings=["Profile does not encode vendor-specific camera syntax."]
        if profile.get("vendor_neutral")
        else [],
        uncertainty_warnings=[f"{field} is not directly observed" for field in uncertainty],
    )
