# Skill Usage Audit Plan (Official Skills)

Date: 2026-04-18

## Goal

Verify that tasks in this repository are actually routed through installed official `github/awesome-copilot` skills.

## Preflight checks

- Confirm selected skills exist in `~/.agents/skills/<skill-name>`.
- Confirm repo-level instructions exist:
  - `.github/copilot-instructions.md`
  - `.github/instructions/official-skills-routing.instructions.md`
- Run automated verifier: `scripts\verify_skill_routing.ps1`.

## Per-task audit checklist

For each major task, capture:

1. **Task classification** (spike, architecture, planning, security, QA, rollout).
2. **Skill route selected** (primary + secondary skills).
3. **Execution evidence**:
   - files read/edited
   - commands run
   - tests/diagnostics output
4. **Outcome**:
   - pass/fail
   - follow-up needed

## Evidence locations

- Documentation: `docs/skills/`
- Online/tool output logs: `mcp_tool_output/`
- Session summary: `outputs.txt`

## Automation

Use the script below to validate skill installation and routing references in one pass:

- Command: `Set-Location <repo-root>; .\scripts\verify_skill_routing.ps1`
- Pass criteria: all required official skills exist under `~/.agents/skills/`.
- Pass criteria: routing/audit files exist in `.github/` and `docs/skills/`.
- Pass criteria: all required skills are referenced in routing configuration files.

## Sample audit record

