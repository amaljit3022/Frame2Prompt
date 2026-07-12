import importlib.util
from pathlib import Path


def _module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "check_change_control.py"
    spec = importlib.util.spec_from_file_location("change_control", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_source_changes_require_tests_and_documentation() -> None:
    module = _module()
    assert len(module.validate_staged(["src/frame2prompt/main.py"])) == 2
    assert (
        module.validate_staged(
            ["src/frame2prompt/main.py", "tests/test_main.py", "docs/architecture/overview.md"]
        )
        == []
    )


def test_non_source_changes_do_not_require_test_or_documentation() -> None:
    assert _module().validate_staged(["README.md"]) == []
