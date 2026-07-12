from frame2prompt.compiler import compile_prompt
from frame2prompt.domain import CompileRequest, Observation, ObservationStatus, SceneSpec


def test_compiler_is_deterministic_and_surfaces_uncertainty() -> None:
    spec = SceneSpec.unknown().model_copy(
        update={
            "scene_summary": Observation(
                value="A cyclist at dusk", status=ObservationStatus.OBSERVED
            ),
            "must_avoid": Observation(value=["logos"], status=ObservationStatus.USER_SPECIFIED),
        }
    )
    request = CompileRequest(user_constraints=["natural motion"])
    first = compile_prompt(spec, request)
    second = compile_prompt(spec, request)
    assert first == second
    assert "cyclist" in first.primary_prompt
    assert first.negative_constraints == ["logos"]
    assert first.uncertainty_warnings
