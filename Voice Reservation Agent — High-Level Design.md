# Voice Reservation Agent — High-Level Design

Dec 30, 2026 · @Lal Sah

## Overview

Annapurna is a browser-based voice agent that books restaurant reservations end to end: it greets the caller, asks their name and city, lists matching restaurants and cuisines, reads rating-ranked options, checks availability for a party size, and books the table on explicit confirmation.

Every turn runs a speech-to-text to LLM to text-to-speech pipeline over a self-hosted LiveKit WebRTC session, with voice-activity detection and semantic turn detection for natural, interruptible speech. OpenAI GPT-4o is the dialog brain and calls four function tools backed by a FastAPI reservation service. Speech-to-text and text-to-speech are switchable per stage: OpenAI in the cloud, or Whisper and Kokoro running natively on the developer’s Mac.

## Goals and non-goals

**Goals**

- Run as a web app the caller uses from a browser mic: no phone line, no native install.
- Stay open-source and self-hostable: LiveKit, the reservation service, and the speech models all run on infrastructure you control.
- Keep the dialog LLM on OpenAI GPT-4o so it runs on complimentary daily tokens, while letting speech-to-text and text-to-speech move on- or off-machine per stage.
- Be production-oriented: stateless agent workers, a real database, and clear hardening steps.

**Non-goals**

- No integration with a live reservation provider such as OpenTable or Resy; availability and bookings are modeled against a seeded dataset.
- No telephony or PSTN path; the transport is browser WebRTC.
- Not a multi-tenant product: one deployment, dev-grade keys by default.

## Architecture

The system spans four runtime zones: the caller’s browser, the Dockerized services, the native Mac processes, and OpenAI’s cloud. The two dashed boundaries are the deployment split: everything in the middle is one docker compose up, everything on the right runs natively on the Mac.

![Diagram: The only data leaving your Mac is the GPT-4o call (system architecture · 4 runtime zones)](images/chart-c86027697015f6ed.png)

+ Docker (on your Mac)
  + web · :3000 · serves UI (Infra (Docker))
  + token-server · :8080 · mints JWT (Infra (Docker))
  + LiveKit server · :7880 · WebRTC media (Infra (Docker))
  + reservation-api · :8000 · 4 tools (Infra (Docker))
  + Postgres · :5432 · bookings (Infra (Docker))
+ Mac host (native)
  + Agent worker · LiveKit Agents · VAD
  + Whisper · STT :8816 (Local speech)
  + Kokoro · TTS :8880 (Local speech)
+ Browser · React client mic + speaker (Infra (Docker))
+ OpenAI cloud · GPT-4o · dialog brain (Cloud LLM)
+ Browser ↔ LiveKit server
+ Browser → token-server
+ Agent worker ↔ LiveKit server
+ Agent worker → reservation-api
+ Agent worker ↔ OpenAI cloud
+ Agent worker ↔ Whisper
+ Agent worker ↔ Kokoro
+ reservation-api → Postgres

The browser exchanges WebRTC audio with LiveKit and fetches a token; the agent joins the same room, runs STT then GPT-4o then TTS each turn, calls the reservation API for tool actions, and reaches Postgres through it.

## Components

Nine components across three runtimes; each has one job.

| Component | Runtime | Port | Responsibility |
| --- | --- | --- | --- |
| Browser client | Browser | — | React UI; captures mic, plays audio, shows the live transcript |
| web | Docker | 3000 | Serves the built React app via nginx |
| token-server | Docker | 8080 | Mints scoped LiveKit JWTs for the browser |
| LiveKit server | Docker | 7880 | WebRTC media transport and room signaling |
| reservation-api | Docker | 8000 | FastAPI; exposes the 4 reservation tools over Postgres |
| Postgres | Docker | 5432 | Stores restaurants (seeded) and bookings |
| Agent worker | Native (Mac) | — | Orchestrates each turn; VAD + turn detection; calls tools and the LLM |
| Whisper (STT) | Native (Mac) | 8816 | Speech-to-text via mlx-openai-server (MLX) |
| Kokoro (TTS) | Native (Mac) | 8880 | Text-to-speech via fastkokoro (ONNX) |
| OpenAI GPT-4o | Cloud | — | Dialog brain; the tool-calling LLM |

## Conversation flow and turn pipeline

The agent follows a fixed script from greeting to booking:

1. Greet as Annapurna and ask what to call the caller.
2. Use the name, then ask which city to search.
3. Report how many restaurants are nearby and the cuisines available.
4. On a chosen cuisine, read the rating-ranked options with rating, review count, and average price.
5. On a chosen restaurant, ask the party size.
6. Check availability for that size and slot.
7. Confirm the details aloud, and book only after the caller explicitly says yes.

Under that script, each spoken turn runs the same loop. Silero voice-activity detection plus a semantic turn detector decide when the caller has finished; the captured audio goes to Whisper for transcription; GPT-4o receives the text and the tool schema and either replies or calls a tool; the reply text is streamed to Kokoro and spoken back through LiveKit. Because the detector supports barge-in, the caller can interrupt mid-sentence and the agent yields.

