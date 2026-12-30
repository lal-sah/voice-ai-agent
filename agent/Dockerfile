FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1

# build tools occasionally needed by audio/model deps
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Pre-download model weights (Silero VAD + turn-detector) into the image so the
# first call isn't slow. Safe to remove if you prefer lazy download.
RUN python agent.py download-files || true

CMD ["python", "agent.py", "start"]
