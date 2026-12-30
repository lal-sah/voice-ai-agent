"""Core reservation logic: querying, availability, and concurrency-safe booking.

Availability is synthetic by design — the source CSV has no real availability or
hours — but it behaves consistently: a slot's capacity is derived from the
restaurant's seating_capacity, and confirmed bookings consume it. Swap these
functions for a real provider (OpenTable/Resy) later without touching the agent.
"""
from __future__ import annotations

import uuid
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .config import settings
from .models import Booking, Restaurant


def today() -> date:
    return date.today()


def slot_capacity(restaurant: Restaurant) -> int:
    seats = restaurant.seating_capacity or settings.default_capacity
    return max(1, int(seats * settings.booking_capacity_factor))


def _booked_seats(session: Session, restaurant_id: str, d: date, slot: str) -> int:
    total = session.scalar(
        select(func.coalesce(func.sum(Booking.party_size), 0)).where(
            Booking.restaurant_id == restaurant_id,
            Booking.reservation_date == d,
            Booking.time_slot == slot,
            Booking.status == "confirmed",
        )
    )
    return int(total or 0)


def _acquire_slot_lock(session: Session, restaurant_id: str, d: date, slot: str) -> None:
    """On Postgres, take a transaction-scoped advisory lock so two concurrent
    book_table calls for the same slot cannot both pass the capacity check.
    No-op on SQLite (single-writer; fine for dev/tests)."""
    if session.bind.dialect.name == "postgresql":
        key = f"{restaurant_id}|{d.isoformat()}|{slot}"
        session.execute(select(func.pg_advisory_xact_lock(func.hashtext(key))))


def find_restaurants(session: Session, city: str, cuisine: str | None, limit: int):
    city_key = city.split(",")[0].strip().lower()
    base = select(Restaurant).where(func.lower(Restaurant.city) == city_key)
    if cuisine:
        base = base.where(func.lower(Restaurant.cuisine) == cuisine.strip().lower())

    rows = list(session.scalars(base))
    total = len(rows)

    cuisines_available: list[str] = []
    if not cuisine:
        cuisines_available = sorted({r.cuisine for r in rows if r.cuisine})

    # Rank by rating (desc, NULLs last), then review_count (desc).
    rows.sort(key=lambda r: (r.rating if r.rating is not None else -1.0,
                             r.review_count or 0), reverse=True)
    return total, cuisines_available, rows[:limit]


def get_restaurant(session: Session, restaurant_id: str) -> Restaurant | None:
    return session.get(Restaurant, restaurant_id)


def check_availability(session: Session, restaurant: Restaurant, party_size: int,
                       d: date, slot: str) -> tuple[bool, int]:
    cap = slot_capacity(restaurant)
    booked = _booked_seats(session, restaurant.restaurant_id, d, slot)
    remaining = cap - booked
    return (party_size <= remaining), max(0, remaining)


def book_table(session: Session, restaurant: Restaurant, party_size: int,
               guest_name: str, d: date, slot: str) -> tuple[bool, str | None, int, str]:
    """Returns (booked, confirmation_id, seats_remaining_after, message)."""
    _acquire_slot_lock(session, restaurant.restaurant_id, d, slot)

    cap = slot_capacity(restaurant)
    booked = _booked_seats(session, restaurant.restaurant_id, d, slot)
    remaining = cap - booked
    if party_size > remaining:
        session.rollback()
        return False, None, max(0, remaining), (
            f"Not enough room — only {max(0, remaining)} seats left at that time."
        )

    confirmation_id = "CONF-" + uuid.uuid4().hex[:8].upper()
    session.add(
        Booking(
            confirmation_id=confirmation_id,
            restaurant_id=restaurant.restaurant_id,
            guest_name=guest_name.strip(),
            party_size=party_size,
            reservation_date=d,
            time_slot=slot,
            status="confirmed",
        )
    )
    session.commit()
    return True, confirmation_id, remaining - party_size, "Booked."
