# Implementation Plan: Switchable, self-hosted dialog brain

**Feature ID**: 004-local-llm-brain
**Spec**: ./spec.md
**Created**: 2026-12-30

## Technical context

- **Language / runtime**: Python 3.12 (the agent worker).
- **Key dependencies**: livekit-agents `openai` plugin (already present) — used for
  all three stages. No new dependency.
- **Storage**: none.
- **Testing**: config-resolution is unit-checkable without keys; a live
  tool-calling check needs a running local model and is a manual acceptance step.
- **Target runtime**: native agent on the Mac (default) or the docker-agent profile.
- **Provider impact**: adds `LLM_PROVIDER` alongside `STT_PROVIDER`/`TTS_PROVIDER`.
  The brain is built by a `_build_llm()` that returns `openai.LLM(...)` with a
  `base_url` override for local — the same single code path as STT/TTS.

## Constitution Check (gate)

| Principle | Status | Note |
| --- | --- | --- |
| I Spec-first | PASS | spec approved, no open clarifications |
| II Provider-agnostic | PASS | config switch, one code path (this IS the article) |
| III Tool-boundary integrity | PASS | FR-005/006 keep it; no silent fallback |
| IV Deterministic, testable core | PASS | reservation core untouched |
| V Local-first privacy | PASS | local brain keeps LLM traffic on-device too |
| VI Observability & idempotency | PASS | brain choice is logged at startup |

Note: this plan amends the constitution (Runtime Constraints line on the LLM)
from 1.0.0 to 1.1.0 — recorded, not a violation. See Complexity Tracking.

## Architecture

The self-hosted brain runs behind an OpenAI-compatible endpoint. The reference
host is Ollama (`http://localhost:11434/v1`), which the operator already runs.
`_build_llm()` picks the provider:

- `openai`: `openai.LLM(model=OPENAI_MODEL)` — unchanged.
- `local`: `openai.LLM(model=LOCAL_LLM_MODEL, base_url=LOCAL_LLM_BASE_URL,
  api_key="ollama")`.

Default local model: `qwen2.5:14b` (strong function-calling, comfortable on an
M4 Max with 16GB+). Lighter/faster fallback: `llama3.1:8b`. The model is
configurable; FR-003 requires whatever is chosen to support tools.

When the agent runs natively, the endpoint is `localhost:11434`; in the
docker-agent profile it is `host.docker.internal:11434`.

## Data model

None.

## Contracts

The brain speaks the OpenAI Chat Completions + tools contract. No new contract
file; the existing tool schemas in `agent/agent.py` are what the brain must call.

## Testing strategy

- **Acceptance (manual)** — with `LLM_PROVIDER=local` and Ollama serving the
  model, run a call and confirm find/availability/booking tool calls fire and a
  table books only on explicit "yes" (S1, S5, S6-from-002).
- **Config resolution** — assert `_build_llm()` returns a local-pointed client
  when `LLM_PROVIDER=local` and the cloud client otherwise (no network).
- **Fail-loud (S4)** — with `LLM_PROVIDER=local` and no server, the first turn
  raises a connection error that surfaces in logs; verified by inspection.

## Phases

1. Setup — add `LLM_PROVIDER`, `LOCAL_LLM_BASE_URL`, `LOCAL_LLM_MODEL` env.
2. Core — `_build_llm()`; use it in `AgentSession`.
3. Integration — compose env (docker-agent), `.env.example`, `run-agent-mac.sh`
   defaults, Ollama preflight note.
4. Polish — README section (incl. the OpenAI-charge explanation), constitution
   amendment to 1.1.0, update the HLD note if asked.

## Complexity tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| Amends constitution Runtime Constraint "LLM is OpenAI GPT-class" | Operator wants zero LLM cost; cloud-only brain was an assumption, not a safety rule | Keeping the brain cloud-only would block the whole feature; a code fork for a local brain would violate Article II |
