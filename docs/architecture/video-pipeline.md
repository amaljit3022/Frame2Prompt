# Video pipeline

Stages are persisted and restartable: ingestion → metadata extraction → proxy generation → scene detection → keyframe selection → deterministic measurements → VLM analysis → schema validation → human correction → prompt compilation → export.

Each stage owns a stable idempotency key `sha256(media):stage:configuration-version`, reports `pending/running/succeeded/failed/skipped`, and never modifies original media. FFprobe verifies container metadata after extension/size checks. Derived data is written only under the project storage root with generated UUID names.

## Current local layout

Originals are stored as `data/media/<project-id>/<sha256>/original.<extension>`. Proxies and frames are stored beneath `data/derived/<project-id>/<sha256>/`. A repeated upload with the same content hash in the same project reuses the existing media/scenes instead of running FFprobe, proxy, or scene processing again. This is synchronous idempotency, not a background job queue.
