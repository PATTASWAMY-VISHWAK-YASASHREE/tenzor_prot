# Tenzor Copilot Project Guidelines

This project uses an **official-skill-first workflow** for planning, architecture, security, QA, and rollout tasks.

## Mandatory official skill routing

Use installed official skills from `github/awesome-copilot` before implementation work:

| Task category | Primary skills | Secondary skills |
| --- | --- | --- |
| Technical spike & research | `create-technical-spike` | `context-map`, `cloud-design-patterns` |
| Architecture decisions | `create-architectural-decision-record` | `create-specification` |
| Implementation planning | `create-implementation-plan` | `update-implementation-plan`, `context-map` |
| Security & compliance | `security-review`, `secret-scanning`, `agent-governance` | `mcp-security-audit`, `codeql`, `dependabot`, `threat-model-analyst` |
| QA & evaluation | `eval-driven-dev`, `quality-playbook` | `context-map` |
| Web/UI testing | `playwright-generate-test`, `webapp-testing` | `quality-playbook` |
| CI/CD and rollout | `create-github-action-workflow-specification`, `devops-rollout-plan` | `codeql`, `dependabot` |

## Invocation protocol

1. Classify the task into one of the categories above.
2. Load relevant `SKILL.md` files before acting.
3. Apply the selected skill workflow while editing files, running tests, and producing docs.
4. If no category matches, use normal workflow and note why.

## Verification protocol

- For each major task, record:
  - selected category
  - skills selected
  - evidence path (commands, docs, changed files)
- Keep evidence under `docs/skills/` and `mcp_tool_output/`.
