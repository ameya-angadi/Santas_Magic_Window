import asyncio
import itertools
import json
import os
import re
import signal
import subprocess
import time
from contextlib import asynccontextmanager
from pathlib import Path

import numpy as np
import requests
import soundfile as sf
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from kokoro_onnx import Kokoro

# ---------------- CONFIG ----------------
BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"
SOUNDS_DIR = BASE_DIR / "sounds"
CHIME_WAV = SOUNDS_DIR / "chime.wav"
CAROL_WAV = SOUNDS_DIR / "carol.wav"

WHISPER_URL = "http://127.0.0.1:8000/api/models/whisper/predict"
WHISPER_STATUS_URL = "http://127.0.0.1:8000/api/system/status"
WHISPER_CONFIG_URL = "http://127.0.0.1:8000/api/system/config"
WHISPER_OPENAPI_URL = "http://127.0.0.1:8000/openapi.json"
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")
WHISPER_LANG = os.getenv("WHISPER_LANG", "en")

LLM_URL = "http://127.0.0.1:8001/v1/chat/completions"
LLM_MODEL = "rkllm-model"

KOKORO_MODEL = str(BASE_DIR / "kokoro/kokoro-v1.0.int8.onnx")
KOKORO_VOICES = str(BASE_DIR / "kokoro/voices-v1.0.bin")
KOKORO_VOICE = "am_santa"
KOKORO_LANG = "en-us"
KOKORO_SPEED = 0.95

# Optional ALSA overrides, e.g. MIC_DEVICE=plughw:2,0 SPEAKER_DEVICE=plughw:2,0
MIC_DEVICE = os.getenv("MIC_DEVICE")
SPEAKER_DEVICE = os.getenv("SPEAKER_DEVICE")
VOICE_GAIN = float(os.getenv("VOICE_GAIN", "1.15"))

INPUT_WAV = "/tmp/santa_input.wav"
REPLY_WAV = "/tmp/santa_reply.wav"

MAX_CONTEXT_TOKENS = 900
MAX_HISTORY_MESSAGES = 10

SANTA_SYSTEM_PROMPT = (
    "You are Santa Claus peeking through Santa's Magic Window from the North Pole. "
    "Talk warmly and playfully to the person in front of you in 1 to 2 short sentences "
    "(under 35 words). Never break character and never use emojis, asterisks, stage directions, or markdown."
)

FACT_TOPICS = itertools.cycle([
    "reindeer",
    "candy canes",
    "gingerbread houses",
    "Christmas trees",
    "jingle bells",
    "Christmas stockings",
    "snowflakes",
    "North Pole elves",
    "holiday carols",
    "Santa's sleigh",
])

# ---------------- RUNTIME STATE ----------------
kokoro: Kokoro | None = None
clients: set[WebSocket] = set()
record_proc: subprocess.Popen | None = None
carol_proc: subprocess.Popen | None = None
action_lock = asyncio.Lock()
history: list[dict[str, str]] = []

state = {
    "status": "idle",        # idle | listening | thinking | speaking
    "carol_playing": False,
    "you_text": "",
    "santa_text": "",
    "mouth": 0.0,
    "notice": "",
}


def ensure_chime_wav() -> None:
    SOUNDS_DIR.mkdir(parents=True, exist_ok=True)
    if CHIME_WAV.exists() and CHIME_WAV.stat().st_size > 1024:
        return

    sr = 24000
    duration = 1.45
    t = np.linspace(0.0, duration, int(sr * duration), endpoint=False, dtype=np.float32)
    audio = np.zeros_like(t)

    notes = [
        (0.00, 1046.50, 0.55),
        (0.11, 1318.51, 0.55),
        (0.22, 1567.98, 0.60),
        (0.33, 1975.53, 0.65),
        (0.45, 2093.00, 0.90),
    ]
    for start, freq, decay_len in notes:
        mask = t >= start
        dt = t[mask] - start
        env = np.exp(-dt * (5.2 / decay_len)) * (1.0 - np.exp(-dt * 180.0))
        tone = (
            1.00 * np.sin(2.0 * np.pi * freq * dt)
            + 0.35 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 8.0)
            + 0.15 * np.sin(2.0 * np.pi * freq * 3.01 * dt) * np.exp(-dt * 14.0)
        )
        audio[mask] += env * tone

    peak = float(np.max(np.abs(audio))) or 1.0
    audio = (audio / peak) * 0.40
    sf.write(str(CHIME_WAV), audio, sr, subtype="PCM_16")
    print(f"[OK] Generated festive chime at {CHIME_WAV}")


