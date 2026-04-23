# pi-mono architecture prerequisites for custom-purpose use

Generated: 2026-04-19  
Scope: Synthesis of completed findings from `research-arch-prereqs-web` and `scan-pimono-arch-prereqs`.

## Executive summary

Before using **pi-mono** for custom purposes, you need a layered baseline:

1. **Runtime/toolchain baseline**: Node.js 20+, npm workspaces, and successful monorepo build/check pipeline. Without this, package-level customizations are unstable. [P1] [P2]
2. **Authentication baseline**: decide API-key vs OAuth providers early. For GitHub Copilot/device-flow, you must support the device-code loop, interval discipline, and token refresh semantics. [P3] [P4] [P5] [W1]
3. **Provider/model baseline**: formalize provider definitions (`baseUrl`, `api`, `apiKey`/OAuth, compat flags, overrides) before custom purpose logic. [P12]
4. **Proxy/network baseline**: decide browser CORS-proxy vs server stream-proxy mode, with explicit proxy URL contract and auth token handling. [P9] [P10] [P11]
5. **State/UI baseline**: plan where auth + proxy settings live (browser local storage and agent auth store with lock-protected refresh). [P6] [P7] [P8] [P10]
6. **Security/operations baseline**: enforce credential storage permissions, locking, endpoint allow-lists, and external observability (request/stream error telemetry) for production. [P6] [P7] [P11] [W2] [W3] [W4]

---

## Architecture prerequisite matrix (by layer)

| Layer | What must exist first | Why it is prerequisite | Minimum acceptance criteria | Evidence |
|---|---|---|---|---|
| Runtime / toolchain | Node 20+, npm workspace install/build/check path | pi-mono is a multi-package workspace; custom work spans packages and shared artifacts | `node >=20`, `npm install`, `npm run build`, `npm run check` complete in your env | [P1] [P2] |
| Auth / OAuth | Provider auth strategy, device-flow poll loop handling, refresh policy | OAuth-backed providers (notably GitHub Copilot) require robust login + refresh behavior | Device-code exchange works; `authorization_pending` and `slow_down` handled; expiry margin enforced | [P3] [P4] [P5] [P7] [W1] |
| Model providers | Provider registry + `models.json`/extension policy (api/baseUrl/compat/auth) | Custom purposes depend on deterministic model routing and compat translation | At least one validated provider profile per purpose; compat flags explicitly set where needed | [P12] |
| Proxy / network | Browser CORS proxy policy + optional server stream proxy endpoint | Some providers/contexts require proxying; proxy shape is strict | `<proxy-url>/?url=<target>` works for browser mode and `/api/stream` works for server mode with bearer token | [P9] [P10] [P11] |
| Storage / state | Credential persistence model for CLI + web contexts | Token lifecycle and settings persistence are split across auth.json and browser storage | Auth file locking and secure perms enabled; browser token/settings persistence behavior accepted | [P6] [P7] [P8] [P10] [W2] [W4] |
| UI | Config surface for enabling proxy + entering proxy URL/token | Custom-purpose users need operational controls without code edits | Proxy toggle/url editable in settings; auth token input flow present and testable | [P8] [P10] |
| Observability / security | Token race prevention, filesystem permissions, proxy error visibility, network allow-list policy | Custom deployments fail silently without stream/error observability and secure credential handling | 0600/0700 credential permissions, refresh-locking, proxy error capture, firewall/allow-list defined | [P6] [P7] [P11] [W2] [W3] |

---

## Explicit minimum checklists

### 1) Required to run locally

- [ ] Node.js 20+ installed (`engines.node >=20`). [P1]
- [ ] Monorepo dependencies installed via npm workspaces. [P1] [P2]
- [ ] Full package build path succeeds (`npm run build`). [P1] [P2]
- [ ] Static checks succeed (`npm run check` after build). [P1] [P2]
- [ ] You can identify which package hosts your customization (`ai`, `agent`, `coding-agent`, `web-ui`, etc.). [P1] [S2]

### 2) Required for OAuth / device-flow login

