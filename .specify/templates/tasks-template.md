# Tasks: [FEATURE NAME]

**Feature ID**: [###-short-slug]
**Plan**: ./plan.md

> Generated from `plan.md`. Rules:
> - Ordered by dependency; a task may start only when its predecessors are done.
> - `[P]` marks tasks that can run in parallel (different files, no shared state).
> - Tests-first: every behavior gets a failing test (Phase 2) before its code
>   (Phase 3). Per the constitution, a test must be seen to fail first.
> - Each task names the exact file(s) it creates or edits.

## Phase 1 — Setup

- [ ] T001 [P] [what + file path]
- [ ] T002 [what + file path]

## Phase 2 — Tests first (must fail before Phase 3)

- [ ] T010 [P] Acceptance test for S1 — [test file]
- [ ] T011 [P] Contract test for [contract] — [test file]

## Phase 3 — Core (make Phase 2 pass)

- [ ] T020 Implement FR-001 — [file]
- [ ] T021 Implement FR-002 — [file]

## Phase 4 — Integration

- [ ] T030 Wire into [pipeline/service] — [file]

## Phase 5 — Polish

- [ ] T040 [P] Logging + docs — [file]
- [ ] T041 [P] Update the HLD / README if behavior changed — [file]

## Dependencies

[State the ordering that isn't obvious, e.g. "T020 blocks T030; T010 and T011
are parallel."]

## Definition of done

- [ ] All acceptance + contract tests pass.
- [ ] Constitution Check still green (re-run at PR time).
- [ ] spec.md status set to Implemented.
