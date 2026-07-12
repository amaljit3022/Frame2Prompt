# Architecture overview

Frame2Prompt is a modular monolith with three deployable processes: Next.js web, FastAPI API, and Dramatiq worker. They share the domain package and PostgreSQL schema. SQLite is a single-user fallback. Original media and derived proxies/frames live under configured local storage roots; original media is immutable.

```mermaid
flowchart LR
  Web["Next.js web"] --> API["FastAPI API"]
  API --> DB[("PostgreSQL / SQLite")]
  API --> Store["Local media storage"]
  API --> Queue["Redis queue (optional)"]
  Queue --> Worker["Pipeline worker"]
  Worker --> Store
  Worker --> DB
  Worker --> FF["FFmpeg / FFprobe"]
  Worker --> SD["PySceneDetect"]
  Worker -. optional .-> VLM["Typed VLM adapter"]
```

Feature flags isolate Redis, Qdrant, Langfuse, Promptfoo, local VLM and cloud VLM. The API performs synchronous development processing when no worker is configured; production jobs are idempotent by content hash and stage key.

## Decisions

Architecture decision records are in `docs/architecture/decisions/`; see [ADR index](decisions/README.md).
