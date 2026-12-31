"""Annapurna — a LiveKit Agents voice worker for restaurant reservations.

Pipeline: STT -> LLM (GPT, + tools) -> TTS, with Silero VAD and LiveKit turn
detection for natural, interruptible turns. The LLM calls the function tools
below, which proxy to the FastAPI reservation service.

All three stages (STT, LLM, TTS) are independently switchable via env vars:
  STT_PROVIDER / LLM_PROVIDER / TTS_PROVIDER
      = "openai"  -> OpenAI cloud (default)
      = "local"   -> self-hosted, OpenAI-compatible endpoints: Whisper
                     (mlx-openai-server) for STT, a model served by Ollama for the
                     LLM, Kokoro (fastkokoro) for TTS. Defaults target localhost
                     (the agent runs natively); the docker-agent compose profile
                     overrides the URLs to host.docker.internal.
Because every stage speaks the OpenAI API, the local path is just a base_url
swap on the same `openai` plugin — no extra plugins, one code path. Setting
LLM_PROVIDER=local runs the dialog brain on a free, self-hosted model (zero
per-token cost); the chosen model MUST support function/tool calling.

NOTE: the LiveKit Agents API evolves quickly. This targets the 1.x line
(AgentSession / Agent / function_tool). If `pip install` pulls a different major,
check the imports against that version — the shape of the pipeline is the same.
Run locally with:  python agent.py dev     (or `start` in production)
"""
from __future__ import annotations

import logging
import os

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import Agent, AgentSession, JobContext, RunContext, function_tool
from livekit.plugins import openai, silero

try:
    # Semantic end-of-turn detection (recommended). Falls back to VAD-only if absent.
    from livekit.plugins.turn_detector.english import EnglishModel
    _TURN = EnglishModel()
except Exception:  # pragma: no cover - optional dependency/model download
    _TURN = None

from prompts import SYSTEM_PROMPT
import tools

load_dotenv()
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("annapurna")

# --- Provider selection (per stage) ---
STT_PROVIDER = os.getenv("STT_PROVIDER", "openai").lower()  # "openai" | "local"
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()  # "openai" | "local"
TTS_PROVIDER = os.getenv("TTS_PROVIDER", "openai").lower()  # "openai" | "local"

# --- OpenAI (cloud) ---
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")          # the dialog brain when LLM_PROVIDER=openai
OPENAI_STT_MODEL = os.getenv("OPENAI_STT_MODEL", "gpt-4o-transcribe")
OPENAI_TTS_MODEL = os.getenv("OPENAI_TTS_MODEL", "gpt-4o-mini-tts")
OPENAI_TTS_VOICE = os.getenv("OPENAI_TTS_VOICE", "alloy")   # alloy, echo, shimmer, ...

# --- Local, self-hosted, OpenAI-compatible endpoints ---
# Defaults are localhost because the agent runs natively; the docker-agent compose
# profile overrides each URL to host.docker.internal (which only resolves inside a
# container). Do NOT put host.docker.internal in .env for a native run — it fails
# with "[Errno 8] nodename nor servname provided, or not known".
# Whisper-large-v3 (MLX) via mlx-openai-server (port 8816, /v1/audio/transcriptions).
LOCAL_STT_BASE_URL = os.getenv("LOCAL_STT_BASE_URL", "http://localhost:8816/v1")
LOCAL_STT_MODEL = os.getenv("LOCAL_STT_MODEL", "whisper")    # must match the server's --served-model-name
# Kokoro via Kokoro-FastAPI (default port 8880, /v1/audio/speech).
LOCAL_TTS_BASE_URL = os.getenv("LOCAL_TTS_BASE_URL", "http://localhost:8880/v1")
LOCAL_TTS_MODEL = os.getenv("LOCAL_TTS_MODEL", "kokoro")
LOCAL_TTS_VOICE = os.getenv("LOCAL_TTS_VOICE", "af_alloy")   # Kokoro voices: af_*, am_*, bf_*, ...
# Local dialog brain via Ollama's OpenAI-compatible endpoint (default port 11434).
# The model MUST support tool calling (e.g. llama3.1, qwen2.5). `ollama pull <model>` first.
LOCAL_LLM_BASE_URL = os.getenv("LOCAL_LLM_BASE_URL", "http://localhost:11434/v1")
LOCAL_LLM_MODEL = os.getenv("LOCAL_LLM_MODEL", "qwen2.5:14b")  # strong tool-calling; llama3.1:8b is lighter/faster


