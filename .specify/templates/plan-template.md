# Implementation Plan: [FEATURE NAME]

**Feature ID**: [###-short-slug]
**Spec**: ./spec.md
**Created**: [DATE]

> HOW. This is where technology appears. Input: an approved, clarification-free
> `spec.md` plus the constitution. Output: enough design that `/tasks` can
> generate an ordered, testable task list.

## Technical context

- **Language / runtime**: [e.g. Python 3.12, Node 20]
- **Key dependencies**: [frameworks, SDKs, plugins]
- **Storage**: [db / files / none]
- **Testing**: [frameworks, how acceptance tests run without keys/mic]
- **Target runtime**: [Docker service | native macOS process | browser | cloud]
- **Provider impact**: [does this touch the STT/LLM/TTS pipeline? how does it
  stay single-code-path per Article II?]

## Constitution Check (gate)

Fill this BEFORE designing and again AFTER. List each principle and PASS / risk.

| Principle | Status | Note |
| --- | --- | --- |
| I Spec-first | PASS | spec approved, no open clarifications |
| II Provider-agnostic | | |
| III Tool-boundary integrity | | |
| IV Deterministic, testable core | | |
| V Local-first privacy | | |
| VI Observability & idempotency | | |

If any row is a risk, it must be removed in design or justified in Complexity
Tracking below. Do not proceed past a RISK that is neither.

## Architecture

[Components touched, how they interact, where this feature sits in the diagram.
A short list or an embedded sketch — not prose paragraphs.]

## Data model (if applicable)

[Entities -> fields -> types -> constraints. Migrations needed?]

## Contracts

[API request/response shapes, tool schemas, message formats. Link
`./contracts/` artifacts. Each contract gets a contract test.]

## Testing strategy

- **Acceptance** — how each spec scenario becomes an automated test.
- **Contract** — one test per contract, asserting shape and error cases.
- **No-keys guarantee** — how the core is tested without network, keys, or mic.

## Phases

1. **Setup** — scaffolding, fixtures, test harness.
2. **Tests first** — write failing acceptance + contract tests.
3. **Core** — make the tests pass.
4. **Integration** — wire into the pipeline / services.
5. **Polish** — logging, docs, cleanup.

## Complexity tracking

Record any constitution tension you are keeping, and why the simpler path was
rejected. An empty table is the goal.

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
