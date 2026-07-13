# Operator and logging guide

## Start from a clean checkout

1. Read `AGENTS.md`, `README.md`, `docs/limitations.md`, `docs/architecture/overview.md`, and `THIRD_PARTY_COMPONENTS.md`.
2. Confirm `PROJECT_ROOT` resolves to the repository root and make no writes outside it.
3. Copy `.env.example` to `.env`; do not commit it. Set `FRAME2PROMPT_DATABASE_URL` to a local SQLite URL for development or a PostgreSQL URL for a deliberate production setup. Keep `FRAME2PROMPT_LOCAL_ONLY=true` and cloud VLM disabled unless a deliberate integration increment changes both code and documentation.
4. Install Python dependencies, run `pytest -q` and `ruff check .`; install web dependencies and run `npm run lint`, `npm run build` in `web`.
5. Run `npm run test:e2e` in `web` for the Chromium upload-to-timeline browser check. It starts isolated API/web servers on ports 40123/40124 and stores test output in ignored `.e2e-data`, avoiding interference with manually running development servers.
6. Start the API with `uvicorn frame2prompt.main:app --reload`. The web app needs `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000`.

## Docker Compose

Run `docker compose up --build` from `PROJECT_ROOT` to start the API, web app, and PostgreSQL. The only published loopback ports are `47180` for the API and `47181` for the web UI; support services stay on the internal Docker network. The API has a named `app-media` volume and PostgreSQL has `postgres-data`, so `docker compose down` preserves local work. Use `docker compose logs -f api` for JSON application logs. Do not use `docker compose down -v` unless you intend to erase the local database and derived media.

Reference photos are optional user-owned JPG, PNG, or WebP files. The browser stores them locally after validation and adds first-frame guidance to the prompt; it does not upload them to any AI provider. `FRAME2PROMPT_MAX_REFERENCE_IMAGE_BYTES` defaults to 20 MiB.

After a successful video upload, selecting a scene displays its representative keyframe. The browser loads `GET /scenes/{scene_id}/keyframe`; it serves only a generated JPEG verified to remain below the configured derived-media root. It never serves the original upload or exposes a local filesystem path.

After Compose is healthy, run `npm run test:docker` from `web` to execute the Chromium upload-to-timeline flow against the running containers at `127.0.0.1:47181`. It creates synthetic test data in the Docker volumes; use `docker compose down -v` only if you want to remove that test data as well.

## Logging contract

The API writes one JSON object per line to stdout. Every entry contains `timestamp`, `level`, `logger`, and `message`; pipeline entries also contain a safe `context` object. Never log request bodies, provider credentials, upload contents, or absolute original-media paths.

Expected messages include `application_started`, `project_created`, `pipeline_stage_succeeded`, `pipeline_stage_completed`, `pipeline_stage_failed`, `cloud_transfer_rejected`, `keyframe_served`, `keyframe_unavailable`, and `prompt_compiled`. Log context uses project IDs, scene IDs, content hashes, stage names, counts, and safe failure reasons.

`FRAME2PROMPT_LOG_LEVEL` controls verbosity. Secret-looking context keys (`api_key`, `authorization`, `password`, `secret`, `token`) are redacted by the formatter; this is defense in depth, not permission to pass secrets into logs.

## Database migrations

The API runs Alembic `upgrade head` at startup. For an explicit operator migration, run `alembic upgrade head` after setting `FRAME2PROMPT_DATABASE_URL` in the environment; use the same URL that the API will use. Revision `20260712_01` creates the implemented core tables. Do not use `Base.metadata.create_all()` or modify an existing migration; create a new revision and add SQLite and PostgreSQL migration tests.

The PostgreSQL migration test uses `FRAME2PROMPT_TEST_POSTGRES_URL`; GitHub Actions supplies a PostgreSQL 16 service. To run it locally, start an isolated database and set this URL, for example: `postgresql+psycopg://frame2prompt:frame2prompt@127.0.0.1:55432/frame2prompt_test`. The baseline revision has been executed successfully against PostgreSQL 16 locally.

## Troubleshooting

| Symptom | First check | Safe next step |
| --- | --- | --- |
| Upload rejected | JSON log `pipeline_stage_failed` reason | Verify extension, size, and `ffprobe -version`. |
| No proxy | `pipeline_stage_completed` with `skipped` | Inspect local FFmpeg codec support; original media remains intact. |
| Keyframe preview unavailable | `keyframe_unavailable` with the scene ID | Re-run the upload after confirming FFmpeg can extract representative frames; originals remain unchanged. |
| One scene for a multi-cut video | No detector-specific error is currently retained | Re-run fixture/manual reproduction; implement explicit detector failure persistence. |
| UI cannot reach API | Browser network request and API `/health` | Set `NEXT_PUBLIC_API_URL`; add CORS only as a scoped future change. |

## Handoff rules for an AI or engineer

Begin with a small, testable increment. Update the capability matrix/licence audit before adding an upstream dependency; update the limitation list when a limitation is removed or discovered. Do not call a feature production-ready until its tests and an operator-visible failure path exist. Preserve Git history; do not replace the JSON store silently—write a migration plan first.
