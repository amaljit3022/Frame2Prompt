# Change control and Git versioning

Every implementation increment must be reconstructable from Git alone. The required sequence is: inspect the clean baseline, state the smallest target, modify only scoped files, inspect the exact diff, run proportional checks, update tests/documentation/`CHANGELOG.md`, and create one conventional commit.

## Mandatory controls

- The local pre-commit hook rejects staged source or migration changes unless the same staged set includes a test and either a documentation file or `CHANGELOG.md`.
- CI runs `scripts/check_change_control.py --head`, which fails if the checkout is dirty or the changelog does not contain the package version and an Unreleased section.
- Use `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `build:`, or `chore:` commit subjects. Keep one atomic behavioral intention per commit.
- Never amend shared history, force-push, reset hard, or silently fold an unrelated user change into an increment.
- Bump `pyproject.toml` using semantic versioning before a release; record the release date and commit references in `CHANGELOG.md`.

## Exact-change audit

Before committing, run:

```powershell
git status --short --branch
git diff --check
git diff --stat
git diff -- <affected paths>
pytest -q
ruff check .
```

The final delivery record must name the commit, test commands and outcomes, and known limitations. `git show --stat <commit>` and `git show <commit> -- <path>` are the canonical debugging entry points.
