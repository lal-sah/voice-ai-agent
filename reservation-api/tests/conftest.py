"""Test fixtures: point the app at a throwaway SQLite DB seeded from the real CSV.

Env must be set BEFORE importing the app, because Settings is read at import time.
"""
from __future__ import annotations

import os
import pathlib
import tempfile

import pytest

_REPO = pathlib.Path(__file__).resolve().parents[2]
_CSV = _REPO / "data" / "restaurants.csv"
_DB = pathlib.Path(tempfile.gettempdir()) / "resv_test.db"

os.environ["RESV_DATABASE_URL"] = f"sqlite:///{_DB}"
os.environ["RESV_SEED_CSV_PATH"] = str(_CSV)
os.environ["RESV_SEED_ON_STARTUP"] = "true"


@pytest.fixture(scope="session")
def client():
    if _DB.exists():
        _DB.unlink()
    from fastapi.testclient import TestClient

    from app.main import app  # imported here so env above is in effect

    with TestClient(app) as c:  # triggers startup (create tables + seed)
        yield c
    if _DB.exists():
        _DB.unlink()


@pytest.fixture(scope="session")
def sample(client):
    """Pick a real seeded restaurant to drive data-independent assertions."""
    from sqlalchemy import select

    from app.db import SessionLocal
    from app.models import Restaurant

    with SessionLocal() as s:
        r = s.scalars(
            select(Restaurant).where(Restaurant.city.is_not(None),
                                     Restaurant.cuisine.is_not(None)).limit(1)
        ).first()
    assert r is not None
    return {"id": r.restaurant_id, "city": r.city, "cuisine": r.cuisine}
