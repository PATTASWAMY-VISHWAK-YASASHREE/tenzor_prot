# Repository Guidelines

## Project Structure & Module Organization
`services/` contains bounded-context FastAPI services. Keep each service entrypoint in `services/<domain>/app/main.py`; place deterministic models in `models/` and external-facing stubs in `integrations/` when needed. Shared event schemas live in `contracts/events.py`. Runtime policy files live in `infra/policies/agent-governance/`. Planning, architecture, and sprint evidence live under `docs/`, `plan/`, and `mcp_tool_output/`. Tests belong in `tests/`.

## Build, Test, and Development Commands
Use PowerShell from the repository root.

- `.\scripts\setup.ps1 -IncludeDev` creates `.venv` and installs core and dev dependencies.
- `.\scripts\verify_setup.ps1` verifies the local foundation imports.
- `.\.venv\Scripts\python.exe -m uvicorn services.session.app.main:app --reload` runs one service locally; swap `session` for `stt`, `offer`, `llm_gateway`, and others.
- `.\.venv\Scripts\python.exe -m pytest -q` runs the test suite.
- `.\.venv\Scripts\python.exe -m ruff check contracts services tests scripts` runs lint checks.
- `.\.venv\Scripts\python.exe -m mypy contracts services tests` runs static type checks.
- `.\.venv\Scripts\bandit.exe -q -r contracts services scripts` and `.\.venv\Scripts\pip-audit.exe -r requirements.txt` mirror CI security checks.

## Coding Style & Naming Conventions
Target Python 3.12, 4-space indentation, and 100-character lines as configured in `pyproject.toml`. Prefer explicit type hints and Pydantic request/response models for API boundaries. Use `snake_case` for modules and functions, `PascalCase` for classes, and uppercase for environment variables and module constants. Keep routes versioned under `/v1/...` and reuse `services/common/governance.py` for auth, policy, and rate-limit behavior.

## Testing Guidelines
Tests use `pytest` and `fastapi.testclient.TestClient`. Name files `tests/test_<area>.py` and keep each test focused on one behavior or contract. Preserve deterministic behavior: do not add real network calls or non-repeatable model execution to tests. When changing an endpoint, update both endpoint tests and any affected contract or governance-policy tests. `tests/conftest.py` seeds required local env vars for test runs.

## Commit & Pull Request Guidelines
Git history is not available in this workspace snapshot, so no repository-specific commit convention could be derived. Use short, imperative commit subjects with domain context, for example `add offer signature validation tests`. Keep PRs scoped, describe affected services and policies, link related issues, and include the exact validation commands you ran.

## Security & Agent Workflow
Do not commit real secrets; update `.env.example` whenever configuration changes. Treat files in `infra/policies/agent-governance/` as runtime code and add tests for policy changes. Follow `.github/copilot-instructions.md`: use official skills first for planning, security, QA, and rollout tasks, and keep supporting evidence in `docs/skills/` or `mcp_tool_output/`.
