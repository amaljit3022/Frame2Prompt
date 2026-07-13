# Frame2Prompt

Local-first reference-video analysis for turning authorised footage into editable, versioned generation prompts.

## Status

| Capability | Status |
| --- | --- |
| Research and architecture baseline | Implemented |
| Core API, media pipeline, SceneSpec and prompt compiler | Implemented in MVP slice |
| Browser timeline/editor | Implemented MVP interface with representative-keyframe preview and SceneSpec editing |
| Cloud VLMs, Langfuse, Promptfoo, Qdrant, DSPy | Optional/planned; disabled by default |
| Commercial generation APIs and collaboration | Planned; out of scope |

See [architecture overview](docs/architecture/overview.md), [roadmap](docs/roadmap.md), and [third-party register](THIRD_PARTY_COMPONENTS.md).

## Documentation

- [Public guide](docs/public-guide.md) — supported workflow, local data handling, configuration, and current boundaries.
- [Limitations](docs/limitations.md) — authoritative, test-backed scope boundary and known risks.
- [Operator guide](docs/operations.md) — installation, migrations, Docker, logging, and troubleshooting.
- [Architecture](docs/architecture/overview.md) — system design and architectural decisions.
- [Contributing](CONTRIBUTING.md) — public contribution and change-control expectations.

Read [limitations](docs/limitations.md) before operating or extending the MVP, and use the [operator guide](docs/operations.md) for reproducible setup and log interpretation.

## Safety and scope

Only upload media you own or are authorised to analyse. Frame2Prompt does not download from platforms, scrape media, or transmit media to cloud providers unless an explicit provider is configured and a caller confirms the transfer.

## Quick start

Prerequisites: Python 3.12–3.14, Node 22+, and FFmpeg/FFprobe on `PATH`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
uvicorn frame2prompt.main:app --reload
```

The API is served at `http://127.0.0.1:8000`; use `GET /docs` for its interactive contract.

The API applies Alembic migrations to the configured database on startup. See the [operator guide](docs/operations.md#database-migrations) before changing database configuration.

## Docker

Run the complete local stack with no common host ports:

```powershell
docker compose up --build
```

Open the web app at `http://127.0.0.1:47181`; the API is at `http://127.0.0.1:47180`. PostgreSQL, Redis, and Qdrant are internal-only by default, so they do not occupy host ports. Stop the stack with `docker compose down`; append `-v` only when you deliberately want to delete local database and media volumes.

## Verification

```powershell
pytest
ruff check .
```

Actual command outcomes are recorded in the delivery report for each implementation increment.
