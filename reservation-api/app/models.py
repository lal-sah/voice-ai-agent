"""ORM models: restaurants (seeded from CSV) and bookings."""
from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    restaurant_id: Mapped[str] = mapped_column(String, primary_key=True)
    restaurant_name: Mapped[str] = mapped_column(String, index=True)
    location: Mapped[str | None] = mapped_column(String)
    city: Mapped[str | None] = mapped_column(String, index=True)       # derived from location
    state: Mapped[str | None] = mapped_column(String)                  # derived from location
    cuisine: Mapped[str | None] = mapped_column(String, index=True)
    price_range: Mapped[str | None] = mapped_column(String)
    rating: Mapped[float | None] = mapped_column(Float)
    review_count: Mapped[int | None] = mapped_column(Integer)
    average_meal_price: Mapped[float | None] = mapped_column(Float)
    seating_capacity: Mapped[int | None] = mapped_column(Integer)
    delivery_available: Mapped[bool | None] = mapped_column()
    opening_year: Mapped[int | None] = mapped_column(Integer)
    monthly_revenue: Mapped[float | None] = mapped_column(Float)
    operating_costs: Mapped[float | None] = mapped_column(Float)

    bookings: Mapped[list["Booking"]] = relationship(back_populates="restaurant")


class Booking(Base):
    __tablename__ = "bookings"
    # One active booking per (restaurant, date, slot, guest) — cheap guard against
    # accidental double-submits. Overbooking by capacity is enforced in code under a lock.
    __table_args__ = (
        UniqueConstraint(
            "restaurant_id", "reservation_date", "time_slot", "guest_name",
            name="uq_booking_once_per_guest_slot",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    confirmation_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    restaurant_id: Mapped[str] = mapped_column(ForeignKey("restaurants.restaurant_id"), index=True)
    guest_name: Mapped[str] = mapped_column(String)
    party_size: Mapped[int] = mapped_column(Integer)
    reservation_date: Mapped[date] = mapped_column(Date, index=True)
    time_slot: Mapped[str] = mapped_column(String, index=True)
    status: Mapped[str] = mapped_column(String, default="confirmed")  # confirmed | cancelled
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    restaurant: Mapped["Restaurant"] = relationship(back_populates="bookings")