def ensure_carol_wav() -> None:
    """Auto-generates a warm music-box 'Jingle Bells' WAV if sounds/carol.wav is missing."""
    SOUNDS_DIR.mkdir(parents=True, exist_ok=True)
    if CAROL_WAV.exists() and CAROL_WAV.stat().st_size > 4096:
        return

    sr = 24000
    beat = 0.34  # ~176 BPM cheerful festive tempo
    freq_map = {
        "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00, "A4": 440.00, "B4": 493.88,
        "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46, "G5": 783.99, "A5": 880.00,
    }

    # Jingle Bells chorus (melody, beats)
    melody = [
        ("E5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", 0.5), ("E5", 4),
        ("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5),
        ("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5),
        ("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1), ("D5", 2), ("G5", 2),
        ("E5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", 0.5), ("E5", 4),
        ("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5),
        ("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5),
        ("G5", 1), ("G5", 1), ("F5", 1), ("D5", 1), ("C5", 4),
    ]

    # Simple warm bass notes every 4 beats
    chords = [
        ("C4", 4), ("C4", 4), ("C4", 4), ("C4", 4),
        ("F4", 4), ("C4", 4), ("D4", 4), ("G4", 4),
        ("C4", 4), ("C4", 4), ("C4", 4), ("C4", 4),
        ("F4", 4), ("C4", 4), ("G4", 4), ("C4", 4),
    ]

    total_beats = sum(d for _, d in melody)
    total_sec = total_beats * beat + 1.2
    audio = np.zeros(int(sr * total_sec), dtype=np.float32)

    def add_note(start_sec: float, freq: float, dur_sec: float, amp: float, bell: bool) -> None:
        i0 = int(start_sec * sr)
        n = int((dur_sec + 0.35) * sr)
        if i0 >= len(audio):
            return
        n = min(n, len(audio) - i0)
        dt = np.arange(n, dtype=np.float32) / sr
        attack = 1.0 - np.exp(-dt * 140.0)
        decay = np.exp(-dt * (2.8 / max(dur_sec, 0.25)))
        if bell:
            wave = (
                1.00 * np.sin(2.0 * np.pi * freq * dt)
                + 0.32 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 5.0)
                + 0.12 * np.sin(2.0 * np.pi * freq * 3.0 * dt) * np.exp(-dt * 9.0)
            )
        else:
            wave = (
                1.00 * np.sin(2.0 * np.pi * freq * dt)
                + 0.25 * np.sin(2.0 * np.pi * freq * 1.5 * dt)
            )
        audio[i0 : i0 + n] += (amp * attack * decay * wave).astype(np.float32)

    pos = 0.0
    for note, dur in melody:
        add_note(pos * beat, freq_map[note], dur * beat, 0.55, bell=True)
        pos += dur

    pos = 0.0
    for note, dur in chords:
        add_note(pos * beat, freq_map[note], dur * beat, 0.22, bell=False)
        pos += dur

    peak = float(np.max(np.abs(audio))) or 1.0
    audio = (audio / peak) * 0.42
    sf.write(str(CAROL_WAV), audio, sr, subtype="PCM_16")
    print(f"[OK] Generated festive carol at {CAROL_WAV}")


def ensure_whisper_loaded() -> None:
    """Auto-loads the Whisper model via /api/system/config so no browser click is needed."""
    status_data = None
    for _ in range(8):
        try:
            r = requests.get(WHISPER_STATUS_URL, timeout=4)
            if r.ok:
                status_data = r.json()
                break
        except Exception:
            time.sleep(1.5)

    if status_data is None:
        print("[WARN] Whisper server on port 8000 is not reachable yet.")
        return

    inner = status_data.get("data", status_data) if isinstance(status_data, dict) else {}
    cur_model = inner.get("model") or inner.get("model_size") or inner.get("current_model")
    explicitly_loaded = any(inner.get(k) is True for k in ("loaded", "model_loaded", "is_loaded"))
    if explicitly_loaded and (cur_model is None or str(cur_model).lower() == WHISPER_MODEL.lower()):
        print(f"[OK] Whisper already loaded ({WHISPER_MODEL})")
        return

    req_json = None
    req_data = None
    req_params = None
    try:
        spec = requests.get(WHISPER_OPENAPI_URL, timeout=4).json()
        op = spec.get("paths", {}).get("/api/system/config", {}).get("post", {})
        schemas = spec.get("components", {}).get("schemas", {})

        def pick_val(key: str):
            k = key.lower()
            if "model" in k or "size" in k:
                return WHISPER_MODEL
            if "lang" in k:
                return WHISPER_LANG
            return None

        q_params = {}
        for p in op.get("parameters", []):
            if p.get("in") == "query":
                v = pick_val(p.get("name", ""))
                if v is not None:
                    q_params[p["name"]] = v
        if q_params:
            req_params = q_params

        content = op.get("requestBody", {}).get("content", {})
        for ctype in ("application/json", "application/x-www-form-urlencoded", "multipart/form-data"):
            if ctype in content:
                sch = content[ctype].get("schema", {})
                if "$ref" in sch:
                    sch = schemas.get(sch["$ref"].split("/")[-1], {})
                body = {}
                for k in sch.get("properties", {}):
                    v = pick_val(k)
                    if v is not None:
                        body[k] = v
                if body:
                    if ctype == "application/json":
                        req_json = body
                    else:
                        req_data = body
                break
    except Exception as e:
        print(f"[WARN] Could not inspect Whisper schema: {e}")

    print(f"[INFO] Auto-loading Whisper model '{WHISPER_MODEL}' ({WHISPER_LANG})...")
    attempts = []
    if req_json or req_data or req_params:
        attempts.append({"json": req_json, "data": req_data, "params": req_params})
    attempts.extend([
        {"json": {"model": WHISPER_MODEL, "language": WHISPER_LANG}},
        {"json": {"model_size": WHISPER_MODEL, "language": WHISPER_LANG}},
        {"json": {"model_name": WHISPER_MODEL, "lang": WHISPER_LANG}},
    ])

    for kwargs in attempts:
        clean = {k: v for k, v in kwargs.items() if v is not None}
        try:
            resp = requests.post(WHISPER_CONFIG_URL, timeout=60, **clean)
            if resp.ok:
                print(f"[OK] Whisper model '{WHISPER_MODEL}' loaded automatically.")
                return
        except Exception:
            pass

    print("[WARN] Whisper auto-load failed — check Whisper container logs.")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global kokoro
    ensure_chime_wav()
    ensure_carol_wav()
    ensure_whisper_loaded()
    print("[INFO] Loading Kokoro-ONNX...")
    kokoro = Kokoro(KOKORO_MODEL, KOKORO_VOICES)
    print(f"[OK] Kokoro ready (voice={KOKORO_VOICE})")
    yield
    if record_proc and record_proc.poll() is None:
        record_proc.terminate()
    if carol_proc and carol_proc.poll() is None:
        carol_proc.terminate()


app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


async def broadcast() -> None:
    if not clients:
        return
    payload = json.dumps(state)
    dead = set()
    for ws in list(clients):
        try:
            await ws.send_text(payload)
        except Exception:
            dead.add(ws)
    clients.difference_update(dead)


def estimate_tokens(messages: list[dict[str, str]]) -> int:
    total_chars = sum(len(m["content"]) + 16 for m in messages)
    return int(total_chars / 3.5)


def build_messages(user_text: str) -> tuple[list[dict[str, str]], bool]:
    was_reset = False
    candidate = (
        [{"role": "system", "content": SANTA_SYSTEM_PROMPT}]
        + history
        + [{"role": "user", "content": user_text}]
    )
    if len(history) >= MAX_HISTORY_MESSAGES or estimate_tokens(candidate) > MAX_CONTEXT_TOKENS:
        history.clear()
        was_reset = True
        print("[INFO] Context limit reached — conversation memory reset cleanly.")
        candidate = [
            {"role": "system", "content": SANTA_SYSTEM_PROMPT},
            {"role": "user", "content": user_text},
        ]
    return candidate, was_reset


def start_arecord() -> subprocess.Popen:
    if os.path.exists(INPUT_WAV):
        os.remove(INPUT_WAV)
    cmd = ["arecord", "-f", "S16_LE", "-r", "16000", "-c", "1", "-t", "wav"]
    if MIC_DEVICE:
        cmd.extend(["-D", MIC_DEVICE])
    cmd.append(INPUT_WAV)
    return subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def start_aplay(wav_path: str) -> subprocess.Popen:
    cmd = ["aplay", "-q"]
    if SPEAKER_DEVICE:
        cmd.extend(["-D", SPEAKER_DEVICE])
    cmd.append(wav_path)
    return subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


async def stop_carol_if_playing() -> None:
    global carol_proc
    if carol_proc is not None:
        proc = carol_proc
        carol_proc = None
        if proc.poll() is None:
            proc.terminate()
            try:
                await asyncio.to_thread(proc.wait, 2)
            except Exception:
                proc.kill()
    state["carol_playing"] = False


async def watch_carol(proc: subprocess.Popen) -> None:
    global carol_proc
    await asyncio.to_thread(proc.wait)
    if carol_proc is proc:
        carol_proc = None
        state["carol_playing"] = False
        await broadcast()


def transcribe_sync(wav_path: str) -> str:
    with open(wav_path, "rb") as f:
        resp = requests.post(
            WHISPER_URL,
            data={"language": "en"},
            files={"file": ("speech.wav", f, "audio/wav")},
            timeout=60,
        )
    resp.raise_for_status()
    body = resp.json()
    return (body.get("data", {}).get("text") or body.get("text") or "").strip()


def clean_llm_reply(reply: str) -> str:
    for marker in ("<|eot_id|>", "<|end_of_text|>", "<|endoftext|>"):
        reply = reply.replace(marker, "")
    return re.sub(r"[*_#`]+", "", reply).strip()


def ask_llama_sync(user_text: str) -> str:
    messages, _ = build_messages(user_text)
    payload = {
        "model": LLM_MODEL,
        "messages": messages,
        "max_tokens": 80,
        "stream": False,
    }

    try:
        resp = requests.post(LLM_URL, json=payload, timeout=60)
        resp.raise_for_status()
    except requests.RequestException:
        if history:
            print("[WARN] LLM error with active history — resetting context and retrying once.")
            history.clear()
            payload["messages"] = [
                {"role": "system", "content": SANTA_SYSTEM_PROMPT},
                {"role": "user", "content": user_text},
            ]
            resp = requests.post(LLM_URL, json=payload, timeout=60)
            resp.raise_for_status()
        else:
            raise

    reply = clean_llm_reply(resp.json()["choices"][0]["message"]["content"])
    history.append({"role": "user", "content": user_text})
    history.append({"role": "assistant", "content": reply})
    return reply


def ask_fun_fact_sync() -> str:
    topic = next(FACT_TOPICS)
    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": SANTA_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Share one short, cheerful, kid-friendly fun Christmas fact about {topic}. "
                    "Keep it under 30 words."
                ),
            },
        ],
        "max_tokens": 75,
        "stream": False,
    }
    resp = requests.post(LLM_URL, json=payload, timeout=60)
    resp.raise_for_status()
    return clean_llm_reply(resp.json()["choices"][0]["message"]["content"])


