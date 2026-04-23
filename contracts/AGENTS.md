# Contract Guidelines

This file applies to everything under `contracts/`.

- Treat contract changes as public interface changes for the rest of the repo.
- Prefer additive evolution over breaking renames or deletions; if you must break a contract, update every consumer and test in the same change.
- Keep event names, payload fields, and model names explicit and stable.
- Use typed Pydantic models for shared payloads and avoid embedding service-specific implementation details here.
- When adding or changing contracts, update affected tests in `tests/` and any service code that emits or consumes the models.

