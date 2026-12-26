#!/usr/bin/env bash
set -e

APP_DIR="$HOME/santa-app"
APP_URL="http://127.0.0.1:5000"
LOG_FILE="/tmp/santa_app.log"

# Optional defaults (uncomment and set your card number if needed)
# export MIC_DEVICE="plughw:2,0"
# export SPEAKER_DEVICE="plughw:2,0"
export VOICE_GAIN="${VOICE_GAIN:-1.15}"

# Use docker without sudo if user is in docker group
if docker info >/dev/null 2>&1; then
  DOCKER="docker"
else
  DOCKER="sudo docker"
fi

echo "=========================================="
echo "   Starting Santa's Magic Window..."
echo "=========================================="

# 1. Ensure Llama 3.2 3B container (port 8001) is running
if $DOCKER ps -a --format '{{.Names}}' | grep -qx 'recomputer-rk-llm'; then
  echo "[1/4] Starting recomputer-rk-llm..."
  $DOCKER start recomputer-rk-llm >/dev/null
else
  echo "[1/4] Creating recomputer-rk-llm container..."
  $DOCKER run -d \
    --name recomputer-rk-llm \
    --restart unless-stopped \
    --privileged \
    -p 8001:8001 \
    -v /dev:/dev \
    -e TARGET_PLATFORM=rk3588 \
    -e LOG_LEVEL=warning \
    ghcr.io/seeed-projects/recomputer-rk-llm/llm/llama-3.2-3b-instruct:rk3588-w8a8 >/dev/null
fi

# 2. Ensure Whisper ASR container (port 8000) is running
if $DOCKER ps -a --format '{{.Names}}' | grep -qx 'rk3588-whisper'; then
  echo "[2/4] Starting rk3588-whisper..."
  $DOCKER start rk3588-whisper >/dev/null
else
  echo "[2/4] Creating rk3588-whisper container..."
  $DOCKER run -d \
    --name rk3588-whisper \
    --restart unless-stopped \
    --privileged \
    --net=host \
    -e PYTHONUNBUFFERED=1 \
    -e RKNN_LOG_LEVEL=0 \
    -v /proc/device-tree/compatible:/proc/device-tree/compatible \
    ghcr.io/seeed-projects/recomputer-rk-cv/rk3588-whisper:latest \
    python3 web_service.py --default_model base --default_lang en >/dev/null
fi

# 3. Wait for Whisper (8000) and Llama (8001) to respond
echo "[3/4] Waiting for services to warm up..."
for i in $(seq 1 45); do
  if curl -sf http://127.0.0.1:8000/api/system/status >/dev/null && \
     curl -sf http://127.0.0.1:8001/health >/dev/null; then
    echo "      Voice & language backends are ready!"
    break
  fi
  sleep 2
  if [ "$i" -eq 45 ]; then
    echo "[ERROR] Timed out waiting for port 8000 or 8001."
    exit 1
  fi
done

# 4. Restart Uvicorn backend cleanly
pkill -f "uvicorn app:app" 2>/dev/null || true
sleep 1

cd "$APP_DIR"
source "$APP_DIR/venv/bin/activate"
uvicorn app:app --host 0.0.0.0 --port 5000 >"$LOG_FILE" 2>&1 &
UVICORN_PID=$!

cleanup() {
  echo ""
  echo "Stopping Santa's Magic Window server..."
  kill "$UVICORN_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "[4/4] Waiting for Santa's Magic Window web app (auto-loading models)..."
for i in $(seq 1 45); do
  if curl -sf "$APP_URL/" >/dev/null; then
    echo "      App is ready! Opening full-screen display..."
    break
  fi
  sleep 1
  if ! kill -0 "$UVICORN_PID" 2>/dev/null; then
    echo "[ERROR] Uvicorn exited early. Recent log:"
    tail -n 25 "$LOG_FILE"
    exit 1
  fi
done

# Detect Chromium binary on Armbian
BROWSER=""
for bin in chromium chromium-browser google-chrome; do
  if command -v "$bin" >/dev/null 2>&1; then
    BROWSER="$bin"
    break
  fi
done

if [ -z "$BROWSER" ]; then
  echo "[WARN] Chromium not found. Open $APP_URL manually. Press Ctrl+C to stop."
  wait "$UVICORN_PID"
else
  "$BROWSER" \
    --user-data-dir=/tmp/santa-kiosk \
    --kiosk \
    --noerrdialogs \
    --disable-session-crashed-bubble \
    --no-first-run \
    --autoplay-policy=no-user-gesture-required \
    "$APP_URL"
fi
