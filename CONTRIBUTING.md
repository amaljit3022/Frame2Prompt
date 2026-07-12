# Contributing

Use Python 3.12–3.14, FFmpeg, and Node 22+. Copy `.env.example`, keep media fixtures tiny and redistributable, and never commit source media without clear rights.

Run `pytest` and `ruff check .` before a pull request. Keep changes focused, typed, documented, and covered by tests. Follow [change control](docs/change-control.md): update `CHANGELOG.md` for each release-facing increment, inspect the exact diff, and use one conventional commit. Do not add a provider, model weight, or binary without updating `THIRD_PARTY_COMPONENTS.md` and the licence audit.
