# Video pipeline

Stages are persisted and restartable: ingestion → metadata extraction → proxy generation → scene detection → keyframe selection → deterministic measurements → VLM analysis → schema validation → human correction → prompt compilation → export.

Each stage owns a stable idempotency key `sha256(media):stage:configuration-version`, reports `pending/running/succeeded/failed/skipped`, and never modifies original media. FFprobe verifies container metadata after extension/size checks. Derived data is written only under the project storage root with generated UUID names.

## Current local layout

Originals are stored as `data/media/<project-id>/<sha256>/original.<extension>`. Proxies and frames are stored beneath `data/derived/<project-id>/<sha256>/`. A repeated upload with the same content hash in the same project reuses the existing media/scenes instead of running FFprobe, proxy, or scene processing again. This is synchronous idempotency, not a background job queue.

Optional user-owned reference photos are stored as `data/references/<scene-id>/<sha256>/reference.<extension>`. They are extension- and decoder-validated locally, linked to the scene by a versioned database migration, and never sent to an AI provider. The compiled prompt instead tells the user to attach the photo manually as a first-frame/image input in their selected generation tool.

## Current deterministic measurements

The keyframe stage uses local OpenCV measurements to set `palette`, `lighting`, and `texture` in the initial SceneSpec. Values are explicitly `observed`, source `opencv-local`, confidence `1.0`, and include the scene time range as evidence. Palette is the average RGB colour, lighting is a luminance band, and texture is a Laplacian-variance threshold. These are broad measurements, not semantic or cinematographic model claims.
