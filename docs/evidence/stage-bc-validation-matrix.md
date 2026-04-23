# Stage BC Validation Matrix (Planned vs Actual)

## Evidence basis

- Planned stage/gate protocol: `docs\master-prompt-autonomous-team.md:78-101,140-148`
- Executed Stage BC + ABC validation run: `mcp_tool_output\terminal_009_stage_bc_abc_validation.txt:1-78`
- Executed Stage A + AB prerequisite validation run: `mcp_tool_output\terminal_010_stage_a_ab_validation.txt:1-23`
- Sprint evidence index: `docs\sprints\sprint-1.md:39-52`

## Planned vs Actual Gate Matrix

| Gate | Planned requirement | Actual command executed | Exact observed outcome | Status | Evidence |
|---|---|---|---|---|---|
| A standalone prerequisite | Stage A must pass standalone checks before downstream bundles. | `.\.venv\Scripts\python -m pytest -q tests/test_contracts.py tests/test_session_service.py` | `6 passed, 1 warning in 0.30s`; `ExitCode: 0` | ✅ Pass | `docs\master-prompt-autonomous-team.md:72-77`; `mcp_tool_output\terminal_010_stage_a_ab_validation.txt:1-11` |
| AB prerequisite | Stage B flow requires A+B integration verification before C. | `.\.venv\Scripts\python -m pytest -q tests/test_contracts.py tests/test_session_service.py tests/test_service_endpoint_contracts.py` | `10 passed, 1 warning in 0.28s`; `ExitCode: 0` | ✅ Pass | `docs\master-prompt-autonomous-team.md:82-85`; `mcp_tool_output\terminal_010_stage_a_ab_validation.txt:13-23` |
| B standalone | Stage B must pass B-alone test/verify gates. | `.\.venv\Scripts\python -m pytest -q tests/test_service_endpoint_contracts.py` | `4 passed, 1 warning in 0.35s`; `ExitCode: 0` | ✅ Pass | `docs\master-prompt-autonomous-team.md:80-81`; `mcp_tool_output\terminal_009_stage_bc_abc_validation.txt:1-11` |
| C standalone | Stage C must pass C-alone test/verify gates. | `.\.venv\Scripts\python -m pytest -q tests/test_agent_governance.py` | `3 passed, 1 warning in 0.27s`; `ExitCode: 0` | ✅ Pass | `docs\master-prompt-autonomous-team.md:88-89`; `mcp_tool_output\terminal_009_stage_bc_abc_validation.txt:13-23` |
| BC integration | Stage C must pass B+C integration test/verify. | `.\.venv\Scripts\python -m pytest -q tests/test_service_endpoint_contracts.py tests/test_agent_governance.py` | `7 passed, 1 warning in 0.30s`; `ExitCode: 0` | ✅ Pass | `docs\master-prompt-autonomous-team.md:90-91`; `mcp_tool_output\terminal_009_stage_bc_abc_validation.txt:25-35` |
| ABC cumulative | Stage C must pass A+B+C integration test/verify before D. | `.\.venv\Scripts\python -m pytest -q tests/test_contracts.py tests/test_session_service.py tests/test_service_endpoint_contracts.py tests/test_agent_governance.py` | `13 passed, 1 warning in 0.33s`; `ExitCode: 0` | ✅ Pass | `docs\master-prompt-autonomous-team.md:92-94,100`; `mcp_tool_output\terminal_009_stage_bc_abc_validation.txt:37-47` |
| Mandatory quality gate: Ruff | Must run and pass `ruff check contracts services tests scripts`. | `.\.venv\Scripts\python -m ruff check contracts services tests scripts` | `All checks passed!`; `ExitCode: 0` | ✅ Pass | `docs\master-prompt-autonomous-team.md:141-143`; `mcp_tool_output\terminal_009_stage_bc_abc_validation.txt:49-52` |
| Mandatory quality gate: Mypy | Must run and pass `mypy contracts services tests`. | `.\.venv\Scripts\python -m mypy contracts services tests` | `Success: no issues found in 28 source files`; `ExitCode: 0` | ✅ Pass | `docs\master-prompt-autonomous-team.md:141-144`; `mcp_tool_output\terminal_009_stage_bc_abc_validation.txt:54-57` |
| Mandatory quality gate: Pytest | Must run and pass `pytest -q`. | `.\.venv\Scripts\python -m pytest -q` | `13 passed, 1 warning in 0.32s`; `ExitCode: 0` | ✅ Pass | `docs\master-prompt-autonomous-team.md:141-145`; `mcp_tool_output\terminal_009_stage_bc_abc_validation.txt:59-69` |
| Mandatory quality gate: Bandit | Must run and pass `bandit -q -r contracts services scripts`. | `.\.venv\Scripts\python -m bandit -q -r contracts services scripts` | `ExitCode: 0` | ✅ Pass | `docs\master-prompt-autonomous-team.md:141-146`; `mcp_tool_output\terminal_009_stage_bc_abc_validation.txt:71-73` |
| Mandatory quality gate: Pip-audit | Must run and pass `pip-audit -r requirements.txt`. | `.\.venv\Scripts\python -m pip_audit -r requirements.txt` | `No known vulnerabilities found`; `ExitCode: 0` | ✅ Pass | `docs\master-prompt-autonomous-team.md:141-147`; `mcp_tool_output\terminal_009_stage_bc_abc_validation.txt:75-78` |
| Stage-transition sign-off evidence | Shepherd Governor sign-off is required before progression and for completion. | N/A (no explicit sign-off command/artifact in inspected evidence set) | Not observed in inspected stage logs/evidence list. | ⚠️ Gap | `docs\master-prompt-autonomous-team.md:123,167`; `docs\sprints\sprint-1.md:39-52`; `mcp_tool_output\terminal_009_stage_bc_abc_validation.txt:1-78` |

## BC Outcome

- BC technical gates are observed as passing (`B standalone`, `C standalone`, `BC integration`) with exit code 0 in executed logs.
- Mandatory validation gates are observed as passing with exact command outputs and exit code 0.
- Remaining evidence gap: explicit stage-transition sign-off artifact is not observed in inspected evidence.
