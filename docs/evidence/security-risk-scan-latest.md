# 🔐 Security Risk Scan (Latest)

Project: `tenzor`  
Scan date: 2026-04-18  
Scope: Entire repository (`contracts/`, `services/`, `scripts/`, `infra/`, `.github/`, dependency manifests, env templates)  
Languages detected: Python, PowerShell, YAML, JSON, Markdown  
Frameworks/libraries: FastAPI, Pydantic, pytest toolchain

---

## 1) Findings Summary

| Severity | Count |
|---|---:|
| CRITICAL | 0 |
| HIGH | 2 |
| MEDIUM | 3 |
| LOW | 1 |
| INFO | 2 |
| **TOTAL** | **8** |

Dependency audit: **1 known CVE** identified in installed dependency set (`pytest`), plus **partial coverage gap** for AI dependency set due local build-tool failure during audit.  
Secrets scan: **0 active secrets exposed** in scanned source/config files (placeholders only in `.env` / `.env.example`).

---

## 2) Detailed Findings (with file:line and confidence)

## HIGH

### [HIGH][Access Control] Missing authentication/authorization on sensitive `/v1/*` APIs
- **Confidence:** High
- **Locations:**
  - `services/session/app/main.py:63`
  - `services/session/app/main.py:76`
  - `services/session/app/main.py:81`
  - `services/offer/app/main.py:125`
  - `services/offer/app/main.py:165`
  - `services/risk/app/main.py:47`
  - `services/stt/app/main.py:50`
  - `services/cv/app/main.py:49`
  - `services/consent/app/main.py:50`
  - `services/data_fusion/app/main.py:47`
  - `services/llm_gateway/app/main.py:48`

**Problem:** Public API routes are callable without any identity check (`Depends`, bearer/API-key validation, or equivalent service auth gate).  
**Why this matters:** Any caller with network reachability can create/read/modify session-linked data and trigger processing paths, enabling unauthorized data access and abuse.

**Example code pattern:**
```python
@app.post("/v1/sessions", response_model=SessionResponse)
def create_session(request: SessionCreateRequest) -> SessionResponse:
    ...
```

---

### [HIGH][Access Control / IDOR] Session object read/write is guarded only by UUID knowledge
- **Confidence:** High
- **Locations:**
  - `services/session/app/main.py:76`
  - `services/session/app/main.py:85`

**Problem:** `get_session` and `add_session_event` authorize solely by path `session_id`; there is no owner/tenant binding check.  
**Why this matters:** UUIDs are not authorization. If IDs leak (logs, referrers, integrations), attackers can read or mutate another session (Broken Object Level Authorization / IDOR).

**Example code pattern:**
```python
@app.get("/v1/sessions/{session_id}", response_model=SessionResponse)
def get_session(session_id: UUID) -> SessionResponse:
    return _get_session_or_404(session_id)
```

---

## MEDIUM

### [MEDIUM][Availability/DoS] No request-size constraints for large base64 payload endpoints
- **Confidence:** High
- **Locations:**
  - `services/stt/app/main.py:24` (`audio_b64`)
  - `services/cv/app/main.py:24` (`image_b64`)

**Problem:** Base64 fields require only `min_length=1`, with no max length or upload cap.  
**Why this matters:** Oversized payloads can exhaust memory/CPU and degrade service availability.

---

### [MEDIUM][Abuse Controls] No API rate limiting on write/compute endpoints
- **Confidence:** High
- **Locations:**
  - `services/session/app/main.py:63`
  - `services/session/app/main.py:81`
  - `services/stt/app/main.py:50`
  - `services/cv/app/main.py:49`
  - `services/risk/app/main.py:47`
  - `services/offer/app/main.py:125`
  - `services/consent/app/main.py:50`
  - `services/data_fusion/app/main.py:47`
  - `services/llm_gateway/app/main.py:48`

**Problem:** No throttling middleware/dependency is present for high-cost and mutation endpoints.  
**Why this matters:** Enables brute-force/abuse traffic and cost-amplification attacks.

---

### [MEDIUM][Data Retention/Availability] Unbounded in-memory stores can cause memory growth and data lifetime issues
- **Confidence:** Medium
- **Locations:**
  - `services/session/app/main.py:39` (`_SESSION_STORE`)
  - `services/offer/app/main.py:25` (`_OFFER_STORE`)

