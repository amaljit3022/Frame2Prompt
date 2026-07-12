# Current limitations and operational boundaries

This document is the authoritative list of known functional and engineering limits as of the MVP commit. Treat any capability not marked **implemented and tested** as unavailable.

## Implemented and tested

| Capability | Evidence | Boundary |
| --- | --- | --- |
| File extension, size, and FFprobe container validation | `tests/test_api.py`, `tests/test_pipeline.py` | Extension is an early filter; FFprobe is the actual container check. |
| Original-media preservation | `test_probe_detects_and_extracts_without_changing_original` | The test verifies bytes only for its fixture. |
| Metadata, proxy, representative keyframe | FFmpeg integration fixture test | Proxy failure is skipped rather than retried. |
| Scene detection | PySceneDetect integration fixture test | The pipeline falls back to one scene if detection fails. |
| SceneSpec and deterministic compiler | Domain/compiler unit tests | Only generic profiles are verified. |
| Local API and browser build | FastAPI tests; `npm run lint`, `npm run build` | No browser-driven test has been run. |

## Not implemented

- Alembic migration scripts and PostgreSQL integration tests. Core projects, media, processing jobs, scenes, and prompt versions now use transactional SQLAlchemy persistence with SQLite development fallback; production migration management and the remaining planned entities are still absent.
- Redis/Dramatiq/Celery worker execution, job restart UI, progress streaming, retries, or durable per-stage error records.
- Any real VLM/local video model, OpenAI-compatible client, cloud-transfer warning UI, provider run, or automatic SceneSpec analysis. The UI only supports manual summary editing.
- Optical flow, lens/motion inference, feature matching, palette/contrast/blur measurements, audio analysis, or frame-range evidence generation.
- Langfuse, Promptfoo, Qdrant, DSPy, commercial generation providers, generation comparison, multi-user access, auth, or deletion confirmation/audit events.
- Alembic migration tests, frontend component tests, Playwright coverage, Docker execution, or GitHub Actions execution.

## Known risks

| Risk | Impact | Mitigation before production |
| --- | --- | --- |
| Schema bootstrap uses `create_all` | Production upgrades can drift or skip controlled transformations | Add and test Alembic migrations before a production deployment. |
| Sync HTTP pipeline | Upload request may time out | Move pipeline to an idempotent worker with persisted states. |
| PySceneDetect broad exception fallback | Undetected detector defects look like a single scene | Record detector failure explicitly and expose it to the user. |
| FFmpeg binary provenance | Licence/security ambiguity | Pin/distribute an audited LGPL-compatible binary. |
| Derived media access | Local filesystem permissions govern access | Add authenticated project authorization before shared deployment. |
| Logs are stdout only | No retention/search/alerting | Configure operator-controlled collector; do not enable telemetry by default. |

## Deliberate safeguards

No source-media downloading, scraping, implicit cloud upload, automatic original deletion, or vendor-specific prompt syntax exists in this MVP. Originals are never modified by the pipeline.
