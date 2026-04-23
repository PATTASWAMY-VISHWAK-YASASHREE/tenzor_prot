---
title: "Copilot Subscription Models for Code Testing Workflows Spike"
category: "API Integration"
status: "🟢 Complete"
priority: "High"
timebox: "1 day"
created: 2026-04-19
updated: 2026-04-19
owner: "Engineering Team"
tags: ["technical-spike", "api-integration", "copilot", "testing"]
---

# Copilot Subscription Models for Code Testing Workflows Spike

## Summary

**Spike Objective:** Determine feasible architecture options to use Copilot subscription models only for code testing workflows in this repository, without runtime service changes.

**Why This Matters:** The repo has deterministic quality gates today, but no explicit Copilot testing architecture. We need safe, policy-aware options that improve test workflows without destabilizing CI.

**Timebox:** 1 day

**Decision Deadline:** Before implementing any Copilot-assisted testing automation.

## Research Question(s)

**Primary Question:** Which architecture options can use Copilot subscription capabilities for testing workflows while preserving deterministic CI and repo governance constraints?

**Secondary Questions:**

- What internal repo constraints limit Copilot SDK/proxy integration paths?
- What subscription/policy constraints affect Copilot model usage in IDE, CLI, and cloud agent surfaces?
- Which patterns are safe for CI vs non-CI usage?

## Investigation Plan

### Research Tasks

- [x] Verify internal repo constraints for testing and governance.
- [x] Research external docs for Copilot plans/requests/policies/MCP/VS Code model API.
- [x] Build 2-3 feasible architecture options with pros/cons.
- [x] Label findings as Observed / Inferred / Unknown.
- [x] Document recommendation and planning notes.

### Success Criteria

**This spike is complete when:**

- [x] Internal constraints are explicitly documented with file references.
- [x] External constraints are documented with source links.
- [x] 2-3 viable options are provided with planning-level pros/cons.
- [x] CI-safe and non-CI-safe usage guidance is explicit.

## Technical Context

**Related Components:** `.github/workflows/quality-gates.yml`, `.github/copilot-instructions.md`, `.github/instructions/official-skills-routing.instructions.md`, `services/common/governance.py`, `services/llm_gateway/app/main.py`, `requirements.txt`, `.env.example`

**Dependencies:** Copilot plan entitlements, organization/enterprise policies (if applicable), budget settings for premium requests.

**Constraints:** No runtime code changes for this task; preserve existing deterministic quality gates.

## Research Findings

### Observed

#### Internal repo constraints (Observed)

1. CI quality gate is deterministic and currently uses `ruff`, `mypy`, `pytest`, `bandit`, and `pip-audit` only (`.github/workflows/quality-gates.yml`).
2. Repo instructions enforce official-skill-first process and evidence-oriented governance (`.github/copilot-instructions.md`, `.github/instructions/official-skills-routing.instructions.md`).
3. No repository MCP configuration file currently exists (`**/*mcp*.{json,yml,yaml,md}` returned no matches).
4. Service-level governance already enforces internal API-key checks and request policy in code (`services/common/governance.py`), so introducing a runtime proxy path would be more invasive than a workflow-level approach.
5. Existing LLM gateway is a service stub with governance wrapper and internal auth dependency (`services/llm_gateway/app/main.py`), not a Copilot-native SDK integration.

#### External constraints (Observed)

1. Copilot plans include request allowances and premium request behavior; premium requests apply to Chat/CLI/Code Review/Extensions/Spaces, with dedicated SKU behavior for cloud agent and Spark (`GitHub Copilot premium requests`, `Requests in GitHub Copilot`, `About billing for GitHub Copilot`).
2. Copilot cloud agent usage consumes both premium requests and GitHub Actions minutes (`GitHub Copilot premium requests`).
3. Org/enterprise policies can control MCP/model/feature availability; MCP policy is relevant for Business/Enterprise-managed users (`Managing policies... organization`, `Managing policies... enterprise`, `Copilot policies`).
4. MCP access policy does not govern all third-party host apps; GitHub MCP server has separate governance model (`about-mcp`, policy docs).
5. GitHub MCP server is available broadly, but specific tools inherit feature subscription requirements (for example cloud-agent-related tools require paid Copilot) (`using-the-github-mcp-server`).
6. VS Code Language Model API supports `vendor: "copilot"` model selection; model access is user-consent gated and can fail for consent/quota/model-availability reasons (`VS Code Language Model API`).
7. VS Code docs explicitly caution against using Language Model API for integration tests due to rate limits (`VS Code Language Model API`).
8. GitHub Models billing is separate from GitHub Copilot billing (`about-billing-for-github-models`).

### Inferred

1. “Copilot subscription models only” is best satisfied by using Copilot-native surfaces (IDE/CLI/cloud agent), not direct GitHub Models paid API paths.
2. LLM-driven testing should be non-blocking and advisory for CI; deterministic quality gates should remain authoritative.
3. The lowest-risk starting point is local developer workflows (IDE/CLI) before introducing cloud-agent automation.
4. Any cloud-agent option needs policy + budget readiness first to prevent unexpected premium request/Actions overages.

### Unknown

1. Actual active plan for this repo’s contributors (Free/Pro/Business/Enterprise).
2. Whether org/enterprise policy currently enables MCP servers in Copilot and premium request paid usage.
3. Whether security/compliance policy allows sending full test/code context to Copilot for this repository.
4. Target editor fleet/version consistency (required for uniform VS Code MCP + model API behavior).