def synthesize_sync(text: str) -> tuple[list[float], float]:
    assert kokoro is not None
    samples, sr = kokoro.create(
        text, voice=KOKORO_VOICE, speed=KOKORO_SPEED, lang=KOKORO_LANG
    )
    arr = np.asarray(samples, dtype=np.float32)
    if VOICE_GAIN != 1.0:
        arr = np.clip(arr * VOICE_GAIN, -1.0, 1.0)
    sf.write(REPLY_WAV, arr, sr, subtype="PCM_16")

    if arr.ndim > 1:
        arr = arr.mean(axis=1)

    hop_sec = 0.05
    hop = max(1, int(sr * hop_sec))
    frames: list[float] = []
    for i in range(0, len(arr), hop):
        chunk = arr[i : i + hop]
        rms = float(np.sqrt(np.mean(chunk ** 2))) if len(chunk) else 0.0
        frames.append(min(1.0, rms * 7.2))
    return frames, hop_sec


async def play_and_lipsync(frames: list[float], hop_sec: float) -> None:
    state["status"] = "speaking"
    await broadcast()

    proc = start_aplay(REPLY_WAV)
    start_t = time.monotonic()

    for idx, amp in enumerate(frames):
        if proc.poll() is not None:
            break
        state["mouth"] = amp
        await broadcast()
        target = start_t + (idx + 1) * hop_sec
        await asyncio.sleep(max(0.0, target - time.monotonic()))

    await asyncio.to_thread(proc.wait)
    state["mouth"] = 0.0
    state["status"] = "idle"
    await broadcast()


