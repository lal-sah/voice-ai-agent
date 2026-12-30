"""Seed the restaurants table from the CSV, coercing types and blanks to NULL."""
from __future__ import annotations

import csv
import os

from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import settings
from .models import Restaurant


def _f(v: str | None) -> float | None:
    v = (v or "").strip()
    if v == "":
        return None
    try:
        return float(v)
    except ValueError:
        return None


def _i(v: str | None) -> int | None:
    f = _f(v)
    return int(f) if f is not None else None


def _b(v: str | None) -> bool | None:
    v = (v or "").strip().lower()
    if v in ("yes", "true", "1", "y"):
        return True
    if v in ("no", "false", "0", "n"):
        return False
    return None


def _split_location(loc: str | None) -> tuple[str | None, str | None]:
    if not loc:
        return None, None
    parts = [p.strip() for p in loc.split(",")]
    city = parts[0] if parts and parts[0] else None
    state = parts[1] if len(parts) > 1 and parts[1] else None
    return city, state


def seed_from_csv(session: Session, csv_path: str | None = None) -> int:
    """Insert rows from the CSV. Returns the number of rows inserted."""
    path = csv_path or settings.seed_csv_path
    if not os.path.exists(path):
        raise FileNotFoundError(f"Seed CSV not found at {path}")

    inserted = 0
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            city, state = _split_location(row.get("location"))
            session.add(
                Restaurant(
                    restaurant_id=row["restaurant_id"].strip(),
                    restaurant_name=(row.get("restaurant_name") or "").strip(),
                    location=(row.get("location") or "").strip() or None,
                    city=city,
                    state=state,
                    cuisine=(row.get("cuisine") or "").strip() or None,
                    price_range=(row.get("price_range") or "").strip() or None,
                    rating=_f(row.get("rating")),
                    review_count=_i(row.get("review_count")),
                    average_meal_price=_f(row.get("average_meal_price")),
                    seating_capacity=_i(row.get("seating_capacity")),
                    delivery_available=_b(row.get("delivery_available")),
                    opening_year=_i(row.get("opening_year")),
                    monthly_revenue=_f(row.get("monthly_revenue")),
                    operating_costs=_f(row.get("operating_costs")),
                )
            )
            inserted += 1
    session.commit()
    return inserted


def seed_if_empty(session: Session, csv_path: str | None = None) -> int:
    """Seed only when the table has no rows. Returns rows inserted (0 if already seeded)."""
    existing = session.scalar(select(Restaurant).limit(1))
    if existing is not None:
        return 0
    return seed_from_csv(session, csv_path)