- [ ] OAuth app/provider supports device flow and it is enabled. [W1]
- [ ] Device flow step-1 call to `/login/device/code` implemented. [P3] [W1]
- [ ] Poll loop to `/login/oauth/access_token` respects minimum `interval`. [P4] [W1]
- [ ] `authorization_pending` continues polling; `slow_down` increases wait interval. [P4] [W1]
- [ ] Copilot token exchange + `expires_at` handling with safety margin in place. [P5]
- [ ] Refresh path is lock-protected for multi-process concurrency. [P7]

### 3) Required for custom providers/models

- [ ] Decide whether to use `~/.pi/agent/models.json` or extension-time `registerProvider()`. [P12]
- [ ] For each custom provider: define `baseUrl`, `api`, `apiKey`/OAuth, headers/authHeader strategy. [P12]
- [ ] Validate OpenAI-compatible quirks (`supportsDeveloperRole`, `supportsReasoningEffort`, etc.). [P12]
- [ ] Confirm merge/override behavior for built-in providers and model overrides. [P12]
- [ ] Validate model-selection fallback order to avoid accidental routing drift. [P12]

### 4) Required for proxy mode

- [ ] Decide browser proxy mode (CORS rewrite) vs server proxy mode (stream relay). [P9] [P11]
- [ ] Browser proxy URL format supported: `<proxy-url>/?url=<encoded-target-base-url>`. [P9] [P10]
- [ ] Provider proxy policy established (always/conditional/no-proxy providers). [P9] [P10]
- [ ] Server proxy endpoint `/api/stream` accepts bearer auth token and streams events. [P11]
- [ ] Proxy errors are surfaced to clients and included in diagnostics. [P11]

### 5) Recommended for production hardening

- [ ] Enforce credential file permissions and locking semantics across hosts. [P6] [P7]
- [ ] Standardize refresh-failure fallback behavior (re-read state; avoid token races). [P7]
- [ ] Define outbound host allow-list/firewall policy for GitHub/VS Code web flows and assets. [W2] [W3]
- [ ] Add explicit stream/request telemetry around proxy and provider failures. [P11]
- [ ] Separate browser-local state risk from durable backend state; commit/persist frequently in web contexts. [W2] [W4]

---

## Practical guidance: “If I want custom purpose X, what prerequisites do I need first?”

### Purpose A: “Run local/private models (Ollama/vLLM/LM Studio) for coding tasks”

Prerequisites first:

1. Runtime baseline (`node >=20`, build/check green). [P1] [P2]
2. `models.json` provider definitions with `baseUrl`, `api: openai-completions`, placeholder/real `apiKey`. [P12]
3. Compat flags tuned for your server (`supportsDeveloperRole`, `supportsReasoningEffort`). [P12]
4. Optional proxy only if browser CORS requires it. [P9] [P10]

### Purpose B: “Use GitHub Copilot through OAuth device flow in CLI-like usage”

Prerequisites first:

1. Device-flow enablement and endpoint path correctness (`/login/device/code`, `/login/oauth/access_token`). [P3] [W1]
2. Polling discipline with `interval`, `authorization_pending`, `slow_down`. [P4] [W1]
3. Copilot token exchange + expiry margin handling. [P5]
4. Lock-protected refresh and fallback reload path. [P7]

### Purpose C: “Route all model traffic through a corporate gateway/proxy”

Prerequisites first:

1. Decide proxy type per client: browser rewrite vs server stream proxy. [P9] [P11]
2. Implement/validate proxy URL contracts (`/?url=` and/or `/api/stream`). [P9] [P10] [P11]
3. Add bearer auth and error-forwarding in proxy stream path. [P11]
4. Configure network/firewall allow-list for required hosts. [W2] [W3]

### Purpose D: “Customize provider behavior without forking all built-in models”

Prerequisites first:

1. Use provider override / `modelOverrides` strategy instead of full replacement where possible. [P12]
2. Define provider-level auth/header rules (`authHeader`, headers, env/command/literal value resolution). [P12]
3. Validate fallback and model-resolution order in realistic failure cases. [P12]
4. Confirm state/auth lookup priority (runtime override > stored > OAuth refresh > env > fallback). [P7]

### Purpose E: “Deploy web-based editing/agent UI (github.dev/vscode.dev style contexts)”

Prerequisites first:

1. Accept browser-sandbox constraints (no full local runtime in web-only mode). [W2] [W4]
2. Plan for browser-local persistence and commit frequently to avoid losing uncommitted state. [W2] [W4]
3. Implement UI settings for proxy and token management. [P8] [P10]
4. Ensure CORS/proxy strategy is explicitly configured for affected providers. [P9] [P10]

