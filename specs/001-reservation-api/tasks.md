# Tasks: Reservation service and tools

**Feature ID**: 001-reservation-api
**Plan**: ./plan.md

## Phase 1 — Setup

- [x] T001 [P] Settings via pydantic-settings — reservation-api/app/config.py
- [x] T002 [P] SQLAlchemy engine/session + Base — reservation-api/app/db.py
- [x] T003 Models Restaurant + Booking — reservation-api/app/models.py
- [x] T004 CSV seed loader (coerce blanks/bools, split location) — reservation-api/app/seed.py
- [x] T005 [P] Test fixtures: temp SQLite + test CSV — reservation-api/tests/conftest.py

## Phase 2 — Tests first (fail before Phase 3)

- [x] T010 [P] S1/S2 find lists cuisines then ranks — tests/test_reservation.py
- [x] T011 [P] S3 details + 404 — tests/test_reservation.py
- [x] T012 [P] S4/S5 availability then book — tests/test_reservation.py
- [x] T013 [P] S6 overbooking is blocked — tests/test_reservation.py

## Phase 3 — Core (make Phase 2 pass)

- [x] T020 Ranking + city/cuisine filter (FR-001..003) — reservation-api/app/availability.py
- [x] T021 get_restaurant + not-found (FR-004) — reservation-api/app/availability.py
- [x] T022 slot capacity + booked-seats (FR-005) — reservation-api/app/availability.py
- [x] T023 book_table with advisory lock (FR-006,007) — reservation-api/app/availability.py

## Phase 4 — Integration

- [x] T030 FastAPI endpoints /tools/*, /health, /bookings (FR-008) — reservation-api/app/main.py
- [x] T031 Async httpx client for the agent — agent/tools.py

## Phase 5 — Polish

- [x] T040 [P] Per-call logging — reservation-api/app/main.py
- [x] T041 [P] Pydantic schemas for all tools — reservation-api/app/schemas.py

## Dependencies

T003 blocks T004/T020; T020-023 block T030; T010-013 (Phase 2) precede T020-023.
All of Phase 2 is parallel; T001/T002/T005 are parallel.

## Definition of done

- [x] All acceptance + contract tests pass (5 pytest tests green).
- [x] Constitution Check green.
- [x] spec.md status = Implemented.
