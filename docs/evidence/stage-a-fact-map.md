# Stage A and Stage AB Fact Map

## Observed

1. **Stage A has a required standalone gate sequence**: implement A, test A, verify A, then mark complete.  
   Evidence: `docs\master-prompt-autonomous-team.md:72-77`
2. **Stage B requires A+B integration checks before progression**: after B-alone checks, test and verify A+B, then allow next stage.  
   Evidence: `docs\master-prompt-autonomous-team.md:78-85`
3. **AB is an explicit verification target** in the required output format and transition governance.  
   Evidence: `docs\master-prompt-autonomous-team.md:123,157,167`
4. **Session event type validation is enum-based in implementation and negative-tested in suite**.  
   Evidence: `services\session\app\main.py:19-21`; `tests\test_session_service.py:62-72`
5. **STT/CV/Risk/Offer contract endpoints are implemented and asserted by tests**.  
   Evidence: `services\stt\app\main.py:50-64`; `services\cv\app\main.py:49-63`; `services\risk\app\main.py:47-61`; `services\offer\app\main.py:51-67`; `tests\test_service_endpoint_contracts.py:14-83`
6. **Latest captured aggregate test run reports full pass** (`13 passed, 1 warning`).  
   Evidence: `mcp_tool_output\terminal_008_sprint1_endpoint_governance.txt:10-18`

## Inferred

1. **Stage AB readiness requires both standalone behavior and integration evidence**, because Stage B explicitly requires B-alone plus A+B checks.  
   Evidence: `docs\master-prompt-autonomous-team.md:80-84`
2. **Current repository contains concrete Stage A baseline evidence** for session validation and domain endpoint contracts.  
   Evidence: `tests\test_session_service.py:62-72`; `tests\test_service_endpoint_contracts.py:14-83`; `mcp_tool_output\terminal_008_sprint1_endpoint_governance.txt:10-18`
3. **Verification ownership and implementation ownership are split**: Shepherd Governor governs progression checks; Engineering Team is documented owner in sprint spike artifact.  
   Evidence: `docs\master-prompt-autonomous-team.md:45-52,123`; `docs\spikes\architecture-sprint1-contract-security-baseline-spike.md:9`

## Unknown

1. **No explicit Stage AB sign-off record is visible in the Sprint 1 evidence list** (evidence list exists, but does not show a named AB sign-off artifact).  
   Evidence: `docs\sprints\sprint-1.md:39-52`; `docs\master-prompt-autonomous-team.md:123,167`
2. **No explicitly named A+B integration test case is visible in current test files inspected** (tests shown are service-contract and session-focused).  
   Evidence: `tests\test_service_endpoint_contracts.py:14-83`; `tests\test_session_service.py:10-72`; `docs\master-prompt-autonomous-team.md:82-83`
