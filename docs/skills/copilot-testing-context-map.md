## Context Map

### Files to Modify
| File | Purpose | Changes Needed |
|------|---------|----------------|
| services\llm_gateway\app\main.py | LLM classify endpoint already applies governance and returns typed output using deterministic logic (services\llm_gateway\app\main.py:54-84). | Add Copilot SDK/model client abstraction for classification while preserving `/v1/llm/classify` contract and pre-call governance checks. |
| services\common\governance.py | Shared guardrails for intent detection, request policy enforcement, audit trail, and API-key/rate-limit checks (services\common\governance.py:76-80,123-168,193-207). | Extend governance hooks for model-invocation payload checks and preserve audit logging around SDK usage paths. |
| infra\policies\agent-governance\service-endpoints-standard.json | Central allowlist and blocked-pattern policy loaded by governed services (infra\policies\agent-governance\service-endpoints-standard.json:3-19). | Update endpoint/pattern policy only if Copilot model testing introduces new governed endpoint names or prompt risk patterns. |
| tests\test_sprint2_service_scaffolds.py | Existing llm_gateway tests cover health/meta, classification behavior, governance-deny flow, and malformed labels (tests\test_sprint2_service_scaffolds.py:61-115). | Replace deterministic keyword assertions with SDK-mocked deterministic assertions; keep governance and validation coverage intact. |
| tests\conftest.py | Global test env bootstrap currently seeds signing/internal API keys (tests\conftest.py:1-4). | Add Copilot/model test env defaults (provider/model IDs, test-mode flags) so tests stay hermetic. |
| requirements.txt | Runtime LLM/tooling dependencies already include langchain/langgraph/openai (requirements.txt:20-24). | Add/pin Copilot SDK runtime dependency only if required by chosen integration path. |
| requirements-dev.txt | Test tooling baseline (pytest, pytest-asyncio, pytest-cov) used by local/CI runs (requirements-dev.txt:2-4). | Add SDK mocking/fixture helper packages only if needed for deterministic test isolation. |
| .env.example | Environment template already declares OpenAI/Azure model config keys ( .env.example:6-10 ). | Document Copilot SDK/model configuration keys needed for local and CI test execution. |
| .github\workflows\quality-gates.yml | CI installs dependencies and executes lint/type/test/security gates ( .github\workflows\quality-gates.yml:24-44 ). | Ensure CI test job sets any required non-secret SDK test env vars and executes updated model-usage tests. |

### Dependencies (may need updates)
| File | Relationship |
|------|--------------|
| services\common\__init__.py | Re-exports governance utilities consumed by service apps; public helper surface should remain stable for callers (services\common\__init__.py:1-23). |
| services\stt\app\main.py, services\cv\app\main.py, services\risk\app\main.py, services\offer\app\main.py, services\consent\app\main.py, services\data_fusion\app\main.py | All services load the shared governance policy and call `enforce_request_policy`; policy changes for Copilot testing can impact all governed endpoints (services\stt\app\main.py:15-67, services\data_fusion\app\main.py:15-64). |
| tests\test_governance_policy_drift.py | Enforces that required governed endpoints (including `llm_gateway.classify`) remain in policy allowlist (tests\test_governance_policy_drift.py:4-31). |
| tests\test_agent_governance.py | Unit coverage for governance enforcement and intent classification; detects regressions from policy logic changes (tests\test_agent_governance.py:11-75). |
| tests\test_service_endpoint_contracts.py | Contract baseline for governed service APIs under internal auth headers (tests\test_service_endpoint_contracts.py:1-89). |
| tests\test_contracts.py and contracts\events.py | Event contract and `LlmClassificationReadyPayload` validation dependency if model output mapping is extended (tests\test_contracts.py:70-112; contracts\events.py:88-107). |
| scripts\setup.ps1 and .github\workflows\quality-gates.yml | Dependency installation/update path for local setup and CI quality gate execution (scripts\setup.ps1:53-64; .github\workflows\quality-gates.yml:24-37). |

### Test Files
| Test | Coverage |
|------|----------|
| tests\test_sprint2_service_scaffolds.py | `llm_gateway` endpoint contract, governance block behavior, and malformed labels validation (tests\test_sprint2_service_scaffolds.py:61-115). |
| tests\test_governance_policy_drift.py | Governance allowlist drift detection for required governed endpoints (tests\test_governance_policy_drift.py:4-31). |
| tests\test_agent_governance.py | Request policy enforcement, audit trail logging, and prompt-injection signal classification (tests\test_agent_governance.py:11-75). |
| tests\test_service_endpoint_contracts.py | Cross-service endpoint request/response contract validation with internal API key requirement (tests\test_service_endpoint_contracts.py:15-99). |
| tests\test_sprint3_offer_engine.py | Env-driven deterministic testing pattern via module reload and seeded variables; reusable for SDK-mocked model tests (tests\test_sprint3_offer_engine.py:15-30,88-128). |
| tests\test_sprint2_model_stubs.py | Deterministic model/integration stub assertions suitable as baseline for no-network model tests (tests\test_sprint2_model_stubs.py:6-41). |
| tests\conftest.py | Suite-wide env bootstrap for auth/signing keys used by endpoint tests (tests\conftest.py:1-4). |

### Reference Patterns
| File | Pattern |
|------|---------|
| services\llm_gateway\app\main.py | Typed FastAPI endpoint with governance enforcement before inference logic and deterministic fallback output shaping (services\llm_gateway\app\main.py:28-84). |
| services\common\governance.py | Reusable governance primitives: policy load, blocked-pattern checks, audit trail, API-key auth, and rate limiting (services\common\governance.py:103-106,123-168,193-207). |
| services\risk\models\xgboost_scorer.py | Deterministic model wrapper class pattern for stable testing interfaces (services\risk\models\xgboost_scorer.py:19-33). |
| services\cv\models\age_estimator.py | Deterministic model stub with explicit input validation and stable outputs (services\cv\models\age_estimator.py:19-36). |
| services\risk\integrations\bureau_sandbox_client.py | No-network integration stub pattern to keep tests reproducible and offline (services\risk\integrations\bureau_sandbox_client.py:20-33). |
| docs\architecture\system-and-key-architecture-diagrams.md | Bounded-context dependency map showing service boundaries to preserve while extending llm gateway behavior (docs\architecture\system-and-key-architecture-diagrams.md:419-443). |
| .github\copilot-instructions.md | Official-skill-first governance routing pattern for planning/QA/security tasks ( .github\copilot-instructions.md:3-24 ). |

### Risk Assessment
- [ ] Breaking changes to public API
- [ ] Database migrations needed
- [x] Configuration changes required
