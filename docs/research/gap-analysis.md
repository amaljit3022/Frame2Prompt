# Gap and missing-link analysis

The target MVP requires durable pipeline stages, a canonical revisioned schema, media storage, deterministic compilation, and a timeline. Upstream tools cover only pieces: PySceneDetect/FFmpeg process media, VLMs describe images, Langfuse/Agenta manage LLM operations, Promptfoo evaluates prompt outputs, and Qdrant searches vectors. None provides the reference-video-to-editable-scene workflow.

| Requirement | First-slice approach | Remaining gap |
| --- | --- | --- |
| Upload through scene/keyframe timeline | FastAPI upload and scene/keyframe records; web client next | Background worker UI/progress events |
| Analysis | Typed null/local adapter yields validated unknowns; explicit OpenAI-compatible contract | Local VLM runner and robust structured extraction |
| Camera motion | Schema and extension point | Optical flow/homography classification |
| Prompt assets | Deterministic generic profiles and versions | Provider-verified profiles, Promptfoo suite |
| Persistence | SQLAlchemy SQLite/PostgreSQL-compatible entities | Alembic migrations and production indexing validation |
| Optional tooling | Feature flags/config only | Containers and real integrations |

The critical missing link is not another prompt tool: it is provenance-preserving translation from media evidence to user-editable SceneSpec revisions.
