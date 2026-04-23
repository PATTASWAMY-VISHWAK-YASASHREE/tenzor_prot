# Sprint 4 — Hardening and Compliance Closure Planning

**Sprint Window:** 2026-06-28 to 2026-07-18  
**Sprint Theme:** deterministic hardening closure and compliance evidence consolidation  
**Status:** In progress

## Sprint Goal

Close hardening carryover from Sprint 3 with roadmap-parity gates and measurable closure criteria before implementation promotion.

## Evidence Freshness Rule

Evidence used for SP4 go/no-go decisions is valid only if **both** conditions are met:
1. Evidence artifact is generated within the last **14 calendar days** of decision date.
2. Evidence artifact timestamp is newer than the latest commit touching `services/`, `contracts/`, or `tests/` that affects the same control area.

If either condition fails, the associated check is stale and must be rerun before status promotion.

## Backlog (SP4-001..SP4-010) — Atomic Execution Sequence

| Seq | ID | Item | Atomic Outcome / Acceptance Criteria | Status |
|---|---|---|---|---|
| 1 | SP4-001 | Sprint 4 scope, timeline, and freshness lock | Sprint board finalized; freshness rule documented; all SP4 IDs sequenced without overlap. | Planned |
| 2 | SP4-002 | Cross-sprint dependency gate map | Dependencies from Sprint 1/2/3 + retest evidence captured with explicit impact statements. | Planned |
| 3 | SP4-003 | Revised hardening/compliance implementation plan | `plan/feature-hardening-compliance-1.md` updated with template integrity and atomic task criteria. | Planned |
| 4 | SP4-004 | Security pen-test planning and closure gate | Pen-test scope + severity rubric documented; closure gate defined: Critical=0 and High=0 open findings. | Planned |
| 5 | SP4-005 | Negative-path and resilience criteria lock | Deterministic negative-path matrix and resilience checks documented with measurable expected behavior. | Planned |
| 6 | SP4-006 | 10K concurrent load-test gate definition | Target fixed at 10K concurrent with pass/fail thresholds (latency/error/saturation) documented. | Planned |
| 7 | SP4-007 | Dependency revalidation and retest traceability | Retest chain (`ruff`, `mypy`, `pytest`, `bandit`, `pip-audit`) linked to Sprint 4 gates and freshness rule. | Planned |
| 8 | SP4-008 | Compliance evidence package and sign-off prerequisites | Manifest + RBI V-CIP / DPDP mapping checklist + approver path documented. | Planned |
| 9 | SP4-009 | Gap audit parity and decision paths | Gap audit includes Red parity rows for missing roadmap items and deterministic decision paths. | Planned |
| 10 | SP4-010 | Go/No-Go protocol with hard/soft blocker split and fraud tuning outputs | Hard/soft blockers separated; fraud tuning output acceptance criteria and escalation path documented. | Planned |

## Risk Remediation Mapping (SP4 Execution Order)

This subsection maps the top items from `docs/evidence/security-risk-scan-latest.md` (**Prioritized Remediation Todo List**) into Sprint 4 execution order.

| SP4 Exec Order | Risk Item ID | Priority | Why this order | Planned Sprint 4 owner lane | Exit check linkage |
|---|---|---|---|---|---|
| 1 | RR-001 | P1 | Foundation control: endpoint authentication must land first to reduce immediate unauthorized access exposure across all services. | API platform + service owners | SP4-004 security closure gate, SP4-010 go/no-go |
| 2 | RR-002 | P2 | Object-level authorization closes active IDOR risk on session data after boundary auth is in place. | Session service owner | SP4-004 security closure gate |
| 3 | RR-003 | P3 | Abuse throttling limits brute-force/cost amplification once identity context exists from RR-001. | Gateway/SRE | SP4-005 resilience criteria, SP4-010 blocker evaluation |
| 4 | RR-004 | P4 | Payload size caps harden compute endpoints against DoS vectors and support resilience baselines. | STT/CV owners | SP4-005 resilience criteria, SP4-006 load-test gate |
| 5 | RR-005 | P5 | Bounded durable storage reduces memory/retention risk and improves long-run operational stability. | Data platform + session/offer owners | SP4-005 resilience criteria, SP4-009 gap-audit parity |
| 6 | RR-006 | P6 | Dependency hygiene cleanup finalizes tooling risk and strengthens release pipeline controls. | DevEx/CI owner | SP4-007 retest traceability |

### SP4 Risk Remediation Execution Notes

1. RR-001 and RR-002 are treated as **hard security blockers** and must be complete before considering conditional go decisions.  
2. RR-003 and RR-004 are required before finalizing 10K and resilience evidence due direct availability/abuse impact.  
3. RR-005 may run partially in parallel with RR-003/RR-004 design work, but closure evidence should be sequenced after primary access-control fixes.  
4. RR-006 must be completed before final compliance evidence packaging so dependency-audit snapshots are fresh and gate-valid.

## Explicit Dependencies from Sprint 1, Sprint 2, Sprint 3, and Retest Evidence

