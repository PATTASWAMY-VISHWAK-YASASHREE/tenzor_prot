---
title: "Quality Full-Code Retest/Re-Audit Baseline Spike"
category: "Architecture & Design"
status: "🔴 Not Started"
priority: "High"
timebox: "1 day"
created: 2026-04-18
updated: 2026-04-18
owner: "Engineering Team"
tags: ["technical-spike", "architecture-design", "quality", "retest"]
---

# Quality Full-Code Retest/Re-Audit Baseline Spike

## Summary

**Spike Objective:** Define and execute a deterministic full-code retest/re-audit workflow for the current sprint baseline so quality and security posture are measured consistently.

**Why This Matters:** Sprint decisions and sign-off quality depend on reproducible, repo-native evidence from linting, typing, tests, static security scans, and dependency vulnerability checks.

**Timebox:** 1 day

**Decision Deadline:** Before sprint baseline closure and any new feature merge approval.

## Research Question(s)

**Primary Question:** What is the exact, deterministic command sequence and pass/fail criteria required to validate full-code quality for the current sprint baseline?

**Secondary Questions:**

- Which repository paths should be included for each quality/security tool to align with CI behavior?
- What ordering of checks minimizes rework and shortens feedback loops?
- What constitutes “baseline accepted” vs “baseline requires remediation”?

## Investigation Plan

### Research Tasks

- [ ] Confirm command set and target paths from repository CI workflow.
- [ ] Run deterministic validation sequence locally in clean environment.
- [ ] Capture outcomes (pass/fail, key failure signatures, timestamps).
- [ ] Verify rerun reproducibility without command changes.
- [ ] Document findings and recommendation for sprint baseline gate.

### Success Criteria

**This spike is complete when:**

- [ ] A single deterministic command set is documented and executable.
- [ ] Command ordering and gating rules are explicit and unambiguous.
- [ ] Clear recommendation documented for baseline sign-off.
- [ ] Follow-up remediation actions are defined for any failed gate.

## Technical Context

**Related Components:** `.github/workflows/quality-gates.yml`, `contracts/`, `services/`, `tests/`, `scripts/`, `requirements.txt`, `requirements-dev.txt`

**Dependencies:** Sprint baseline quality gate decision, release-readiness review, follow-up implementation/remediation tasks.

**Constraints:** Must match repo-native tooling and path scope; must be deterministic, repeatable, and actionable; no ad-hoc tool substitutions.

## Research Findings

### Investigation Results

Deterministic validation command set (aligned with repository quality workflow):

1. `python -m pip install --upgrade pip`
2. `pip install -r requirements.txt`
3. `pip install -r requirements-dev.txt`
4. `ruff check contracts services tests scripts`
5. `mypy contracts services tests`
6. `pytest -q`
7. `bandit -q -r contracts services scripts`
8. `pip-audit -r requirements.txt`

Deterministic gating rule:

- Baseline is **accepted** only when all commands exit with status code `0`.
- Baseline **needs work** when any command fails; remediation must target failing gate(s) and full sequence must be rerun.

Recommended execution order rationale:

- Run fast/static checks (`ruff`, `mypy`) before heavier test/security checks to shorten failure feedback loop.
- Keep `pip-audit` in the same sequence as final dependency risk gate to match CI expectations.

### Prototype/Testing Notes

Planned deterministic execution block:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt
ruff check contracts services tests scripts
mypy contracts services tests
pytest -q
bandit -q -r contracts services scripts
pip-audit -r requirements.txt
```

Evidence capture requirements:

- Record execution date/time, tool versions, and exit codes.
- Preserve terminal output for failed commands in sprint artifacts.
- Re-run full sequence after fixes to confirm baseline stability.

### External Resources

- Repository quality workflow: `.github/workflows/quality-gates.yml`
- Ruff documentation: https://docs.astral.sh/ruff/
- Mypy documentation: https://mypy.readthedocs.io/
- Pytest documentation: https://docs.pytest.org/
- Bandit documentation: https://bandit.readthedocs.io/
- pip-audit documentation: https://pypi.org/project/pip-audit/

## Decision

### Recommendation

Adopt the documented eight-step validation sequence as the mandatory full-code retest/re-audit gate for the current sprint baseline, using unchanged paths and command arguments.

### Rationale

This approach is deterministic, aligned with existing CI behavior, and produces consistent quality/security evidence suitable for sprint closure decisions.

### Implementation Notes

- Execute from repository root.
- Do not alter tool targets during baseline audit runs.
- Treat any non-zero exit as a blocker until resolved and revalidated.

### Follow-up Actions

- [ ] Execute the full command sequence and capture outputs for sprint baseline artifact.
- [ ] Create remediation tickets for each failing gate (if any).
- [ ] Update architecture/quality documents with final baseline outcome.
- [ ] Create implementation tasks for unresolved quality/security debt.

## Status History

| Date       | Status         | Notes |
| ---------- | -------------- | ----- |
| 2026-04-18 | 🔴 Not Started | Spike created and scoped for full-code retest/re-audit baseline |
| 2026-04-18 | 🟡 In Progress | Deterministic command set and gate criteria documented |
| 2026-04-18 | 🟢 Complete    | Pending execution evidence and baseline sign-off publication |

---

_Last updated: 2026-04-18 by Engineering Team_
