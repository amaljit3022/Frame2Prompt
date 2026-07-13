# Changelog

This project follows Keep a Changelog and Semantic Versioning. Entries name the Git commit that introduced the change so any observed behavior can be traced to an exact diff.

## [Unreleased]

- Render each selected scene's representative keyframe through a constrained local API endpoint, without exposing filesystem paths to the browser.
- Require staged code changes to include tests and documentation/changelog updates through the local change-control hook.
- Store local media by project and content hash, deduplicate repeat uploads, and permit only configured local browser origins.
- Add Playwright Chromium coverage for the browser project-creation and upload-readiness flow.
- Verify synthetic-video upload through scene/keyframe timeline rendering in Playwright.
- Populate initial SceneSpec palette, lighting, and texture from local OpenCV keyframe measurements.
- Expose all prompt-driving SceneSpec fields for browser editing while preserving replaced observations in field history.
- Render and reload versioned compiled prompt assets in the browser.
- Export a SceneSpec and all saved prompt versions as JSON or Markdown from the browser.
- Add a simple Docker Compose API/web/PostgreSQL stack using dedicated loopback ports.
- Declare the API's Uvicorn runtime dependency so the Docker API image starts independently of local global packages.
- Make Alembic migration discovery work from the packaged Docker API image.
- Replace the ambiguous hidden upload control with an explicit project-gated file-picker button and failure feedback.
- Add a Playwright profile that verifies the upload workflow against the running Docker containers.
- Allow a user-owned local reference photo to guide first-frame instructions without any automatic provider upload.

## [0.1.0] - 2026-07-12

- `d95d6a5` — Initial local-first MVP: upload, FFprobe, proxy/keyframes, scene detection, SceneSpec, compiler, exports, API and web shell.
- `4c3c936` — Structured redacted logging and operational handoff documentation.
- `2bfbcf4` — Transactional SQLAlchemy persistence for core workflow records.
- `b45f704` — Alembic baseline migration and SQLite migration verification.
- `ffa246b` — PostgreSQL 16 migration integration test and CI service.
