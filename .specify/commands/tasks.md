---
name: tasks
summary: Generate an ordered, tests-first task list from plan.md.
---

You are running `/tasks`.

1. Run `.specify/scripts/bash/check-prerequisites.sh --for tasks`. Stop on failure.
2. Read `plan.md` (and the spec it points to).
3. Fill `tasks.md` from the template:
   - Group into phases: Setup, Tests first, Core, Integration, Polish.
   - Tests-first is mandatory (Article IV): every behavior gets a failing
     acceptance or contract test in Phase 2 before its implementation in Phase 3.
   - Each task names the exact file(s) it touches.
   - Mark `[P]` on tasks that are genuinely parallel (different files, no shared
     state). Everything else is sequential by dependency.
   - Add a Dependencies note for any ordering that isn't obvious.

Output: the tasks path and the count of tasks per phase. Do not start
implementing — that is `/implement`.
