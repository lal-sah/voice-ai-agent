<!--
Sync Impact Report
- Version: 1.0.0 -> 1.1.0 (feature 004: dialog brain is now provider-swappable)
- Amended: Runtime Constraints — the LLM is no longer fixed to a cloud provider;
  any OpenAI-compatible, tool-capable model (cloud or self-hosted) is valid.
  Supersedes spec 003 FR-006. Article II (provider-agnostic) unchanged.
- Version: 0.0.0 -> 1.0.0 (initial ratification)
- Principles defined: I Spec-first delivery, II Provider-agnostic pipeline,
  III Tool-boundary integrity, IV Deterministic, testable core,
  V Local-first privacy option, VI Observability & idempotency
- Added sections: Runtime Constraints, Development Workflow, Governance
- Templates requiring updates: spec-template.md (OK), plan-template.md (OK,
  Constitution Check gate), tasks-template.md (OK, tests-first ordering)
- Follow-up TODOs: none
-->

# Annapurna Voice Reservation Agent — Constitution

This constitution governs how the voice reservation agent is specified, planned,
built, and changed. It is the top authority for the repository: when any spec,
plan, task, or review conflicts with it, the constitution wins. Principles are
non-negotiable; everything else is guidance.

## Core Principles

### I. Spec-first delivery (NON-NEGOTIABLE)
Every behavioral change starts as an approved `spec.md`, not as code. A spec
states WHAT and WHY in language a non-engineer can check; it names no libraries,
frameworks, or APIs. No `plan.md` is written before the spec is free of
`[NEEDS CLARIFICATION]` markers, and no implementation task runs before a plan
exists. Code that has no spec is a defect, not a feature.

### II. Provider-agnostic pipeline (NON-NEGOTIABLE)
Speech-to-text, the LLM, and text-to-speech are addressed through one
OpenAI-compatible interface. A provider is selected by configuration
(`STT_PROVIDER`, `TTS_PROVIDER`), never by a code fork: cloud and local paths
differ only by `base_url`. A change that adds a second code path for a second
provider violates this article; extend the configuration instead.

### III. Tool-boundary integrity (NON-NEGOTIABLE)
The agent states only facts returned by the reservation tools. It never invents
restaurants, availability, prices, or confirmation numbers. A table is booked
only after the caller explicitly confirms the specific restaurant, party size,
date, and slot. Resolving a spoken name to a `restaurant_id` uses the last
tool result, never a guess.

### IV. Deterministic, testable core
The reservation logic — ranking, availability, booking, overbooking prevention —
is deterministic and covered by tests that need no network, API keys, or
microphone. These tests are data-independent: they assert behavior against
whatever data is seeded, never against a hardcoded row. A spec for this layer
is not done until its acceptance criteria are expressible as such tests.

### V. Local-first privacy option
The system must support a mode in which caller audio never leaves the machine:
speech-to-text and text-to-speech run on-device and only text reaches the LLM.
Any feature that makes on-device operation impossible requires an explicit,
spec-level decision recording why.

### VI. Observability & idempotency
Every tool call is logged. Booking is idempotent under contention: concurrent
callers cannot overbook one slot (enforced by a database-level lock). A feature
that writes reservations without this guarantee is incomplete.

## Runtime Constraints

- All three stages (STT, LLM, TTS) are provider-swappable by configuration. The
  dialog brain may be a cloud GPT-class model or a self-hosted, tool-capable model
  (e.g. via Ollama); whatever is chosen MUST support function calling.
- On Apple Silicon, GPU-bound speech models run natively (no container), because
  Docker on macOS has no Metal access. Stateless, GPU-free services run in Docker.
- Dev credentials (LiveKit dev keys, open CORS, default Postgres password) are
  placeholders. A deployment reachable by anyone else must replace all three.
- Transport is browser WebRTC via self-hosted LiveKit. No telephony is in scope
  unless a spec adds it.

## Development Workflow

The lifecycle is: `/constitution` -> `/specify` -> `/clarify` -> `/plan` ->
`/tasks` -> `/analyze` -> `/implement`. Each stage consumes the previous stage's
artifact and the constitution.

- A plan must pass a Constitution Check gate before and after its design step;
  any violation is either removed or recorded in a Complexity Tracking table with
  justification.
- Tasks are ordered tests-first: an acceptance test for a behavior is written and
  seen to fail before the code that satisfies it.
- Pull requests state which spec they implement and show the Constitution Check
  passing. A reviewer may block a PR solely for drifting from its spec.

## Governance

This constitution supersedes other process docs. Amendments are proposed as a PR
that edits this file, states the rationale, and updates the Sync Impact Report
comment at the top. Versioning is semantic:

- MAJOR: a principle is removed or redefined in a backward-incompatible way.
- MINOR: a principle or section is added, or materially expanded.
- PATCH: wording, typo, or non-semantic clarification.

Compliance is reviewed at every `/plan` (the Constitution Check) and every
`/analyze`. Complexity that violates a principle must be justified in writing or
removed; "it was easier" is not a justification.

**Version**: 1.1.0 | **Ratified**: 2026-12-30 | **Last amended**: 2026-12-30
