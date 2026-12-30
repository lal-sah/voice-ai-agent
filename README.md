# Annapurna — voice AI restaurant reservation agent

A production-oriented, self-hosted voice agent that takes restaurant reservations
over a web browser, following this flow:

> greet → ask the caller's name → ask their city → list restaurants + cuisines →
> pick a cuisine → read ranked options (rating, reviews, avg price) → pick one →
> ask party size → check availability → confirm → **book**.

The pipeline is all **OpenAI** behind a single API key — STT (`gpt-4o-transcribe`),
the **GPT‑4o** dialog brain (tool-calling), and TTS; the real-time loop runs on
**self-hosted LiveKit** with **Silero VAD** + turn detection; reservations live in
a **FastAPI + PostgreSQL** service seeded from your `restaurants.csv`.

## Decisions baked in (you were asleep — all swappable)

You chose **web app + open-source self-hosted + production-ready**, and asked to
run everything on your **OpenAI** key:

- **LLM = OpenAI GPT‑4o** always (so it runs on your complimentary daily tokens).
- **STT + TTS are switchable per stage** via `STT_PROVIDER` / `TTS_PROVIDER`:
  `openai` (cloud) or `local` (self-hosted on your Mac — Whisper‑large‑v3 via MLX
  for STT, Kokoro via fastkokoro for TTS). Both paths use the same LiveKit
  `openai` plugin; local is just a `base_url` swap, so there's one code path, not
  two. See **“Running STT/TTS locally on your Mac”** below.
- **The agent runs natively** (`./run-agent-mac.sh`), not in a container — cheaper
  and lower latency. It's excluded from the default `docker compose up`; the
  `docker-agent` compose profile still runs it in Docker if you want.
- **LiveKit self-hosted** (runs in compose), **Postgres** for storage.
- Lower latency alternative, if you want it: OpenAI's **Realtime API**
  (speech-to-speech) via `openai.realtime.RealtimeModel` — one model instead of
  the STT→LLM→TTS chain. Tools still work; I can switch to it on request.

## Repository layout

```
reservation-api/   FastAPI + SQLAlchemy: seeds the CSV, exposes the 4 tools, bookings
agent/             LiveKit Agents worker: STT → GPT(tools) → TTS, provider-switchable
token-server/      Mints LiveKit JWTs for the browser
web/               React + LiveKit SDK: mic + live transcript
data/              restaurants.csv (seed data)
docker-compose.yml One command to run the whole stack
run-local-mac.sh   Starts native Whisper (mlx-openai-server) + Kokoro (fastkokoro) servers
run-agent-mac.sh   Runs the agent natively (default; cheaper than a container)
```

## Prerequisites

- Docker + Docker Compose
- An **OpenAI** API key (the LLM always; STT/TTS when their provider is `openai`)
- *(Optional, for local STT/TTS)* an Apple Silicon Mac with `uv` + `ffmpeg` — see below

## Run it

The agent runs natively; everything else runs in Docker. Two steps:

```bash
cp .env.example .env         # paste in your OpenAI key
docker compose up --build    # stack WITHOUT the agent (postgres, livekit, reservation-api, token-server, web)
./run-agent-mac.sh           # the agent, natively
```

`.env` ships with `STT_PROVIDER`/`TTS_PROVIDER=local`, so also start the speech
servers (`./run-local-mac.sh`) — see the Mac section below. To use OpenAI cloud
STT/TTS instead, set both to `openai` and skip the speech servers.

Then open **http://localhost:3000**, click **Start call**, allow the microphone,
and talk. (Chrome/Edge recommended for mic + WebRTC.)

Prefer everything in containers (agent included)? One command:
`docker compose --profile docker-agent up --build`.

Service ports: web `3000`, token server `8080`, reservation API `8000`
(`/docs` for Swagger), LiveKit `7880`, Postgres `5432`.

> Defaults: `OPENAI_MODEL=gpt-4o`, `OPENAI_STT_MODEL=gpt-4o-transcribe`,
> `OPENAI_TTS_MODEL=gpt-4o-mini-tts`, `OPENAI_TTS_VOICE=alloy` — override in `.env`.

## Running STT/TTS locally on your Mac (M4 Max) — cut the per-minute cost

Keep **GPT‑4o** as the brain (complimentary daily tokens), and move the two
per-minute stages — speech-to-text and text-to-speech — onto your machine:

- **STT:** **Whisper-large-v3** via **MLX**, served by `mlx-openai-server` on
  `:8816` with an OpenAI-compatible `/v1/audio/transcriptions` (binds `0.0.0.0`,
  no `numba`). Parakeet would edge it on accuracy, but its only OpenAI-compatible
  server (`parakeet-api`) hard-pins an ancient `numba`/`llvmlite` that won't build
  on modern Python — so Whisper-large-v3 on MLX is the clean, fast choice here.
  Swap `STT_MODEL_PATH=mlx-community/whisper-large-v3-turbo` for lower latency.
