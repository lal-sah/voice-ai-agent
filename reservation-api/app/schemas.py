"""Pydantic request/response models for the tool endpoints."""
from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


# ---- requests ----
class FindRestaurantsReq(BaseModel):
    city: str = Field(..., description="City the caller is in, e.g. 'Austin' or 'Austin, TX'.")
    cuisine: str | None = Field(None, description="Optional cuisine filter, e.g. 'Japanese'.")
    limit: int = Field(8, ge=1, le=25)


class RestaurantDetailsReq(BaseModel):
    restaurant_id: str


class CheckAvailabilityReq(BaseModel):
    restaurant_id: str
    party_size: int = Field(..., ge=1, le=50)
    reservation_date: date | None = None
    time_slot: str | None = Field(None, description="e.g. '19:00'. Defaults to the house dinner slot.")


class BookTableReq(BaseModel):
    restaurant_id: str
    party_size: int = Field(..., ge=1, le=50)
    guest_name: str
    reservation_date: date | None = None
    time_slot: str | None = None


# ---- responses ----
class RestaurantSummary(BaseModel):
    restaurant_id: str
    restaurant_name: str
    cuisine: str | None = None
    rating: float | None = None
    review_count: int | None = None
    average_meal_price: float | None = None
    price_range: str | None = None


class FindRestaurantsResp(BaseModel):
    city: str
    cuisine: str | None
    total: int
    cuisines_available: list[str] = []
    restaurants: list[RestaurantSummary] = []


class RestaurantDetailsResp(RestaurantSummary):
    location: str | None = None
    seating_capacity: int | None = None
    delivery_available: bool | None = None
    opening_year: int | None = None


class AvailabilityResp(BaseModel):
    available: bool
    restaurant_id: str
    restaurant_name: str
    party_size: int
    reservation_date: date
    time_slot: str
    seats_remaining: int
    message: str


class BookingResp(BaseModel):
    booked: bool
    confirmation_id: str | None = None
    restaurant_id: str
    restaurant_name: str
    party_size: int
    reservation_date: date
    time_slot: str
    message: str
