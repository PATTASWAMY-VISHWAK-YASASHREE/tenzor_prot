# LLM Gateway Testing Console — Real-World Runbook

## Purpose

Use the in-app testing console to validate real `llm_gateway` behavior end-to-end without writing ad hoc scripts.

UI route:

- `GET /ui/llm-testing-console`

Key APIs tested by the UI:

- `POST /v1/llm/classify`
- `GET /v1/llm/provider-meta`

## Prerequisites

- Python environment with project dependencies installed.
- `INTERNAL_API_KEY` configured in `.env`.
- LLM gateway service running locally or in a reachable environment.

Required local env values (minimum):

- `INTERNAL_API_KEY`
- `LLM_TEST_MODE` (`deterministic` or Copilot modes)
- Optional proxy/policy flags for advanced scenarios:
  - `LLM_PROXY_MODE`
  - `LLM_ALLOWED_OUTBOUND_HOSTS`
  - `LLM_ENFORCE_OUTBOUND_ALLOWLIST`

### Temporary GitHub proxy routing profile (testing only)

To temporarily route OpenAI-dependent flows in this repo through the GitHub/Copilot path,
set:

- `LLM_TEST_MODE=copilot_sdk`
- `LLM_PROXY_MODE=server`
- `LLM_PROXY_URL=https://api.individual.githubcopilot.com`
- `COPILOT_BASE_URL=https://api.individual.githubcopilot.com`
- `LLM_ALLOWED_OUTBOUND_HOSTS=api.individual.githubcopilot.com`
- `LLM_ENFORCE_OUTBOUND_ALLOWLIST=true`
- `COPILOT_GITHUB_TOKEN=<your testing token>`

You can mint and persist `COPILOT_GITHUB_TOKEN` using the included PowerShell helper:

```powershell
Set-Location "c:\Users\pvish\OneDrive - UCB-O365\Desktop\tenzor"
.\scripts\bootstrap_github_app_device_token.ps1 -ClientId "Iv23liuVgYbLZwlARzsi" -PersistToEnv
```

Notes:

- `Client ID` is used for device flow; `App ID` is different and not used in the device-code exchange request.
- If you get `device_flow_disabled`, enable **Device Flow** in your GitHub App settings first.

Rollback after testing:

- `LLM_TEST_MODE=deterministic`
- `LLM_PROXY_MODE=disabled`
- `LLM_PROXY_URL=`
- `LLM_ALLOWED_OUTBOUND_HOSTS=`
- `LLM_ENFORCE_OUTBOUND_ALLOWLIST=false`
- `COPILOT_BASE_URL=`

## Start and open

1. Start the gateway service.
2. Open browser to `http://127.0.0.1:8000/ui/llm-testing-console` (or your deployed base URL).
3. Enter:
   - Gateway Base URL
   - Internal API key
4. Run quick scenario templates or configure custom input.

### PowerShell quick start (local)

```powershell
Set-Location "c:\Users\pvish\OneDrive - UCB-O365\Desktop\tenzor"
.\.venv\Scripts\python.exe -m uvicorn services.llm_gateway.app.main:app --host 127.0.0.1 --port 8000 --reload
```

Then open:

```powershell
Start-Process "http://127.0.0.1:8000/ui/llm-testing-console"
```

## Recommended scenario matrix

### Scenario A: Baseline deterministic

- Mode: `deterministic`
- Expected: stable label/confidence and straightforward rationale.

### Scenario B: Model override metadata

- Set `model_override`.
- Expected rationale token: `selection_layer=override`.

### Scenario C: Prompt policy behavior

- Set `prompt_delta` and/or `prompt_template`.
- Expected rationale tokens include prompt policy/template identifiers when valid.

### Scenario D: Outbound allow-list block

- Configure allow-list to exclude current Copilot base URL.
- Expected token in rationale: `outbound_policy=blocked` and deterministic fallback result.

## Assertion workflow

- Use **Expected label** and **Expected rationale token** fields.
- Mark **Pass/Fail** per scenario.
- Export bundle via **Copy scenario bundle** for PR comments / issue reports.

## Reproducibility features

- **Save preset**: stores test setup in browser local storage.
- **Load preset**: restores previous setup.
- **Copy scenario bundle**: captures input + last request/response + provider-meta + result mark.

## Operational hardening notes

- Restrict access to UI route in production networks.
- Rotate `INTERNAL_API_KEY` regularly.
- Keep `LLM_ENFORCE_OUTBOUND_ALLOWLIST=true` for Copilot policy-sensitive environments.
- Treat browser-saved presets as non-secret configuration only (do not store long-lived secrets in UI fields).

## Troubleshooting

- `401 invalid_internal_api_key`
  - Verify `INTERNAL_API_KEY` matches the `X-API-Key` value entered in UI.

- `403 governance_policy_denied`
  - Request content likely matched blocked governance pattern; adjust payload.

- `400 invalid_prompt_configuration:*`
  - Prompt delta/template is not policy-allowed in strict mode.

- Missing provider-meta fields
  - Confirm service is running the latest code that includes proxy/allow-list metadata.
