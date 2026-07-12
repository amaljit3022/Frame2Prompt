# Data model

Relational source of truth: `projects`, `media_assets`, `processing_jobs`, `scenes`, `frames`, `analyses`, `scene_spec_versions`, `prompt_profiles`, `prompt_versions`, `provider_runs`, `generated_assets`, `evaluations`, `user_corrections`, `reusable_components`, and `audit_events`.

`SceneSpec` is canonical JSON with `schema_version`, provenance-bearing field wrappers, timestamps/frame ranges, and an immutable version chain. Each observation is `{value, confidence, source, status, evidence}`. `status` is one of `observed`, `estimated`, `model-inferred`, `user-specified`, or `unknown`. A correction creates a new SceneSpec version and retains its parent/inference history.

Within each field wrapper, `history` records superseded observations. The browser editor appends the previous measured/inferred observation when the user changes a value, then marks the replacement `user-specified`; it does not claim that the prior observation vanished.

Explicit indexed columns include project/media IDs, content hash, processing stage/status, scene start/end seconds, frame timestamp, profile ID/version, and creation time. JSON is reserved for structured flexible values and output payloads.

## Current implementation

`projects`, `media_assets`, `processing_jobs`, `scenes`, and `prompt_versions` are implemented with SQLAlchemy 2 and work with SQLite or PostgreSQL connection URLs. The API upgrades the configured database to Alembic `head` during startup. Revision `20260712_01` is tested on SQLite; the remaining entities listed above are target schema, not yet tables.
