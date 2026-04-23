# Service Guidelines

This file applies to everything under `services/`. This repository uses `services/` as the source tree in place of a `src/` directory.

- Keep each bounded context self-contained under `services/<domain>/`.
- Preserve the existing FastAPI pattern with service entrypoints in `app/main.py`.
- Prefer explicit Pydantic request/response models and keep external routes versioned under `/v1/...`.
- Reuse `services/common/governance.py` for shared auth, policy, and audit behavior instead of re-implementing cross-cutting checks.
- Keep behavior deterministic unless the task explicitly introduces a real provider integration.
- Minimize cross-service coupling; shared contracts belong in `contracts/events.py`, not ad hoc imports between services.
- Keep changes surgical and aligned with existing style per service.

