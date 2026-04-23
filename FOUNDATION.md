# Project Foundation (Phase 0)

## What I understood from your architecture document

The project is a **video-first, agentic AI loan onboarding platform** with strict BFSI compliance needs:

- Multi-agent orchestration (LangGraph + specialist agents)
- Real-time STT + CV + risk + offer generation pipeline
- Event-driven architecture (Kafka), strong auditability, and policy controls
- High security/compliance baseline (RBI V-CIP, DPDP, zero-trust, immutable audit trails)

## Foundation goal achieved in this repo

This repo now has a **practical local foundation** to start implementation quickly:

- Python virtual environment bootstrap (`scripts/setup.ps1`)
- Core dependencies (`requirements.txt`)
- Dev/quality dependencies (`requirements-dev.txt`)
- Optional heavy AI/ML dependencies (`requirements-ai.txt`)
- Environment placeholders (`.env`, `.env.example`)
- Basic verification script (`scripts/verify_setup.ps1`)

## Why these dependency groups

- `requirements.txt`: service/runtime + agent orchestration + data + observability
- `requirements-dev.txt`: linting, typing, testing, security checks
- `requirements-ai.txt`: model-heavy extras (install only when needed)

This split keeps setup fast while allowing AI modules to be added on demand.

## Next implementation-ready moves

1. Create bounded-context service folders (`session`, `stt`, `cv`, `risk`, `offer`, `audit`).
2. Define event contracts (Pydantic models) and Kafka topic naming constants.
3. Scaffold LangGraph orchestrator with typed state transitions.
4. Add API contract stubs for `/v1/sessions`, `/v1/stt/transcribe`, `/v1/offers/generate`.
5. Add CI checks for `ruff`, `mypy`, `pytest`, `pip-audit`.

## Security note

`.env` was created with placeholders only. Replace all `CHANGE_ME` values before connecting real services.
