---
description: "Use when planning, architecture, security, QA, CI/CD, testing, or technical spikes for this repo. Enforces routing to installed official github/awesome-copilot skills and requires usage evidence."
applyTo: "**"
---

# Official Skills Routing Guardrail

Always route work through the official installed skills set:

- Spike/research: `create-technical-spike`
- Architecture/ADR: `create-architectural-decision-record`
- Planning: `create-implementation-plan`, `update-implementation-plan`
- Security: `security-review`, `secret-scanning`, `agent-governance`, `mcp-security-audit`, `codeql`, `dependabot`, `threat-model-analyst`
- QA/evals: `eval-driven-dev`, `quality-playbook`
- Web test: `playwright-generate-test`, `webapp-testing`
- CI/CD rollout: `create-github-action-workflow-specification`, `devops-rollout-plan`

## Minimum behavior

1. Select applicable skill(s) first.
2. Load skill guidance before implementation.
3. Produce task evidence in docs/logs.
4. Do not substitute non-official sources when an official skill is available.
