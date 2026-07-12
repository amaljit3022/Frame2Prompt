# Frame2Prompt agent guidance

Set and print `PROJECT_ROOT` before changing files. Keep all writes inside it. Read this file, the README, configuration, and relevant architecture documents before code changes. Preserve user work; use Git history rather than destructive replacement.

Work in small vertical slices: inspect, implement, test, format/type-check, document, then commit when requested. Do not claim execution without command evidence. After three failures on one defect, write `docs/diagnostics/<topic>.md` with logs and a recommended next action.

Security rules: never alter original media, validate extension and container using FFprobe, store files beneath configured storage roots, redact secrets in logs, keep external AI disabled unless explicitly enabled, and require `cloud_transfer_confirmed=true` before a cloud adapter receives frame bytes.