**Problem:** In-memory dictionaries grow without TTL/eviction or bounded capacity.  
**Why this matters:** Long-running process memory growth can become an availability risk; in-memory persistence also weakens auditability and integrity expectations.

---

## LOW

### [LOW][Dependency Hygiene] Vulnerable dev dependency detected
- **Confidence:** Medium
- **Location:** `requirements-dev.txt:2`

**Problem:** `pytest>=8.3,<9.0` currently resolves to `pytest 8.4.2`, flagged by `pip-audit` with `CVE-2025-71176` (fix: `9.0.3`).  
**Why this matters:** Primarily impacts dev/CI context, not production runtime, but should still be patched to reduce tooling attack surface.

---

## INFO

### [INFO][Secrets Scan] Placeholder-only values in env template and local env file
- **Confidence:** High
- **Locations:**
  - `.env:7-25`
  - `.env.example:6-20`

**Observation:** Scanned entries are placeholders (`YOUR_*`, `CHANGE_ME`, `REPLACE_WITH_SECURE_KEY`). No active credential string matched high-confidence secret signatures.

---

### [INFO][Audit Coverage Gap] Full dependency audit on AI extras was blocked by local build tooling
- **Confidence:** High
- **Evidence:** `pip-audit -r requirements.txt -r requirements-dev.txt -r requirements-ai.txt` failed during pandas metadata build (missing Visual Studio `vswhere.exe`).

**Observation:** Core+dev dependency audit completed; AI dependency set could not be fully resolved in this environment.

---

## 3) Proposed Patches (CRITICAL/HIGH only, not applied)

⚠️ **Review each patch before applying. Nothing has been changed yet.**

### Patch A (HIGH): Enforce auth on `/v1/*` routes

**Before (example from `services/session/app/main.py`):**
```python
@app.post("/v1/sessions", response_model=SessionResponse)
def create_session(request: SessionCreateRequest) -> SessionResponse:
    ...
```

**After (proposed):**
```python
from fastapi import Depends, Header, HTTPException


def require_service_auth(x_api_key: str | None = Header(default=None)) -> None:
    # Fixed: deny-by-default auth gate for all external /v1 routes
    expected = "<load-from-secret-manager-or-env>"
    if x_api_key is None or x_api_key != expected:
        raise HTTPException(status_code=401, detail="unauthorized")


@app.post("/v1/sessions", response_model=SessionResponse, dependencies=[Depends(require_service_auth)])
def create_session(request: SessionCreateRequest) -> SessionResponse:
    ...
```

**Apply same dependency pattern to all `/v1/*` endpoints** in session/stt/cv/risk/offer/consent/data_fusion/llm_gateway services.

---

### Patch B (HIGH): Add object-level authorization to session read/write operations

**Before (`services/session/app/main.py`):**
```python
@app.get("/v1/sessions/{session_id}", response_model=SessionResponse)
def get_session(session_id: UUID) -> SessionResponse:
    return _get_session_or_404(session_id)
```

**After (proposed):**
```python
from fastapi import Header


def _assert_session_access(session: SessionResponse, x_session_token: str | None) -> None:
    # Fixed: enforce per-session access control rather than UUID-only access
    if not x_session_token or session.access_token != x_session_token:
        raise HTTPException(status_code=403, detail="session_access_denied")


class SessionResponse(BaseModel):
    session_id: UUID
    campaign_id: str
    status: str
    created_at: datetime
    access_token: str
    events: list[SessionEventResponse] = Field(default_factory=list)


@app.get("/v1/sessions/{session_id}", response_model=SessionResponse)
def get_session(session_id: UUID, x_session_token: str | None = Header(default=None)) -> SessionResponse:
    session = _get_session_or_404(session_id)
    _assert_session_access(session, x_session_token)
    return session
```

Also apply same `_assert_session_access(...)` in `add_session_event(...)` to block unauthorized updates.

---

## 4) Clear Statement of What Was Scanned

### Repository scope scanned
- `contracts/`
- `services/`
- `scripts/`
- `infra/`
- `.github/`
- root dependency and config files (`requirements*.txt`, `pyproject.toml`, `.env`, `.env.example`, `.gitignore`)

