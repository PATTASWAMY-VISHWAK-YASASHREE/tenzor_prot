# Testing Guidelines

This file applies to everything under `tests/`.

- Use `pytest` conventions consistently: `test_<area>.py` files and focused test functions.
- Keep tests deterministic, isolated, and free of real network calls or non-repeatable model behavior.
- Prefer contract-level and behavior-level assertions over implementation-detail coupling.
- When an endpoint, policy, or contract changes, add both positive and negative-path coverage where applicable.
- Reuse shared fixtures and environment defaults from `tests/conftest.py` instead of duplicating setup logic.

