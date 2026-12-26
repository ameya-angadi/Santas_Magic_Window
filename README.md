# Santa's Magic Window — 100% Offline Edge AI Holiday Companion

![Santa's Magic Window Hero](images/hero_banner.jpg)

[![Watch the Demo on YouTube](https://img.shields.io/badge/YouTube-Watch%20Full%20Demo-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/A2r4gETFJoc)
![Seeed Studio #MerryMake](https://img.shields.io/badge/Seeed%20Studio-%23MerryMake-8FC31F?style=for-the-badge)
[![100% Offline Edge AI](https://img.shields.io/badge/Edge%20AI-100%25%20Offline-0A66C2?style=for-the-badge)](#software-architecture-and-ai-pipeline)

**Santa's Magic Window** is a completely offline, voice-interactive Edge AI holiday companion built on **Seeed Studio's reComputer RK3588** and **reSpeaker Flex XVF3800 Linear-4**. Running **Whisper (STT)**, **Llama 3.2 3B Instruct (LLM)**, and **Kokoro-ONNX (TTS)** locally on the device—with zero cloud dependency or internet connection required—it brings an animated Santa Claus to life on a 7-inch DSI touchscreen display.

> Built for the **Seeed Studio #MerryMake Christmas Maker Project Collection** by **Ameya Angadi (SparkBot Labs)**.

---

## Video Demo and Build Guides

* **Full Live Demo and Technical Walkthrough:** [Watch on YouTube](https://youtu.be/A2r4gETFJoc)
* **reComputer RK3588 and RK3576 Series Playlist:** [YouTube Tutorials and Projects Playlist](https://www.youtube.com/playlist?list=PLUiMog4nqU34)
* **Hackster.io and element14 Step-by-Step Guides:** Coming soon — links will be added here once published.

---

## Key Features

* **100% Offline Voice Pipeline:** Speech-to-Text, LLM inference, and Text-to-Speech all execute locally on the RK3588 NPU and CPU.
* **Interactive Magic Window UI:** Custom HTML5 Canvas kiosk interface featuring an animated Santa behind a snowy wooden window with a pine garland, ornaments, and a red ribbon bow.
* **Real-Time Lip-Sync and Natural Blinking:** Santa's mouth animates in sync with live audio amplitude while speaking.
* **In-Character Multi-Turn Memory:** Powered by Llama 3.2 3B Instruct with a dedicated Santa persona prompt and short-term conversation context so Santa remembers follow-up questions and stays in character.
* **Festive Interactive Controls:**
  * **Sleigh-Bell Thinking Chime:** Plays a synthesized chime to mask local inference latency.
  * **Play Carol Button:** Plays an instrumental *Jingle Bells* melody over the 3W speaker while Santa sways along.
  * **Christmas Fact Button:** Generates and narrates fun, kid-friendly holiday facts on demand.
  * **One-Click Launch and Clean Exit:** Custom desktop launcher boots all local services into full-screen kiosk mode, and **Close Conversation** shuts down the backend cleanly.

---

## Software Architecture and AI Pipeline

```text
[User Voice]
     |
     v
reSpeaker Flex XVF3800 Linear-4 (4-Mic Array + Onboard AEC / Noise Suppression)
     |  USB Audio (ALSA)
     v
Whisper STT (RK3588 6 TOPS NPU via reComputer AI Lab — Port 8000)
     |  Transcribed Prompt
     v
Llama 3.2 3B Instruct (RK3588 6 TOPS NPU via reComputer AI Lab — Port 8001)
     |  In-Character Santa Response + Conversation Memory
     v
Kokoro-ONNX TTS (RK3588 CPU — Santa Voice)
     |  24 kHz PCM Audio + Real-Time Amplitude Envelope
     +-------------------------------+
     |                               |
     v                               v
3W Speaker (via reSpeaker)    FastAPI + WebSocket -> HTML5 Canvas (7" DSI Display Lip-Sync)
```

---

## Hardware and Bill of Materials

> **Discount Codes:**
> * Use coupon code **`VXXNP09A`** at checkout for **3% off** any **reComputer RK3576 or RK3588** board.
> * Use coupon code **`ZHODDQ59`** at checkout for **10% off** the **reSpeaker Flex XVF3800**.

| Component | Role in Build | Link |
| :--- | :--- | :--- |
| **Seeed Studio reComputer RK3588-40 (16GB RAM)** *(Featured)* | Main Edge AI computer (Octa-core RK3588 + 6 TOPS NPU) | [Seeed Studio](https://www.seeedstudio.com/reComputer-RK3588-40-p-6818.html?sensecap_affiliate=JI84v1k&referring_service=link) |
| **Seeed Studio reSpeaker Flex XVF3800 Linear-4** | Far-field 4-mic array with onboard AEC, beamforming, and speaker amp (`ZHODDQ59` for 10% off) | [Seeed Studio](https://www.seeedstudio.com/reSpeaker-Flex-XVF3800-Linear-4-p-6738.html?sensecap_affiliate=JI84v1k&referring_service=link) |
| **Seeed Studio 256GB NVMe M.2 2280 SSD** | High-speed local storage for OS, Docker images, and local AI models | [Seeed Studio](https://www.seeedstudio.com/M-2-NVME-2280-SSD-256GB-Jetson-ORINtm-Nano-Super-Developer-Kit-p-6690.html?sensecap_affiliate=JI84v1k&referring_service=link) |
| **7-inch Raspberry Pi DSI Touchscreen Display** | Kiosk display and touch interface for Santa's Magic Window | Standard Raspberry Pi 7" DSI Display |
| **3W Speaker** | Audio output wired directly to the reSpeaker JST speaker connector | Standard 3W 4-ohm / 8-ohm speaker |
| **Shielded USB-C Data Cable** | Connects reSpeaker XVF3800 to reComputer RK3588 USB 3.0 port | Quality shielded data cable *(see hardware tip below)* |

### Compatible Alternative reComputer Boards
* [Seeed Studio reComputer RK3588 (8GB RAM)](https://www.seeedstudio.com/reComputer-RK3588-30-p-6817.html?sensecap_affiliate=JI84v1k&referring_service=link) *(Code: `VXXNP09A`)*
* [Seeed Studio reComputer RK3576 (16GB RAM)](https://www.seeedstudio.com/reComputer-RK3576-40-p-6954.html?sensecap_affiliate=JI84v1k&referring_service=link) *(Code: `VXXNP09A`)*
* [Seeed Studio reComputer RK3576 (8GB RAM)](https://www.seeedstudio.com/reComputer-RK3576-30-p-6815.html?sensecap_affiliate=JI84v1k&referring_service=link) *(Code: `VXXNP09A`)*
* [Seeed Studio reComputer RK3576 (4GB RAM)](https://www.seeedstudio.com/reComputer-RK3576-20-p-6816.html?sensecap_affiliate=JI84v1k&referring_service=link) *(Code: `VXXNP09A`)*

---

## Part 1: Hardware Assembly

Reference documentation:
* [reComputer RK3588 Overview and Hardware Docs (reComputer AI Lab)](https://sensecraft.seeed.cc/ai-lab/en/tutorials/rk/edge-ai-computer/rk3588/recomputer-rk3588-overview)
* [Getting Started with reSpeaker Flex XVF3800 (Seeed Studio Wiki)](https://wiki.seeedstudio.com/respeaker_flex_introduction/)

### Step 1: Unbox and Open the reComputer RK3588 Enclosure
Unbox the **reComputer RK3588** and unscrew the bottom enclosure cover to expose the main PCB, M.2 NVMe slot, cooling fan assembly, and internal MIPI-DSI connector.

![Unboxing the Seeed Studio reComputer RK3588](images/01_unboxing_contents.jpg)

![Bare PCB overview of the reComputer RK3588](images/02_bare_pcb_overview.jpg)

### Step 2: Install the 256GB NVMe SSD and Connect the 7-inch DSI Display
1. Locate the onboard **M.2 NVMe slot** on the RK3588 mainboard, insert the **Seeed Studio 256GB NVMe M.2 SSD** at a slight angle, and fasten it with the retaining screw. *(A microSD card also works, though NVMe provides noticeably faster OS boot and Docker model loading.)*
2. Connect the **MIPI-DSI ribbon cable** from the 7-inch Raspberry Pi touchscreen display to the RK3588 internal DSI connector, ensuring the contact orientation is correct and the locking latch is seated evenly.
3. Route the DSI ribbon cable cleanly out of the housing and reassemble the enclosure.

![Internal ports, cooling fan, and GPIO header on the RK3588](images/03_internal_ports_gpio.jpg)

### Step 3: Assemble and Wire the reSpeaker Flex XVF3800 Linear-4
1. With power disconnected, gently lift the locking tab on the **MIC Connector** of the **reSpeaker Flex XVF3800** mainboard, insert the **Linear-4 microphone strip** FPC ribbon cable straight in without sharp bends, and close the tab carefully.
2. Connect the **3W speaker** to the upright **Speaker JST Connector** on the reSpeaker board.
3. Connect the reSpeaker's **XMOS USB-C port** to a **USB 3.0 port** on the reComputer RK3588 using a **proper shielded USB data cable**.
4. Power the 7-inch DSI display and plug in the reComputer RK3588 power supply.

> **Hardware Tip (USB Cable Quality):** Do not use thin or unshielded peripheral cables. Underpowered or poorly shielded cables can allow speaker playback to work while introducing severe electrical noise into the microphone input stream, preventing Whisper from recognizing speech.

![Complete external hardware setup on workbench](images/04_external_io_setup.jpg)

---

## Part 2: Software Setup and AI Model Installation

### Step 1: Install the OS onto the 256GB NVMe SSD
* **Official Documentation:** [reComputer RK3588 Overview and Setup Guide (reComputer AI Lab)](https://sensecraft.seeed.cc/ai-lab/en/tutorials/rk/edge-ai-computer/rk3588/recomputer-rk3588-overview)

Download the latest official **Armbian / Linux OS image** for the reComputer RK3588 from the documentation portal above, then follow the steps below to boot from a microSD card and migrate the OS onto the 256GB NVMe M.2 SSD:

1. Flash the reComputer RK3588 Armbian image onto a microSD card using **Armbian Imager**.
2. Insert the microSD card into the reComputer RK3588, connect an HDMI monitor (for initial setup) and keyboard/mouse, and power on the board.
3. Complete the first-boot user setup, open a terminal, and verify that the 256GB NVMe drive is detected (typically listed as `/dev/nvme0n1`):
   ```bash
   lsblk
   ```
4. Launch the built-in Armbian installer utility to copy the OS onto the NVMe SSD and write the bootloader to SPI Flash:
   ```bash
   sudo armbian-install
   ```
5. In the interactive menu, select the option to **boot from MTD/SPI Flash with the system on NVMe** (e.g., `Boot from MTD Flash - system on SATA, USB or NVMe`), choose `/dev/nvme0n1`, and select `ext4` as the filesystem.
6. Wait for the copy and SPI bootloader update to finish, then power off the board cleanly:
   ```bash
   sudo poweroff
   ```
7. Remove the microSD card and power the reComputer RK3588 back on. Confirm it is booting directly from the NVMe SSD by running `lsblk` (root `/` should now be mounted on `/dev/nvme0n1p1`).

---

### Step 2: Set Up and Enable the 7-inch Raspberry Pi DSI Touchscreen Display
* **Official Documentation:** [reComputer RK3588 Hardware and Peripheral Docs](https://sensecraft.seeed.cc/ai-lab/en/tutorials/rk/edge-ai-computer/rk3588/recomputer-rk3588-overview)

1. **Verify Display Power and Ribbon Connection:** Confirm the 7-inch Raspberry Pi DSI display controller board is powered (5V and GND via the 40-pin GPIO header or a dedicated 5V USB power source) and that the MIPI-DSI ribbon is seated evenly in the RK3588 DSI connector.
2. **Enable the DSI Device Tree Overlay (DTBO):**
   * List the available DSI overlays included in your Armbian kernel:
     ```bash
     ls /boot/dtb/rockchip/overlay/*dsi*
     ```
   * Either enable the matching Raspberry Pi 7-inch DSI overlay interactively via `sudo armbian-config` (**System** -> **Kernel / Hardware overlays**), or edit `/boot/armbianEnv.txt` directly:
     ```bash
     sudo nano /boot/armbianEnv.txt
     ```
     Add the exact matching overlay name from the `ls` output above (without the `.dtbo` extension) to the `overlays=` line, save (`Ctrl + O`, `Enter`, `Ctrl + X`), and reboot:
     ```bash
     sudo reboot
     ```
3. **Verify Display Output and Touch Input:**
   After rebooting, the Linux desktop should appear directly on the 7-inch DSI screen. You can also verify both the DSI panel and capacitive touch controller from a terminal:
   ```bash
   cat /sys/class/drm/card*-DSI-*/status
   cat /proc/bus/input/devices | grep -iE "touch|ft5406|edt|goodix"
   ```
4. **Configure Kiosk Display Settings:**
   * Open **Settings -> Displays** on the desktop, confirm landscape orientation (0 or 180 degrees depending on your stand/mounting), and set display scaling to **100%**.
   * Open **Settings -> Power** and disable **Screen Blank** and **Automatic Suspend** so Santa's Magic Window remains awake continuously.

![Linux desktop booted on the 7-inch DSI display](images/05_linux_desktop_boot.jpg)

---

### Step 3: Verify reSpeaker Audio Capture and Playback (ALSA)
Open a terminal on the reComputer RK3588 and confirm that Linux recognizes the **reSpeaker XVF3800** for both capture and playback (see the [reSpeaker Flex ALSA Setup Wiki](https://wiki.seeedstudio.com/respeaker_flex_introduction/)):

```bash
arecord -l
aplay -l
```

Identify the ALSA card number assigned to the reSpeaker (for example, `card 2`). Test a 4-second microphone recording and play it back through the 3W speaker (replace `2` with your actual card number):

```bash
arecord -D plughw:2,0 -f S16_LE -r 16000 -c 1 -d 4 -t wav /tmp/test_mic.wav
aplay -D plughw:2,0 /tmp/test_mic.wav
```

#### Adjust Speaker Output Volume (`alsamixer`)
By default, Linux does not drive the reSpeaker Flex XVF3800 amplifier at full power, so Santa's voice may sound noticeably quiet over the 3W speaker. Increase the playback level manually using `alsamixer` (replace `2` with your reSpeaker card number from `aplay -l`):

```bash
alsamixer -c 2
```

1. Press **F3** to make sure you are viewing **Playback** controls, then use the **Up/Down arrow keys** to raise the speaker volume to **around 80%**.
2. **Avoid setting volume to 100%:** Pushing the 3W speaker to maximum output can cause sharp USB current spikes, leading to audio clipping, microphone dropouts, or brownouts on the reSpeaker/USB rail (especially since `start_santa.sh` already applies a slight software boost via `VOICE_GAIN=1.15`).
3. If recording is silent while playback works, check that the hardware **Mute LED** on the reSpeaker board is off, or press **F4** (or run `alsamixer -c 2 -V capture`) to verify capture gain.
4. Press **Esc** to exit `alsamixer`, then save your volume levels permanently so they persist across reboots:

```bash
sudo alsactl store
```

---

### Step 4: Verify the RKNPU Driver and Install Docker
Before pulling containers from **[reComputer AI Lab](https://sensecraft.seeed.cc/ai-lab/en)**, verify that your kernel includes **RKNPU driver v0.9.8 or newer** and install Docker as specified in the official model deployment guides:

1. **Check the RKNPU driver version:**
   ```bash
   sudo cat /sys/kernel/debug/rknpu/version
   ```
   If the reported version is older than `v0.9.8`, update to the latest supported Armbian / Seeed Studio OS image for the reComputer RK3588 and reboot before continuing.

2. **Install Docker (official reComputer AI Lab command):**
   ```bash
   bash <(curl -fsSL [https://get.docker.com](https://get.docker.com))
   ```
   Enable and start the Docker daemon, and add your user to the `docker` group:
   ```bash
   sudo systemctl enable docker
   sudo systemctl start docker
   sudo usermod -aG docker $USER
   ```
   Log out and back in (or reboot) after adding your user to the `docker` group so the desktop shortcut can start and stop Docker containers without prompting for a password.

   > **Note for Armbian 26.8.7 Gnome or newer with OTA `overlayroot`:** Per the official reComputer AI Lab documentation, configure Docker's storage driver/root directory before running containers to avoid overlay mount errors.

---

### Step 5: Install and Run Whisper (STT) via reComputer AI Lab
* **Official Documentation:** [Run Whisper on Rockchip RK3588 | reComputer AI Lab](https://sensecraft.seeed.cc/ai-lab/en/models/whisper/rk3588)

1. **Pull and launch the prebuilt RK3588 Whisper NPU container:**
   ```bash
   sudo docker run --rm -d \
     --name rk3588-whisper \
     --privileged \
     --net=host \
     -e PYTHONUNBUFFERED=1 \
     -e RKNN_LOG_LEVEL=0 \
     -v /proc/device-tree/compatible:/proc/device-tree/compatible \
     ghcr.io/seeed-projects/recomputer-rk-cv/rk3588-whisper:latest \
     python3 web_service.py
   ```
   *(Remove `-d` if you want to watch the live startup logs directly in your terminal, or inspect logs afterward with `sudo docker logs -f rk3588-whisper`.)*

2. **Verify the Whisper REST API (Port `8000`):**
   * Check the loaded model and language:
     ```bash
     curl -s [http://127.0.0.1:8000/api/system/status](http://127.0.0.1:8000/api/system/status) && echo ""
     ```
   * Test synchronous speech transcription using the sample recording from Step 3 (recommended for clips under 20 seconds):
     ```bash
     curl -X POST "[http://127.0.0.1:8000/api/models/whisper/predict](http://127.0.0.1:8000/api/models/whisper/predict)" \
       -F "file=@/tmp/test_mic.wav" \
       -F "language=en"
     ```
   * **Key API Endpoints (per official docs):**
     * `POST /api/models/whisper/predict` — Synchronous transcription for short audio clips (`file` required, optional `language` parameter).
     * `POST /api/models/whisper/task` and `GET /api/models/whisper/task/{task_id}` — Asynchronous transcription for longer clips.
     * `GET /api/system/status` — Returns the currently loaded Whisper model and language.
     * `POST /api/system/config` — Switches model size (`tiny`, `base`, `small`), language, or output limits at runtime.

---

### Step 6: Install and Run Llama 3.2 3B Instruct (LLM) via reComputer AI Lab
* **Official Documentation:** [reComputer AI Lab Portal](https://sensecraft.seeed.cc/ai-lab/en) and [Seeed-Projects/reComputer-RK-LLM GitHub Repository](https://github.com/Seeed-Projects/reComputer-RK-LLM)
* **Model Reference:** [Llama 3.2 3B Instruct on reComputer AI Lab](https://sensecraft.seeed.cc/ai-lab/en/models/llama-3.2-3b-instruct/rk3588)

1. **Pull and launch the prebuilt RK3588 RKLLM container (`w8a8` quantization):**
   ```bash
   sudo docker run --rm -d \
     --name recomputer-rk-llm \
     --privileged \
     -p 8001:8001 \
     -v /dev:/dev \
     -e INTERACTIVE_CHAT=true \
     -e LOG_LEVEL=warning \
     ghcr.io/seeed-projects/recomputer-rk-llm/llm/llama-3.2-3b-instruct:rk3588-w8a8
   ```
   *(If automatic SoC platform detection fails on a custom kernel, add `-e TARGET_PLATFORM=rk3588` to the command above. Check the [reComputer AI Lab](https://sensecraft.seeed.cc/ai-lab/en) page for the latest quantization tag if Seeed publishes an updated tag.)*

2. **Monitor container startup and verify the OpenAI-compatible API (Port `8001`):**
   ```bash
   sudo docker logs -f recomputer-rk-llm
   ```
   Once the model finishes loading onto the RK3588 NPU, test chat completion using `curl`:
   ```bash
   curl -N [http://127.0.0.1:8001/v1/chat/completions](http://127.0.0.1:8001/v1/chat/completions) \
     -H 'Content-Type: application/json' \
     -d '{
       "model": "rkllm-model",
       "messages": [{"role": "user", "content": "Ho ho ho! Introduce yourself as Santa Claus in one sentence."}],
       "max_tokens": 128,
       "stream": true
     }'
   ```
   * **Key API Endpoints (per official docs):**
     * `POST /v1/chat/completions` — OpenAI-compatible chat completion endpoint (`"model": "rkllm-model"`).
     * `POST /api/chat` — Ollama-compatible chat endpoint.
     * To stop the container manually: `sudo docker stop recomputer-rk-llm`.

![Testing local Edge AI services in the terminal](images/06_edge_ai_demo.jpg)

---

### Step 7: Clone the Application and Install Kokoro-ONNX (TTS)
* **Official Documentation:** [thewh1teagle/kokoro-onnx GitHub Repository](https://github.com/thewh1teagle/kokoro-onnx) and [Kokoro-ONNX Model Releases](https://github.com/thewh1teagle/kokoro-onnx/releases)

1. **Clone this repository and create a Python virtual environment:**
   ```bash
   git clone [https://github.com/ameya-angadi/Santas_Magic_Window.git](https://github.com/ameya-angadi/Santas_Magic_Window.git) ~/santa-app
   cd ~/santa-app

   python3 -m venv venv
   source venv/bin/activate
   pip install --upgrade pip
   pip install fastapi uvicorn websockets requests numpy soundfile kokoro-onnx
   ```

2. **Download the official Kokoro-ONNX v1.0 model weights and voice pack (`model-files-v1.1` release):**
   ```bash
   mkdir -p ~/santa-app/kokoro
   wget -P ~/santa-app/kokoro [https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.int8.onnx](https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.int8.onnx)
   wget -P ~/santa-app/kokoro [https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.0.bin](https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.0.bin)
   ```
   *(Ensure `kokoro-v1.0.int8.onnx` and `voices-v1.0.bin` are inside `~/santa-app/kokoro`, which is the path expected by `app.py`.)*

---

### Step 8: Configure Audio Devices and the One-Click Launcher
Open `start_santa.sh` and set your reSpeaker ALSA device (from Step 3) and preferred Whisper model size (`base` or `small`):

```bash
nano ~/santa-app/start_santa.sh
```

```bash
export MIC_DEVICE="plughw:2,0"
export SPEAKER_DEVICE="plughw:2,0"
export WHISPER_MODEL="small"
```

Make the launch script executable:

```bash
chmod +x ~/santa-app/start_santa.sh
```

---

### Step 9: Create the Desktop Kiosk Shortcut
Create a desktop launcher icon so Santa's Magic Window opens like a standalone appliance directly from the 7-inch touchscreen:

```bash
cat << EOF > ~/Desktop/santas-magic-window.desktop
[Desktop Entry]
Name=Santa's Magic Window
Comment=100% Offline Edge AI Santa Companion
Exec=/home/$USER/santa-app/start_santa.sh
Icon=/home/$USER/santa-app/static/icon.svg
Terminal=false
Type=Application
Categories=Utility;
EOF

chmod +x ~/Desktop/santas-magic-window.desktop
```

Double-tap **Santa's Magic Window** on the desktop to start both NPU Docker containers, auto-load the Whisper model, launch the FastAPI server (`app.py`), and open the full-screen Chromium kiosk interface.

---

## Repository Structure

```text
Santas_Magic_Window/
├── README.md                # Full hardware and software documentation
├── .gitignore               # Python virtual environment and cache ignores
├── app.py                   # FastAPI backend, ALSA recording/playback, AI pipeline and lip-sync
├── start_santa.sh           # One-click startup script for Docker, FastAPI, and Chromium kiosk
├── static/
│   ├── index.html           # Animated Santa Canvas UI, snowfall, buttons, and WebSocket client
│   └── icon.svg             # Desktop launcher icon
├── sounds/                  # Optional synthesized carol and chime WAV files
│   ├── carol.wav
│   └── chime.wav
└── images/                  # Hardware assembly and demo photographs
    ├── hero_banner.jpg
    ├── 01_unboxing_contents.jpg
    ├── 02_bare_pcb_overview.jpg
    ├── 03_internal_ports_gpio.jpg
    ├── 04_external_io_setup.jpg
    ├── 05_linux_desktop_boot.jpg
    └── 06_edge_ai_demo.jpg
```

---

## Troubleshooting

* **Whisper returns empty or garbled text while speaker playback works:**
  1. Replace the USB cable between the reSpeaker Flex XVF3800 and the RK3588 with a **shielded USB data cable**.
  2. Listen to the recorded file (`aplay /tmp/santa_input.wav`) and verify `MIC_DEVICE` is explicitly pinned in `start_santa.sh`.
* **Whisper accuracy is low (defaults to `tiny`):** Set `WHISPER_MODEL="small"` (or `"base"`) in `start_santa.sh` or switch the model via `POST /api/system/config`.
* **Docker container fails to access NPU:** Confirm `sudo cat /sys/kernel/debug/rknpu/version` reports `v0.9.8` or newer, and verify `--privileged` is included in both `docker run` commands.
* **Docker overlay mount error on Armbian 26.8.7+ with OTA `overlayroot`:** Configure Docker's storage directory on persistent storage before launching containers as documented in the reComputer AI Lab guides.
* **Background services remain active after closing:** Always exit using the in-app **Close Conversation** button so Chromium, FastAPI, and the AI containers terminate cleanly.

---

## Open-Source Credits

* Built with **[OpenAI Whisper](https://github.com/openai/whisper)**, **[Meta Llama 3.2 3B Instruct](https://ai.meta.com/llama/)**, **[Kokoro-ONNX](https://github.com/thewh1teagle/kokoro-onnx)**, **[FastAPI](https://fastapi.tiangolo.com/)**, and **[Seeed Studio reComputer AI Lab](https://sensecraft.seeed.cc/ai-lab/en)** (**[reComputer-RK-LLM](https://github.com/Seeed-Projects/reComputer-RK-LLM)**).
