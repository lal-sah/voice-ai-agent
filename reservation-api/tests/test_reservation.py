"""End-to-end tests for the reservation tools. Data-independent: every expected
value is derived from the API's own responses, so they pass on any seed CSV."""
from __future__ import annotations


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_find_lists_cuisines_then_filters(client, sample):
    # No cuisine -> count + distinct cuisines for the city.
    r = client.post("/tools/find_restaurants", json={"city": sample["city"]}).json()
    assert r["total"] >= 1
    assert sample["cuisine"] in r["cuisines_available"]

    # With cuisine -> ranked list, highest rating first (NULLs last).
    r2 = client.post(
        "/tools/find_restaurants",
        json={"city": sample["city"], "cuisine": sample["cuisine"], "limit": 10},
    ).json()
    assert r2["total"] >= 1
    ratings = [x["rating"] for x in r2["restaurants"] if x["rating"] is not None]
    assert ratings == sorted(ratings, reverse=True)
    assert all(x["cuisine"] == sample["cuisine"] for x in r2["restaurants"])


def test_details(client, sample):
    r = client.post("/tools/restaurant_details", json={"restaurant_id": sample["id"]}).json()
    assert r["restaurant_id"] == sample["id"]

    missing = client.post("/tools/restaurant_details", json={"restaurant_id": "NOPE-0000"})
    assert missing.status_code == 404


def test_availability_then_book(client, sample):
    body = {"restaurant_id": sample["id"], "party_size": 2, "time_slot": "19:00"}
    av = client.post("/tools/check_availability", json=body).json()
    assert av["available"] is True
    assert av["seats_remaining"] >= 2

    book = client.post(
        "/tools/book_table",
        json={**body, "guest_name": "Lal"},
    ).json()
    assert book["booked"] is True
    assert book["confirmation_id"].startswith("CONF-")

    # It shows up in the bookings list.
    confs = [b["confirmation_id"] for b in client.get("/bookings").json()]
    assert book["confirmation_id"] in confs


def test_overbooking_is_blocked(client, sample):
    # Use a dedicated future-ish slot so other tests don't interfere.
    slot = "21:30"
    body = {"restaurant_id": sample["id"], "time_slot": slot}

    av = client.post("/tools/check_availability", json={**body, "party_size": 1}).json()
    remaining = av["seats_remaining"]
    assert remaining >= 1

    # Fill the slot exactly.
    fill = client.post(
        "/tools/book_table",
        json={**body, "party_size": remaining, "guest_name": "BigParty"},
    ).json()
    assert fill["booked"] is True

    # One more seat must now be refused (capacity enforced).
    over = client.post(
        "/tools/book_table",
        json={**body, "party_size": 1, "guest_name": "OneMore"},
    ).json()
    assert over["booked"] is False
    assert "room" in over["message"].lower() or "no table" in over["message"].lower()
