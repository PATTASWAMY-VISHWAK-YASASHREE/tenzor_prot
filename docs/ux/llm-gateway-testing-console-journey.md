# User Journey — LLM Gateway Testing Console

## Persona

- **Who:** QA Engineer validating `llm_gateway` integration behavior
- **Goal:** Verify provider mode, prompt policy, and outbound policy behavior before merge
- **Context:** Local dev or PR validation window with limited time
- **Success metric:** Complete high-priority scenario suite without external scripts

## Journey stages

### Stage 1: Trigger / Intake

**What user is doing:** Opens testing console after code changes or failed CI signal.  
**Thinking:** "I need to confirm this change didn’t break provider behavior."  
**Feeling:** 😬 Cautious, time-pressured.  
**Pain points:** Unsure which config combination to start with.  
**Opportunity:** Provide scenario templates (baseline, proxy blocked, prompt strict).

### Stage 2: Configure Scenario

**What user is doing:** Sets mode, model overrides, prompt delta/template, and proxy/allow-list inputs.  
**Thinking:** "Are these fields valid for this mode?"  
**Feeling:** 😕 Slightly uncertain.  
**Pain points:** Invalid combinations discovered only after execution.  
**Opportunity:** Inline validation + incompatible option disabling.

### Stage 3: Execute Request

**What user is doing:** Submits classify request and waits for response.  
**Thinking:** "Did this hit provider path or deterministic fallback?"  
**Feeling:** 😐 Focused.  
**Pain points:** Hard to interpret rationale strings quickly.  
**Opportunity:** Structured rationale parser view with tagged metadata chips.

### Stage 4: Inspect Metadata and Outcome

**What user is doing:** Compares classify response and provider-meta output side-by-side.  
**Thinking:** "Does this match expected selection layer and policy behavior?"  
**Feeling:** 🧐 Analytical.  
**Pain points:** Cross-referencing outputs is manual.  
**Opportunity:** Auto-compare panel (expected vs observed) with pass/fail markers.

### Stage 5: Decide and Share

**What user is doing:** Marks scenario pass/fail, exports payload + response snapshot for PR comments.  
**Thinking:** "Can another engineer replay this exactly?"  
**Feeling:** 🙂 Relieved when reproducible.  
**Pain points:** Repro details often incomplete.  
**Opportunity:** One-click “copy reproducible scenario” bundle.

### Stage 6: Regression Sweep

**What user is doing:** Runs saved scenario set (smoke matrix) before closeout.  
**Thinking:** "Did we regress prompt or proxy behavior elsewhere?"  
**Feeling:** 😊 Confident if matrix stays green.  
**Pain points:** Sequential manual reruns are slow.  
**Opportunity:** Batch-run queue with per-scenario status timeline.

## Journey risks

- Overloaded screen if all advanced fields shown at once.
- Misinterpretation of fallback behavior if rationale is not normalized.
- Accessibility debt if console is mouse-first and lacks focus hierarchy.

## Journey success indicators

- Users can configure valid scenarios without docs lookup.
- Fallback cause is immediately visible after execution.
- Scenario replay package is sufficient for another engineer to reproduce.
