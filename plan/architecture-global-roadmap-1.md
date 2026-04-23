---
goal: Tenzor global roadmap from deterministic scaffold to production-ready loan onboarding platform
version: 1.0
date_created: 2026-04-23
last_updated: 2026-04-23
owner: Platform Engineering
status: In progress
tags: [architecture, roadmap, process, feature]
---

# Introduction

![Status: In progress](https://img.shields.io/badge/status-In%20progress-yellow)

This roadmap consolidates shipped work from Sprint 0 through Sprint 3, the active Sprint 4 hardening backlog, and the remaining implementation path to reach the documented target architecture. It is the single planning view for answering three questions: what is already implemented, what is still missing, and what should be executed next.

```mermaid
flowchart LR
  A[Sprint 0-3<br/>Implemented Baseline] --> B[Sprint 4<br/>Hardening + Compliance]
  B --> C[Core Runtime<br/>Orchestrator + Persistence]
  C --> D[Real Integrations<br/>STT CV Bureau LLM]
  D --> E[Experience Layer<br/>Frontend Dashboard Notifications]
  E --> F[Production Readiness<br/>Scale Observability Release]
```

## 1. Requirements & Constraints

- **REQ-001**: Treat `docs/sprints/sprint-0.md` through `docs/sprints/sprint-4.md` as the source of truth for delivered sprint scope.
- **REQ-002**: Separate implemented capabilities from target-architecture-only capabilities in every roadmap view.
- **REQ-003**: Prioritize Sprint 4 hardening items before net-new feature expansion.
- **REQ-004**: Preserve contract-first delivery: update `contracts/events.py`, service tests, and governance tests together when behavior changes.
- **SEC-001**: Resolve `RR-001` through `RR-006` in `docs/evidence/security-risk-scan-latest.md` before any production release recommendation.
- **CON-001**: Do not mark Kafka, PostgreSQL, Redis, S3, Elasticsearch, React/WebRTC, or Temporal/LangGraph orchestration as implemented until code and tests exist in this repository.
- **CON-002**: Current runtime remains deterministic and mostly in-memory; production claims are blocked until durable state, authn/authz, and load evidence exist.
- **GUD-001**: Use sprint-sized vertical slices with measurable exit criteria rather than parallel speculative architecture work.
- **PAT-001**: Land cross-cutting controls first: authentication, authorization, rate limits, payload bounds, persistence bounds, and auditability.

### Capability Snapshot

| Lane | Implemented now | Still required |
|---|---|---|
| Foundation | repo scaffolding, setup scripts, CI gates, ADRs | release automation maturity |
| Core services | `session`, `stt`, `cv`, `risk`, `offer`, `consent`, `audit` baselines | durable storage, richer domain logic, full authn/authz |
| Intelligence layer | `data_fusion`, `llm_gateway`, deterministic model stubs | real provider integrations and evaluation gates |
| Governance | policy loading, blocked-pattern checks, audit trail, internal API key flow | full endpoint auth coverage, rate limiting rollout, compliance sign-off |
| Experience layer | documentation only | React/WebRTC frontend, operator dashboard, notifications |
| Platform/data layer | documentation only | orchestrator, PostgreSQL, Kafka, Redis, S3, Elasticsearch, observability, deployment topology |

### Priority and Complexity Legend

| Value | Meaning |
|---|---|
| **P0** | Release blocker or security/compliance prerequisite |
| **P1** | Core runtime capability required for end-to-end platform behavior |
| **P2** | High-value product capability after core runtime exists |
| **P3** | Scale, optimization, or release acceleration |
| **Easy** | Single service or documentation-only change |
| **Medium** | Cross-file or cross-service change with test updates |
| **Hard** | Multi-service, infra-backed, or external-integration change |

## 2. Implementation Steps

### Implementation Phase 1

- GOAL-001: Consolidate the already-implemented baseline completed across Sprint 0 through Sprint 3.

| Task | Description | Completed | Date |
|------|-------------|-----------|------|
| TASK-001 | Complete Sprint 0 foundation setup, verification scripts, ADR, and baseline folder structure. | ✅ | 2026-04-30 |
| TASK-002 | Complete Sprint 1 service API baseline for `session`, `stt`, `cv`, `risk`, and `offer`, plus green local/CI validation chain. | ✅ | 2026-05-09 |
| TASK-003 | Complete Sprint 2 intelligence-layer scaffolds for `data_fusion`, `llm_gateway`, model stubs, and contract extensions. | ✅ | 2026-05-30 |
| TASK-004 | Complete Sprint 3 deterministic offer engine baseline, consent service work, and remediation evidence closure. | ✅ | 2026-06-27 |

### Implementation Phase 2

- GOAL-002: Close Sprint 4 release blockers and convert the current scaffold into a hardened internal platform baseline.

| Task | Description | Completed | Date |
|------|-------------|-----------|------|
| TASK-005 | Apply deny-by-default authentication to all `/v1/*` endpoints across `services/`. |  |  |
| TASK-006 | Add object-level authorization to session read/write paths in `services/session/app/main.py`. |  |  |
| TASK-007 | Add rate limiting and payload size bounds to compute and mutation endpoints. |  |  |
| TASK-008 | Replace unbounded in-memory retention with bounded durable storage or TTL-backed persistence for session and offer state. |  |  |
| TASK-009 | Produce fresh pen-test, load, fraud-tuning, and compliance evidence required by `docs/sprints/sprint-4.md`. |  |  |

### Implementation Phase 3

- GOAL-003: Implement the minimum end-to-end runtime that matches the documented orchestration architecture.

| Task | Description | Completed | Date |
|------|-------------|-----------|------|
| TASK-010 | Add gateway/orchestrator execution path aligned with `docs/architecture/system-and-key-architecture-diagrams.md`. |  |  |
| TASK-011 | Replace service-local in-memory coupling with durable state and event transport contracts. |  |  |
| TASK-012 | Introduce PostgreSQL/Redis/Kafka integration boundaries with deterministic local test doubles. |  |  |
| TASK-013 | Persist audit, session, and offer lifecycle data using explicit retention policies. |  |  |

### Implementation Phase 4

- GOAL-004: Replace stubs with real signal-processing and decisioning integrations while preserving governance controls.

| Task | Description | Completed | Date |
|------|-------------|-----------|------|
| TASK-014 | Integrate real STT and CV providers behind validated adapters and bounded payload rules. |  |  |
| TASK-015 | Integrate bureau and external risk signals behind retry, fallback, and audit controls. |  |  |
| TASK-016 | Promote `llm_gateway` from deterministic fallback service to policy-controlled provider router with evaluation coverage. |  |  |
| TASK-017 | Expand `data_fusion` from numeric aggregation baseline to cross-signal decision context assembly. |  |  |

### Implementation Phase 5

- GOAL-005: Deliver the product-facing experience layer and operational surfaces required for a usable platform.

| Task | Description | Completed | Date |
|------|-------------|-----------|------|
| TASK-018 | Build the customer-facing React/WebRTC onboarding flow documented in architecture diagrams. |  |  |
| TASK-019 | Build the operator dashboard for manual review, fraud handling, and compliance operations. |  |  |
| TASK-020 | Add notification workflows for offer delivery and lifecycle communication. |  |  |

### Implementation Phase 6

- GOAL-006: Reach production-ready platform operations with scale, observability, and deployment controls.

| Task | Description | Completed | Date |
|------|-------------|-----------|------|
| TASK-021 | Implement observability stack, SLO guardrails, and post-deploy rollback signals. |  |  |
| TASK-022 | Implement deployment topology and environment promotion controls for staging and production. |  |  |
| TASK-023 | Re-run security, compliance, performance, and disaster-recovery gates on the integrated platform. |  |  |

### Global Scrum Backlog

| Backlog ID | Epic | Status | Priority | Complexity | Recommended sprint lane | Definition of done |
|---|---|---|---|---|---|---|
| BG-001 | Endpoint authentication rollout | In progress | P0 | Medium | Sprint 4 | All external `/v1/*` routes reject unauthenticated traffic with consistent tests |
| BG-002 | Session object authorization | Planned | P0 | Medium | Sprint 4 | Session read/write paths require owner or token binding and negative tests pass |
| BG-003 | Abuse controls and payload caps | Planned | P0 | Medium | Sprint 4 | Rate limits and body-size boundaries exist for STT/CV/risk/offer/session paths |
| BG-004 | Bounded durable session/offer storage | Planned | P0 | Hard | Sprint 4-5 | State has TTL or persistence bounds and memory-growth risk is removed |
| BG-005 | Orchestrator and gateway runtime | Planned | P1 | Hard | Sprint 5 | Happy-path state machine executes across services with traceable events |
| BG-006 | Data plane and event transport | Planned | P1 | Hard | Sprint 5-6 | PostgreSQL, Redis, and Kafka boundaries exist with contract tests |
| BG-007 | Real AI and bureau integrations | Planned | P2 | Hard | Sprint 6 | Providers run behind adapters, policy checks, retries, and deterministic fallbacks |
| BG-008 | Customer and ops experience layer | Planned | P2 | Hard | Sprint 6-7 | Frontend, dashboard, and notifications support the end-to-end journey |
| BG-009 | Observability and release engineering | Planned | P3 | Hard | Sprint 7 | Dashboards, traces, deployment gates, and rollback signals are live |
| BG-010 | Final compliance and scale closure | Planned | P3 | Hard | Sprint 7 | 10K-load, pen-test, fraud tuning, and sign-off package are current and green |

## 3. Alternatives

- **ALT-001**: Build the frontend first. Rejected because the current repo’s highest risks are in authn/authz, persistence, and orchestration rather than UI absence.
- **ALT-002**: Replace deterministic stubs with real providers immediately. Rejected because nondeterministic integrations without hardening and persistence would increase delivery risk and reduce test reliability.
- **ALT-003**: Continue service-by-service expansion without a platform roadmap. Rejected because cross-cutting blockers now dominate and need a platform-sequenced backlog.

## 4. Dependencies

- **DEP-001**: `docs/sprints/sprint-0.md`
- **DEP-002**: `docs/sprints/sprint-1.md`
- **DEP-003**: `docs/sprints/sprint-2.md`
- **DEP-004**: `docs/sprints/sprint-3.md`
- **DEP-005**: `docs/sprints/sprint-4.md`
- **DEP-006**: `docs/evidence/security-risk-scan-latest.md`
- **DEP-007**: `docs/architecture/system-and-key-architecture-diagrams.md`
- **DEP-008**: Green validation chain for `ruff`, `mypy`, `pytest`, `bandit`, and `pip-audit`

## 5. Files

- **FILE-001**: `plan/architecture-global-roadmap-1.md` — global roadmap and execution order
- **FILE-002**: `README.md` — repository landing page and roadmap entry link
- **FILE-003**: `docs/sprints/sprint-0.md` through `docs/sprints/sprint-4.md` — sprint-level source of truth
- **FILE-004**: `docs/evidence/security-risk-scan-latest.md` — security-driven priority source
- **FILE-005**: `docs/architecture/system-and-key-architecture-diagrams.md` — target architecture reference
- **FILE-006**: `services/common/governance.py` — cross-cutting control baseline
- **FILE-007**: `contracts/events.py` — shared contract baseline

## 6. Testing

- **TEST-001**: Keep `ruff`, `mypy`, `pytest`, `bandit`, and `pip-audit` green after each roadmap phase.
- **TEST-002**: Add negative tests for unauthenticated, unauthorized, oversized, and rate-limited requests in Sprint 4.
- **TEST-003**: Add orchestration contract tests once gateway/orchestrator flow exists.
- **TEST-004**: Add persistence and event-transport integration tests with deterministic fixtures when data-plane work begins.
- **TEST-005**: Add load, resilience, fraud-tuning, and compliance evidence checks before production recommendation.

## 7. Risks & Assumptions

- **RISK-001**: The repo currently documents a larger system than it implements; roadmap drift is possible if future work ignores the sprint and architecture artifacts.
- **RISK-002**: Real provider integrations can destabilize deterministic tests unless adapters and fallback modes are defined first.
- **RISK-003**: Delaying persistence/orchestration work after Sprint 4 will keep the platform at scaffold maturity even if more services are added.
- **ASSUMPTION-001**: Sprint 0 through Sprint 3 statuses remain accepted as completed baseline.
- **ASSUMPTION-002**: Sprint 4 remains the active blocker-clearing sprint.
- **ASSUMPTION-003**: The architecture diagrams describe the intended target state rather than current runtime parity.

## 8. Related Specifications / Further Reading

- `README.md`
- `docs/architecture/system-and-key-architecture-diagrams.md`
- `docs/sprints/sprint-0.md`
- `docs/sprints/sprint-1.md`
- `docs/sprints/sprint-2.md`
- `docs/sprints/sprint-3.md`
- `docs/sprints/sprint-4.md`
- `docs/evidence/security-risk-scan-latest.md`
- `docs/evidence/sprint-4-gap-audit.md`