### Security workflow concepts executed
1. **Dependency audit:** `pip-audit` run on core/dev dependencies (successful); attempted with AI dependencies (blocked by local build toolchain).  
2. **Secrets/exposure scan:** regex-driven scan for API keys, tokens, private keys, credentials across code/config/docs.  
3. **Vulnerability deep scan:** manual + pattern scan for injection, unsafe execution/deserialization, crypto misuse, authz gaps, abuse controls.  
4. **Cross-file data flow analysis:** traced `session_id` and request payload handling from API entry points to in-memory state reads/writes and policy checks.  
5. **Self-verification pass:** downgraded/filtered findings where exploitability was unclear; reported confidence per finding.

### Coverage metrics (measured)
- Files scanned (selected security-relevant scope): **95**
- Python files analyzed: **39**
- Python LOC analyzed: **872**

---

## Summary Recommendations
1. Implement deny-by-default auth dependency on every `/v1/*` endpoint (highest priority).  
2. Add object-level authorization for session resources (owner/token binding).  
3. Add request size caps and endpoint rate limiting to reduce DoS/abuse risk.  
4. Update vulnerable dev dependency (`pytest`) and re-run `pip-audit`.  
5. Re-run full dependency audit in CI/container image with complete native build toolchain to cover `requirements-ai.txt` fully.

---

## Infected-to-Victim Mapping Table

| Infected source (vulnerable component/path) | Victim surfaces (affected services/endpoints/users/data) | Risk severity | Exploit path summary | Current controls | Required fix |
|---|---|---|---|---|---|
| Missing auth gate on public API routes in `services/session/app/main.py`, `services/stt/app/main.py`, `services/cv/app/main.py`, `services/risk/app/main.py`, `services/offer/app/main.py`, `services/consent/app/main.py`, `services/data_fusion/app/main.py`, `services/llm_gateway/app/main.py` | `/v1/*` endpoints; borrower/user session lifecycle; consent capture, risk score, CV/STT payload processing, offer generation, fused data, LLM classification outputs | HIGH | External caller with network reachability invokes protected business routes without identity proof, enabling unauthorized read/write/compute across services | `enforce_request_policy(...)` is present for policy checks and audit trail, but no authentication dependency/credential validation is enforced at API boundary | Add deny-by-default authentication dependency (API key/JWT/mTLS-backed identity) on every `/v1/*` route and reject unauthenticated calls with 401/403 |
| IDOR on session object access in `services/session/app/main.py` (`GET /v1/sessions/{session_id}`, `POST /v1/sessions/{session_id}/events`) | Session records and event timeline data tied to a session UUID; downstream consumers relying on session integrity | HIGH | Attacker obtains/guesses leaked `session_id` and reads or mutates another session because authorization is UUID-only | UUIDs are random and missing sessions return 404, but no owner/tenant/session-token binding check exists | Enforce object-level authorization (owner/tenant or session-token binding) for read/write session operations; deny cross-subject access |
| Unbounded base64 payload fields in `services/stt/app/main.py` (`audio_b64`) and `services/cv/app/main.py` (`image_b64`) | STT/CV compute endpoints; API workers; memory/CPU budget; legitimate users during traffic contention | MEDIUM | Oversized payloads are accepted, causing memory/CPU pressure and degraded response/availability under malicious or accidental large requests | Pydantic validates field presence/min length and governance policy executes, but no max payload cap is enforced | Add maximum payload size validation (request body + decoded bytes), upstream gateway body-size limits, and fail-fast 413 responses |
| Missing throttling on mutation/compute routes across session/stt/cv/risk/offer/consent/data_fusion/llm_gateway services | High-cost endpoints and write paths; shared compute pools; user-facing latency/SLOs; operational spend | MEDIUM | Adversary floods endpoints (or replays scripted traffic), causing abuse, brute-force style pressure, and cost amplification | Governance policy and audit trail provide observability but not per-client rate enforcement | Implement per-identity/IP rate limits and burst controls (gateway + app), with stricter quotas on compute-heavy endpoints and alerting on abuse patterns |
| Unbounded in-memory stores `_SESSION_STORE` (`services/session/app/main.py`) and `_OFFER_STORE` (`services/offer/app/main.py`) | Session/offer data retention, process memory, service availability, audit consistency over long uptime | MEDIUM | Continuous object creation without TTL/eviction grows memory footprint; process restarts can also drop state unexpectedly | Data lookup helpers and 404 handling exist; no storage cap, expiry, or durable persistence controls | Move to bounded durable store (DB/Redis with TTL), add retention policy and eviction safeguards, and instrument memory growth alarms |
| Vulnerable dev dependency spec in `requirements-dev.txt` (`pytest>=8.3,<9.0` resolving to vulnerable 8.4.2 with `CVE-2025-71176`) | Developer/CI environments; test pipeline integrity; supply-chain trust boundary | LOW | Compromised or vulnerable dev dependency can be exploited in CI/dev context and chained into broader pipeline compromise | Dependency pin range exists and audit process identified issue, but vulnerable resolved version remains allowed | Upgrade/pin to fixed version (`pytest>=9.0.3` or exact safe pin), re-run `pip-audit`, and enforce vulnerability gate in CI |

