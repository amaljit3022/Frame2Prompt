"""Enforce the repository's minimal traceability policy."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE_PREFIXES = ("src/", "web/src/", "migrations/")
TEST_PREFIXES = ("tests/", "web/tests/")
DOCUMENTATION_PREFIXES = ("docs/", "CHANGELOG.md", "README.md", "AGENTS.md")


def git(*args: str) -> list[str]:
    result = subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True)
    return [line for line in result.stdout.splitlines() if line]


def staged_files() -> list[str]:
    return git("diff", "--cached", "--name-only")


def validate_staged(files: list[str]) -> list[str]:
    source_changed = any(path.startswith(CODE_PREFIXES) for path in files)
    if not source_changed:
        return []
    errors = []
    if not any(path.startswith(TEST_PREFIXES) for path in files):
        errors.append("staged source changes require a staged test change")
    if not any(path.startswith(DOCUMENTATION_PREFIXES) for path in files):
        errors.append("staged source changes require docs or CHANGELOG.md")
    return errors


def validate_head() -> list[str]:
    errors = []
    if git("status", "--porcelain"):
        errors.append("working tree must be clean")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    version = next(
        line.split('"')[1]
        for line in (ROOT / "pyproject.toml").read_text(encoding="utf-8").splitlines()
        if line.startswith("version =")
    )
    if "## [Unreleased]" not in changelog:
        errors.append("CHANGELOG.md must include an Unreleased section")
    if f"## [{version}]" not in changelog:
        errors.append(f"CHANGELOG.md must include release version {version}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("--head", action="store_true")
    args = parser.parse_args()
    errors = validate_staged(staged_files()) if args.staged else validate_head()
    if errors:
        print("Change-control check failed:", *errors, sep="\n- ", file=sys.stderr)
        return 1
    print("Change-control check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
