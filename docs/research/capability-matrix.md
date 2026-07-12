# Upstream capability matrix

Researched from official repositories/docs on 2026-07-12. Versions are integration targets, not vendored code.

| Component | Official repository | Licence / maintenance | Integration | Mandatory | Reuse / do not duplicate | Risks and replacement |
| --- | --- | --- | --- | --- | --- | --- |
| Langfuse | https://github.com/langfuse/langfuse | MIT core (EE folders excepted); active, v3.185.0 | Optional self-hosted service + Python SDK/OpenTelemetry | No | Trace provider runs, prompt registry, evaluations; do not build a second observability UI | Operational dependencies; fall back to local `provider_runs` |
| Promptfoo | https://github.com/promptfoo/promptfoo | MIT; active | Optional Node CLI in CI | No | Regression/evaluation harness; do not build prompt-eval runner | Node tooling; use pytest fixtures for core tests |
| Agenta | https://github.com/Agenta-AI/agenta | Apache-2.0 (verify at adoption); active | Not integrated | No | Candidate prompt management/evaluation | Overlaps Langfuse; replacement is Langfuse/local versions |
| PySceneDetect | https://github.com/Breakthrough/PySceneDetect | BSD-3-Clause; active, 0.7 | Python package | Yes for scene detection | Content/adaptive detectors; do not implement shot-cut algorithms | False cuts; detector settings configurable, OpenCV fallback |
| CLIP Interrogator | https://github.com/pharmapsychotic/clip-interrogator | MIT; last release 0.6.0 (2023), low activity | Optional Python extra | No | Caption/tag suggestion only; do not treat output as ground truth | CUDA/BLIP weight and stale release risk; generic VLM adapter |
| FFmpeg | https://github.com/FFmpeg/FFmpeg | LGPL-2.1+ by default; GPL if GPL components enabled; active | System CLI (`ffmpeg`, `ffprobe`) | Yes | Metadata, proxy and frames; do not implement codecs | Binary distribution/licence; require LGPL-compatible build, report availability |
| OpenCV | https://github.com/opencv/opencv | Apache-2.0; active 4.x/5 transition | Python package | Optional in first slice | Optical-flow/palette measurements; do not write CV primitives | Native wheels/platform issues; disable measurement stage |
| Qdrant | https://github.com/qdrant/qdrant | Apache-2.0; active, v1.18.1 | Optional container/service + client | No | Semantic similarity over scene embeddings; do not store relational truth | Extra service; PostgreSQL remains source of truth |
| PostgreSQL | https://github.com/postgres/postgres | PostgreSQL License; actively maintained | Container/managed database | Production | Transactions, indexed canonical data; do not emulate with vectors | Local setup; SQLite development fallback |
| LLaVA-NeXT-Video | https://github.com/LLaVA-VL/LLaVA-NeXT | Model/code terms require review; research project, not selected | Optional local adapter only | No | Structured VLM observations; do not couple schema to model text | Hardware and model licence; prefer generic OpenAI-compatible adapter, evaluate Qwen VL alternative at adoption |

## Recommended boundary

Langfuse is the optional observability/prompt-management integration because it has a mature OpenTelemetry/SDK boundary and can coexist with Frame2Prompt's canonical, local version history. Promptfoo remains a separate optional CLI for offline regression tests. Neither runs in the MVP.

Sources: official [Langfuse repository](https://github.com/langfuse/langfuse), [Promptfoo repository](https://github.com/promptfoo/promptfoo), [PySceneDetect documentation](https://www.scenedetect.com/docs/latest/), [FFmpeg licence](https://github.com/FFmpeg/FFmpeg/blob/master/LICENSE.md), [OpenCV licence](https://github.com/opencv/opencv/blob/4.x/LICENSE), and [Qdrant releases](https://github.com/qdrant/qdrant/releases).
