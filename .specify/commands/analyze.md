---
name: analyze
summary: Cross-check spec, plan, and tasks for drift and constitution violations.
---

You are running `/analyze` — a read-only audit before implementation.

1. Read the current `spec.md`, `plan.md`, `tasks.md`, and
   `.specify/memory/constitution.md`.
2. Check and report, as a short findings list (most severe first):
   - Coverage: every `FR-###` maps to at least one task and one test. Flag any
     requirement with no task, and any task with no requirement.
   - Scenario coverage: every Given/When/Then scenario has an acceptance test task.
   - Constitution: re-run the gate. Flag any violation not recorded in Complexity
     Tracking.
   - Tests-first: flag any Phase 3 task whose test is missing from Phase 2.
   - Drift: flag anything in the plan or tasks that the spec does not justify
     (scope creep), and anything the spec requires that the plan omits.
3. Make NO edits. Output findings and a go / no-go recommendation for
   `/implement`.
