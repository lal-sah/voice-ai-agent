"""Configuration for the reservation service.

All settings are environment-driven so the same image runs in dev (SQLite) and
production (Postgres) without code changes.
"""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="RESV_", env_file=".env", extra="ignore")

    # sqlite for local dev; override with a postgresql+psycopg2://... URL in prod
    database_url: str = "sqlite:///./reservations.db"

    # Path to the seed CSV (mounted into the container in docker-compose).
    seed_csv_path: str = "/app/data/restaurants.csv"

    # Capacity assumed when a restaurant row has no seating_capacity value.
    default_capacity: int = 40

    # Fraction of seats a single dinner service is allowed to book (keeps some
    # walk-in / turnover headroom instead of filling to the rafters).
    booking_capacity_factor: float = 0.85

    # Default reservation slot used when the caller does not specify a time.
    default_time_slot: str = "19:00"

    # Re-seed on startup only if the restaurants table is empty.
    seed_on_startup: bool = True


settings = Settings()
