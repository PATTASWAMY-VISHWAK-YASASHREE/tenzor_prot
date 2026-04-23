# Infrastructure Guidelines

This file applies to everything under `infra/`.

- Treat policy and infrastructure configuration as runtime code, not passive documentation.
- Keep JSON and YAML changes explicit, minimal, and deterministic.
- Never add real secrets, credentials, or environment-specific private values.
- When changing governance policies, align with `services/common/governance.py` behavior and update related tests or evidence.
- Preserve naming consistency across policy files, sprint docs, and roadmap artifacts.

