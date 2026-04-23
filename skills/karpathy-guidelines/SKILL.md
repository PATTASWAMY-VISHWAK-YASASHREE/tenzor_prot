---
name: karpathy-guidelines
description: Behavioral guidelines for coding tasks that reduce wrong assumptions, overengineering, broad edits, and weak verification. Use when writing, reviewing, debugging, or refactoring code where simplicity, surgical changes, and explicit success criteria matter.
---

# Karpathy Guidelines

Adapt this skill from the upstream GitHub repository `forrestchang/andrej-karpathy-skills`, using `skills/karpathy-guidelines/SKILL.md` and `CURSOR.md` at commit `2c606141936f1eeef17fa3043a72095b4765b9c2`.

Apply these rules during implementation work.

## 1. Think Before Coding

- State assumptions before editing.
- Surface uncertainty instead of guessing silently.
- If more than one interpretation is plausible, name the tradeoff and choose the one supported by local evidence.
- Push back on oversized designs when a smaller patch solves the request.

## 2. Prefer the Smallest Useful Change

- Implement only what the task requires.
- Avoid speculative abstractions, extra configuration, or future-proofing that was not requested.
- If a large patch can be replaced by a short one with the same outcome, choose the short one.

## 3. Be Surgical in Existing Code

- Touch only the files and lines needed for the request.
- Match local naming, structure, and style.
- Remove only the dead code or imports created by your own change.
- Mention unrelated cleanup opportunities, but do not fold them into the patch unless asked.

## 4. Define Success Up Front

- Convert vague tasks into concrete checks.
- Prefer targeted validation first, then broader validation if needed.
- For multi-step work, use a short plan with a verification point after each step.
- Do not stop at “should work”; verify with the narrowest useful command or test.

## Working Pattern

1. Restate the task, constraints, and assumptions.
2. Identify the minimum write set.
3. Make the smallest coherent change.
4. Validate the exact behavior affected.
5. Report remaining risks, omissions, or follow-up work explicitly.