| Dependency ID | Prerequisite | Sprint 4 impact |
|---|---|---|
| DEP-S1-001 | Sprint 1 SP1-007 full quality chain passed (`ruff`, `mypy`, `pytest`, `bandit`, `pip-audit`) | Sprint 4 closure must preserve baseline quality/security posture |
| DEP-S1-002 | Sprint 1 SP1-008..SP1-010 endpoint and governance baselines (`stt`, `cv`, `risk`, `offer`) | Hardening checks use these stable API contracts as baseline |
| DEP-S2-001 | Sprint 2 SP2-004..SP2-007 scaffolds/stubs/contracts/tests completed | Sprint 4 hardening reuses deterministic intelligence-layer contract assumptions |
| DEP-S2-002 | Sprint 2 SP2-010 validation run completed (`terminal_013_sprint2_scaffold_validation.txt`) | Sprint 4 evidence chain must preserve Sprint 2 validation continuity |
| DEP-S3-001 | Sprint 3 SP3-004..SP3-010 implementation/remediation/validation completed | Sprint 4 starts from Sprint 3 closure and deferred hardening |
| DEP-S3-002 | Sprint 3 gap audit deferred hardening items (`docs/evidence/sprint-3-gap-audit.md`) | Sprint 4 must disposition each carryover as closed/deferred with rationale |
| DEP-RT-001 | Full retest evidence success (`mcp_tool_output/terminal_016_full_retest_validation.txt`) | Sprint 4 closure must maintain or improve this baseline |
| DEP-RM-001 | Roadmap Phase 4 hardening criteria (`MarkdownFile.md`, section 18.1) | Sprint 4 board must explicitly satisfy 10K load, pen-test closure, and fraud tuning parity |

## Evidence Targets Matrix

| Backlog ID | Evidence target | Validation command or check | Planned artifact path |
|---|---|---|---|
| SP4-001 | Scope + sequencing + freshness rule locked | File review for sequence and freshness clauses | `docs/sprints/sprint-4.md` |
| SP4-002 | Dependency map includes Sprint 1/2/3 + retest + roadmap parity source | Dependency table cross-check | `docs/sprints/sprint-4.md` |
| SP4-003 | Template-compliant revised plan with atomic tasks | Front matter + sections 1..8 + atomic acceptance checks | `plan/feature-hardening-compliance-1.md` |
| SP4-004 | Pen-test scope and closure gate defined | Severity and closure criteria review (Critical/High open = fail) | `plan/feature-hardening-compliance-1.md`, `docs/evidence/sprint-4-gap-audit.md` |
| SP4-005 | Negative-path/resilience matrix defined | Deterministic scenario and expected-outcome checklist | `plan/feature-hardening-compliance-1.md` |
| SP4-006 | 10K concurrent gate criteria defined | Target and thresholds present with pass/fail decision field | `plan/feature-hardening-compliance-1.md`, `docs/evidence/sprint-4-gap-audit.md` |
| SP4-007 | Retest chain + freshness dependency linked | Command-chain + artifact date recency check | `docs/sprints/sprint-4.md`, `mcp_tool_output/terminal_016_full_retest_validation.txt` |
| SP4-008 | Compliance package manifest and sign-off prerequisites defined | Checklist completeness review (RBI V-CIP + DPDP + approvers) | `docs/evidence/sprint-4-gap-audit.md` |
| SP4-009 | Gap audit has Red parity rows and decision paths | Red-row presence + decision-path completeness check | `docs/evidence/sprint-4-gap-audit.md` |
| SP4-010 | Hard/soft blocker split and fraud tuning outputs defined | Go/no-go table + fraud output criteria review | `docs/sprints/sprint-4.md`, `plan/feature-hardening-compliance-1.md` |

## Go / No-Go Decision Split

### Hard Blockers (No-Go if any open)

| Blocker ID | Condition | Decision Rule |
|---|---|---|
| HB-001 | Any open Critical or High pen-test finding | Automatic No-Go |
| HB-002 | 10K concurrent load test target not met | Automatic No-Go |
| HB-003 | Mandatory compliance mapping incomplete (RBI V-CIP / DPDP) | Automatic No-Go |
| HB-004 | Fraud tuning output bundle missing required metrics/threshold disposition | Automatic No-Go |
| HB-005 | Evidence freshness rule violated for any hard-gate artifact | Automatic No-Go |

### Soft Blockers (Conditional Go with risk acceptance)

| Blocker ID | Condition | Conditional Go Requirement |
|---|---|---|
| SB-001 | Open Medium/Low pen-test findings | Risk acceptance note, owner, and due date recorded |
| SB-002 | Non-critical observability coverage gap | Mitigation plan and completion date approved |
| SB-003 | Documentation packaging minor incompleteness | Tracked follow-up item with accountable owner |
| SB-004 | Non-regulatory resilience test gaps | Approved remediation sprint slot and monitoring guardrail |

## Exit Criteria

1. `plan/feature-hardening-compliance-1.md` preserves template sections 1..8 and contains atomic measurable tasks, including roadmap parity controls.
2. Backlog rows `SP4-001`..`SP4-010` are atomic and sequenced in execution order.
3. Hard/soft blocker split and explicit go/no-go decision rules are published.
4. Evidence freshness rule is defined and referenced by go/no-go decisions.
5. `docs/evidence/sprint-4-gap-audit.md` contains explicit Red rows for roadmap parity gaps with decision paths.
6. Documentation-only change boundary is preserved.

## Handoff Notes

- Sprint 4 implementation todos must attach fresh execution evidence under `mcp_tool_output/` and update SP4 statuses from Planned to Done only after gates pass.
- Any parity item not met must remain Red with explicit defer/close decision in the gap audit before release recommendation.