| Date | Task | Category | Skills used | Evidence files | Result |
| --- | --- | --- | --- | --- | --- |
| 2026-04-18 | Official skill enforcement setup | Planning/Governance | `agent-customization` + official routing set | `.github/copilot-instructions.md`, `.github/instructions/official-skills-routing.instructions.md` | Completed |
| 2026-04-18 | Skill routing automated verification | Governance/QA | `agent-customization`, `context-map` | `scripts/verify_skill_routing.ps1`, `mcp_tool_output/terminal_005_verify_skill_routing.txt` | Passed |
| 2026-04-18 | Sprint 1 continuation (quality unblock + session API v1) | Implementation/QA | `context-map`, `update-implementation-plan` | `docs/sprints/sprint-1.md`, `services/session/app/main.py`, `tests/test_session_service.py`, `mcp_tool_output/terminal_007_sprint1_resume_quality_and_session_api.txt` | Passed |
| 2026-04-18 | Sprint 1 endpoint baselines with policy guardrails | Security/Governance + Implementation | `agent-governance`, `create-implementation-plan`, `context-map` | `services/common/governance.py`, `infra/policies/agent-governance/service-endpoints-standard.json`, `services/stt/app/main.py`, `services/cv/app/main.py`, `services/risk/app/main.py`, `services/offer/app/main.py`, `tests/test_agent_governance.py`, `mcp_tool_output/terminal_008_sprint1_endpoint_governance.txt` | Passed |
| 2026-04-18 | Sprint 2 gap audit + planning artifact generation | Planning/Timeline Alignment | `update-implementation-plan`, `context-map` | `docs/sprints/sprint-2.md`, `plan/feature-intelligence-layer-1.md`, `docs/evidence/sprint-2-gap-audit.md`, `docs/skills/skills-usage-audit-plan.md` | Completed |
| 2026-04-18 | Sprint 2 scaffold execution + validation | Implementation/QA | `update-implementation-plan`, `context-map` | `services/data_fusion/app/main.py`, `services/llm_gateway/app/main.py`, `services/cv/models/age_estimator.py`, `services/risk/models/xgboost_scorer.py`, `services/risk/integrations/bureau_sandbox_client.py`, `tests/test_sprint2_service_scaffolds.py`, `tests/test_sprint2_model_stubs.py`, `mcp_tool_output/terminal_013_sprint2_scaffold_validation.txt` | Passed |
| 2026-04-18 | Sprint 3 Offer Engine planning artifacts | Planning/Phase 3 Readiness | `create-implementation-plan`, `context-map` | `plan/feature-offer-engine-1.md`, `docs/sprints/sprint-3.md`, `docs/skills/skills-usage-audit-plan.md` | Completed |
| 2026-04-18 | Sprint 3 Offer Engine baseline implementation | Implementation/QA | `eval-driven-dev` | `services/offer/app/main.py`, `services/consent/app/main.py`, `infra/policies/agent-governance/service-endpoints-standard.json`, `tests/test_service_endpoint_contracts.py`, `tests/test_sprint3_offer_engine.py`, `mcp_tool_output/terminal_014_sprint3_offer_engine_baseline.txt` | Passed |
| 2026-04-18 | Sprint 3 P0 blocked-audit remediations | Security/Governance + QA | `security-review` | `services/offer/app/main.py`, `services/consent/app/main.py`, `tests/test_service_endpoint_contracts.py`, `tests/test_sprint3_offer_engine.py`, `mcp_tool_output/terminal_015_sprint3_remediate_p0.txt` | Passed |
| 2026-04-18 | Sprint 3 implementation execution closure | Implementation | `eval-driven-dev`, `context-map` | `services/offer/app/main.py`, `services/consent/app/main.py`, `tests/test_sprint3_offer_engine.py`, `mcp_tool_output/terminal_014_sprint3_offer_engine_baseline.txt` | Completed |
| 2026-04-18 | Sprint 3 evidence gap audit | Audit/Governance | `context-map`, `security-review` | `docs/evidence/sprint-3-gap-audit.md`, `docs/sprints/sprint-3.md`, `mcp_tool_output/terminal_015_sprint3_remediate_p0.txt` | Completed |
| 2026-04-18 | Sprint 3 validation pass confirmation | Validation/QA | `eval-driven-dev` | `mcp_tool_output/terminal_014_sprint3_validation.txt`, `tests/test_service_endpoint_contracts.py`, `tests/test_sprint3_offer_engine.py` | Passed |
| 2026-04-18 | Sprint 3 remediation closure confirmation | Remediation/Security | `security-review`, `agent-governance` | `mcp_tool_output/terminal_015_sprint3_remediate_p0.txt`, `services/offer/app/main.py`, `services/consent/app/main.py` | Passed |
| 2026-04-18 | Sprint 4 planning governance/audit tracking | Planning/Governance | `create-implementation-plan`, `context-map` | `plan/feature-hardening-compliance-1.md`, `docs/sprints/sprint-4.md`, `docs/evidence/sprint-4-gap-audit.md` | Completed |
| 2026-04-19 | Copilot subscription model testing plan finalization | Planning/Test Strategy | `create-implementation-plan`, `context-map`, `create-technical-spike` | `C:\Users\pvish\.copilot\session-state\93e1ad48-8c7d-4cee-8e66-9a7a891bd81b\plan.md`, `docs/skills/skills-usage-audit-plan.md` | Completed |
| 2026-04-19 | LLM gateway provider-mode scaffolding (phase 1) | Implementation/Integration | `context-map`, `copilot-sdk` | `services/llm_gateway/app/provider_modes.py`, `services/llm_gateway/app/main.py`, `.env.example`, `tests/test_llm_gateway_provider_modes.py` | Passed |
| 2026-04-19 | LLM gateway provider abstraction + classify integration (phase 2A kickoff) | Implementation/Integration | `context-map`, `copilot-sdk` | `services/llm_gateway/app/providers/base.py`, `services/llm_gateway/app/providers/deterministic.py`, `services/llm_gateway/app/providers/registry.py`, `services/llm_gateway/app/main.py`, `tests/test_llm_gateway_provider_modes.py`, `mcp_tool_output/fetch_014_phase2_start_urls.txt`, `mcp_tool_output/fetch_015_phase2_start_raw_sources.txt` | Passed |
| 2026-04-19 | LLM gateway auth lifecycle foundation (phase 2B) | Implementation/Auth + Integration | `context-map`, `copilot-sdk` | `services/llm_gateway/app/auth/copilot_token.py`, `services/llm_gateway/app/auth/token_manager.py`, `services/llm_gateway/app/auth/token_refresher.py`, `services/llm_gateway/app/providers/copilot.py`, `services/llm_gateway/app/providers/registry.py`, `services/llm_gateway/app/main.py`, `tests/test_llm_gateway_auth_lifecycle.py`, `tests/test_llm_gateway_provider_modes.py`, `mcp_tool_output/fetch_016_phase2b_auth_refs.txt` | Passed |
| 2026-04-19 | LLM gateway layered model selection + prompt policy integration (phase 2C/2D slice) | Implementation/Integration | `context-map`, `copilot-sdk` | `services/llm_gateway/app/provider_modes.py`, `services/llm_gateway/app/main.py`, `services/llm_gateway/app/providers/base.py`, `services/llm_gateway/app/providers/deterministic.py`, `services/llm_gateway/app/providers/copilot.py`, `services/llm_gateway/app/prompts/system_prompts.py`, `services/llm_gateway/app/prompts/prompt_templates.py`, `services/llm_gateway/app/prompts/policy.py`, `infra/policies/agent-governance/prompt-policies-v1.json`, `tests/test_llm_gateway_provider_modes.py`, `tests/test_llm_gateway_prompt_policy.py` | Passed |
| 2026-04-19 | LLM gateway prerequisite hardening (phase 2E: device-flow + proxy/allow-list contracts) | Implementation/Security + Integration | `context-map`, `copilot-sdk` | `services/llm_gateway/app/auth/device_flow.py`, `services/llm_gateway/app/auth/__init__.py`, `services/llm_gateway/app/provider_modes.py`, `services/llm_gateway/app/main.py`, `tests/test_llm_gateway_device_flow.py`, `tests/test_llm_gateway_provider_modes.py`, `.env.example`, `.env`, `mcp_tool_output/fetch_017_prereq_primary_urls.txt`, `mcp_tool_output/fetch_018_prereq_recursive_links.txt`, `mcp_tool_output/fetch_019_prereq_rfc8628_section35.txt`, `mcp_tool_output/terminal_021_phase2e_focused_tests.txt`, `mcp_tool_output/terminal_022_phase2e_full_suite.txt` | Passed |
| 2026-04-19 | UI/UX documentation for llm_gateway testing console | Planning/QA UX | `context-map`, `create-implementation-plan`, `webapp-testing` | `docs/ux/llm-gateway-testing-console-jtbd.md`, `docs/ux/llm-gateway-testing-console-journey.md`, `docs/ux/llm-gateway-testing-console-flow.md`, `services/llm_gateway/app/main.py`, `tests/test_llm_gateway_provider_modes.py`, `todo-list.txt` | Completed |
| 2026-04-19 | Real-world llm_gateway testing UI implementation | Implementation/UX + QA | `spark-app-template`, `context-map`, `webapp-testing` | `services/llm_gateway/app/main.py`, `services/llm_gateway/app/ui/testing_console.html`, `tests/test_llm_gateway_ui_console.py`, `.env.example`, `docs/ux/llm-gateway-testing-console-runbook.md`, `todo-list.txt` | Completed |
| 2026-04-19 | Temporary GitHub proxy routing for OpenAI-dependent test flows | Implementation/Test Configuration | N/A (no planning/architecture/security/QA/CI-CD skill category match) | `.env`, `docs/ux/llm-gateway-testing-console-runbook.md`, `todo-list.txt`, `mcp_tool_output/fetch_023_temp_github_proxy_refs.txt`, `outputs.txt` | Completed |
| 2026-04-19 | GitHub App Client ID/App ID bootstrap for Copilot token setup | Implementation/Test Configuration | N/A (no planning/architecture/security/QA/CI-CD skill category match) | `.env`, `.env.example`, `scripts/bootstrap_github_app_device_token.ps1`, `docs/ux/llm-gateway-testing-console-runbook.md`, `mcp_tool_output/fetch_024_github_app_token_bootstrap_refs.txt`, `outputs.txt`, `todo-list.txt` | Completed |
| 2026-04-19 | LLM gateway token-based auth fallback after device flow | Implementation/Auth | `context-map`, `agent-governance` | `services/llm_gateway/app/main.py`, `tests/test_llm_gateway_provider_modes.py`, `todo-list.txt`, `mcp_tool_output/terminal_027_llm_gateway_auth_fallback_tests.txt`, `outputs.txt` | Passed |
| 2026-04-23 | GitHub CI/CD and DevSecOps pipeline modernization (OSS-informed) | CI/CD Rollout + Security | `create-github-action-workflow-specification`, `devops-rollout-plan`, `codeql`, `dependabot`, `secret-scanning`, `create-implementation-plan` | `.github/workflows/quality-gates.yml`, `.github/workflows/codeql-analysis.yml`, `.github/workflows/dependency-review.yml`, `.github/workflows/secret-scan.yml`, `.github/workflows/release-artifacts.yml`, `.github/dependabot.yml`, `docs/skills/ci-cd-pipeline-oss-research-2026-04-23.md`, `mcp_tool_output/fetch_028_ci_cd_oss_pipeline_research.txt`, `mcp_tool_output/fetch_029_ci_cd_workflow_snippets_followup.txt`, `outputs.txt`, `todo-list.txt` | Completed |
| 2026-04-24 | Main-branch protection matrix + ruleset automation | CI/CD Rollout/Governance | `create-github-action-workflow-specification`, `devops-rollout-plan`, `create-implementation-plan` | `FOUNDATION.md`, `.github/rulesets/main-branch-protection.json`, `scripts/apply_main_branch_ruleset.ps1`, `docs/skills/branch-protection-matrix-2026-04-24.md`, `todo-list.txt` | Completed |
