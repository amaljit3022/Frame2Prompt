# Frame2Prompt public guide

Frame2Prompt is a local-first application for turning authorised reference
video into editable, versioned prompt material. It helps an operator record a
scene's visual intent, refine it in a structured form, and export it for use in
a separate generation tool. It does not generate video, download media, or
scrape platforms.

## Intended use

Use Frame2Prompt when you own the footage or have clear permission to analyse
it, and need a reproducible prompt-development record. The MVP is designed for
local, single-operator use. It is not yet a shared, hosted, or authenticated
production service.

## Supported workflow

1. Create a project and upload an authorised local video.
2. Validate the filename, size, and actual media container with FFprobe.
3. Preserve the original while deriving a proxy, representative keyframes, and
   scene boundaries.
4. Create a SceneSpec for each detected scene, seeded with local palette,
   lighting, and texture measurements.
5. Review and edit prompt-driving SceneSpec fields. Corrections retain prior
   observations instead of silently replacing them.
6. Compile a generic prompt, keep its versioned output, and export the scene
   and prompts as JSON or Markdown.

The browser provides the project, upload, scene-timeline, keyframe-preview,
SceneSpec-editing, prompt, and export flow. The API contract is available at
`/docs` when the service is running.

## What is stored locally

| Item | Purpose | Handling |
| --- | --- | --- |
| Original video | Authorised source material | Stored under the configured media root and never modified. |
| Proxy and keyframes | Faster review and scene evidence | Derived beneath the configured derived-media root. |
| SceneSpec and prompt versions | Editable creative record | Stored transactionally in SQLite or PostgreSQL. |
| Optional reference photo | First-frame guidance for a separate tool | Validated and stored locally; never sent to a provider by this MVP. |

Repeated uploads with the same content hash within a project reuse the existing
media and scenes. This deduplication is project-scoped and synchronous.

## Privacy and security posture

- Originals are immutable; processing creates separate derived files.
- By default, Frame2Prompt is local-only and cloud VLM support is disabled.
- A future enabled cloud adapter must receive an explicit
  `cloud_transfer_confirmed=true` confirmation before it can receive frame
  bytes. No cloud adapter or transfer-warning UI is implemented in the MVP.
- Application logs use identifiers, hashes, stage states, and safe failure
  reasons. They must not contain media bytes, source-media paths, request
  bodies, or credentials.
- Derived keyframes are served only after their location and JPEG type have
  been checked against the configured derived-media root; original uploads are
  never served by that endpoint.

Only add media you are entitled to use. Frame2Prompt is not a rights-management
system and cannot determine whether a user has permission to analyse a file.

## Analysis and prompt outputs

The initial analysis is deliberately conservative. Local OpenCV measurements
produce broad pixel statistics: average-colour palette, luminance-band
lighting, and a texture threshold based on Laplacian variance. These values are
observations, not semantic or cinematographic claims. Scene detection can fall
back to one scene when the detector fails, so review every SceneSpec before
using a prompt.

The deterministic prompt compiler accepts a SceneSpec, profile, mode, duration,
aspect ratio, and user constraints. It produces a primary and concise prompt,
structured data, negative guidance, continuity guidance, and warnings for
unsupported or uncertain inputs. The available profiles are generic
(`cinematic-video`, `image-to-video`, and `text-to-image`); provider-specific
syntax is intentionally not hard-coded.

## Installation and first run

### Prerequisites

- Python 3.12–3.14
- Node.js 22 or later for the browser interface
- FFmpeg and FFprobe available on `PATH`

### API

From the repository root, create an environment, install development
dependencies, and start the API:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
uvicorn frame2prompt.main:app --reload
```

The API runs at `http://127.0.0.1:8000`; use
`http://127.0.0.1:8000/docs` for the interactive API contract.

### Browser interface

Install web dependencies and start the Next.js app from `web` after the API is
available. Set `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000` when the API is not
using that default address. The browser interface is an MVP and should be used
with media you are authorised to process.

### Docker Compose

`docker compose up --build` starts the local stack. The web interface is
published on `127.0.0.1:47181` and the API on `127.0.0.1:47180`; PostgreSQL,
Redis, and Qdrant remain internal to the Compose network. Stop it with
`docker compose down`. Do not add `-v` unless you deliberately intend to delete
the local database and media volumes.

## Configuration

Copy `.env.example` to `.env` for local configuration; do not commit `.env`.
The defaults favour local operation.

| Setting | Default | Publicly relevant effect |
| --- | --- | --- |
| `FRAME2PROMPT_STORAGE_ROOT` | `./data` | Parent directory for media, derived files, references, and the default SQLite database. |
| `FRAME2PROMPT_DATABASE_URL` | SQLite below the storage root | Sets SQLite or an intentional PostgreSQL connection. |
| `FRAME2PROMPT_MAX_UPLOAD_BYTES` | 100 MiB | Rejects larger video uploads before processing. |
| `FRAME2PROMPT_MAX_REFERENCE_IMAGE_BYTES` | 20 MiB | Rejects larger reference-image uploads. |
| `FRAME2PROMPT_LOCAL_ONLY` | `true` | Documents the local-only operating intent. |
| `FRAME2PROMPT_ENABLE_CLOUD_VLM` | `false` | Must remain disabled for the MVP; no usable cloud adapter is included. |
| `FRAME2PROMPT_LOG_LEVEL` | `INFO` | Controls JSON log verbosity. |

Read the [operator guide](operations.md) before changing database, storage, or
deployment settings.

## Current boundaries

The MVP does not provide authentication, multi-user collaboration, commercial
generation-provider integrations, source-media downloading, automatic deletion,
cloud-transfer UI, semantic automatic SceneSpec analysis, audio analysis, or
background job execution. The authoritative and test-backed record of what is
implemented is [limitations](limitations.md). Planned work is listed in the
[roadmap](roadmap.md), not represented as current functionality.

## Documentation map

- [README](../README.md) — project status, quick start, and Docker entrypoint.
- [Limitations](limitations.md) — authoritative scope boundary and known risks.
- [Operator guide](operations.md) — migrations, logs, testing, and troubleshooting.
- [Architecture overview](architecture/overview.md) — system structure and ADRs.
- [Contributing](../CONTRIBUTING.md) — contributor expectations and change control.
- [Third-party components](../THIRD_PARTY_COMPONENTS.md) and
  [licence audit](research/licence-audit.md) — dependency and licensing posture.
