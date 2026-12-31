---
name: clarify
summary: Resolve every [NEEDS CLARIFICATION] in the current spec, by asking.
---

You are running `/clarify`.

1. Find the current feature spec (branch name or newest under `specs/`).
2. Collect every `[NEEDS CLARIFICATION: ...]` marker.
3. Ask the user each question — grouped, specific, with a recommended default
   where there is a sensible one. Do not answer them yourself from assumption;
   these are decisions the user owns.
4. When answered, replace each marker inline with the decision, in the spec's
   own words (still WHAT/WHY, no tech).
5. Re-scan. The spec is "Clarified" only when zero markers remain. Update the
   Status line.

Never proceed to `/plan` while a marker remains — `setup-plan.sh` will refuse
anyway. Output: confirmation that the spec is clarification-free, or the list of
questions still open.
