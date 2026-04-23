# GitHub Branch Protection Matrix (2026-04-24)

## Task classification

- Category: CI/CD and rollout
- Objective: Add an enforceable branch-protection recommendation matrix mapped to active workflow check names.

## Official skills selected and loaded

- `create-github-action-workflow-specification`
- `devops-rollout-plan`
- `create-implementation-plan`

## Main branch policy matrix

| Policy control | Recommended value | Implementation artifact |
|---|---|---|
| Require pull request before merge | Enabled | `.github/rulesets/main-branch-protection.json` (`pull_request` rule) |
| Minimum approvals | `1` | `.github/rulesets/main-branch-protection.json` (`required_approving_review_count`) |
| Dismiss stale approvals | Enabled | `.github/rulesets/main-branch-protection.json` (`dismiss_stale_reviews_on_push`) |
| Require review thread resolution | Enabled | `.github/rulesets/main-branch-protection.json` (`required_review_thread_resolution`) |
| Require up-to-date branch before merge | Enabled | `.github/rulesets/main-branch-protection.json` (`strict_required_status_checks_policy`) |
| Block force pushes | Enabled | `.github/rulesets/main-branch-protection.json` (`non_fast_forward`) |
| Block branch deletion | Enabled | `.github/rulesets/main-branch-protection.json` (`deletion`) |

## Required status checks mapped to workflows

| Workflow file | Job/check context to require |
|---|---|
| `.github/workflows/quality-gates.yml` | `Quality gate status` |
| `.github/workflows/codeql-analysis.yml` | `Analyze (python)` |
| `.github/workflows/dependency-review.yml` | `Dependency review` |
| `.github/workflows/secret-scan.yml` | `Secret scan (TruffleHog)` |

## Enforcement options

### Option A: Automated (recommended)

```powershell
.\scripts\apply_main_branch_ruleset.ps1 -Owner "PATTASWAMY-VISHWAK-YASASHREE" -Repository "tenzor_prot"
```

### Option B: Dry-run preview

```powershell
.\scripts\apply_main_branch_ruleset.ps1 -Owner "PATTASWAMY-VISHWAK-YASASHREE" -Repository "tenzor_prot" -DryRun
```

### Option C: GitHub UI manual setup

1. Open repository **Settings → Rules → Rulesets**.
2. Create a branch ruleset for `refs/heads/main`.
3. Enable pull-request requirements and set approval count to `1`.
4. Enable required status checks and add all four contexts listed above.
5. Enable protections for non-fast-forward and deletion.

## Validation checklist

1. Open a test PR to `main`.
2. Confirm all required checks appear as pending and must pass before merge.
3. Confirm direct push to `main` is blocked for non-bypass actors.
4. Confirm force-push to `main` is blocked.
