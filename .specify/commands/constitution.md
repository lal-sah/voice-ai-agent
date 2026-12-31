---
name: constitution
summary: Create or amend the project constitution.
---

You are running `/constitution`.

1. Read `.specify/memory/constitution.md` if it exists.
2. With the user, add, remove, or reword principles. Keep principles
   non-negotiable and testable; move guidance that isn't a hard rule into the
   workflow or runtime sections.
3. On any change:
   - Bump the version semantically (MAJOR = principle removed/redefined
     incompatibly; MINOR = principle/section added or expanded; PATCH = wording).
   - Update the Sync Impact Report comment at the top of the file.
   - Update the Ratified / Last amended dates.
4. Check the templates (`spec-template.md`, `plan-template.md`,
   `tasks-template.md`) still reflect the principles; flag any that need edits.

Output: the new version number and a one-line changelog. The constitution is the
top authority — if a change conflicts with existing specs, say so.
