# Copilot Testing Pipeline Inventory

**Todo ID:** `copilot-test-inventory`  
**Scope:** Planning-only inventory of test commands, entrypoints, and CI hooks (no runtime/service code changes).

## 1) Current test pipeline inventory

| Command / hook | Source file (evidence) | Current purpose | Copilot-driven test assistance insertion point (non-runtime) |
|---|---|---|---|
| `quality-gates` trigger on `pull_request` + `push` (`main`, `test`) | `.\.github\workflows\quality-gates.yml:1-8` | Auto-runs quality/test/security gate chain on PRs and protected branches. | Add a separate CI helper job to prepare risk-ranked test focus and post run summaries before/after test steps. |
| `ruff check contracts services tests scripts` | `.\.github\workflows\quality-gates.yml:30-31`; `.\docs\master-prompt-autonomous-team.md:141-143` | Static lint gate before tests. | On lint failure, run Copilot helper to cluster lint errors and map them to likely affected test modules. |
| `mypy contracts services tests` | `.\.github\workflows\quality-gates.yml:33-34`; `.\docs\master-prompt-autonomous-team.md:141-144` | Type-check gate before tests. | Add helper step to convert mypy failures into suggested targeted pytest command list. |
| `pytest -q` | `.\.github\workflows\quality-gates.yml:36-37`; `.\docs\master-prompt-autonomous-team.md:141-145` | Full unit/integration regression gate. | Add helper wrapper script around pytest to produce AI-generated failure triage + retry plan artifact. |
| `bandit -q -r contracts services scripts` | `.\.github\workflows\quality-gates.yml:39-40`; `.\docs\master-prompt-autonomous-team.md:145-146` | Security static scan gate in same pipeline. | Add post-bandit Copilot explainer step that maps findings to missing/needed tests (without touching runtime code). |
| `pip-audit -r requirements.txt` | `.\.github\workflows\quality-gates.yml:42-43`; `.\docs\master-prompt-autonomous-team.md:146-147` | Dependency vulnerability gate in CI. | Add helper step to open/refresh a dependency-risk test checklist artifact for vulnerable packages. |
| Stage-combination pytest commands (`A`, `AB`, `B`, `C`, `BC`, `ABC`) | `.\docs\evidence\stage-bc-validation-matrix.md:14-23` | Enforces progressive standalone + integration test sequencing. | Add Copilot command composer that auto-generates stage command matrix from changed test files and stage labels. |
| Targeted debug commands with `-k` selectors | `.\todo-list.txt:81-86` | Fast local repro loops for specific failing test intents. | Add helper script to propose `-k` selectors based on git diff + previous failure text. |
| `pytest -q tests/test_contracts.py` | `.\tests\test_contracts.py:13-111` | Contract/event schema and payload validation checks. | Generate additional edge-case payload tests into new/adjacent test-only files. |
| `pytest -q tests/test_session_service.py` | `.\tests\test_session_service.py:11-99` | Session lifecycle API behavior + auth requirement regression checks. | Add helper to synthesize boundary event sequences and auth-negative scenarios. |
| `pytest -q tests/test_service_endpoint_contracts.py` | `.\tests\test_service_endpoint_contracts.py:15-88` | STT/CV/Risk/Offer endpoint contract baseline checks. | Add helper for response-shape drift detection and contract snapshot suggestions. |
| `pytest -q tests/test_agent_governance.py` | `.\tests\test_agent_governance.py:11-75` | Governance deny/allow behavior and prompt-injection signal checks. | Add helper to generate additional blocked-pattern prompts and expected policy outcomes. |
| `pytest -q tests/test_governance_policy_drift.py` | `.\tests\test_governance_policy_drift.py:16-31` | Prevents policy allowlist drift vs required governed endpoints. | Add helper to diff policy JSON changes and propose matching drift tests automatically. |
| `pytest -q tests/test_sprint2_service_scaffolds.py` | `.\tests\test_sprint2_service_scaffolds.py:12-114` | Data-fusion/LLM-gateway scaffold behavior, governance, and validation checks. | Add helper to generate malformed/oversized payload scenario sets as parametrized tests. |
| `pytest -q tests/test_sprint2_model_stubs.py` | `.\tests\test_sprint2_model_stubs.py:6-40` | Determinism/shape checks for model stubs and integrations. | Add helper to suggest deterministic fixture expansions and invariants. |
| `pytest -q tests/test_sprint3_offer_engine.py` | `.\tests\test_sprint3_offer_engine.py:43-137` | Offer engine deterministic EMI/signature and key-presence checks. | Add helper to generate additional signature tamper and boundary precision tests. |

## 2) Constraints (security, API key handling, governance fit)

- **Use test-only credentials and never real secrets in helper I/O.** Test defaults set `OFFER_SIGNATURE_KEY` and `INTERNAL_API_KEY`; API endpoints are exercised with `X-API-Key` and explicit auth checks.  
  Evidence: `.\tests\conftest.py:1-4`; `.\tests\test_session_service.py:8,96-99`; `.\tests\test_sprint3_offer_engine.py:11-18,28-30`.
- **Governance policy blocks secret-like and prompt-injection patterns; helper-generated prompts must respect those constraints.**  
  Evidence: `.\infra\policies\agent-governance\service-endpoints-standard.json:13-19`; `.\tests\test_agent_governance.py:11-37,73-75`.
- **Policy allowlist consistency is enforced; helper suggestions must remain aligned to governed endpoint set.**  
  Evidence: `.\infra\policies\agent-governance\service-endpoints-standard.json:3-12`; `.\tests\test_governance_policy_drift.py:4-13,16-31`.
- **CI integration must fit existing workflow hooks (`pull_request`, `push`) and quality gate ordering.**  
  Evidence: `.\.github\workflows\quality-gates.yml:3-8,30-43`.
- **Repository governance requires official-skill-first routing + evidence tracking in `docs\skills\` / `mcp_tool_output\`.**  
  Evidence: `.\.github\copilot-instructions.md:3-33`; `.\.github\instructions\official-skills-routing.instructions.md:6-23`; `.\docs\skills\skills-usage-audit-plan.md:31-35`.

## 3) Evidence citation index (file:line ranges)

- `.\.github\workflows\quality-gates.yml:1-8,30-43`
- `.\docs\master-prompt-autonomous-team.md:141-147`
- `.\docs\evidence\stage-bc-validation-matrix.md:14-23`
- `.\todo-list.txt:81-86`
- `.\tests\conftest.py:1-4`
- `.\tests\test_contracts.py:13-111`
- `.\tests\test_session_service.py:8-11,96-99`
- `.\tests\test_service_endpoint_contracts.py:15-88`
- `.\tests\test_agent_governance.py:11-75`
- `.\tests\test_governance_policy_drift.py:4-13,16-31`
- `.\tests\test_sprint2_service_scaffolds.py:12-114`
- `.\tests\test_sprint2_model_stubs.py:6-40`
- `.\tests\test_sprint3_offer_engine.py:11-18,28-30,43-137`
- `.\infra\policies\agent-governance\service-endpoints-standard.json:3-19`
- `.\.github\copilot-instructions.md:3-33`
- `.\.github\instructions\official-skills-routing.instructions.md:6-23`
- `.\docs\skills\skills-usage-audit-plan.md:31-35`
