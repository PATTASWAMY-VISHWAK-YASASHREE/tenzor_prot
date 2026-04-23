# Script Guidelines

This file applies to everything under `scripts/`.

- Prefer PowerShell-first workflows because this repository is operated from Windows.
- Keep scripts idempotent where practical and safe to rerun from the repository root.
- Use explicit paths and validate targets before any recursive or destructive action.
- Keep setup, verification, and utility scripts aligned with the commands documented in `AGENTS.md` and `README.md`.
- Avoid hidden side effects; scripts should do one clear job and fail loudly when prerequisites are missing.

