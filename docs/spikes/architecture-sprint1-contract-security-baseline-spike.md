---
title: "Sprint 1 Contract + Security Baseline Closure Spike"
category: "Architecture & Design"
status: "🟢 Complete"
priority: "High"
timebox: "2 days"
created: 2026-04-18
updated: 2026-04-18
owner: "Engineering Team"
tags: ["technical-spike", "architecture-design", "research"]
---

# Sprint 1 Contract + Security Baseline Closure Spike

## Summary

**Spike Objective:** Determine the minimum architecture and security changes required to align implemented services with Sprint 1 API contracts and zero-trust direction.

**Why This Matters:** Current service behavior diverges from declared Sprint 1 scope and architecture docs, creating delivery and security risk before feature expansion.

**Timebox:** 2 days

**Decision Deadline:** Before implementing SP1-008/SP1-009/SP1-010 endpoints.

## Research Question(s)

**Primary Question:** What is the safest, smallest implementation slice that restores API contract integrity while establishing a usable security baseline?

**Secondary Questions:**

- Which contract tests are failing and why?
- What security controls are missing on currently writable endpoints?
- Which controls should be mandatory now vs deferred to Sprint 2?

## Investigation Plan

### Research Tasks

- [x] Review service implementations for session/stt/cv/risk/offer/audit.
- [x] Review tests and sprint documentation for expected behavior.
- [x] Run quality and security checks (`pytest`, `ruff`, `mypy`, `bandit`, `pip-audit`).
- [x] Analyze architecture/security docs against current code reality.
- [x] Document recommendation and phased implementation actions.

### Success Criteria

**This spike is complete when:**

- [x] Endpoint and test-contract drift is explicitly identified.
- [x] Current security exposure on writable APIs is documented.
- [x] A concrete recommendation sequence is documented.
- [x] Follow-up implementation tasks are clear and sprint-ready.

## Technical Context

**Related Components:** `services/session`, `services/stt`, `services/cv`, `services/risk`, `services/offer`, `tests/test_service_endpoint_contracts.py`, `tests/test_session_service.py`, `.github/workflows/quality-gates.yml`

**Dependencies:** Sprint 1 backlog items SP1-008, SP1-009, SP1-010; contract design in `contracts/events.py`; architecture target in `docs/architecture/system-and-key-architecture-diagrams.md`.

**Constraints:** Keep changes minimal and deterministic; maintain passing lint/type/security checks; avoid introducing heavy infra dependencies in local baseline phase.

## Research Findings

### Investigation Results

1. Contract drift exists:
   - `stt`, `cv`, `risk`, `offer` services only expose `/healthz` and `/meta`; expected POST contract endpoints are absent.
   - `pytest` shows 4 endpoint contract failures (`tests/test_service_endpoint_contracts.py`).
2. Session event validation drift exists:
   - Session service accepts arbitrary `event_type` as free-form string.
   - `test_add_event_rejects_unknown_event_type_issue_na` fails because invalid type currently returns `200`.
3. Security baseline gap:
   - No authentication/authorization checks are present on session write/read endpoints (`/v1/sessions`, `/v1/sessions/{id}`, `/v1/sessions/{id}/events`).
   - No rate limiting or abuse-control guardrails are present.
4. Positive controls already in place:
   - CI quality workflow includes lint/type/test/security/dependency audit steps.
   - `ruff`, `mypy`, `bandit`, and `pip-audit` are currently green; `pip-audit` reports no known vulnerabilities.
   - `.env` is ignored in git and uses placeholder values.

### Prototype/Testing Notes

- Executed in local repo: `pytest -q`, `ruff check contracts services tests scripts`, `mypy contracts services tests`, `bandit -q -r contracts services scripts`, `pip-audit -r requirements.txt`.
- Observed result: test suite fails on 5 tests (4 missing endpoints + 1 event validation), while static quality/security tools pass.

### External Resources

- Internal architecture baseline: `docs/architecture/system-and-key-architecture-diagrams.md`
- OWASP API Security Top 10 (BOLA, broken auth, abuse controls): https://owasp.org/www-project-api-security/
- FastAPI security utilities: https://fastapi.tiangolo.com/tutorial/security/

## Decision

### Recommendation

Adopt a **two-step closure**:

1. **Contract-first closure (immediate):**
   - Implement minimal POST endpoints for STT/CV/Risk/Offer with request validation and explicit `501/422` behavior as needed.
   - Enforce event type as `EventType` enum in session event input.
2. **Security baseline closure (same sprint):**
   - Add service-level auth dependency on all `/v1/*` routes (token verification stub + deny-by-default).
   - Add basic per-route rate limiting for write endpoints.

### Rationale

This sequence removes current contract failures quickly while preventing security debt from compounding as new endpoints are introduced.

### Implementation Notes

- Reuse `contracts.events.EventType` directly in session API models to remove event-type drift.
- Keep auth implementation adapter-based so local development can use a lightweight stub and production can bind to gateway/mesh identity later.
- Add tests that assert unauthorized requests are rejected and unknown event types fail validation.

### Follow-up Actions

- [ ] Implement SP1-008 endpoint baseline (`/v1/stt/transcribe`) with typed contract.
- [ ] Implement SP1-009 endpoint baseline (`/v1/cv/analyze-frame`) with typed contract.
- [ ] Implement SP1-010 endpoint baseline (`/v1/risk/score`, `/v1/offers/generate`) with typed contract.
- [ ] Update session event model to enum-based validation and align tests.
- [ ] Add API auth dependency + unauthorized-path tests for all `/v1/*` endpoints.
- [ ] Add lightweight rate limiting on write endpoints and test abuse paths.

## Status History

| Date       | Status         | Notes |
| ---------- | -------------- | ----- |
| 2026-04-18 | 🔴 Not Started | Spike created and scoped |
| 2026-04-18 | 🟡 In Progress | Code/doc/test/security evidence collected |
| 2026-04-18 | 🟢 Complete    | Contract and security baseline closure recommendation finalized |

---

_Last updated: 2026-04-18 by Engineering Team_