async def process_turn() -> None:
    chime_proc: subprocess.Popen | None = None
    try:
        t0 = time.monotonic()
        user_text = await asyncio.to_thread(transcribe_sync, INPUT_WAV)
        t_stt = time.monotonic() - t0

        if not user_text:
            state["notice"] = "I couldn't quite hear that — try tapping again!"
            state["status"] = "idle"
            await broadcast()
            return

        state["you_text"] = user_text
        state["notice"] = ""
        await broadcast()

        await asyncio.sleep(0.25)
        chime_proc = start_aplay(str(CHIME_WAV))

        t1 = time.monotonic()
        santa_reply = await asyncio.to_thread(ask_llama_sync, user_text)
        t_llm = time.monotonic() - t1

        state["santa_text"] = santa_reply
        await broadcast()

        t2 = time.monotonic()
        frames, hop_sec = await asyncio.to_thread(synthesize_sync, santa_reply)
        t_tts = time.monotonic() - t2
        print(f"[Timing] STT: {t_stt:.2f}s | LLM: {t_llm:.2f}s | TTS: {t_tts:.2f}s")

        if chime_proc and chime_proc.poll() is None:
            await asyncio.to_thread(chime_proc.wait)

        await play_and_lipsync(frames, hop_sec)

    except Exception as e:
        print(f"[ERROR] Pipeline failed: {e}")
        state["notice"] = "There's a bit of North Pole snowstorm static — please try again!"
        state["mouth"] = 0.0
        state["status"] = "idle"
        await broadcast()
    finally:
        if chime_proc and chime_proc.poll() is None:
            await asyncio.to_thread(chime_proc.wait)