## Viable Architecture Options (Planning)

### Option 1 — IDE-Local Copilot Agent Testing Lane (Non-CI, Human-in-the-Loop)

**Architecture:** Use Copilot Chat Agent mode in IDE as a local testing copilot lane for generating/fixing tests, triaging failures, and proposing patches; developer runs existing repo test commands locally and commits reviewed changes.

**Pros**
- Lowest implementation risk; no CI/runtime architecture changes.
- Natural fit for user-consent and approval-based tool usage.
- Keeps deterministic CI unchanged.

**Cons**
- Depends on individual developer behavior and local setup quality.
- Less centralized observability of Copilot usage/cost.
- Results may vary by user prompt quality.

**Best for:** Immediate rollout with minimal governance friction.

---

### Option 2 — Copilot CLI Test-Assistant Workflow (Non-CI, Repeatable Local/Devcontainer)

**Architecture:** Standardize a CLI-based testing assistant flow (prompt templates + command sequence) using Copilot CLI for test diagnostics/remediation support, while preserving current test execution commands.

**Pros**
- More repeatable than ad hoc IDE-only usage.
- Keeps all changes developer-reviewed before commit.
- No GitHub Actions minute consumption from cloud agent sessions.

**Cons**
- Still user-driven (not centrally enforced).
- Premium request consumption may vary with usage intensity.
- Requires enablement/training and consistent prompt templates.

**Best for:** Teams wanting predictable local workflows without cloud-agent governance overhead.

---

### Option 3 — On-Demand Copilot Cloud Agent for PR Test Triage (Non-Blocking CI Adjunct)

**Architecture:** Add a repository-level, manually triggered cloud-agent testing flow to triage failing tests and propose fix PRs/comments; keep existing `quality-gates` as required deterministic gate.

**Pros**
- Centralized, asynchronous support on PRs/issues.
- Better audit trail in GitHub-native workflows.
- Can accelerate remediation for flaky or complex failures.

**Cons**
- Consumes both premium requests and Actions minutes.
- Requires policy and budget governance (especially org/enterprise).
- Autonomous tool use requires strict tool allowlists and guardrails.

**Best for:** Mature governance setups that can manage policy, budget, and autonomy risk.

## Safe Usage Patterns

### Non-CI safe patterns

- Keep Copilot use advisory: generate/debug tests, but require human review before merge.
- Restrict enabled tools/toolsets to minimum needed capabilities.
- Prefer user-initiated model calls (consent-aligned behavior).
- Avoid passing secrets; continue placeholder-only secret handling and standard secret hygiene.

### CI-safe patterns

- Do **not** make LLM output a required deterministic quality gate.
- Keep `quality-gates.yml` as authoritative pass/fail source.
- If cloud agent is adopted, run it as non-blocking/manual adjunct (not merge blocker).
- Enforce premium request paid-usage policy and budgets before rollout.

## Decision

### Recommendation

Adopt a phased path:

1. **Phase 1 (Now):** Option 1 + Option 2 for local/non-CI Copilot-assisted testing.
2. **Phase 2 (After governance readiness):** Pilot Option 3 as a non-blocking PR triage assistant.

### Rationale

This sequence delivers near-term value with minimal risk and aligns with observed constraints: deterministic CI remains intact, runtime services remain untouched, and governance/policy uncertainty is handled before cloud-agent automation.

### Implementation Notes (Planning-Only)

- Keep this as workflow/process rollout, not runtime service integration.
- Capture usage and outcomes in existing evidence paths before scaling.
- Reassess once plan/policy/budget unknowns are resolved.

### Follow-up Actions

- [ ] Confirm Copilot plan coverage for active contributors.
- [ ] Confirm org/enterprise policy state for MCP and premium-request overages.
- [ ] Draft team-standard prompt templates for test triage/remediation.
- [ ] Define pilot success metrics (MTTR on failing tests, accepted suggestions, cost per resolved failure).

## External Resources

- https://docs.github.com/en/copilot/get-started/plans-for-github-copilot
- https://docs.github.com/en/billing/concepts/product-billing/github-copilot-premium-requests
- https://docs.github.com/en/copilot/concepts/billing/copilot-requests
- https://docs.github.com/en/billing/managing-billing-for-your-products/about-billing-for-github-copilot
- https://docs.github.com/en/copilot/concepts/policies
- https://docs.github.com/en/copilot/how-tos/administer-copilot/manage-for-organization/manage-policies
- https://docs.github.com/en/copilot/how-tos/administer/enterprises/managing-policies-and-features-for-copilot-in-your-enterprise
- https://docs.github.com/en/copilot/concepts/about-mcp
- https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers
- https://docs.github.com/en/copilot/how-tos/provide-context/use-mcp/extend-copilot-chat-with-mcp
- https://docs.github.com/en/copilot/how-tos/context/model-context-protocol/using-the-github-mcp-server
- https://docs.github.com/en/copilot/how-tos/context/use-mcp/configure-toolsets
- https://code.visualstudio.com/api/extension-guides/language-model
- https://docs.github.com/en/billing/managing-billing-for-your-products/about-billing-for-github-models

## Status History

| Date       | Status         | Notes |
| ---------- | -------------- | ----- |
| 2026-04-19 | 🔴 Not Started | Spike created and scoped |
| 2026-04-19 | 🟡 In Progress | Internal and external constraints researched |
| 2026-04-19 | 🟢 Complete    | Options, constraints, and phased recommendation finalized |

---

_Last updated: 2026-04-19 by Engineering Team_
