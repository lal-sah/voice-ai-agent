#!/usr/bin/env bash
# run-local-mac.sh — start the self-hosted speech servers NATIVELY on an Apple
# Silicon Mac (M1/M2/M3/M4), so they use Metal / the Neural Engine, bound to
# 0.0.0.0 so the Dockerized agent can reach them at host.docker.internal.
#
# Why not Docker? Docker Desktop on a Mac runs containers inside a Linux VM that
# has no access to the Apple GPU, so anything in a container falls back to CPU.
# These two servers therefore run on the host; the rest of the stack
# (LiveKit, reservation API, token server, web, agent) stays in docker-compose.
#
#   STT: Whisper-large-v3 (MLX) via mlx-openai-server -> http://localhost:8816/v1
#   TTS: Kokoro via fastkokoro (ONNX Runtime)         -> http://localhost:8880/v1
#
# (STT note: Parakeet would edge Whisper on accuracy, but the only
# OpenAI-compatible Parakeet server, parakeet-api, hard-pins an ancient
# numba/llvmlite that won't build on modern Python. Whisper-large-v3 on MLX is
# the clean, fast alternative and needs no numba.)
#
# Each server is installed into its OWN isolated environment that carries all of
# its dependencies (huggingface_hub, uvicorn, ...). We deliberately do NOT use
# `uv tool run --from`, which runs an entry point in an ephemeral env that does
# not expose those binaries on PATH — that is what caused the earlier
# "No module named 'huggingface_hub'" / "Failed to spawn: uvicorn" failures.
#
# Prerequisites:
#   - uv        (https://docs.astral.sh/uv/ — `curl -LsSf https://astral.sh/uv/install.sh | sh`)
#   - ffmpeg    (`brew install ffmpeg`)
#
# Usage:
#   ./run-local-mac.sh          # starts both servers, waits, Ctrl-C stops both
#   ./run-local-mac.sh stt      # just the STT server
#   ./run-local-mac.sh tts      # just the TTS server
#
# Then run the agent against them:
#   STT_PROVIDER=local TTS_PROVIDER=local docker compose up --build
set -euo pipefail

STT_PORT="${STT_PORT:-8816}"
TTS_PORT="${TTS_PORT:-8880}"
STT_MODEL_PATH="${STT_MODEL_PATH:-mlx-community/whisper-large-v3-mlx}"  # or whisper-large-v3-turbo for lower latency
STT_SERVED_NAME="${STT_SERVED_NAME:-whisper}"   # the agent sends this as LOCAL_STT_MODEL
# 0.0.0.0 so the agent container can reach these via host.docker.internal.
BIND_HOST="${BIND_HOST:-0.0.0.0}"
# Pin the interpreter: the ML deps (numba/llvmlite for Parakeet, torch for
# Kokoro) have no wheels on the newest Python yet, and on 3.15 uv backtracks to
# ancient versions that won't build. 3.12 has prebuilt wheels for everything.
PY_VERSION="${PY_VERSION:-3.12}"

if [[ "$(uname)" != "Darwin" || "$(uname -m)" != "arm64" ]]; then
  echo "This script targets Apple Silicon macOS. On other hardware, run the"
  echo "equivalent servers for your platform and point LOCAL_*_BASE_URL at them." >&2
  exit 1
fi

command -v uv  >/dev/null || { echo "Missing 'uv'. Install: curl -LsSf https://astral.sh/uv/install.sh | sh" >&2; exit 1; }
command -v ffmpeg >/dev/null || echo "WARNING: ffmpeg not found (brew install ffmpeg) — non-wav STT input may fail." >&2

# Make sure the pinned interpreter is available (uv fetches a managed build).
uv python install "$PY_VERSION" >/dev/null 2>&1 || true

PIDS=()
cleanup() { echo; echo "Stopping speech servers..."; for pid in "${PIDS[@]:-}"; do kill "$pid" 2>/dev/null || true; done; }
trap cleanup EXIT INT TERM

start_stt() {
  echo "==> STT: Whisper-large-v3 (MLX) on :$STT_PORT (host $BIND_HOST)"
  # mlx-openai-server is MLX-native and OpenAI-compatible and does NOT pull numba.
  # --force recreates the env if an earlier run built it on the wrong Python.
  # First launch downloads the model (~3 GB).
  uv tool install --force --quiet --python "$PY_VERSION" mlx-openai-server
  # Ensure uv's tool bin dir is on PATH for this shell.
  export PATH="$HOME/.local/bin:$PATH"
  mlx-openai-server launch \
    --model-type whisper \
    --model-path "$STT_MODEL_PATH" \
    --served-model-name "$STT_SERVED_NAME" \
    --host "$BIND_HOST" \
    --port "$STT_PORT" &
  PIDS+=($!)
}

start_tts() {
  echo "==> TTS: Kokoro via fastkokoro (ONNX) on :$TTS_PORT (host $BIND_HOST)"
  # fastkokoro is a real PyPI package (unlike `uvx kokoro-fastapi`, which only
  # exists as a git clone in another project's docs and is NOT pip-installable).
  # It's OpenAI-compatible, serves the model as "kokoro", and defaults to
  # 0.0.0.0:8880. The [cpu] extra pulls onnxruntime (arm64 wheels on Mac); the
  # model auto-downloads from Hugging Face on first use.
  uv tool install --force --quiet --python "$PY_VERSION" "fastkokoro[cpu]"
  export PATH="$HOME/.local/bin:$PATH"
  FASTKOKORO_HOST="$BIND_HOST" FASTKOKORO_PORT="$TTS_PORT" fastkokoro &
  PIDS+=($!)
}

case "${1:-both}" in
  stt)  start_stt ;;
  tts)  start_tts ;;
  both) start_stt; start_tts ;;
  *)    echo "usage: $0 [both|stt|tts]" >&2; exit 2 ;;
esac

echo
echo "Speech servers starting. First launch downloads models — give it a minute."
echo "  STT health:  curl http://localhost:$STT_PORT/health"
echo "  TTS health:  curl http://localhost:$TTS_PORT/health"
echo "Both must answer before you place a call. Then, in another terminal:"
echo "  STT_PROVIDER=local TTS_PROVIDER=local docker compose up --build"
echo "Ctrl-C here stops the servers."
wait