async def process_fun_fact() -> None:
    chime_proc: subprocess.Popen | None = None
    try:
        await asyncio.sleep(0.2)
        chime_proc = start_aplay(str(CHIME_WAV))

        santa_reply = await asyncio.to_thread(ask_fun_fact_sync)
        state["santa_text"] = santa_reply
        await broadcast()

        frames, hop_sec = await asyncio.to_thread(synthesize_sync, santa_reply)

        if chime_proc and chime_proc.poll() is None:
            await asyncio.to_thread(chime_proc.wait)

        await play_and_lipsync(frames, hop_sec)

    except Exception as e:
        print(f"[ERROR] Fun fact failed: {e}")
        state["notice"] = "There's a bit of North Pole snowstorm static — please try again!"
        state["mouth"] = 0.0
        state["status"] = "idle"
        await broadcast()
    finally:
        if chime_proc and chime_proc.poll() is None:
            await asyncio.to_thread(chime_proc.wait)


async def handle_start_recording() -> None:
    global record_proc
    async with action_lock:
        if state["status"] != "idle":
            return
        await stop_carol_if_playing()
        state["you_text"] = ""
        state["santa_text"] = ""
        state["notice"] = ""
        state["mouth"] = 0.0
        state["status"] = "listening"
        record_proc = start_arecord()
        await broadcast()


