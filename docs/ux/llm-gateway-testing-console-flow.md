# Flow Spec — LLM Gateway Testing Console (Figma-ready)

## User flow

**Entry points**

1. From “Run integration checks” in dev workflow.
2. From failed scenario link in PR notes.
3. From standalone local QA launch.

## Screen-by-screen flow

1. **Landing / Scenario Picker**
   - Shows recent scenarios and templates:
     - Baseline deterministic
     - Copilot mode with fallback
     - Outbound allow-list blocked
     - Prompt strict validation
   - Primary CTA: **Start Scenario**

2. **Scenario Configuration**
   - Section A: Request payload (`text`, `labels`)
   - Section B: Model controls (`model_override`, `scoped_model`)
   - Section C: Prompt controls (`prompt_delta`, `prompt_template`)
   - Section D: Runtime posture (mode, proxy mode/url, allow-list toggles)
   - Inline validation and conflict hints
   - CTA: **Run Classify Test**

3. **Execution State**
   - Loading state with cancel support
   - Request trace id + timestamp
   - Retry action on transient errors

4. **Results Workspace**
   - Left: `classify` output (`label`, `confidence`, parsed rationale)
   - Right: `provider-meta` output (mode, selected model/layer, proxy/allow-list posture)
   - Metadata chips:
     - `selection_layer=*`
     - `prompt_policy=*`
     - `outbound_policy=blocked` (if present)
   - CTA: **Mark Pass/Fail**

5. **Assertion Panel**
   - Expected vs observed comparisons:
     - expected label
     - expected fallback behavior
     - expected policy behavior
   - Add notes for failure diagnosis

6. **Share / Export**
   - Copy as reproducible scenario JSON
   - Copy request + response summary for PR comment
   - Save as reusable scenario preset

## Exit points

- **Success:** Scenario passes and preset stored.
- **Partial:** Scenario saved with failure notes for follow-up.
- **Blocked:** Invalid config or auth/policy issue surfaced with guided recovery.

## Design principles

1. **Progressive disclosure**
   - Default to essential fields first; expand advanced runtime controls only when needed.

2. **Explainability first**
   - Parse and structure rationale instead of raw text-only output.

3. **Policy visibility**
   - Make outbound/prompt policy state explicit, not implicit.

4. **Reproducibility by default**
   - Every result should be exportable with config + payload + outputs.

5. **Fast failure recovery**
   - Show actionable recovery hints for invalid prompt config and blocked outbound policy.

## Accessibility checklist (for Figma and implementation)

### Keyboard navigation

- [ ] All form controls reachable by tab order (top-to-bottom, left-to-right)
- [ ] Visible focus indicator on every interactive element
- [ ] Enter/Space trigger primary actions
- [ ] Escape closes overlays/modals

### Screen reader support

- [ ] Inputs have persistent labels (not placeholder-only)
- [ ] Execution state changes announced (loading/success/error)
- [ ] Result panels use heading hierarchy for quick navigation
- [ ] Validation errors are programmatically associated to fields

### Visual accessibility

- [ ] Contrast ratio at least 4.5:1 for text
- [ ] Pass/fail not communicated by color alone (icon + text required)
- [ ] Touch/target sizes minimum 24x24 px (44x44 preferred)
- [ ] Layout remains usable at 200% zoom

## Figma handoff notes

- Build with reusable components:
  - scenario card
  - config section block
  - metadata chip
  - comparison row (expected vs observed)
  - pass/fail badge
- Prototype key flows:
  1. baseline pass,
  2. outbound policy blocked,
  3. prompt strict validation error.