---

## Prioritized Remediation Todo List

Ordered by **severity first**, then **exploitability** (higher likelihood/easier abuse first).

| ID | Priority | Fix scope | Owner suggestion | Acceptance criteria | Verification command(s) |
|---|---|---|---|---|---|
| RR-001 | P1 (HIGH / Very High exploitability) | Enforce deny-by-default authentication on all `/v1/*` routes in: `services/session`, `services/stt`, `services/cv`, `services/risk`, `services/offer`, `services/consent`, `services/data_fusion`, `services/llm_gateway` | API platform lead + service owners | 1) All external `/v1/*` endpoints require validated service identity (API key/JWT/mTLS). 2) Unauthenticated requests return 401/403 consistently. 3) Authn check is centralized and documented. | `rg -n "@app\\.(get|post|put|patch|delete)\\(\"/v1/" services`  \| `rg -n "Depends\\(|require_.*auth|Authorization|x_api_key" services`  \| `pytest -q` |
| RR-002 | P2 (HIGH / High exploitability) | Add object-level authorization for session read/write in `services/session/app/main.py` for `GET /v1/sessions/{session_id}` and `POST /v1/sessions/{session_id}/events` | Session service owner | 1) Session read/write requires owner/tenant/session-token binding, not UUID-only access. 2) Cross-subject access attempts return 403. 3) Positive/negative authorization tests added. | `rg -n "def get_session|def add_session_event|session_access_denied|_assert_session_access" services/session/app/main.py`  \| `pytest -q services/session` |
| RR-003 | P3 (MEDIUM / High exploitability) | Implement rate limiting and burst controls for mutation/compute routes across all listed services | API gateway owner + SRE | 1) Per-IP/per-identity quotas enforced at gateway/app. 2) Compute-heavy endpoints have stricter limits. 3) Abuse alert thresholds and logs enabled. | `rg -n "rate.?limit|throttle|slowapi|limiter" services infra`  \| `pytest -q` |
| RR-004 | P4 (MEDIUM / Medium-High exploitability) | Enforce max request/body + decoded payload size constraints for `audio_b64` and `image_b64` in STT/CV services | STT/CV service owners | 1) Explicit maximum size validation exists in schema/service logic. 2) Oversized payloads fail fast with 413/validation error. 3) Boundary tests for max+1 and valid-max pass. | `rg -n "audio_b64|image_b64|max_length|413|RequestEntityTooLarge" services/stt services/cv`  \| `pytest -q services/stt services/cv` |
| RR-005 | P5 (MEDIUM / Medium exploitability) | Replace/augment unbounded in-memory stores with bounded durable storage (TTL/eviction + retention policy) for session/offer data | Data platform owner + session/offer owners | 1) Storage path has bounded capacity or TTL eviction. 2) Retention policy is codified. 3) Memory growth alarms/metrics are in place and documented. | `rg -n "_SESSION_STORE|_OFFER_STORE|ttl|evict|redis|retention" services/session services/offer`  \| `pytest -q services/session services/offer` |
| RR-006 | P6 (LOW / Medium exploitability in CI/dev) | Upgrade vulnerable `pytest` spec and enforce dependency vulnerability gate | DevEx/CI owner | 1) `pytest` pinned/ranged to fixed non-vulnerable version (>=9.0.3). 2) `pip-audit` returns no known vulnerable pytest resolution. 3) CI fails on future known vulnerabilities above agreed threshold. | `rg -n "pytest" requirements-dev.txt`  \| `pip-audit -r requirements.txt -r requirements-dev.txt` |
