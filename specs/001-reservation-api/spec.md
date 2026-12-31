# Feature Specification: Reservation service and tools

**Feature ID**: 001-reservation-api
**Status**: Implemented
**Created**: 2026-12-30
**Owner**: Annapurna team

## Summary

The reservation service is the agent's source of truth about restaurants and
bookings. It answers four questions — which restaurants exist for a city and
cuisine, the details of one, whether a table is free, and a request to book —
and it is the only place the agent gets facts. It must behave identically whether
driven by voice or by a direct caller, and it must never let two parties take the
same seats.

## User scenarios (acceptance)

- **S1** — Given a seeded city, when the agent asks for restaurants there without
  a cuisine, then the service returns the total count and the list of cuisines
  available in that city.
- **S2** — Given a city and a cuisine, when the agent asks for restaurants, then
  the service returns a list ranked by rating (then review count), each with
  rating, review count, and average meal price.
- **S3** — Given a known restaurant id, when details are requested, then the
  service returns that restaurant; given an unknown id, it returns a not-found
  error, not an empty success.
- **S4** — Given a restaurant with capacity, when availability is checked for a
  party size and slot, then the service reports whether the party fits given
  existing bookings.
- **S5** — Given an available slot, when a booking is confirmed, then a
  confirmation id is returned and the seats are consumed.
- **S6** — Given a slot at capacity, when two bookings are attempted at once,
  then at most one succeeds; the other is refused as full.

## Functional requirements

- **FR-001** The service MUST list, for a city, the restaurant count and the set
  of cuisines present.
- **FR-002** The service MUST, for a city and cuisine, return restaurants ranked
  by rating descending, ties broken by review count descending, nulls last.
- **FR-003** Each listed restaurant MUST carry a stable id, name, rating, review
  count, and average meal price.
- **FR-004** The service MUST return full details for a valid id and a not-found
  error for an invalid one.
- **FR-005** The service MUST report availability for a given restaurant, party
  size, and time slot, accounting for seats already booked.
- **FR-006** The service MUST create a booking only for an available slot and
  return a unique confirmation id.
- **FR-007** The service MUST NOT allow a slot to be booked beyond its modeled
  capacity, even under concurrent requests.
- **FR-008** The service MUST log every tool invocation.
- **FR-009** The core MUST be testable with no network access, API keys, or
  microphone.

## Key entities

- **Restaurant** — a dining option in a city: name, city, cuisine, price range,
  rating, review count, average meal price, seating capacity.
- **Booking** — a held reservation: the restaurant, guest name, party size, date,
  time slot, status, and a confirmation id.
- **Slot availability** — a derived view: a restaurant's modeled seats for a date
  and slot, minus seats already consumed by confirmed bookings.

## Constitution alignment

- Article III (tool-boundary integrity): this service IS the boundary; it returns
  only real seeded data and real booking results.
- Article IV (deterministic, testable core): ranking, availability, and booking
  are deterministic and covered by data-independent tests.
- Article VI (observability & idempotency): every call logged; booking is safe
  under contention.

## Out of scope

- Real-world availability or hours (modeled synthetically — see 003).
- Integration with OpenTable / Resy.
- Payment or contact details.

## Open questions

- None. (Resolved: availability is modeled as capacity x a load factor; the
  factor and default capacity are configuration, not spec.)

## Acceptance criteria (definition of done)

- [x] Every FR has a passing test.
- [x] No `[NEEDS CLARIFICATION]` markers remain.
- [x] find/rank/filter, details+404, availability, booking, and overbooking all
  behave per the scenarios.
