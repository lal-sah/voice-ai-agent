#!/usr/bin/env bash
# run-agent-mac.sh — run the LiveKit Agents worker NATIVELY on the Mac (no
# container), wired to the Dockerized services on their published localhost
# ports and to the native speech servers from ./run-local-mac.sh.
#
# Why native: a container for the agent is pure overhead here — the worker just
# needs to reach LiveKit, the reservation API, and the two speech servers, all
# of which are already on localhost. Running it natively is cheaper and lower
# latency, and it uses the Mac's Python directly.
#
# Prerequisites (start these first, in this order):
#   1) The stack, WITHOUT the agent:   docker compose up --build
#      (brings up postgres, livekit:7880, reservation-api:8000, token-server:8080, web:3000)
#   2) The speech servers:             ./run-local-mac.sh
#   3) This script:                    ./run-agent-mac.sh        (or: ./run-agent-mac.sh start)
#
# Needs: uv, and OPENAI_API_KEY in .env (the LLM brain stays on OpenAI).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY_VERSION="${PY_VERSION:-3.12}"
RUN_MODE="${1:-dev}"          # dev = hot-reload + console logs; start = production worker

command -v uv >/dev/null || { echo "Missing 'uv'. Install: curl -LsSf https://astral.sh/uv/install.sh | sh" >&2; exit 1; }

# Load OPENAI_API_KEY (and any user overrides) from the project .env if present.
if [[ -f "$SCRIPT_DIR/.env" ]]; then
  set -a; # shellcheck disable=SC1091
  source "$SCRIPT_DIR/.env"; set +a
fi
: "${OPENAI_API_KEY:?Set OPENAI_API_KEY in .env or the environment}"

# Native wiring: Docker services on their published localhost ports, speech
# servers on localhost. Any value already set (env or .env) is respected.
export LIVEKIT_URL="${LIVEKIT_URL:-ws://localhost:7880}"
export LIVEKIT_API_KEY="${LIVEKIT_API_KEY:-devkey}"
export LIVEKIT_API_SECRET="${LIVEKIT_API_SECRET:-secret}"
export RESERVATION_API_URL="${RESERVATION_API_URL:-http://localhost:8000}"
export STT_PROVIDER="${STT_PROVIDER:-local}"
export LLM_PROVIDER="${LLM_PROVIDER:-local}"
export TTS_PROVIDER="${TTS_PROVIDER:-local}"
export LOCAL_STT_BASE_URL="${LOCAL_STT_BASE_URL:-http://localhost:8816/v1}"
export LOCAL_TTS_BASE_URL="${LOCAL_TTS_BASE_URL:-http://localhost:8880/v1}"
# Native agent -> Ollama on localhost (not host.docker.internal).
export LOCAL_LLM_BASE_URL="${LOCAL_LLM_BASE_URL:-http://localhost:11434/v1}"
export LOCAL_LLM_MODEL="${LOCAL_LLM_MODEL:-qwen2.5:14b}"

# Preflight: if the brain is local, make sure Ollama is up and the model is pulled.
if [[ "$LLM_PROVIDER" == "local" ]]; then
  if ! curl -sf "${LOCAL_LLM_BASE_URL%/v1}/api/tags" >/dev/null 2>&1; then
    echo "WARNING: Ollama not reachable at ${LOCAL_LLM_BASE_URL%/v1} — start it with 'ollama serve'." >&2
  elif ! curl -sf "${LOCAL_LLM_BASE_URL%/v1}/api/tags" | grep -q "\"${LOCAL_LLM_MODEL%%:*}"; then
    echo "WARNING: model '$LOCAL_LLM_MODEL' not found in Ollama — run 'ollama pull $LOCAL_LLM_MODEL'." >&2
  fi
fi

# Isolated venv on the pinned Python with the agent's deps.
VENV="$SCRIPT_DIR/.agent-venv"
[[ -d "$VENV" ]] || uv venv --python "$PY_VERSION" "$VENV"
uv pip install --python "$VENV/bin/python" -r "$SCRIPT_DIR/agent/requirements.txt"

cd "$SCRIPT_DIR/agent"
# Pre-fetch Silero VAD + turn-detector models (no-op if already cached).
"$VENV/bin/python" agent.py download-files || true

echo "Agent providers: STT=$STT_PROVIDER LLM=$LLM_PROVIDER TTS=$TTS_PROVIDER | LiveKit=$LIVEKIT_URL | API=$RESERVATION_API_URL"
echo "Starting worker ($RUN_MODE). Open http://localhost:3000 and click Start call."
exec "$VENV/bin/python" agent.py "$RUN_MODE"
