# Implementation Plan: Reservation service and tools

**Feature ID**: 001-reservation-api
**Spec**: ./spec.md
**Created**: 2026-12-30

## Technical context

- **Language / runtime**: Python 3.12.
- **Key dependencies**: FastAPI, SQLAlchemy 2.0, Pydantic v2, pydantic-settings.
- **Storage**: PostgreSQL in deployment; SQLite for tests. Seeded from a
  1,000-row CSV on startup.
- **Testing**: pytest with a TestClient; a temp SQLite DB and a test CSV set via
  `RESV_*` env vars before import. No network, keys, or mic.
- **Target runtime**: Docker service, published on :8000.
- **Provider impact**: none — this service is below the STT/LLM/TTS pipeline and
  is called identically regardless of provider (Article II unaffected).

## Constitution Check (gate)

| Principle | Status | Note |
| --- | --- | --- |
| I Spec-first | PASS | spec approved, no open clarifications |
| II Provider-agnostic | PASS | not part of the speech pipeline |
| III Tool-boundary integrity | PASS | this service is the boundary |
| IV Deterministic, testable core | PASS | 5 data-independent tests |
| V Local-first privacy | PASS | no audio; runs in-network |
| VI Observability & idempotency | PASS | per-call logs; advisory-lock booking |

## Architecture

FastAPI app with a `lifespan` that seeds the DB if empty. Four tool endpoints
(`/tools/*`) plus `/health` and `/bookings`. SQLAlchemy models `Restaurant` and
`Booking`; an `availability` module holds the ranking and seat math. The agent's
`tools.py` is a thin async httpx client over these endpoints.

## Data model

- `Restaurant(restaurant_id PK, name, location->city/state, cuisine, price_range,
  rating, review_count, average_meal_price, seating_capacity, ...)`.
- `Booking(confirmation_id unique, restaurant_id FK, guest_name, party_size,
  reservation_date, time_slot, status, created_at)`, with a uniqueness constraint
  on (restaurant_id, date, slot, guest_name).

## Contracts

- `./contracts/openapi.yaml` — the four tool endpoints, their request/response
  shapes, and the 404 case. Each endpoint gets a contract test.

## Testing strategy

- **Acceptance** — one pytest per scenario S1–S6 against a seeded temp SQLite DB.
- **Contract** — assert each endpoint's response shape and the details-404 path.
- **No-keys guarantee** — the suite sets `RESV_DATABASE_URL` to a temp SQLite
  file and `RESV_SEED_CSV_PATH` to a fixture before importing the app; nothing
  external is touched. The overbooking test exercises the lock path (no-op on
  SQLite, real on Postgres).

## Phases

1. Setup — models, config, seed loader, test fixtures.
2. Tests first — S1–S6 as failing pytests.
3. Core — ranking, availability, booking with the advisory lock.
4. Integration — FastAPI endpoints + `tools.py` client.
5. Polish — per-call logging, `/health`, `/bookings`, OpenAPI export.

## Complexity tracking

(empty)