def _build_llm():
    if LLM_PROVIDER == "local":
        log.info("LLM provider: local (%s @ %s)", LOCAL_LLM_MODEL, LOCAL_LLM_BASE_URL)
        return openai.LLM(
            model=LOCAL_LLM_MODEL,
            base_url=LOCAL_LLM_BASE_URL,
            api_key=os.getenv("LOCAL_LLM_API_KEY", "ollama"),
        )
    log.info("LLM provider: openai (%s)", OPENAI_MODEL)
    return openai.LLM(model=OPENAI_MODEL)


def _build_stt():
    if STT_PROVIDER == "local":
        log.info("STT provider: local (%s @ %s)", LOCAL_STT_MODEL, LOCAL_STT_BASE_URL)
        return openai.STT(
            model=LOCAL_STT_MODEL,
            base_url=LOCAL_STT_BASE_URL,
            api_key=os.getenv("LOCAL_STT_API_KEY", "not-needed"),
        )
    log.info("STT provider: openai (%s)", OPENAI_STT_MODEL)
    return openai.STT(model=OPENAI_STT_MODEL)


def _build_tts():
    if TTS_PROVIDER == "local":
        log.info("TTS provider: local (%s, voice=%s @ %s)",
                 LOCAL_TTS_MODEL, LOCAL_TTS_VOICE, LOCAL_TTS_BASE_URL)
        return openai.TTS(
            model=LOCAL_TTS_MODEL,
            voice=LOCAL_TTS_VOICE,
            base_url=LOCAL_TTS_BASE_URL,
            api_key=os.getenv("LOCAL_TTS_API_KEY", "not-needed"),
            response_format="wav",  # Kokoro-FastAPI streams wav cleanly
        )
    log.info("TTS provider: openai (%s, voice=%s)", OPENAI_TTS_MODEL, OPENAI_TTS_VOICE)
    return openai.TTS(model=OPENAI_TTS_MODEL, voice=OPENAI_TTS_VOICE)


def _fmt_find(data: dict) -> str:
    """Compact, model-friendly rendering of a find_restaurants result."""
    out = {
        "city": data.get("city"),
        "cuisine": data.get("cuisine"),
        "total": data.get("total"),
        "cuisines_available": data.get("cuisines_available", []),
        "restaurants": [
            {
                "restaurant_id": r["restaurant_id"],
                "name": r["restaurant_name"],
                "rating": r.get("rating"),
                "reviews": r.get("review_count"),
                "avg_meal_price": r.get("average_meal_price"),
            }
            for r in data.get("restaurants", [])
        ],
    }
    return str(out)


class ReservationAgent(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=SYSTEM_PROMPT)

    @function_tool
    async def find_restaurants(self, context: RunContext, city: str,
                               cuisine: str | None = None) -> str:
        """Find restaurants in a city. Omit cuisine to get the total count and the
        list of available cuisines; pass a cuisine to get a rating-ranked list.

        Args:
            city: The city to search, e.g. "Austin".
            cuisine: Optional cuisine filter, e.g. "Japanese".
        """
        data = await tools.find_restaurants(city=city, cuisine=cuisine)
        return _fmt_find(data)

    @function_tool
    async def get_restaurant_details(self, context: RunContext, restaurant_id: str) -> str:
        """Get full details for one restaurant by its restaurant_id."""
        return str(await tools.restaurant_details(restaurant_id))

    @function_tool
    async def check_availability(self, context: RunContext, restaurant_id: str,
                                 party_size: int, time_slot: str | None = None) -> str:
        """Check whether a table for party_size is available at a restaurant.
        time_slot is like "19:00"; omit it to use the default dinner slot."""
        return str(await tools.check_availability(
            restaurant_id=restaurant_id, party_size=party_size, time_slot=time_slot))

    @function_tool
    async def book_table(self, context: RunContext, restaurant_id: str, party_size: int,
                         guest_name: str, time_slot: str | None = None) -> str:
        """Book a table. Call ONLY after the caller explicitly confirms.
        Returns a confirmation number on success."""
        return str(await tools.book_table(
            restaurant_id=restaurant_id, party_size=party_size,
            guest_name=guest_name, time_slot=time_slot))


async def entrypoint(ctx: JobContext) -> None:
    await ctx.connect()
    session = AgentSession(
        stt=_build_stt(),
        llm=_build_llm(),
        tts=_build_tts(),
        vad=silero.VAD.load(),
        **({"turn_detection": _TURN} if _TURN is not None else {}),
    )
    await session.start(room=ctx.room, agent=ReservationAgent())
    # Open the conversation exactly as the spec does.
    await session.generate_reply(
        instructions="Greet the caller as Annapurna and ask what you should call them."
    )


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
