---
name: implement
summary: Execute tasks.md in order, tests-first, honoring the constitution.
---

You are running `/implement`.

1. Run `.specify/scripts/bash/check-prerequisites.sh --for implement`. Stop on failure.
2. Read `tasks.md`, `plan.md`, `spec.md`, and the constitution.
3. Execute tasks in order:
   - Respect dependencies; run `[P]` tasks together only when safe.
   - Phase 2 before Phase 3: write each test and SEE IT FAIL before writing the
     code that makes it pass (Article IV). Do not write code for a behavior whose
     test does not yet exist and fail.
   - After each code task, run the relevant tests; do not advance on red.
   - Never invent reservation data or book without explicit confirmation in the
     behavior being built (Article III).
4. When all tasks pass:
   - Set the spec Status to Implemented.
   - Re-run the Constitution Check and include it in the PR description, naming
     the spec this PR implements.
   - Update the HLD / README if observable behavior changed.

Output: a summary of what was built, test results, and the final Constitution
Check.
