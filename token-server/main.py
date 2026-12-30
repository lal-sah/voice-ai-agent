"""Mints short-lived LiveKit access tokens for browser clients.

The browser calls POST /token, gets a JWT + the LiveKit URL, and joins a room.
The agent worker is dispatched into that room automatically by LiveKit.
In production put this behind your auth so only signed-in users can get a token.
"""
from __future__ import annotations

import os
import uuid

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from livekit import api
from pydantic import BaseModel

LIVEKIT_URL = os.getenv("LIVEKIT_URL", "ws://localhost:7880")
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY", "devkey")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET", "secret")
# Comma-separated list of allowed browser origins; "*" for dev.
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")

app = FastAPI(title="LiveKit Token Server", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TokenReq(BaseModel):
    identity: str | None = None
    room: str | None = None


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/token")
def create_token(req: TokenReq) -> dict:
    identity = req.identity or f"caller-{uuid.uuid4().hex[:8]}"
    room = req.room or f"reservation-{uuid.uuid4().hex[:8]}"
    token = (
        api.AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET)
        .with_identity(identity)
        .with_name(identity)
        .with_grants(api.VideoGrants(room_join=True, room=room))
        .to_jwt()
    )
    return {"token": token, "url": LIVEKIT_URL, "room": room, "identity": identity}
