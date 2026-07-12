# Prompt compiler

The compiler is a pure deterministic function of `SceneSpec`, a versioned YAML/JSON model profile, mode, duration, aspect ratio, and user constraints. It emits primary/concise prompt, structured JSON, negatives, first/last frame and continuity guidance, plus unsupported-feature and uncertainty warnings.

Profiles declare capabilities; commercial syntax is not hard-coded. Initial generic profiles are `cinematic-video`, `image-to-video`, and `text-to-image`. Veo, Kling, and Runway are deliberately placeholders until official syntax and terms are verified.
