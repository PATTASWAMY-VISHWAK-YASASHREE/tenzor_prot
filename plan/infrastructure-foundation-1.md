---
goal: Sprint 0 Foundation Kickoff and Readiness Baseline
version: 1.0
date_created: 2026-04-17
last_updated: 2026-04-17
owner: Architecture & AI Engineering Team
status: 'Completed'
tags: [infrastructure, process, sprint-0, foundation]
---

# Introduction

![Status: Completed](https://img.shields.io/badge/status-Completed-brightgreen)

This implementation plan starts Sprint 0 execution using the existing workspace baseline and produces verifiable readiness artifacts for Sprint 1.

## 1. Requirements & Constraints

- **REQ-001**: Use the existing Python foundation (`.venv`, `requirements*.txt`, setup/verify scripts) as the baseline.
- **REQ-002**: Keep Sprint 0 scope focused on readiness and governance artifacts, not feature implementation.
- **REQ-003**: Produce machine-readable sprint and architecture documentation in-repo.
- **SEC-001**: Preserve placeholder-only secrets in `.env`; do not commit production credentials.
- **CON-001**: Operate within current workspace scope and avoid cloud provisioning from local environment.
- **GUD-001**: Ensure each Sprint 0 output has measurable completion criteria.
- **PAT-001**: Follow incremental delivery: verify foundation first, then document and scaffold.

## 2. Implementation Steps

### Implementation Phase 1

- **GOAL-001**: Validate existing Sprint 0 technical baseline.

|Task|Description|Completed|Date|
|---|---|---|---|
|TASK-001|Confirm workspace contains foundation artifacts (`.venv`, env files, requirements files, setup scripts).|✅|2026-04-17|
|TASK-002|Execute `scripts\verify_setup.ps1` to validate core imports.|✅|2026-04-17|
|TASK-003|Execute `python -m pip check` in `.venv` to verify dependency integrity.|✅|2026-04-17|

### Implementation Phase 2

- **GOAL-002**: Establish Sprint 0 delivery governance and architecture decisions.

|Task|Description|Completed|Date|
|---|---|---|---|
|TASK-004|Create Sprint 0 workspace sprint board document (`docs/sprints/sprint-0.md`).|✅|2026-04-17|
|TASK-005|Create ADR for Sprint 0 scope and readiness boundary (`docs/architecture/ADR-001-sprint-0-foundation-boundary.md`).|✅|2026-04-17|

### Implementation Phase 3

- **GOAL-003**: Prepare non-functional repository scaffolding for Sprint 1.

|Task|Description|Completed|Date|
|---|---|---|---|
|TASK-006|Create baseline top-level folders for service, contract, infra, and test growth.|✅|2026-04-17|
|TASK-007|Update local workspace execution checklist in `todo-list.txt`.|✅|2026-04-17|

## 3. Alternatives

- **ALT-001**: Jump directly into Sprint 1 feature coding without Sprint 0 readiness artifacts. Not chosen due to higher coordination and rework risk.
- **ALT-002**: Provision cloud infra immediately in Sprint 0 from this repo. Not chosen because environment context and credentials are not yet production-ready.

## 4. Dependencies

- **DEP-001**: Python virtual environment and dependency manifests.
- **DEP-002**: Existing architecture source docs (`s`, `MarkdownFile.md`, `FOUNDATION.md`).
- **DEP-003**: Team alignment on Sprint 1 scope after Sprint 0 closure.

## 5. Files

- **FILE-001**: `plan/infrastructure-foundation-1.md`
- **FILE-002**: `docs/sprints/sprint-0.md`
- **FILE-003**: `docs/architecture/ADR-001-sprint-0-foundation-boundary.md`
- **FILE-004**: `services/.gitkeep`
- **FILE-005**: `contracts/.gitkeep`
- **FILE-006**: `infra/.gitkeep`
- **FILE-007**: `tests/.gitkeep`
- **FILE-008**: `todo-list.txt`

## 6. Testing

- **TEST-001**: `scripts\verify_setup.ps1` returns successful core import validation.
- **TEST-002**: `python -m pip check` returns zero broken requirements.

## 7. Risks & Assumptions

- **RISK-001**: Foundation verification may pass locally but differ in CI runners.
- **RISK-002**: Sprint 1 estimates may change after service-level scaffolding is expanded.
- **ASSUMPTION-001**: Current dependency versions are adequate for initial scaffolding.
- **ASSUMPTION-002**: Placeholder secrets will be replaced before any external integration tests.

## 8. Related Specifications / Further Reading

- `FOUNDATION.md`
- `MarkdownFile.md`
- `s`

## 9. Spike Research Log

### 9.1 Investigation Results

- **2026-04-17:** This file remained the active technical spike artifact for Sprint 1 readiness.
- **2026-04-17:** Research objective refined to: "derive production-safe defaults and a phased adoption plan from official docs only."
- **2026-04-17:** Two deep documentation passes were completed (broad architecture pass + production-hardening pass).

#### Daily (room access + token controls)

- Meeting access should be controlled using private rooms + server-minted meeting tokens.
- Token hardening defaults are explicit in docs: always set `room_name`, set `exp`, optionally set `nbf`, and keep token generation server-side.
- `is_owner`, `permissions`, and recording/transcription flags allow per-user least-privilege controls.
- Token payload size guidance is explicit for complex options (keep token size constrained; prefer runtime APIs for very complex recording configs).

#### OPA/Rego (policy delivery + secure control plane)

- Bundle distribution supports robust production patterns: ETag caching, optional long polling, bundle persistence, scoped roots, and signed bundles.
- Delta bundles are data-only and have operational caveats (cannot update policies, no signing support), which makes full snapshot bundles the safer default for early rollout.
- OPA service hardening guidance is explicit: HTTPS/TLS, authentication (`token` or `tls`), authorization (`basic` with `system.authz` policy), localhost binding when possible, and separated diagnostic listener.

#### MLflow (tracking server network security)

- Modern MLflow server security middleware (FastAPI-based path) provides host-header validation, CORS controls, and clickjacking protection.
- Production baseline should explicitly set `--allowed-hosts`, `--cors-allowed-origins`, and `--x-frame-options` rather than relying on permissive defaults.
- Disabling security middleware is documented as an exception path only when equivalent controls are enforced upstream.

#### Temporal (safe workflow upgrades)

- Worker Versioning is the recommended production path when deployment platform supports blue-green/rainbow strategies.
- Rolling deployment is documented as incompatible with Worker Versioning behavior guarantees.
- Decision model for workflow behavior is clear:
  - **Pinned** for execution consistency and safer non-replay-safe changes.
  - **Auto-Upgrade** for workflows that span many deployments and can be replay-safe/patched.
- For Kubernetes operations, official EKS guide confirms env-driven worker configuration and strict separation of ConfigMap (non-sensitive) vs Secret (API keys/certs).

#### LangGraph (durability and HITL)

- Persistence/checkpointing is mandatory for interrupt workflows, time travel, thread memory, and fault-tolerant resume.
- `thread_id` is a required key for state continuity.
- Production guidance favors persistent checkpointer backends and optional serializer encryption (`LANGGRAPH_AES_KEY`) over in-memory defaults.

#### Istio (mesh security + observability)

- Security best-practice trajectory is explicit: permissive mTLS for onboarding, then migration to strict mTLS + default-deny authorization.
- Safer authorization policy patterns are documented (`ALLOW` positive matching, `DENY` negative matching) with explicit guidance on normalization testing.
- Observability at production scale should use recording rules + federation to reduce cardinality and preserve query performance.

#### Vault / Kafka / Evidently

- Vault quickstart remains local-only guidance; production expectations require non-dev mode, scoped auth, and controlled secret lifecycle.
- Kafka quickstart confirms local bootstrap path and clearly separates smoke-test setup from production cluster operations.
- Evidently and MLflow together provide a practical baseline for LLM observability plus evaluation loops.

#### Addendum (continuation pass): deployment-safety controls

- **OPA rollout safety:**
  - Signed **snapshot** bundles are the recommended early baseline (`.signatures.json`, verification key/scope) with `persist: true`, ETag caching, and optional long polling.
  - Delta bundles are intentionally constrained (data-only, no signing support, persistence caveats), so they are best deferred until sequencing and rollback playbooks are mature.
  - Status plugin payloads expose activation timing, error codes/messages, and plugin states suitable for promotion gates.
- **Temporal lifecycle automation:**
  - Worker Versioning + blue/green or rainbow rollout model is reinforced as the safe path; rolling-only assumptions remain incompatible.
  - Worker Controller provides progressive ramping, optional gate workflows, and per-version autoscaling alignment.
  - Patching guidance is explicit for replay safety: place newest `patched()` branch first to avoid unexpected branch selection.
- **LangGraph persistence posture:**
  - `thread_id` remains mandatory for checkpoint retrieval and resume continuity.
  - In-memory checkpointers are dev/test only; production should use persistent checkpointer integrations (for example Postgres/Redis families) with encryption where required (`LANGGRAPH_AES_KEY`).
- **Istio migration and authz hardening:**
  - Safe migration is still permissive-to-strict mTLS, validated via telemetry before lock-down.
  - Authorization should start from allow-nothing and expand incrementally with explicit ALLOW rules.
  - Dry-run annotation (`istio.io/dry-run`) provides shadow outcomes in logs/metrics/traces before enforcement.
  - Advisory ISTIO-SECURITY-2021-004 confirms mTLS-only authz fields must not be relied on with plaintext traffic unless explicit compensating rules are added.

### 9.2 MCP Discovery Notes

- **Status:** Completed for this spike cycle
- **Discovery scope:** `https://github.com/mcp` ecosystem entries relevant to documentation retrieval.
- **Best-fit documentation MCPs identified:**
  - **Context7 MCP (`upstash/context7`)** for broad, version-aware library docs lookup.
  - **Microsoft Learn MCP (`microsoftdocs/mcp`)** for Microsoft ecosystem authoritative docs and examples.
  - **Terraform MCP (`hashicorp/terraform-mcp-server`)** for IaC-centric phases.
- **Decision recorded for this spike:**
  - Proceeded with current built-in research tooling for this cycle.
  - No additional MCP installation executed during this spike.
  - Revisit Context7-first installation before Sprint 2 implementation spikes.

### 9.3 External Resources

- **Status:** Completed (authoritative links curated)

- MCP registry index: `https://github.com/mcp`
- Microsoft Learn MCP server: `https://github.com/mcp/microsoftdocs/mcp`
- Context7 MCP server: `https://github.com/mcp/upstash/context7`
- Terraform MCP server: `https://github.com/mcp/hashicorp/terraform-mcp-server`
- Azure MCP server: `https://github.com/mcp/com.microsoft/azure`
- Daily REST API: `https://docs.daily.co/reference/rest-api`
- Daily meeting access control guide: `https://docs.daily.co/guides/controlling-who-joins-a-meeting`
- Daily meeting token endpoint: `https://docs.daily.co/reference/rest-api/meeting-tokens/create-meeting-token`
- Daily room configuration guide: `https://docs.daily.co/guides/configurations-and-settings/setting-up-calls`
- OPA docs (latest): `https://www.openpolicyagent.org/docs/latest/`
- OPA bundle management: `https://www.openpolicyagent.org/docs/latest/management-bundles`
- OPA security hardening: `https://www.openpolicyagent.org/docs/latest/security`
- MLflow tracing quickstart: `https://mlflow.org/docs/latest/genai/tracing/quickstart/`
- MLflow evaluation quickstart: `https://mlflow.org/docs/latest/genai/eval-monitor/quickstart/`
- MLflow network security middleware: `https://mlflow.org/docs/latest/self-hosting/security/network/`
- Temporal quickstarts: `https://docs.temporal.io/quickstarts`
- Temporal Python developer guide: `https://docs.temporal.io/develop/python`
- Temporal production deployment: `https://docs.temporal.io/production-deployment`
- Temporal worker versioning: `https://docs.temporal.io/production-deployment/worker-deployments/worker-versioning`
- Temporal workers on EKS: `https://docs.temporal.io/production-deployment/worker-deployments/deploy-workers-to-aws-eks`
- Temporal Worker Controller: `https://docs.temporal.io/production-deployment/worker-deployments/kubernetes-controller`
- Temporal patching semantics: `https://docs.temporal.io/patching`
- Vault developer quickstart: `https://developer.hashicorp.com/vault/docs/get-started/developer-qs`
- Vault KV secrets engine: `https://developer.hashicorp.com/vault/docs/secrets/kv`
- Kafka quickstart: `https://kafka.apache.org/quickstart`
- Evidently LLM evaluation quickstart: `https://docs.evidentlyai.com/quickstart_llm`
- LangGraph overview: `https://docs.langchain.com/oss/python/langgraph/overview`
- LangGraph persistence/checkpointing: `https://docs.langchain.com/oss/python/langgraph/persistence`
- LangGraph checkpointer integrations: `https://docs.langchain.com/oss/python/integrations/checkpointers/index`
- LangGraph repository: `https://github.com/langchain-ai/langgraph`
- Istio overview: `https://istio.io/latest/docs/overview/`
- Istio setup: `https://istio.io/latest/docs/setup/`
- Istio operations: `https://istio.io/latest/docs/ops/`
- Istio security best practices: `https://istio.io/latest/docs/ops/best-practices/security/`
- Istio observability best practices: `https://istio.io/latest/docs/ops/best-practices/observability/`
- Istio PeerAuthentication reference: `https://istio.io/latest/docs/reference/config/security/peer_authentication/`
- Istio AuthorizationPolicy reference: `https://istio.io/latest/docs/reference/config/security/authorization-policy/`
- Istio mTLS migration task: `https://istio.io/latest/docs/tasks/security/authentication/mtls-migration/`
- Istio authorization dry-run task: `https://istio.io/latest/docs/tasks/security/authorization/authz-dry-run/`
- Istio security advisory ISTIO-SECURITY-2021-004: `https://istio.io/latest/news/security/istio-security-2021-004/`
- OPA monitoring: `https://www.openpolicyagent.org/docs/latest/monitoring`
- OPA status management API: `https://www.openpolicyagent.org/docs/latest/management-status`
- OPA configuration reference: `https://www.openpolicyagent.org/docs/latest/configuration`

### 9.4 Decision / Recommendation

#### Sprint 1 baseline (adopt now)

1. **Daily token hardening by default**
   - Always issue server-side tokens with `room_name` + `exp`.
   - Reserve `is_owner` and elevated permissions for explicit admin paths.
2. **OPA policy gate with snapshot bundle flow**
   - Start with signed snapshot bundles + ETag caching.
   - Defer delta bundles until policy lifecycle and rollback procedures are stable.
3. **Temporal deployment model upgrade path**
   - Avoid rolling-only assumptions in workflow worker deployments.
   - Introduce Worker Versioning-compatible deployment strategy (blue-green/rainbow capable) before long-running workflow expansion.
4. **LangGraph persistence requirement**
   - Treat checkpointer-backed execution and stable `thread_id` management as non-optional for agent durability.
5. **MLflow tracking server hardening**
   - Explicitly configure allowed hosts/origins/frame policy in non-local environments.

#### Sprint 2+ hardening (adopt after baseline)

1. **Istio strict security profile**
   - Migrate from permissive to strict mTLS and enforce default-deny authorization patterns.
   - Add positive/negative path normalization tests before enforcing stricter normalization behavior.
2. **Istio observability federation model**
   - Add recording rules + Prometheus federation for cost and cardinality control.
3. **Temporal advanced version lifecycle automation**
   - Add drainage monitoring, pinned-workflow migration playbooks, and Continue-as-New upgrade handling for long-running flows.
4. **MCP documentation tooling expansion**
   - Install Context7 first, then Microsoft Learn MCP if Microsoft service surface area expands.

#### Operational rollout gates (apply across sprints)

1. **OPA gate**
   - Promote only when latest status reports show successful activation (`last_successful_activation` advanced), no bundle error code, and plugin states remain `OK`.
2. **Istio gate**
   - Require dry-run evidence (proxy shadow-denied logs + Prometheus dry-run counters + trace tags) before changing a policy from shadow to enforced.
3. **Temporal gate**
   - For versioned workers, require progressive ramp + gate workflow success + no critical queue/capacity regression before setting new current version.
4. **LangGraph gate**
   - Require persistent checkpointer backend and deterministic `thread_id` propagation in all stateful/HITL execution paths.

#### Risk notes from this spike

- Security defaults across tools are often development-friendly; production posture requires explicit flags/config.
- Worker rollout strategy and policy bundle strategy are both upgrade-safety critical; treating them as late concerns increases incident risk.
- HITL/interrupt agent workflows without persistent checkpoints create reliability gaps that are difficult to remediate post hoc.

### 9.5 Status History

- **2026-04-17:** Spike started; research questions and MCP discovery scope defined.
- **2026-04-17:** Official documentation deep-read completed across architecture stack.
- **2026-04-17:** Decision matrix and phased recommendations finalized for Sprint 1/Sprint 2+ planning.
- **2026-04-17:** Continuation pass added deep controls from OPA status/monitoring, Temporal Worker Controller + patching semantics, LangGraph checkpointer integrations, and Istio dry-run/advisory guidance.