### Purpose F: “Production multi-user/custom-purpose service with stronger reliability”

Prerequisites first:

1. Harden secret storage and rotation paths (file perms, lock semantics, refresh behavior). [P6] [P7]
2. Introduce proxy + provider observability (stream failures, error reasons, retry metrics). [P11]
3. Establish network policy and allow-listed domains for auth/update/sync flows. [W2] [W3]
4. Keep provider/mode configuration declarative and auditable via models/custom-provider contracts. [P12]

---

## Evidence with citations

### A) pi-mono code evidence (path + line ranges)

| ID | Path + line range | Claim supported |
|---|---|---|
| P1 | `package.json:2-7,13-23,45-47` | Monorepo workspaces, build/check scripts, Node >=20 requirement |
| P2 | `README.md:58-68` | Local dev sequence (`npm install`, `build`, `check`, tests) |
| P3 | `packages/ai/src/utils/oauth/github-copilot.ts:57-66,70-91` | Device/OAuth URLs and proxy-ep -> api base URL derivation |
| P4 | `packages/ai/src/utils/oauth/github-copilot.ts:170-236` | Device-flow polling logic incl. `authorization_pending` and `slow_down` handling |
| P5 | `packages/ai/src/utils/oauth/github-copilot.ts:248-271` | Copilot token exchange and 5-minute expiry safety margin |
| P6 | `packages/coding-agent/src/core/auth-storage.ts:46-59,62-87,110-146` | `auth.json` storage, secure perms, lock acquisition/retries |
| P7 | `packages/coding-agent/src/core/auth-storage.ts:365-423,444-482` | Lock-protected refresh and auth lookup priority/fallback behavior |
| P8 | `packages/web-ui/src/utils/auth-token.ts:4-22` | Browser auth token persisted in `localStorage` |
| P9 | `packages/web-ui/src/utils/proxy-utils.ts:19-50,61-81,127-138` | Provider-based proxy policy and URL rewrite format |
| P10 | `packages/web-ui/src/dialogs/SettingsDialog.ts:43-57,63-69,81-108` | Proxy enable/url settings are user-configured and persisted |
| P11 | `packages/agent/src/proxy.ts:59-64,67-83,121-150,168-177` | Server proxy stream contract (`/api/stream`, bearer auth, streamed events/errors) |
| P12 | `packages/coding-agent/src/core/model-registry.ts:37-181,365-410,430-455,635-687,704-817`; `packages/coding-agent/src/core/model-resolver.ts:467-553`; `packages/coding-agent/docs/models.md:16-119,120-203,204-312`; `packages/coding-agent/docs/custom-provider.md:3-199` | Provider/model schema, overrides, authHeader/custom auth, dynamic provider registration, and model-resolution behavior |

### B) Official docs references (URL + claim)

| ID | URL | Claim |
|---|---|---|
| W1 | <https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps#device-flow> | Device flow is for headless apps; requires polling at returned `interval`; `slow_down` increases required wait by 5 seconds |
| W2 | <https://docs.github.com/en/codespaces/the-githubdev-web-based-editor> | github.dev runs in browser sandbox; work/state can be browser-local; specific allow-list/network considerations apply |
| W3 | <https://code.visualstudio.com/docs/setup/network> | VS Code/network proxy behavior, required hostnames in restricted networks, and `vscode.dev/redirect` auth fallback hostname |
| W4 | <https://code.visualstudio.com/docs/editor/vscode-web> | vscode.dev is browser-based and lacks full runtime/terminal/debug capabilities; browser-local persistence until commit |

### C) Completed findings used

- S1: `pi-mono-vscode-proxy-github-deviceflow-research.md:17-85` (OAuth, proxy strategy, browser auth-context implications).  
- S2: `pi-mono-model-selection-prompting-research.md:42-79,128-149` (provider/model registry and citation index for custom-model architecture).

---

## Bottom line

If your goal is custom-purpose pi-mono usage, treat prerequisites as a **stack**:  
**toolchain -> auth -> provider schema -> proxy/network -> state/UI -> hardening**.  
Most failed custom deployments happen when teams start at “prompt/model customization” before stabilizing auth/proxy/state and fallback behavior.
