---
name: specify
summary: Turn a feature description into an approved spec.md (WHAT/WHY only).
---

You are running the `/specify` stage of spec-driven development for the Annapurna
voice reservation agent.

Input: a short feature description (the user's argument).

Steps:
1. Run `.specify/scripts/bash/create-new-feature.sh "<description>"`. It prints the
   path to a new `specs/<NNN>-<slug>/spec.md` seeded from the template (and
   creates a feature branch in a git repo).
2. Read `.specify/memory/constitution.md`. The spec must align with every
   principle; note tensions explicitly.
3. Fill the spec from the template. Rules:
   - WHAT and WHY only — no languages, frameworks, endpoints, or file names.
   - Every user scenario is Given/When/Then so it can become a test.
   - Number functional requirements `FR-###`; each must be testable.
   - Mark every genuine unknown `[NEEDS CLARIFICATION: question]` instead of
     guessing. Do not invent behavior to look complete.
4. Do NOT write plan.md or tasks.md. Stop after the spec.

Output: the path to the spec and a one-line summary of open clarifications (if
any). If any remain, tell the user to run `/clarify` next.
