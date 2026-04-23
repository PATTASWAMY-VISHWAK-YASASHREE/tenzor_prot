# Project Foundation (Phase 0)

## What I understood from your architecture document

The project is a **video-first, agentic AI loan onboarding platform** with strict BFSI compliance needs:

- Multi-agent orchestration (LangGraph + specialist agents)
- Real-time STT + CV + risk + offer generation pipeline
- Event-driven architecture (Kafka), strong auditability, and policy controls
- High security/compliance baseline (RBI V-CIP, DPDP, zero-trust, immutable audit trails)

## Foundation goal achieved in this repo

This repo now has a **practical local foundation** to start implementation quickly:

- Python virtual environment bootstrap (`scripts/setup.ps1`)
- Core dependencies (`requirements.txt`)
- Dev/quality dependencies (`requirements-dev.txt`)
- Optional heavy AI/ML dependencies (`requirements-ai.txt`)
- Environment placeholders (`.env`, `.env.example`)
- Basic verification script (`scripts/verify_setup.ps1`)

## Why these dependency groups

- `requirements.txt`: service/runtime + agent orchestration + data + observability
- `requirements-dev.txt`: linting, typing, testing, security checks
- `requirements-ai.txt`: model-heavy extras (install only when needed)

This split keeps setup fast while allowing AI modules to be added on demand.

## Next implementation-ready moves

1. Create bounded-context service folders (`session`, `stt`, `cv`, `risk`, `offer`, `audit`).
2. Define event contracts (Pydantic models) and Kafka topic naming constants.
3. Scaffold LangGraph orchestrator with typed state transitions.
4. Add API contract stubs for `/v1/sessions`, `/v1/stt/transcribe`, `/v1/offers/generate`.
5. Add CI checks for `ruff`, `mypy`, `pytest`, `pip-audit`.

## Security note

`.env` was created with placeholders only. Replace all `CHANGE_ME` values before connecting real services.

## Branch protection matrix for `main` (GitHub)

To make merge policy immediately enforceable for the new CI/CD setup, use the following baseline:

| Control | Recommended value | Why |
|---|---|---|
| Require pull request before merge | Enabled | Prevent direct pushes and enforce review flow |
| Required approving reviews | `1` | Minimal but effective peer review gate |
| Dismiss stale approvals when new commits are pushed | Enabled | Avoid stale approvals after code changes |
| Require review conversation resolution | Enabled | Ensure review feedback is fully addressed |
| Require branches to be up to date before merging | Enabled | Enforce merge-on-green from latest base |
| Block force pushes | Enabled | Preserve auditability and history integrity |
| Block deletions on protected branch | Enabled | Prevent accidental branch removal |

### Required status checks (match current workflows)

| Workflow | Required check context |
|---|---|
| `quality-gates` | `Quality gate status` |
| `codeql-analysis` | `Analyze (python)` |
| `dependency-review` | `Dependency review` |
| `secret-scan` | `Secret scan (TruffleHog)` |

### Enforce with repository artifacts

- Ruleset template: `.github/rulesets/main-branch-protection.json`
- Apply script: `scripts/apply_main_branch_ruleset.ps1`

```powershell
.\scripts\apply_main_branch_ruleset.ps1 -Owner "PATTASWAMY-VISHWAK-YASASHREE" -Repository "tenzor_prot"
```
