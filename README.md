# Tenzor

<div align="center">

**Deterministic platform scaffold for a video-first, agentic AI loan onboarding system**

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)
![Architecture](https://img.shields.io/badge/Architecture-Microservices-5B21B6)
![Status](https://img.shields.io/badge/Status-Sprint%204%20Planning-orange)
![CI](https://img.shields.io/badge/CI-ruff%20%7C%20mypy%20%7C%20pytest%20%7C%20bandit%20%7C%20pip--audit-success)

</div>

## What This Repository Is

Tenzor is a contract-first backend foundation for a regulated loan onboarding platform. The target system is a real-time, video-led journey that captures customer session data, analyzes speech and frames, fuses risk signals, classifies intent with an LLM gateway, and generates a personalized loan offer under governance controls.

This repository is **not** the full production system yet. It is a staged implementation with:

- deterministic FastAPI service scaffolds
- shared event contracts
- policy-based request governance
- test-first validation
- architecture, sprint, and compliance planning artifacts

## Current State At A Glance

| Area | Status | Notes |
|---|---|---|
| Foundation setup | Done | Python env, dependency manifests, setup/verify scripts |
| Service skeletons | Done | `session`, `stt`, `cv`, `risk`, `offer`, `audit` |
| Intelligence layer scaffolds | Done | `data_fusion`, `llm_gateway`, deterministic model stubs |
| Offer engine baseline | Done | EMI logic, offer signature, bounded in-memory store |
| Governance baseline | Done | internal API key auth, allowlists, blocked patterns, audit trail |
| CI quality gates | Done | `ruff`, `mypy`, `pytest`, `bandit`, `pip-audit` |
| Orchestration layer | Planned | docs reference LangGraph + Temporal, code not implemented yet |
| Persistent storage/event bus | Planned | PostgreSQL, Kafka, Redis are in target architecture only |
| Frontend/WebRTC experience | Planned | documented, not implemented in this repo |
| Sprint 4 hardening closure | In progress | roadmap parity, load, pen-test, compliance evidence still pending |

## System Vision

```mermaid
flowchart LR
  U[Customer Journey] --> FE[Frontend / WebRTC]
  FE --> GW[API Gateway]
  GW --> ORCH[Orchestrator]
  ORCH --> SES[Session]
  ORCH --> STT[STT]
  ORCH --> CV[CV]
  ORCH --> DF[Data Fusion]
  ORCH --> RISK[Risk]
  ORCH --> LLM[LLM Gateway]
  ORCH --> OFFER[Offer]
  ORCH --> AUDIT[Audit]
  RISK --> EXT[Bureau / External Signals]
  OFFER --> OUT[Offer Decision]
  AUDIT --> EVD[Audit + Evidence Trail]
```

## What Exists In Code Today

### Service Map

| Service | Purpose | Current behavior | Key file |
|---|---|---|---|
| `session` | Session lifecycle | create session, append/list events, track status | `services/session/app/main.py` |
| `stt` | Speech-to-text stub | deterministic transcript response | `services/stt/app/main.py` |
| `cv` | Computer vision stub | deterministic age/liveness response | `services/cv/app/main.py` |
| `risk` | Risk scoring stub | deterministic band + score | `services/risk/app/main.py` |
| `offer` | Offer engine baseline | eligibility cap, EMI calculation, signed offers | `services/offer/app/main.py` |
| `audit` | Audit service placeholder | health and metadata only | `services/audit/app/main.py` |
| `consent` | Consent capture | deterministic consent response | `services/consent/app/main.py` |
| `data_fusion` | Signal aggregation | aggregates numeric data points | `services/data_fusion/app/main.py` |
| `llm_gateway` | LLM routing/classification | provider modes, prompt policy, deterministic fallback | `services/llm_gateway/app/main.py` |

### Request Governance

All governed services reuse `services/common/governance.py`, which provides:

- policy loading from `infra/policies/agent-governance/`
- blocked-pattern enforcement
- prompt-injection and secret-exposure signal detection
- internal API key validation
- in-memory rate limiting
- audit trail logging

### Shared Contracts

`contracts/events.py` defines the event taxonomy and typed payloads used across services, including:

- session lifecycle events
- STT and CV result events
- risk and offer events
- Sprint 2 additions for data fusion, LLM classification, and bureau checks

## Repository Structure

```text
.
|-- services/              # FastAPI bounded-context services
|-- contracts/             # Shared Pydantic event contracts
|-- infra/                 # Runtime policies and guardrails
|-- tests/                 # Pytest suite for contracts, services, governance
|-- scripts/               # PowerShell setup and verification helpers
|-- skills/                # Repo-local Codex skills
|-- docs/
|   |-- architecture/      # System diagrams and ADRs
|   |-- sprints/           # Sprint boards and roadmap execution state
|   |-- evidence/          # Gap audits, validation and security evidence
|   |-- ux/                # LLM testing console UX docs
|   `-- skills/            # Agent skill usage and audit artifacts
|-- plan/                  # Detailed implementation plans
|-- mcp_tool_output/       # Validation output and execution evidence
|-- requirements*.txt      # Dependency groups
|-- pyproject.toml         # Ruff and mypy configuration
|-- AGENTS.md              # Contributor instructions
`-- README.md              # This file
```

## Core Files Worth Reading First

| File | Why it matters |
|---|---|
| `services/common/governance.py` | core auth, policy, audit, and rate-limit logic |
| `contracts/events.py` | shared event schema and payload contracts |
| `services/session/app/main.py` | clearest example of a stateful service |
| `services/offer/app/main.py` | richest implemented business logic |
| `services/llm_gateway/app/main.py` | provider routing, prompt policy, and fallback logic |
| `services/llm_gateway/app/provider_modes.py` | environment-driven model selection behavior |
| `infra/policies/agent-governance/service-endpoints-standard.json` | governed endpoint allowlist |
| `infra/policies/agent-governance/prompt-policies-v1.json` | approved prompt deltas/templates |
| `.github/workflows/quality-gates.yml` | CI validation contract |

## End-To-End Runtime Flow

```mermaid
sequenceDiagram
  autonumber
  participant Client
  participant Session
  participant STT
  participant CV
  participant DataFusion
  participant Risk
  participant LLM
  participant Offer

  Client->>Session: create session
  Client->>STT: audio chunk
  Client->>CV: frame
  STT-->>DataFusion: transcript signal
  CV-->>DataFusion: age/liveness signal
  DataFusion-->>Risk: fused profile
  Risk-->>LLM: classify / enrich
  Risk-->>Offer: risk band
  Offer-->>Client: personalized offer + EMI options
```

## Delivery Roadmap

| Sprint | Focus | Outcome |
|---|---|---|
| Sprint 0 | foundation boundary | env setup, baseline folders, ADR, planning |
| Sprint 1 | service skeletons | session/STT/CV/risk/offer/audit scaffolds |
| Sprint 2 | intelligence layer | `data_fusion`, `llm_gateway`, deterministic model stubs |
| Sprint 3 | offer engine | EMI logic, signed offer responses, consent service |
| Sprint 4 | hardening and compliance | load criteria, pen-test closure, fraud tuning, evidence freshness |

### Done

- environment bootstrap and verification scripts
- repo structure for services/contracts/infra/tests/docs
- deterministic service APIs with Pydantic models
- shared event contracts
- governance policies and policy drift tests
- CI quality and security gate workflow
- LLM gateway testing console and provider meta surface

### Still To Do

- orchestrator implementation
- persistent state and durable stores
- event bus wiring
- real model integrations
- frontend and operator dashboard
- production-grade observability and deployment topology
- Sprint 4 execution evidence for hardening/compliance gates

## Roadmap Parity Matrix

| Capability | Documented target | Implemented here |
|---|---|---|
| WebRTC onboarding UX | Yes | No |
| API gateway and orchestrator | Yes | No |
| Session service | Yes | Partial |
| STT / CV / risk / offer services | Yes | Deterministic baseline |
| Kafka / PostgreSQL / Redis / S3 / Elasticsearch | Yes | No |
| LLM routing and prompt governance | Yes | Partial |
| Compliance evidence workflow | Yes | Planning + evidence docs |
| 10K load / pen-test closure / fraud tuning | Yes | Planned, not executed |

## Quick Start

```powershell
.\scripts\setup.ps1 -IncludeDev
.\scripts\verify_setup.ps1
.\.venv\Scripts\python.exe -m uvicorn services.llm_gateway.app.main:app --reload
.\.venv\Scripts\python.exe -m pytest -q
```

## Validation Pipeline

The same quality gates expected locally are enforced in CI:

```powershell
.\.venv\Scripts\python.exe -m ruff check contracts services tests scripts
.\.venv\Scripts\python.exe -m mypy contracts services tests
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\bandit.exe -q -r contracts services scripts
.\.venv\Scripts\pip-audit.exe -r requirements.txt
```

## Architecture And Planning References

<details>
<summary><strong>Open the detailed project map</strong></summary>

- `docs/roadmap-dashboard.md`
- `plan/architecture-global-roadmap-1.md`
- `docs/architecture/system-and-key-architecture-diagrams.md`
- `docs/architecture/ADR-001-sprint-0-foundation-boundary.md`
- `docs/sprints/sprint-0.md`
- `docs/sprints/sprint-2.md`
- `docs/sprints/sprint-3.md`
- `docs/sprints/sprint-4.md`
- `docs/evidence/sprint-4-gap-audit.md`
- `docs/evidence/security-risk-scan-latest.md`

</details>

## Reading Strategy For New Contributors

1. Start with this `README.md`.
2. Read `AGENTS.md` for repo-specific contributor rules.
3. Open `services/common/governance.py` and `contracts/events.py`.
4. Inspect `services/offer/app/main.py` and `services/llm_gateway/app/main.py`.
5. Run the tests to understand the current contract surface.
6. Use the sprint docs to separate shipped baseline from planned roadmap.

## Summary

Tenzor currently functions as a **deterministic, governance-aware backend scaffold** for a larger financial onboarding platform. The codebase is strongest in service boundaries, contract design, testing discipline, and compliance-oriented planning. The next major leap is moving from scaffolded local services to orchestrated, persistent, and production-grade runtime behavior.
