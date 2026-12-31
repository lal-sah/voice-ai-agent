---
name: plan
summary: Produce plan.md (HOW) from an approved spec + the constitution.
---

You are running `/plan`.

1. Run `.specify/scripts/bash/check-prerequisites.sh --for plan`. If it fails
   (missing or unclarified spec), stop and tell the user.
2. Run `.specify/scripts/bash/setup-plan.sh` to seed `plan.md` (and a
   `tasks.md` stub) in the current feature dir.
3. Read the spec and `.specify/memory/constitution.md`.
4. Fill `plan.md`:
   - Technical context: language, runtime, dependencies, storage, testing,
     target runtime (Docker service / native macOS / browser / cloud), and the
     provider impact (how it stays one code path per Article II).
   - Constitution Check: fill the gate table BEFORE designing. Any RISK must be
     removed in design or recorded in Complexity Tracking with justification.
     Re-fill the table AFTER the design is written.
   - Architecture, data model, contracts (write contract artifacts under
     `./contracts/`), testing strategy (including the no-keys/no-mic guarantee),
     and phases.
5. Do NOT expand tasks here — that is `/tasks`.

Output: the plan path and the Constitution Check result (green, or the list of
tracked complexities).
