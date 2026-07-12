# Licence audit

This is an engineering assessment, not legal advice. Frame2Prompt will be MIT-licensed; dependencies are consumed through package, CLI, or service boundaries and none are vendored.

| Dependency | Licence | Compatibility posture |
| --- | --- | --- |
| FastAPI, Pydantic, SQLAlchemy, Alembic, Dramatiq | MIT | Compatible |
| PySceneDetect | BSD-3-Clause | Compatible; preserve notices if redistributed |
| OpenCV, Qdrant, Agenta (pending adoption verification) | Apache-2.0 | Compatible; preserve NOTICE/attribution where required |
| PostgreSQL | PostgreSQL License | Compatible |
| Langfuse core | MIT; EE excluded | Use only community/core interfaces without EE code |
| Promptfoo | MIT | Compatible as optional dev/CI tool |
| FFmpeg | LGPL-2.1+ default, possibly GPL | Do not distribute GPL-enabled builds in an MIT distribution; document binary provenance |
| CLIP Interrogator | MIT | Package is compatible; model-weight licences must be audited independently |
| LLaVA-NeXT-Video/Qwen alternatives | code/model terms vary | Not bundled; adoption blocked pending model-card and weight licence review |

No known incompatible licence is introduced by the first slice. Model weights and FFmpeg binaries are separate distribution risks.
