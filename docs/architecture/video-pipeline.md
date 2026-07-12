# Video pipeline

Stages are persisted and restartable: ingestion → metadata extraction → proxy generation → scene detection → keyframe selection → deterministic measurements → VLM analysis → schema validation → human correction → prompt compilation → export.

Each stage owns a stable idempotency key `sha256(media):stage:configuration-version`, reports `pending/running/succeeded/failed/skipped`, and never modifies original media. FFprobe verifies container metadata after extension/size checks. Derived data is written only under the project storage root with generated UUID names.
