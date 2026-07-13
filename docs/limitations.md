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
| Local API, browser build, project setup, and video timeline | FastAPI tests; Next lint/build; Playwright Chromium | Browser test uses a synthetic fixture; real-world browser performance is untested. |
| Browser video upload, scene timeline, and representative-keyframe preview | Playwright Chromium test | API connectivity errors are shown to the user; VLM analysis remains unavailable. |
| Project/hash-organized local media and repeat-upload reuse | Pipeline/API tests | Dedupe is scoped to a project and synchronous. |
| Local keyframe palette, lighting, and texture measurements | Pipeline/domain tests | Measurements are broad pixel statistics, not semantic scene understanding. |
| Browser editing of prompt-driving SceneSpec fields | Playwright Chromium test | Input values are editable; full revision-history browsing UI is not yet implemented. |
| Browser compiled prompt asset display | Playwright Chromium test | The UI renders the latest stored version; version comparison and export controls remain pending. |
| Scene-plus-prompt JSON and Markdown export | Store/API/browser-link tests | Browser provides download links; custom export templates remain pending. |
| Docker Compose local stack | API/web health probes and container-targeted Playwright flow | It retains synthetic browser-test data in named volumes. |
| Explicit browser upload control | Playwright enabled/disabled control assertions | Native file-picker UI itself is provided by the browser/OS. |
| Optional local reference photo attachment | API/pipeline/browser tests | The photo is not semantically analysed or sent to providers; users attach it manually in generation tools. |

## Not implemented

- The remaining planned persistence entities. Core projects, media, processing jobs, scenes, and prompt versions use transactional SQLAlchemy persistence and an Alembic baseline migration; SQLite and PostgreSQL 16 upgrades are tested.
- Redis/Dramatiq/Celery worker execution, job restart UI, progress streaming, retries, or durable per-stage error records. Repeated same-project uploads are deduplicated, but first-time processing remains synchronous.
- Any real VLM/local video model, OpenAI-compatible client, cloud-transfer warning UI, provider run, or semantic automatic SceneSpec analysis. The UI supports manual editing of prompt-driving fields, local pixel-statistic observations, and optional local reference-photo guidance.
- Optical flow, lens/motion inference, feature matching, palette/contrast/blur measurements, audio analysis, or frame-range evidence generation.
- Langfuse, Promptfoo, Qdrant, DSPy, commercial generation providers, generation comparison, multi-user access, auth, or deletion confirmation/audit events.
- Frontend component tests, full browser upload/timeline coverage, Docker Compose execution, or GitHub Actions execution.

## Known risks

| Risk | Impact | Mitigation before production |
| --- | --- | --- |
| Migration only covers core tables | New entities can ship without safe upgrade/downgrade coverage | Require SQLite and PostgreSQL migration tests for every revision. |
| Sync HTTP pipeline | Upload request may time out | Move pipeline to an idempotent worker with persisted states. |
| PySceneDetect broad exception fallback | Undetected detector defects look like a single scene | Record detector failure explicitly and expose it to the user. |
| FFmpeg binary provenance | Licence/security ambiguity | Pin/distribute an audited LGPL-compatible binary. |
| Derived media access | Local filesystem permissions govern access | Add authenticated project authorization before shared deployment. |
| Logs are stdout only | No retention/search/alerting | Configure operator-controlled collector; do not enable telemetry by default. |

## Deliberate safeguards

No source-media downloading, scraping, implicit cloud upload, automatic original deletion, or vendor-specific prompt syntax exists in this MVP. Originals are never modified by the pipeline.
