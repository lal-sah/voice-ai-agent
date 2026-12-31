# Feature Specification: Agent conversation flow

**Feature ID**: 002-agent-conversation
**Status**: Implemented
**Created**: 2026-12-30
**Owner**: Annapurna team

## Summary

The agent, "Annapurna", holds a spoken conversation that takes a caller from
hello to a booked table, following a fixed script. It must sound natural and be
interruptible, must only ever state facts the reservation tools returned, and
must book a table only when the caller has explicitly agreed to the specific
details.

## User scenarios (acceptance)

- **S1** — Given a new call, when it connects, then the agent greets as Annapurna
  and asks what to call the caller, and thereafter uses that name.
- **S2** — Given the caller has given a city, when the agent responds, then it
  states how many restaurants are nearby and which cuisines are available, using
  only the tool result.
- **S3** — Given the caller picks a cuisine, when the agent responds, then it
  reads the options ranked by rating, each with rating, review count, and average
  price.
- **S4** — Given the caller picks a restaurant by spoken name, when the agent
  acts, then it resolves that name to the id from the last results, not a guess;
  if the name is ambiguous or absent, it asks again.
- **S5** — Given a chosen restaurant and party size, when the agent checks
  availability, then it reports the tool's verdict without embellishment.
- **S6** — Given availability, when the agent is ready to book, then it restates
  restaurant, party size, date, and slot and books only after the caller says yes.
- **S7** — Given the agent is speaking, when the caller starts talking, then the
  agent stops and listens (barge-in).

## Functional requirements

- **FR-001** The agent MUST follow the scripted order: greet -> name -> city ->
  count+cuisines -> cuisine -> ranked options -> restaurant -> party size ->
  availability -> confirm -> book.
- **FR-002** The agent MUST state only facts returned by the tools; it MUST NOT
  invent restaurants, ratings, prices, availability, or confirmation numbers.
- **FR-003** The agent MUST resolve a spoken restaurant name to a
  `restaurant_id` from the most recent find result.
- **FR-004** The agent MUST call `book_table` only after the caller explicitly
  confirms the specific restaurant, party size, date, and slot.
- **FR-005** The agent MUST support interruption: a caller speaking over the
  agent stops its speech and captures the new input.
- **FR-006** The agent MUST decide turn boundaries from voice activity plus a
  semantic end-of-turn signal, not a fixed timeout alone.
- **FR-007** On a tool error, the agent MUST tell the caller it could not do that
  and offer to retry or change course, never fabricate a result.

## Key entities

- **Dialog state** — the caller's name, the current city, the last find result
  (so names resolve to ids), the chosen restaurant, party size, date, and slot.
- **Turn** — one caller utterance and the agent's response, produced by the
  speech-to-text -> LLM(tools) -> text-to-speech loop.

## Constitution alignment

- Article III (tool-boundary integrity): FR-002/003/004 are this article made
  concrete.
- Article II (provider-agnostic): the dialog logic is identical whether STT/TTS
  are cloud or local; it sees only text and tool results.
- Article V (local-first): the dialog brain receives text only, so audio can stay
  on-device.

## Out of scope

- Multi-party calls, hold/transfer, or changing an existing booking.
- Languages other than English for turn detection.

## Open questions

- None. (Resolved: the booking confirmation must be explicit and specific;
  implicit "sure, whatever" does not satisfy FR-004.)

## Acceptance criteria (definition of done)

- [x] The scripted order is followed end to end.
- [x] No fabricated facts; names resolve to real ids; booking needs explicit yes.
- [x] Barge-in works.