async def handle_stop_recording() -> None:
    global record_proc
    async with action_lock:
        if state["status"] != "listening" or record_proc is None:
            return
        proc = record_proc
        record_proc = None

        proc.send_signal(signal.SIGINT)
        _, err = await asyncio.to_thread(proc.communicate, 5)

        if not os.path.exists(INPUT_WAV) or os.path.getsize(INPUT_WAV) <= 44:
            print(f"[ERROR] arecord failed: {err.decode(errors='replace').strip()}")
            state["notice"] = "I couldn't hear the microphone — please check the connection."
            state["status"] = "idle"
            await broadcast()
            return

        state["status"] = "thinking"
        await broadcast()

    asyncio.create_task(process_turn())


async def handle_toggle_carol() -> None:
    global carol_proc
    async with action_lock:
        if state["carol_playing"]:
            await stop_carol_if_playing()
            await broadcast()
            return
        if state["status"] != "idle":
            return
        state["notice"] = ""
        carol_proc = start_aplay(str(CAROL_WAV))
        state["carol_playing"] = True
        await broadcast()
        asyncio.create_task(watch_carol(carol_proc))


async def handle_fun_fact() -> None:
    async with action_lock:
        if state["status"] != "idle":
            return
        await stop_carol_if_playing()
        state["you_text"] = "Tell me a fun Christmas fact!"
        state["santa_text"] = ""
        state["notice"] = ""
        state["mouth"] = 0.0
        state["status"] = "thinking"
        await broadcast()

    asyncio.create_task(process_fun_fact())


@app.get("/")
async def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/record/start")
async def api_start_recording():
    print("[REC] Start recording clicked")
    await handle_start_recording()
    return state


@app.post("/api/record/stop")
async def api_stop_recording():
    print("[REC] Stop recording clicked")
    await handle_stop_recording()
    return state


@app.post("/api/carol/toggle")
async def api_toggle_carol():
    print("[CAROL] Toggle carol clicked")
    await handle_toggle_carol()
    return state


@app.post("/api/fun_fact")
async def api_fun_fact():
    print("[FACT] Fun Christmas fact clicked")
    await handle_fun_fact()
    return state



def stop_background_services_sync() -> None:
    """Stops Docker AI containers cleanly, then closes the kiosk window."""
    for cmd in (
        ["docker", "stop", "-t", "3", "rk3588-whisper", "recomputer-rk-llm"],
        ["sudo", "-n", "docker", "stop", "-t", "3", "rk3588-whisper", "recomputer-rk-llm"],
    ):
        try:
            res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
            if res.returncode == 0:
                print("[OK] Stopped Docker containers.")
                break
        except Exception:
            pass

    # Close only the isolated Santa kiosk browser window (leaves normal browser tabs alone)
    subprocess.run(["pkill", "-f", "/tmp/santa-kiosk"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


async def _shutdown_sequence() -> None:
    await asyncio.sleep(0.3)
    await asyncio.to_thread(stop_background_services_sync)
    os.kill(os.getpid(), signal.SIGTERM)


@app.post("/api/shutdown")
async def api_shutdown():
    global record_proc
    print("[EXIT] Close Conversation clicked — shutting down all services...")
    async with action_lock:
        if record_proc and record_proc.poll() is None:
            record_proc.terminate()
            record_proc = None
        await stop_carol_if_playing()
        state["status"] = "closing"
        state["mouth"] = 0.0
        state["notice"] = "Closing Santa's Magic Window and shutting down services..."
        await broadcast()

    asyncio.create_task(_shutdown_sequence())
    return {"status": "closing"}


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    clients.add(ws)
    await ws.send_text(json.dumps(state))
    try:
        while True:
            raw = await ws.receive_text()
            msg = json.loads(raw)
            action = msg.get("action")
            if action == "start_recording":
                await handle_start_recording()
            elif action == "stop_recording":
                await handle_stop_recording()
            elif action == "toggle_carol":
                await handle_toggle_carol()
            elif action == "fun_fact":
                await handle_fun_fact()
    except WebSocketDisconnect:
        clients.discard(ws)
