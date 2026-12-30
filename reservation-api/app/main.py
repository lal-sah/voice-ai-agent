"""FastAPI reservation service — the tool backend the voice agent calls.

Endpoints map 1:1 to the agent's function tools:
  POST /tools/find_restaurants
  POST /tools/restaurant_details
  POST /tools/check_availability
  POST /tools/book_table
Plus /health and /bookings (for review/debugging).
"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import availability as av
from .config import settings
from .db import Base, SessionLocal, engine, get_session
from .models import Booking
from .schemas import (
    AvailabilityResp,
    BookingResp,
    BookTableReq,
    CheckAvailabilityReq,
    FindRestaurantsReq,
    FindRestaurantsResp,
    RestaurantDetailsReq,
    RestaurantDetailsResp,
    RestaurantSummary,
)
from .seed import seed_if_empty

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("reservation-api")

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    if settings.seed_on_startup:
        with SessionLocal() as s:
            n = seed_if_empty(s)
            if n:
                log.info("Seeded %d restaurants from %s", n, settings.seed_csv_path)
    yield


app = FastAPI(title="Reservation API", version="1.0.0", lifespan=lifespan)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


def _summary(r) -> RestaurantSummary:
    return RestaurantSummary(
        restaurant_id=r.restaurant_id,
        restaurant_name=r.restaurant_name,
        cuisine=r.cuisine,
        rating=r.rating,
        review_count=r.review_count,
        average_meal_price=r.average_meal_price,
        price_range=r.price_range,
    )


@app.post("/tools/find_restaurants", response_model=FindRestaurantsResp)
def find_restaurants(req: FindRestaurantsReq, s: Session = Depends(get_session)) -> FindRestaurantsResp:
    total, cuisines, rows = av.find_restaurants(s, req.city, req.cuisine, req.limit)
    log.info("find_restaurants city=%s cuisine=%s -> total=%d", req.city, req.cuisine, total)
    return FindRestaurantsResp(
        city=req.city,
        cuisine=req.cuisine,
        total=total,
        cuisines_available=cuisines,
        restaurants=[_summary(r) for r in rows],
    )


@app.post("/tools/restaurant_details", response_model=RestaurantDetailsResp)
def restaurant_details(req: RestaurantDetailsReq, s: Session = Depends(get_session)) -> RestaurantDetailsResp:
    r = av.get_restaurant(s, req.restaurant_id)
    if r is None:
        raise HTTPException(status_code=404, detail="restaurant not found")
    return RestaurantDetailsResp(
        restaurant_id=r.restaurant_id,
        restaurant_name=r.restaurant_name,
        cuisine=r.cuisine,
        rating=r.rating,
        review_count=r.review_count,
        average_meal_price=r.average_meal_price,
        price_range=r.price_range,
        location=r.location,
        seating_capacity=r.seating_capacity,
        delivery_available=r.delivery_available,
        opening_year=r.opening_year,
    )


@app.post("/tools/check_availability", response_model=AvailabilityResp)
def check_availability(req: CheckAvailabilityReq, s: Session = Depends(get_session)) -> AvailabilityResp:
    r = av.get_restaurant(s, req.restaurant_id)
    if r is None:
        raise HTTPException(status_code=404, detail="restaurant not found")
    d = req.reservation_date or av.today()
    slot = req.time_slot or settings.default_time_slot
    ok, remaining = av.check_availability(s, r, req.party_size, d, slot)
    msg = (
        f"A table for {req.party_size} is available at {r.restaurant_name} on {d} at {slot}."
        if ok else
        f"Sorry, no table for {req.party_size} at {r.restaurant_name} on {d} at {slot} — "
        f"{remaining} seats left."
    )
    log.info("check_availability %s party=%d %s %s -> %s", r.restaurant_id, req.party_size, d, slot, ok)
    return AvailabilityResp(
        available=ok, restaurant_id=r.restaurant_id, restaurant_name=r.restaurant_name,
        party_size=req.party_size, reservation_date=d, time_slot=slot,
        seats_remaining=remaining, message=msg,
    )


@app.post("/tools/book_table", response_model=BookingResp)
def book_table(req: BookTableReq, s: Session = Depends(get_session)) -> BookingResp:
    r = av.get_restaurant(s, req.restaurant_id)
    if r is None:
        raise HTTPException(status_code=404, detail="restaurant not found")
    d = req.reservation_date or av.today()
    slot = req.time_slot or settings.default_time_slot
    booked, conf, _remaining, msg = av.book_table(s, r, req.party_size, req.guest_name, d, slot)
    log.info("book_table %s party=%d guest=%s -> %s (%s)", r.restaurant_id, req.party_size,
             req.guest_name, booked, conf)
    human = (
        f"Booked a table for {req.party_size} at {r.restaurant_name} on {d} at {slot}. "
        f"Your confirmation is {conf}." if booked else msg
    )
    return BookingResp(
        booked=booked, confirmation_id=conf, restaurant_id=r.restaurant_id,
        restaurant_name=r.restaurant_name, party_size=req.party_size,
        reservation_date=d, time_slot=slot, message=human,
    )


@app.get("/bookings")
def list_bookings(s: Session = Depends(get_session)) -> list[dict]:
    rows = s.scalars(select(Booking).order_by(Booking.created_at.desc())).all()
    return [
        {
            "confirmation_id": b.confirmation_id,
            "restaurant_id": b.restaurant_id,
            "guest_name": b.guest_name,
            "party_size": b.party_size,
            "reservation_date": str(b.reservation_date),
            "time_slot": b.time_slot,
            "status": b.status,
        }
        for b in rows
    ]
