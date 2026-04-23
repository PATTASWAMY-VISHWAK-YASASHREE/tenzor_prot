# LLM Gateway Testing Console — Jobs-to-be-Done (JTBD)

## Scope

This artifact defines the user jobs for a UI/UX testing console focused on validating `services/llm_gateway` behavior (`/v1/llm/provider-meta` and `/v1/llm/classify`) in this workspace.

## Target personas

- **QA Engineer (Primary):** Validates provider mode behavior, prompt policy behavior, and regression scenarios.
- **Backend Developer (Primary):** Reproduces classify-path issues quickly and verifies deterministic fallback.
- **Security/Governance Reviewer (Secondary):** Verifies outbound allow-list posture and policy-constrained behavior.

## JTBD discovery prompts (to validate with stakeholders)

1. Which persona is the primary operator day-to-day (QA vs backend dev)?
2. Is this used mostly during local debugging, PR validation, or release sign-off?
3. Which failures are most expensive today: auth/token, proxy/allow-list, prompt validation, or model selection drift?
4. Should this UI support only deterministic/copilot modes, or future providers too?
5. Are there accessibility constraints (screen-reader or keyboard-only operation) required for internal users?

## Primary job statement

**When** I need to validate `llm_gateway` integration behavior before merge or release,  
**I want** a single testing console where I can configure mode/proxy/prompt overrides, run classify requests, and inspect rationale/metadata,  
**so I can** confirm behavior quickly without stitching together env edits, manual API calls, and test output logs.

## Secondary job statements

1. **When** classify behavior changes unexpectedly, **I want** reproducible scenario presets, **so I can** isolate root cause quickly.
2. **When** governance controls are tightened, **I want** explicit visibility into allow-list and fallback outcomes, **so I can** prove policy compliance.
3. **When** adding prompt templates/deltas, **I want** strict/non-strict validation paths visible in one place, **so I can** verify safe prompt behavior.

## Current solution and pain points

### Current workflow

- Manually edit env variables (mode/proxy/prompt flags).
- Call endpoints via scripts or ad hoc API tools.
- Correlate with test files (`tests/test_llm_gateway_*`) and rationale strings.

### Pain points

- Configuration context is fragmented and error-prone.
- Difficult to compare expected vs actual rationale metadata quickly.
- Policy/fallback behaviors are not obvious without deep code familiarity.
- Reproducing a failing scenario across teammates is slow.

## Desired outcomes and success metrics

- Time to run a full scenario (configure + execute + inspect): **< 2 minutes**.
- Time to reproduce a reported classify issue: **< 5 minutes**.
- Misconfiguration-induced false failures reduced by **50%+**.
- Regression confidence increases via reusable scenario presets.

## Assumptions used for this draft

- Desktop-first internal tool (developer/QA workflow).
- Keyboard-heavy usage by technical users.
- FastAPI endpoints are the primary test target.
- Initial release focuses on existing mode/prompt/proxy contracts in `llm_gateway`.