- **TTS:** **Kokoro** (82M, Apache-2.0) via **fastkokoro** (ONNX Runtime) on
  `:8880`, OpenAI-compatible `/v1/audio/speech`, serving the model as `kokoro`
  (binds `0.0.0.0`). Note: `uvx kokoro-fastapi` is **not** a real package — the
  remsky Kokoro-FastAPI project is Docker/clone-only, so `fastkokoro` is the
  pip-installable server used here.

**Why the speech servers run outside Docker:** Docker Desktop on a Mac runs
containers in a Linux VM with **no access to the Apple GPU**, so a containerized
model falls back to CPU. They therefore run **natively on the host**.

**The agent also runs natively** — a container for it is pure overhead, so it's
excluded from the default `docker compose up` and launched with
`./run-agent-mac.sh`, reaching everything over `localhost`. (To run it in Docker
instead: `docker compose --profile docker-agent up --build`.)

Three terminals:

```bash
brew install ffmpeg                       # once

# 1) The stack WITHOUT the agent (postgres, livekit, reservation-api, token-server, web):
docker compose up --build

# 2) The native speech servers (first run downloads models):
./run-local-mac.sh                        # Whisper :8816 + Kokoro :8880

# 3) The agent, natively (reads OPENAI_API_KEY + provider toggles from .env):
./run-agent-mac.sh                        # `./run-agent-mac.sh start` for production mode
```

Mix and match providers — e.g. local STT but OpenAI TTS:
`STT_PROVIDER=local TTS_PROVIDER=openai ./run-agent-mac.sh`. You can also set
`STT_PROVIDER` / `TTS_PROVIDER` (and `LOCAL_TTS_VOICE`; Kokoro voices look like
`af_alloy`, `am_adam`, …) in `.env`. A/B by flipping these and listening — no
code changes.

> First-run notes: model downloads take a minute; `curl http://localhost:8816/health`
> and `curl http://localhost:8880/health` should return OK before you place a call.
> Whisper-family STT isn't streaming, but the session's **Silero VAD** segments
> speech and feeds each turn to the endpoint, so the chunked pattern works as-is.

## Test it

**Reservation logic (no keys, no voice needed) — this is verified and passing:**

```bash
cd reservation-api
pip install -r requirements.txt
pytest -q          # 5 tests: find/filter, details, availability, booking, overbooking
```

**The tools directly (with the stack up):**

```bash
curl -s localhost:8000/tools/find_restaurants -H 'content-type: application/json' \
  -d '{"city":"Austin"}' | jq
curl -s localhost:8000/tools/find_restaurants -H 'content-type: application/json' \
  -d '{"city":"Austin","cuisine":"Japanese"}' | jq
curl -s localhost:8000/bookings | jq      # see what the agent booked
```

**The voice flow:** open the web app and run the scripted conversation end to end.
Bookings you make by voice show up at `GET /bookings`.

## How availability/booking works (and its honest limits)

Your CSV has no real availability or hours, so this layer is **synthetic but
consistent**: a slot's capacity = `seating_capacity × 0.85` (a default is used
when capacity is missing), confirmed bookings consume it, and `book_table`
re-checks under a Postgres advisory lock so two callers can't overbook the same
slot. Swap `reservation-api/app/availability.py` for a real provider
(OpenTable/Resy) later without touching the agent.

## What's verified vs. what you should check first run

- **Verified here:** the reservation API — all 5 tests pass; the CSV seeds; find/
  rank/filter, availability, booking, and overbooking all behave. All Python is
  syntax-checked.
- **Not runnable in my sandbox (needs your keys + mic), check on first run:**
  the LiveKit agent pipeline and the browser client. Two version notes, because
  these SDKs move fast:
  - **`agent/agent.py`** targets **LiveKit Agents 1.x** (`AgentSession`,
    `Agent`, `@function_tool`). If `pip` pulls a different major, reconcile the
    imports — the pipeline shape is unchanged.
  - **`web/`** uses `@livekit/components-react` 2.x (`useVoiceAssistant`,
    `useTranscriptions`). Verify hook names against the installed version.
  - Confirm the OpenAI model ids in `.env` are current (STT `gpt-4o-transcribe`,
    LLM `gpt-4o`, TTS `gpt-4o-mini-tts`).

## Production hardening (scaffolded, tighten before real traffic)

- **Scale:** run multiple `agent` workers (stateless; LiveKit load-balances jobs).
- **Auth:** put the token server behind your login so only signed-in users get a
  token; lock `CORS_ORIGINS` to your domain.
- **LiveKit:** replace `--dev` keys with generated keys + a config file + TURN for
  real networks; terminate TLS (wss/https) at your ingress.
- **Secrets:** move keys out of `.env` into a secret manager.
- **Observability:** the reservation API logs each tool call; add request IDs,
  per-turn latency metrics, and store transcripts (LiveKit emits them) for QA.
- **Data:** Postgres is wired; add migrations (Alembic) before you evolve the schema.

## The four tools (reservation API)

| Endpoint | Purpose |
|---|---|
| `POST /tools/find_restaurants` | count + cuisines for a city, or a rating-ranked list for a cuisine |
| `POST /tools/restaurant_details` | full details for one restaurant |
| `POST /tools/check_availability` | is a table for N free at a slot |
| `POST /tools/book_table` | book (confirm first), returns a confirmation id |
