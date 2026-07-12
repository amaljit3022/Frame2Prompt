# Frame2Prompt agent guidance

Set and print `PROJECT_ROOT` before changing files. Keep all writes inside it. Read this file, the README, configuration, and relevant architecture documents before code changes. Preserve user work; use Git history rather than destructive replacement.

Mandatory reading for a fresh agent: `docs/limitations.md`, `docs/operations.md`, `docs/research/capability-matrix.md`, `docs/research/licence-audit.md`, and the relevant ADR. Re-run the documented verification commands before claiming the starting state is healthy. Treat `docs/limitations.md` as the scope boundary.

Work in small vertical slices: inspect, implement, test, format/type-check, document, inspect the exact diff, then create one meaningful conventional commit for every implementation increment. Do not claim execution without command evidence. Follow `docs/change-control.md`; do not bypass the staged change-control hook. After three failures on one defect, write `docs/diagnostics/<topic>.md` with logs and a recommended next action.

Security rules: never alter original media, validate extension and container using FFprobe, store files beneath configured storage roots, redact secrets in logs, keep external AI disabled unless explicitly enabled, and require `cloud_transfer_confirmed=true` before a cloud adapter receives frame bytes.

Logging rules: use `frame2prompt.logging.event()` for operational events; log identifiers/hashes and stage state, never media bytes, source paths, request bodies, or credentials. Add a test when changing secret-redaction or a failure path.