## Data model and availability

Two tables and a synthetic availability layer back the four tools. Restaurants are seeded on startup from a 1,000-row CSV (name, city, cuisine, price range, rating, review count, average meal price, seating capacity). Bookings record the restaurant, guest name, party size, date, slot, and a confirmation id.

The CSV carries no real hours or availability, so a slot’s capacity is modeled as seating\_capacity x 0.85; confirmed bookings consume it. book\_table re-checks capacity under a Postgres advisory lock (pg\_advisory\_xact\_lock) so two concurrent callers cannot overbook the same slot; on SQLite the lock is a no-op for tests. Swapping this layer for a real provider (OpenTable, Resy) would not touch the agent.

| Tool | Purpose |
| --- | --- |
| find\_restaurants | Count + cuisines for a city, or a rating-ranked list for a cuisine |
| get\_restaurant\_details | Full details for one restaurant by id |
| check\_availability | Whether a table for N is free at a slot |
| book\_table | Book after explicit confirmation; returns a confirmation id |

## Runtime topology and deployment

The split is dictated by hardware: Docker Desktop on a Mac runs containers in a Linux VM with no access to the Apple GPU, so MLX/Metal models fall back to CPU inside a container. The speech servers therefore run natively on the host, and the agent runs natively too (a container for it is pure overhead and adds latency). The stateless, GPU-free services stay in Docker.

In Docker: Postgres, LiveKit, reservation-api, token-server, web. Native on the Mac: the agent worker, Whisper (:8816), and Kokoro (:8880). The agent is excluded from the default compose run via a docker-agent profile and reaches the services over published localhost ports.

Start order is three terminals:

1. docker compose up --build (stack without the agent)
2. ./run-local-mac.sh (Whisper + Kokoro, first run downloads models)
3. ./run-agent-mac.sh (agent, native)

Then open http://localhost:3000. The all-in-Docker path still exists for non-Mac hosts via docker compose --profile docker-agent up --build, where the agent reaches the host speech servers at host.docker.internal.

## Provider configuration and cost

STT and TTS each pick a provider independently via STT\_PROVIDER and TTS\_PROVIDER (openai or local); the LLM is always OpenAI GPT-4o. Because every stage speaks the OpenAI API, local is just a base\_url swap on the same LiveKit openai plugin, so there is one code path, not two.

The cost tradeoff is simple. OpenAI STT and TTS bill per minute of audio from the first request. The local path is free after the one-time model download: Whisper-large-v3 on MLX for STT, Kokoro (82M) via fastkokoro for TTS. Keeping GPT-4o as the brain means the per-token LLM cost runs against complimentary daily tokens, while the per-minute speech cost drops to zero on local.

Parakeet would edge Whisper on accuracy, but its only OpenAI-compatible server pins an unbuildable numba/llvmlite, so Whisper-large-v3 on MLX is the clean choice. To A/B quality and latency, flip the two env vars and listen; no code changes. Mixed modes are allowed, for example local STT with OpenAI TTS.

## Scaling and production hardening

The design is production-shaped but ships with dev defaults; tighten these before real traffic.

- Scale: agent workers are stateless, so run several; LiveKit load-balances jobs across them.
- LiveKit: replace the --dev keys with generated keys and a config file, add TURN for restrictive networks, and terminate TLS (wss/https) at the ingress.
- Auth: put the token-server behind your login so only signed-in users get a token, and lock CORS to your domain.
- Secrets: move keys out of .env into a secret manager.
- Data: Postgres is wired; add migrations (Alembic) before evolving the schema.
- Observability: the reservation API logs each tool call; add request ids, per-turn latency metrics, and store transcripts (LiveKit emits them) for QA.

## Security and privacy

In local STT/TTS mode, the only data that leaves the machine is the text sent to GPT-4o; the caller’s audio is transcribed and synthesized on-device and never uploaded. Switching either stage to OpenAI sends that audio to the cloud instead, which is the main privacy knob.

Access is gated by short-lived LiveKit JWTs scoped to a single room and minted by the token-server; in production that server sits behind login and CORS is locked to the app’s domain. The data collected is minimal: a guest name, party size, date, and slot per booking, with no payment or contact details in scope. Dev builds use fixed LiveKit keys and an open CORS origin, so both must change before exposure.

## Limitations and future work

- Whisper is not a streaming model, so turn latency scales with utterance length; Silero VAD segments speech per turn, but a true streaming ASR (for example a Nemotron streaming model, or OpenAI’s realtime transcription) would feel snappier.
- Parakeet, the more accurate open STT, has no currently buildable OpenAI-compatible server; revisit if one appears.
- Availability is synthetic (capacity x 0.85), not a real booking system; it is consistent but not authoritative.
- The whole STT -> LLM -> TTS chain could be replaced by OpenAI’s Realtime API (speech-to-speech) for lower latency, keeping the same tools; it is the natural next step if cloud cost is acceptable.
- Dev-grade LiveKit keys, open CORS, and no auth are placeholders; see Scaling and production hardening.
