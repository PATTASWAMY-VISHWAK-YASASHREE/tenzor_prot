# Official Copilot Skills Selection (Project Fit)

Date: 2026-04-18  
Project: `tenzor` (Agentic AI onboarding platform)

## Selection policy

- Source must be **official/open-source**.
- Selected skills must come from **`github/awesome-copilot`**.
- Must be relevant to project priorities: architecture planning, security/compliance, QA/evals, rollout.
- Keep set practical (high-value, reusable in multiple sprints).

## Installed official skills (current set)

### 1) Planning, architecture, and delivery governance

| Skill | Why selected for this project | Status |
| --- | --- | --- |
| `context-map` | File-level impact mapping before changes in multi-service codebase | ✅ Installed |
| `create-implementation-plan` | Deterministic implementation plans for sprint execution | ✅ Installed |
| `update-implementation-plan` | Maintain plan quality as requirements evolve | ✅ Installed |
| `create-specification` | Generate AI-friendly specs for features and services | ✅ Installed |
| `create-technical-spike` | Formalize and execute technical spikes with traceability | ✅ Installed |
| `create-architectural-decision-record` | Preserve architectural decisions (ADRs) across sprints | ✅ Installed |
| `create-github-action-workflow-specification` | Standardize CI/CD workflow specs before implementation | ✅ Installed |
| `cloud-design-patterns` | Pattern reference for event-driven, resilient distributed design | ✅ Installed |
| `devops-rollout-plan` | Structured rollout + rollback plans for staged delivery | ✅ Installed |

### 2) Security, compliance, and trust

| Skill | Why selected for this project | Status |
| --- | --- | --- |
| `agent-governance` | Safety/trust controls for agent workflows and tools | ✅ Installed |
| `secret-scanning` | Secret hygiene and remediation guidance | ✅ Installed |
| `security-review` | Security-first code auditing across services | ✅ Installed |
| `threat-model-analyst` | STRIDE-A threat modeling for architecture and updates | ✅ Installed |
| `codeql` | Code scanning and security workflow integration | ✅ Installed |
| `dependabot` | Dependency hygiene and vulnerability surface reduction | ✅ Installed |
| `mcp-security-audit` | Security audit for MCP configurations and tool bindings | ✅ Installed |

### 3) QA, testing, and quality system

| Skill | Why selected for this project | Status |
| --- | --- | --- |
| `eval-driven-dev` | Eval-based QA loop for Python LLM services | ✅ Installed |
| `quality-playbook` | End-to-end quality constitution and protocol generation | ✅ Installed |
| `playwright-generate-test` | Generate browser test cases for onboarding/web flows | ✅ Installed |
| `webapp-testing` | Frontend/system behavior validation using Playwright tooling | ✅ Installed |

## Skills already available before this phase

- `find-skills`
- `shadcn`

## Optional next additions (not installed in this pass)

| Candidate skill | Why it may help later |
| --- | --- |
| `create-github-issues-feature-from-implementation-plan` | Convert implementation plans into actionable issue sets |
| `documentation-writer` | Formal documentation production for runbooks and compliance packs |
| `github-issues` | MCP-assisted issue lifecycle management |

## Install provenance

- Installed via Skills CLI (`npx skills`) from `github/awesome-copilot`.
- Install mode: user/global (`-g`) with non-interactive confirmation (`-y`).
- CLI install method aligns with official GitHub changelog guidance for agent skills.

## Outcome

This project now has a focused official skill set that supports:

1. Sprint planning + architecture governance
2. Security and compliance hardening
3. Eval-driven QA and rollout readiness

## Usage enforcement (configured)

To improve actual usage consistency (not just installation), repository-level customization is now configured:

- `.github/copilot-instructions.md`
- `.github/instructions/official-skills-routing.instructions.md`
- `docs/skills/skills-usage-audit-plan.md`

These files define task-to-skill routing and an audit checklist for evidencing skill application in future work.

Automated verifier: `scripts/verify_skill_routing.ps1` (checks installed skills + routing references).
