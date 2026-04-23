# Sprint 1 — Service Baseline and Quality Stabilization

**Sprint Window:** 2026-04-18 to 2026-05-09  
**Sprint Theme:** move from service stubs to first API contract baseline  
**Status:** Completed

## Sprint Goal

Establish a production-aligned baseline for service APIs and make local/CI quality gates consistently pass with deterministic commands.

## Scope (Current)

1. Keep bounded-context service skeletons in place.
2. Implement first real domain API (`session` service) from architecture contracts.
3. Resolve quality blocker in aggregate local checks.
4. Ensure lint/type/test/security/audit chain is green.

## Backlog Progress

| ID | Item | Outcome | Status |
|---|---|---|---|
| SP1-001 | Service stubs for bounded contexts | `session`, `stt`, `cv`, `risk`, `offer`, `audit` base apps available | ✅ Done |
| SP1-002 | Shared event envelope contracts | `contracts/events.py` available + tested | ✅ Done |
| SP1-003 | CI quality workflow | `.github/workflows/quality-gates.yml` in place | ✅ Done |
| SP1-004 | Local quality baseline unblock | Added `scripts/__init__.py` to avoid mypy empty-dir failure | ✅ Done |
| SP1-005 | Session API v1 baseline | Added `POST /v1/sessions`, `GET /v1/sessions/{id}`, `POST /v1/sessions/{id}/events` | ✅ Done |
| SP1-006 | Session API tests | Added `tests/test_session_service.py` (create/get/event/404) | ✅ Done |
| SP1-007 | Full quality command validation | ruff + mypy + pytest + bandit + pip-audit all pass | ✅ Done |
| SP1-008 | STT service API baseline | Added `POST /v1/stt/transcribe` with request/response models and governance pre-flight checks | ✅ Done |
| SP1-009 | CV service API baseline | Added `POST /v1/cv/analyze-frame` with request/response models and governance pre-flight checks | ✅ Done |
| SP1-010 | Risk and offer service API baseline | Added `POST /v1/risk/score` and `POST /v1/offers/generate` with deterministic contract responses + governance checks | ✅ Done |

## Exit Criteria

- Aggregate local quality command passes without manual command edits.
- Session service supports first architecture-aligned API contract endpoints.
- Session endpoint behavior is covered by automated tests.

## Evidence

- `mcp_tool_output/terminal_007_sprint1_resume_quality_and_session_api.txt`
- `mcp_tool_output/terminal_008_sprint1_endpoint_governance.txt`
- `services/session/app/main.py`
- `services/stt/app/main.py`
- `services/cv/app/main.py`
- `services/risk/app/main.py`
- `services/offer/app/main.py`
- `services/common/governance.py`
- `tests/test_session_service.py`
- `tests/test_service_endpoint_contracts.py`
- `tests/test_agent_governance.py`
- `scripts/__init__.py`

## Next-up Handoff

- Continue Sprint 1 by implementing STT/CV/Risk/Offer endpoint baselines.
- Add corresponding contract and endpoint tests.
- Keep quality chain green after each incremental change.

