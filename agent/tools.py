"""Thin async client over the reservation API. The agent's function tools call
these; keeping HTTP here makes the tools trivial to unit-test and the API
swappable (e.g. for a real OpenTable/Resy backend) without touching the agent.
"""
from __future__ import annotations

import os

import httpx

RESERVATION_API_URL = os.getenv("RESERVATION_API_URL", "http://reservation-api:8000")
_TIMEOUT = httpx.Timeout(10.0)


async def _post(path: str, payload: dict) -> dict:
    async with httpx.AsyncClient(base_url=RESERVATION_API_URL, timeout=_TIMEOUT) as c:
        resp = await c.post(path, json=payload)
        resp.raise_for_status()
        return resp.json()


async def find_restaurants(city: str, cuisine: str | None = None, limit: int = 8) -> dict:
    return await _post("/tools/find_restaurants",
                       {"city": city, "cuisine": cuisine, "limit": limit})


async def restaurant_details(restaurant_id: str) -> dict:
    return await _post("/tools/restaurant_details", {"restaurant_id": restaurant_id})


async def check_availability(restaurant_id: str, party_size: int,
                             time_slot: str | None = None,
                             reservation_date: str | None = None) -> dict:
    payload = {"restaurant_id": restaurant_id, "party_size": party_size}
    if time_slot:
        payload["time_slot"] = time_slot
    if reservation_date:
        payload["reservation_date"] = reservation_date
    return await _post("/tools/check_availability", payload)


async def book_table(restaurant_id: str, party_size: int, guest_name: str,
                     time_slot: str | None = None,
                     reservation_date: str | None = None) -> dict:
    payload = {"restaurant_id": restaurant_id, "party_size": party_size,
               "guest_name": guest_name}
    if time_slot:
        payload["time_slot"] = time_slot
    if reservation_date:
        payload["reservation_date"] = reservation_date
    return await _post("/tools/book_table", payload)
