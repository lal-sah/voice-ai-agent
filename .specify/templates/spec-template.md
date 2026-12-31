# Feature Specification: [FEATURE NAME]

**Feature ID**: [###-short-slug]
**Status**: Draft | Clarified | Planned | Implemented
**Created**: [DATE]
**Owner**: [NAME]

> WHAT and WHY only. No tech stack, no libraries, no endpoints, no file names.
> If you cannot describe it without naming a technology, the decision belongs in
> `plan.md`, not here. Mark every unknown with `[NEEDS CLARIFICATION: question]`
> rather than guessing — an unresolved marker blocks `/plan`.

## Summary

[One paragraph: what this feature lets a user do and why it matters. The first
sentence is the point.]

## User scenarios (acceptance)

Write each scenario as Given / When / Then so it can become a test.

- **S1** — Given [state], when [the user does X], then [observable result].
- **S2** — Given [state], when [edge case], then [result].

## Functional requirements

Number every requirement `FR-###`. Each must be testable and unambiguous.

- **FR-001** The system MUST [capability].
- **FR-002** The system MUST [capability].
- **FR-003** The system MUST NOT [prohibited behavior].

## Key entities (if data is involved)

- **[Entity]** — what it represents; the attributes that matter to this feature
  (described, not typed — no column types here).

## Constitution alignment

Name the articles this feature touches and how it honors them. Call out any
tension (e.g. a feature that strains the local-first option) so `/plan` can
resolve it.

## Out of scope

- [Explicitly excluded, so reviewers don't assume it.]

## Open questions

- `[NEEDS CLARIFICATION: ...]` — list every unresolved decision. `/clarify`
  turns these into answers; none may remain before `/plan`.

## Acceptance criteria (definition of done)

- [ ] Every FR has at least one passing acceptance test.
- [ ] No `[NEEDS CLARIFICATION]` markers remain.
- [ ] Behavior matches the user scenarios above.
