# Tenzor Roadmap Dashboard

<div align="center">

**Program view from current scaffold maturity to production-ready platform**

![Program State](https://img.shields.io/badge/Program-Sprint%204%20Active-orange)
![Baseline](https://img.shields.io/badge/Baseline-Sprint%200--3%20Delivered-brightgreen)
![Top Priority](https://img.shields.io/badge/Top%20Priority-P0%20Hardening-red)
![Current Maturity](https://img.shields.io/badge/Maturity-Deterministic%20Scaffold-blue)

</div>

## Executive View

- **Implemented baseline:** Sprint 0 through Sprint 3 are complete: foundation, service baselines, shared contracts, governance controls, intelligence-layer scaffolds, and deterministic offer-engine behavior.
- **Current focus:** Sprint 4 is the active blocker-clearing wave: endpoint authentication, session authorization, rate limits, payload bounds, bounded persistence, and fresh compliance/load evidence.
- **Next platform jump:** after Sprint 4, the highest-value move is not more standalone services; it is orchestrator plus durable state plus data-plane integration.
- **Target state:** the documented architecture remains a future-state platform with frontend, gateway, orchestration, real providers, data systems, observability, and release controls.

## Delivery Posture

```mermaid
flowchart LR
  subgraph Done["Delivered"]
    A["Sprint 0<br/>Foundation"]
    B["Sprint 1<br/>Service Baseline"]
    C["Sprint 2<br/>Intelligence Layer"]
    D["Sprint 3<br/>Offer Engine"]
  end

  subgraph Active["Active Now"]
    E["Sprint 4<br/>Hardening + Compliance"]
  end

  subgraph Next["Next Waves"]
    F["Core Runtime<br/>Orchestrator + Persistence"]
    G["Data Plane<br/>PostgreSQL Redis Kafka"]
    H["Real Integrations<br/>STT CV Bureau LLM"]
    I["Experience Layer<br/>Frontend Dashboard Notifications"]
    J["Production Readiness<br/>Observability Release Scale"]
  end

  A --> B --> C --> D --> E --> F --> G --> H --> I --> J

  classDef done fill:#DCFCE7,stroke:#16A34A,stroke-width:2px,color:#14532D;
  classDef active fill:#FFEDD5,stroke:#EA580C,stroke-width:2px,color:#9A3412;
  classDef planned fill:#DBEAFE,stroke:#2563EB,stroke-width:2px,color:#1E3A8A;
  class A,B,C,D done;
  class E active;
  class F,G,H,I,J planned;
```

## Status Board

| Workstream | Current state | Evidence base | Next promotion gate |
|---|---|---|---|
| Foundation | Delivered | `docs/sprints/sprint-0.md` | none |
| Core API services | Delivered baseline | `docs/sprints/sprint-1.md` | add authn/authz and bounded persistence |
| Intelligence layer | Delivered baseline | `docs/sprints/sprint-2.md` | replace stubs with governed provider adapters |
| Offer engine | Delivered baseline | `docs/sprints/sprint-3.md` | connect to persistent orchestration flow |
| Security and compliance | In progress | `docs/sprints/sprint-4.md`, `docs/evidence/security-risk-scan-latest.md` | clear P0 hardening backlog |
| Orchestration and data plane | Planned | `docs/architecture/system-and-key-architecture-diagrams.md` | implement runtime path and transport |
| Frontend and operator UX | Planned | architecture docs only | build actual product surfaces |
| Observability and release | Planned | architecture docs only | add deployment, SLO, and rollback controls |

## Current vs Target Capability Matrix

| Capability | Current reality in repo | Target architecture state | Gap level |
|---|---|---|---|
| Session and service APIs | Deterministic FastAPI baselines | governed, persistent, orchestrated APIs | Medium |
| Governance | policy loading, audit trail, prompt checks | full auth, authz, abuse control, compliance gates | Medium |
| Offer generation | deterministic EMI and signed offers | integrated decision engine with persistence and downstream delivery | Medium |
| LLM gateway | provider metadata and deterministic fallback | live governed routing with eval-backed controls | Hard |
| Data fusion | basic aggregation baseline | multi-signal decision context assembler | Hard |
| Persistence | mostly in-memory stores | PostgreSQL, Redis, S3, Elasticsearch | Hard |
| Eventing | contract-first only | Kafka-backed event transport | Hard |
| Orchestration | documented only | gateway plus orchestrator runtime | Hard |
| Frontend and dashboard | documented only | React/WebRTC journey and ops console | Hard |

## Scrum Swimlanes

```mermaid
flowchart TB
  subgraph S["Security & Governance"]
    S1["BG-001 Authn on all /v1 routes<br/>P0 | Medium | In progress"]
    S2["BG-002 Session authz<br/>P0 | Medium | Planned"]
    S3["BG-003 Rate limits + payload caps<br/>P0 | Medium | Planned"]
  end

  subgraph R["Runtime & State"]
    R1["BG-004 Bounded durable storage<br/>P0 | Hard | Planned"]
    R2["BG-005 Orchestrator + gateway runtime<br/>P1 | Hard | Planned"]
    R3["BG-006 PostgreSQL Redis Kafka boundaries<br/>P1 | Hard | Planned"]
  end

  subgraph A["AI & Decisioning"]
    A1["BG-007 Real STT CV Bureau LLM integrations<br/>P2 | Hard | Planned"]
  end

  subgraph X["Experience Layer"]
    X1["BG-008 Frontend dashboard notifications<br/>P2 | Hard | Planned"]
  end

  subgraph O["Operations & Release"]
    O1["BG-009 Observability and release engineering<br/>P3 | Hard | Planned"]
    O2["BG-010 Final compliance and scale closure<br/>P3 | Hard | Planned"]
  end

  S1 --> S2 --> S3 --> R1 --> R2 --> R3 --> A1 --> X1 --> O1 --> O2

  classDef inprogress fill:#FEF3C7,stroke:#D97706,stroke-width:2px,color:#78350F;
  classDef planned fill:#E0E7FF,stroke:#4F46E5,stroke-width:2px,color:#312E81;
  class S1 inprogress;
  class S2,S3,R1,R2,R3,A1,X1,O1,O2 planned;
```

## Priority by Sprint Wave

### Now — Sprint 4 Blockers

| ID | Item | Priority | Complexity | Why now |
|---|---|---|---|---|
| BG-001 | Endpoint authentication rollout | P0 | Medium | highest security gap across all `/v1/*` routes |
| BG-002 | Session object authorization | P0 | Medium | closes current IDOR-style risk on session reads/writes |
| BG-003 | Rate limits and payload caps | P0 | Medium | reduces abuse, DoS, and cost amplification risk |
| BG-004 | Bounded durable session/offer storage | P0 | Hard | removes memory growth risk and enables real runtime maturity |
| BG-010 | Compliance, pen-test, load, fraud evidence | P0 | Hard | required for any serious release recommendation |

### Next — Core Platform Buildout

| ID | Item | Priority | Complexity | Why next |
|---|---|---|---|---|
| BG-005 | Orchestrator and gateway runtime | P1 | Hard | turns isolated services into one platform flow |
| BG-006 | Data plane and event transport | P1 | Hard | supports persistence, replay, and reliable inter-service behavior |

### Later — Product and Scale Expansion

| ID | Item | Priority | Complexity | Why later |
|---|---|---|---|---|
| BG-007 | Real AI and bureau integrations | P2 | Hard | only safe once guardrails and persistence exist |
| BG-008 | Experience layer | P2 | Hard | depends on real end-to-end runtime |
| BG-009 | Observability and release engineering | P3 | Hard | most useful after integrated runtime exists |

## Complexity Matrix

| Complexity | Items | Typical shape |
|---|---|---|
| Easy | none of the remaining strategic epics | not the dominant backlog pattern anymore |
| Medium | BG-001, BG-002, BG-003 | cross-service policy and API hardening with tests |
| Hard | BG-004 through BG-010 | infra-backed, multi-service, or external-integration work |

## Release Blocker Dashboard

| Blocker | Status | Source | Exit rule |
|---|---|---|---|
| Public `/v1/*` route authentication gap | Open | `RR-001` | all governed routes require validated identity |
| Session object authorization gap | Open | `RR-002` | session read/write requires token or ownership binding |
| Abuse and payload controls gap | Open | `RR-003`, `RR-004` | rate limits and max payload guards enforced |
| Unbounded in-memory state | Open | `RR-005` | storage bounded by TTL or durable persistence |
| Dev dependency vulnerability | Open | `RR-006` | safe `pytest` version and clean audit |
| Pen-test and 10K evidence freshness | Open | `docs/sprints/sprint-4.md` | fresh evidence set within Sprint 4 gates |

## Core Artifacts to Drive Execution

| Artifact | Purpose |
|---|---|
| `plan/architecture-global-roadmap-1.md` | atomic implementation-oriented roadmap |
| `docs/sprints/sprint-4.md` | active sprint gate and hardening acceptance criteria |
| `docs/evidence/security-risk-scan-latest.md` | security-ranked remediation source |
| `docs/architecture/system-and-key-architecture-diagrams.md` | target-state system design and future runtime shape |
| `services/common/governance.py` | existing cross-cutting enforcement baseline |
| `contracts/events.py` | shared event and payload contract surface |

## Recommended Reading Order

1. `README.md`
2. `docs/roadmap-dashboard.md`
3. `plan/architecture-global-roadmap-1.md`
4. `docs/sprints/sprint-4.md`
5. `docs/evidence/security-risk-scan-latest.md`
6. `docs/architecture/system-and-key-architecture-diagrams.md`

## Bottom Line

The program is past initial scaffolding and no longer needs broad idea generation. The immediate requirement is disciplined closure of Sprint 4 blockers, followed by a platform-runtime buildout. If that order is reversed, the repo will grow in surface area without materially improving release readiness.
