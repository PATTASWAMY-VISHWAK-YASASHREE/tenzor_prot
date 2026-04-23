# Pi-mono integration findings (workspace-only handoff for AI agents)

## 1) Purpose and scope

This document is now **workspace-only** and intended for AI agents working in this repo.

- Upstream pi-mono scan artifacts live under: `mcp_tool_output/pi-mono-sources/`
- Active integration target in this repo lives under: `services/llm_gateway/`
- Test evidence lives under: `tests/test_llm_gateway_*.py`
- Captured standards/reference extracts (already fetched) live under: `mcp_tool_output/fetch_017_prereq_primary_urls.txt`, `mcp_tool_output/fetch_018_prereq_recursive_links.txt`, and `mcp_tool_output/fetch_019_prereq_rfc8628_section35.txt`

> Important: references like `packages/...` refer to the **snapshot path inside** `mcp_tool_output/pi-mono-sources/`, not active runtime code in this repository.

## 2) Executive summary

- Device-flow polling semantics are implemented locally with explicit pending/slow_down behavior and timeout backoff.
- Copilot token parsing + lifecycle handling are implemented locally, including `proxy-ep`-driven base URL derivation and refresh margin policy.
- Proxy/allow-list contracts are implemented locally with enforcement support and deterministic fallback when blocked.
- Prompt policy and layered model selection are implemented locally and covered by focused tests.
- Browser `localStorage` token risk observed in pi-mono snapshot is **not present in active runtime services in this repo**.

## 3) Comparison matrix (snapshot evidence -> workspace implementation)

| Domain | Upstream snapshot evidence (local path) | Workspace implementation (active) | Status | Residual risk |
| --- | --- | --- | --- | --- |
| OAuth device polling | `mcp_tool_output/pi-mono-sources/packages/ai/src/utils/oauth/github-copilot.ts` | `services/llm_gateway/app/auth/device_flow.py`; `tests/test_llm_gateway_device_flow.py` | Implemented | Keep provider-specific terminal error handling aligned with token endpoint responses. |
| Copilot token exchange + endpoint derivation | `mcp_tool_output/pi-mono-sources/packages/ai/src/utils/oauth/github-copilot.ts` | `services/llm_gateway/app/auth/copilot_token.py`; `services/llm_gateway/app/auth/token_manager.py`; `tests/test_llm_gateway_auth_lifecycle.py` | Implemented | Dependence on token field format stability (`proxy-ep`, `exp`). |
| Token refresh concurrency | `mcp_tool_output/pi-mono-sources/packages/coding-agent/src/core/auth-storage.ts` | `services/llm_gateway/app/auth/token_refresher.py`; `services/llm_gateway/app/auth/token_manager.py`; `tests/test_llm_gateway_auth_lifecycle.py` | Implemented | Refresh strategy is lock-safe but still relies on injected refresh function quality. |
| Proxy/network contract | `mcp_tool_output/pi-mono-sources/packages/web-ui/src/utils/proxy-utils.ts`; `mcp_tool_output/pi-mono-sources/packages/agent/src/proxy.ts` | `services/llm_gateway/app/provider_modes.py`; `services/llm_gateway/app/main.py`; `tests/test_llm_gateway_provider_modes.py` | Implemented (gateway-side) | UI-side proxy controls are out of scope in this repo currently. |
| Model routing/defaults | `mcp_tool_output/pi-mono-sources/packages/coding-agent/src/core/model-registry.ts` | `services/llm_gateway/app/provider_modes.py`; `services/llm_gateway/app/main.py`; `tests/test_llm_gateway_provider_modes.py` | Implemented | Auto-model parity/telemetry optimization remains a future enhancement. |
| Prompt layering boundaries | (snapshot prompt composition patterns from pi-mono research artifacts) | `services/llm_gateway/app/prompts/system_prompts.py`; `services/llm_gateway/app/prompts/prompt_templates.py`; `services/llm_gateway/app/prompts/policy.py`; `tests/test_llm_gateway_prompt_policy.py` | Implemented | Continue hardening trusted/untrusted context boundaries as features expand. |
| Browser token localStorage risk | `mcp_tool_output/pi-mono-sources/packages/web-ui/src/utils/auth-token.ts` | Not present in `services/` runtime code | Not applicable (current runtime) | Re-assess if a browser UI auth layer is added later. |

## 4) Prioritized actions from earlier report: current workspace status

1. **Move web auth token out of localStorage**  
   **Status:** Not applicable right now (no active browser auth-token storage in `services/`).

2. **Enforce strict proxy safety defaults**  
   **Status:** Done in gateway contract layer via `LLM_ALLOWED_OUTBOUND_HOSTS`, `LLM_ENFORCE_OUTBOUND_ALLOWLIST`, and blocked-outbound fallback behavior.

3. **Add model-routing guardrails**  
   **Status:** Partially done (layered model selection and deterministic fallback exist).  
   **Next:** add runtime latency/cost telemetry before introducing adaptive auto-selection.

4. **Harden prompt layering boundaries**  
   **Status:** Partially done (policy allow-list + strict validation mode exist).  
   **Next:** add explicit trusted/untrusted origin tags if user-supplied context grows.

5. **Codify device-flow conformance tests**  
   **Status:** Done in `tests/test_llm_gateway_device_flow.py`.

## 5) Agent operating notes (do/don't)

### Do

- Treat `services/llm_gateway/` and `tests/test_llm_gateway_*.py` as authoritative for runtime behavior.
- Use `mcp_tool_output/pi-mono-sources/` only as upstream comparison evidence.
- Keep deterministic fallback behavior intact when adding Copilot-path features.

### Don’t

- Don’t treat `mcp_tool_output/pi-mono-sources/packages/...` as active app code.
- Don’t introduce external assumptions without first mapping to existing local files.
- Don’t relax outbound allow-list enforcement defaults in Copilot modes.

## 6) Workspace evidence index

### Active implementation files

- `services/llm_gateway/app/main.py`
- `services/llm_gateway/app/provider_modes.py`
- `services/llm_gateway/app/auth/device_flow.py`
- `services/llm_gateway/app/auth/copilot_token.py`
- `services/llm_gateway/app/auth/token_manager.py`
- `services/llm_gateway/app/auth/token_refresher.py`
- `services/llm_gateway/app/prompts/system_prompts.py`
- `services/llm_gateway/app/prompts/prompt_templates.py`
- `services/llm_gateway/app/prompts/policy.py`

### Validation tests

- `tests/test_llm_gateway_device_flow.py`
- `tests/test_llm_gateway_auth_lifecycle.py`
- `tests/test_llm_gateway_provider_modes.py`
- `tests/test_llm_gateway_prompt_policy.py`

### Snapshot/research artifacts

- `mcp_tool_output/pi-mono-sources/packages/ai/src/utils/oauth/github-copilot.ts`
- `mcp_tool_output/pi-mono-sources/packages/coding-agent/src/core/auth-storage.ts`
- `mcp_tool_output/pi-mono-sources/packages/web-ui/src/utils/proxy-utils.ts`
- `mcp_tool_output/pi-mono-sources/packages/web-ui/src/utils/auth-token.ts`
- `mcp_tool_output/pi-mono-sources/packages/agent/src/proxy.ts`
- `pi-mono-architecture-prerequisites-research.md`
- `pi-mono-vscode-proxy-github-deviceflow-research.md`
- `mcp_tool_output/fetch_017_prereq_primary_urls.txt`
- `mcp_tool_output/fetch_018_prereq_recursive_links.txt`
- `mcp_tool_output/fetch_019_prereq_rfc8628_section35.txt`
