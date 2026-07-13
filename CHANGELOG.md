# Changelog

This project follows Keep a Changelog and Semantic Versioning. Entries name the Git commit that introduced the change so any observed behavior can be traced to an exact diff.

## [Unreleased]

- Documentation: add a public guide for the supported local-first workflow, media handling, and MVP boundaries.
- Documentation: expand the public guide with setup, configuration, privacy, output, and contribution reference material.

## [0.1.1] - 2026-07-13

- `4c3c936` — Add structured operational logging and handoff documentation.
- `2bfbcf4` — Persist core projects, media, jobs, scenes, and prompt versions transactionally.
- `b45f704`, `ffa246b` — Add Alembic migrations with SQLite and PostgreSQL verification.
- `9a90a55` — Enforce Git-based change control for staged source changes.
- `07a0a4a` — Organize, validate, and deduplicate local media by project and content hash.
- `44c9845`, `96352c2` — Cover browser project creation and video upload through the scene timeline.
- `d3d5456` — Populate local palette, lighting, and texture observations from representative keyframes.
- `8d1ff07` — Expose prompt-driving SceneSpec fields for browser editing with observation history.
- `b7cadaf`, `54e82b4` — Render versioned prompt assets and export SceneSpec/prompt bundles.
- `95dbedf`, `d26829b`, `14f779c` — Add the Docker stack, explicit upload control, and Docker browser verification.
- `58bf20d` — Add local-only reference photo attachment and first-frame guidance.
- `698f1ac` — Render selected representative keyframes through a constrained local API endpoint without exposing filesystem paths.

## [0.1.0] - 2026-07-12

- `d95d6a5` — Initial local-first MVP: upload, FFprobe, proxy/keyframes, scene detection, SceneSpec, compiler, exports, API and web shell.
- `4c3c936` — Structured redacted logging and operational handoff documentation.
- `2bfbcf4` — Transactional SQLAlchemy persistence for core workflow records.
- `b45f704` — Alembic baseline migration and SQLite migration verification.
- `ffa246b` — PostgreSQL 16 migration integration test and CI service.
