# Third-party components

See `docs/research/capability-matrix.md` for the full assessment. Pin exact lockfile/container versions before release; the versions below are initial integration targets.

| Component | Version / commit | Licence | Type | Purpose | Required | Update procedure | Risk |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FFmpeg | system binary, minimum 6 | LGPL-2.1+ default | CLI | Probe/proxy/frame extraction | Yes | validate `ffmpeg -version`; audit build flags | GPL/nonfree build |
| PySceneDetect | 0.7 | BSD-3-Clause | Python package | Shot detection | Yes | upgrade in isolated PR with fixture comparison | detector drift |
| SQLAlchemy | 2.x | MIT | Python package | Transactional relational persistence | Yes | test SQLite/PostgreSQL compatibility | schema mapping drift |
| Alembic | 1.x | MIT | Python package | Controlled schema migrations | Yes | add/rehearse every revision on SQLite/PostgreSQL | migration coverage drift |
| psycopg | 3.x | LGPL-3.0-or-later | Python package | PostgreSQL database driver | Yes for PostgreSQL | test against PostgreSQL 16 in CI | binary/package compatibility |
| Uvicorn | 0.x | BSD-3-Clause | Python package | ASGI server for the API process | Yes | smoke-test API container | runtime/server configuration |
| OpenCV | 4.x | Apache-2.0 | Python package | Measurements | No | benchmark + test platform wheels | native deps |
| PostgreSQL | 16+ | PostgreSQL | container/service | Production data | Production | migration rehearsal | ops |
| Qdrant | 1.18.1 | Apache-2.0 | service | Semantic retrieval | No | client/server compatibility test | extra service |
| Langfuse | 3.185.0 | MIT core | service/SDK | Observability | No | release notes + trace smoke test | EE boundary |
| Promptfoo | latest pinned in dev lock | MIT | CLI | Prompt regression | No | run suite + release notes | Node surface |

No upstream repository is cloned or vendored. Every update needs licence and integration re-validation.
