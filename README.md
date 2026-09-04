# VideoCraft Studio 🎬✨
### *AI-Powered Speech-Synced Video Editor*

VideoCraft Studio is a modern, lightweight, and intuitive web application that automatically synchronizes images to voiceover narration. By analyzing audio speech waveforms and natural breath pause boundaries with FFmpeg, it aligns story beats with precision and generates cinematic videos with smooth Ken Burns motion effects.

---

## 🌟 Key Highlights

- **🎙 Natural Speech-Pause Alignment**: Detects voice breath pauses and sentence boundaries to calculate exact, natural scene cut points.
- **⏱ Single-Track Visual Timeline & Waveform**: Simulated audio waveform display with proportional scene blocks and real-time draggable playhead scrubber.
- **🎬 Live Video Preview Player**: 16:9 preview player with synchronized audio streaming, live subtitles, and CSS Ken Burns animations (`Zoom In`, `Zoom Out`, `Pan Left`, `Pan Right`, `Static Cut`).
- **📋 Compact Storyboard (200+ Scenes)**: Smoothly browse and search through hundreds of scenes with thumbnails, timecodes, motion pills, and AI match scores (`91% ✓`). Includes drag-and-drop reordering.
- **⚙️ Scene Details Inspector**: Fine-tune single scene beats, edit narration scripts, adjust durations (with automatic drift-free timestamp recalculation), and change motion effects.
- **✨ AI Image Suggestion**: Analyzes script keywords to automatically recommend and swap the most relevant image from your media pool.
- **🚀 Master Video Export Modal**: Fast 10-scene preview rendering, full master video export (1080p, 720p, 4K, 30/60 FPS, multi-threaded CPU workers), real-time terminal monitor, and direct MP4 file downloads.
- **⌨️ Keyboard Shortcuts & History**: Full Undo/Redo stack (<kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd>), Play/Pause (<kbd>Space</kbd>), and scene navigation (<kbd>←</kbd> / <kbd>→</kbd>).

---

## 📂 Project Structure

```
videocraft_studio/
├── server.py              # FastAPI server & REST API endpoints
├── video_engine.py        # Speech pause analysis & multi-threaded FFmpeg rendering
├── static/                # Modern front-end web application
│   ├── index.html         # HTML5 UI with stepper, preview player, & modals
│   ├── app.css            # Dark navy/black theme & responsive styles
│   └── app.js             # Front-end logic, audio sync, undo/redo & timeline
├── tests/                 # Unit and integration test scripts
│   ├── accurate_engine.py
│   ├── test_api.py
│   └── ...
├── outputs/               # Rendered MP4 videos (.gitkeep)
├── temp_render/           # Intermediate render segments (.gitkeep)
├── uploads/               # Uploaded media sessions (.gitkeep)
├── requirements.txt       # Python dependencies
├── run_app.bat            # 1-Click Windows launcher
├── run_app.sh             # 1-Click macOS / Linux launcher
├── .gitignore             # Git ignore configuration
└── README.md              # Documentation
```

---

## ⚡ Quick Start

### 1. Prerequisites
- **Python 3.8+** installed.
- **FFmpeg** installed and accessible in your system's PATH.
  - *Windows*: Download from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) or install via `winget install Gyan.FFmpeg`.
  - *macOS*: `brew install ffmpeg`
  - *Linux (Ubuntu/Debian)*: `sudo apt update && sudo apt install ffmpeg`

### 2. Installation

Clone this repository or download the folder:
```bash
git clone https://github.com/<your-username>/VideoCraft-Studio.git
cd VideoCraft-Studio
```

Install Python dependencies:
```bash
pip install -r requirements.txt
```

### 3. Launching the App

**On Windows:**
Double-click `run_app.bat` or run:
```cmd
python server.py
```

**On macOS / Linux:**
Run the startup script or command:
```bash
chmod +x run_app.sh
./run_app.sh
# or: python3 server.py
```

Open your browser and navigate to:
```
http://localhost:8000
```

---

## 📖 How It Works (Workflow Guide)

```
1. IMPORT ───> 2. ANALYZE ───> 3. EDIT ───> 4. EXPORT
```

1. **Import Screen**:
   - Provide your **Images** (local folder path or upload files).
   - Provide your **Voiceover Audio** (`.mp3`, `.wav`, `.m4a`).
   - (Optional) Provide your **Transcription/Script** (`.txt` file or paste text).
   - Click **✨ Auto Sync Video** or test with **⚡ 1-Click Load Demo**.

2. **Analysis**:
   - The engine analyzes audio waveforms using FFmpeg silencedetect (`-af silencedetect=noise=-26dB:d=0.15`).
   - Detects vocal pause intervals and snaps visual cut points to natural pauses.

3. **Studio Workspace (Edit)**:
   - **Video Preview**: Press <kbd>Space</kbd> to listen and watch the synchronized scene cuts with Ken Burns animations.
   - **Visual Timeline**: Click any scene block or drag the scrubber to jump to any part of the audio.
   - **Storyboard & Inspector**: Select scenes to edit narration beats, adjust duration, change camera motion, or reorder scenes via drag-and-drop.

4. **Export Master Video**:
   - Click **🚀 Export Video** in the header.
   - Choose your resolution, frame rate, and CPU workers.
   - Click **▶ Render 10-Scene Preview** (renders in seconds) or **🚀 Render Full Master Video**.
   - Download the resulting MP4 directly to your PC.

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| <kbd>Space</kbd> | Toggle video preview play / pause with synchronized audio |
| <kbd>←</kbd> (Left Arrow) | Jump to previous scene |
| <kbd>→</kbd> (Right Arrow) | Jump to next scene |
| <kbd>Ctrl</kbd> + <kbd>Z</kbd> | Undo last action (duration, motion, reorder, delete) |
| <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>Z</kbd> / <kbd>Ctrl</kbd> + <kbd>Y</kbd> | Redo |
| <kbd>Esc</kbd> | Close any open modal dialog (Export / Image Replacement) |

---

## 🛠️ API Reference

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/analyze-paths` | `POST` | Analyze audio and align images using server file paths |
| `/api/upload` | `POST` | Upload audio, images, and script via multipart form |
| `/api/quick-load` | `POST` | 1-Click quick load demo project files |
| `/api/state` | `GET` | Retrieve current project status, duration, and counts |
| `/api/timeline` | `GET` | Get current synchronized scene timeline |
| `/api/timeline/update`| `POST` | Update individual scene properties (motion, duration) |
| `/api/timeline/save`  | `POST` | Persist full timeline modifications and order |
| `/api/audio` | `GET` | Stream project voiceover audio for preview player |
| `/api/images-pool` | `GET` | List available project images for AI suggestions |
| `/api/image/{id}` | `GET` | Fetch scene image by index |
| `/api/image-by-name/{name}` | `GET` | Fetch image by filename |
| `/api/render` | `POST` | Queue multi-threaded FFmpeg rendering task |
| `/api/render/status` | `GET` | Poll rendering progress, status, and terminal logs |
| `/api/download/{filename}` | `GET` | Direct attachment download for rendered MP4 |
| `/api/reset` | `POST` | Reset current workspace session |

---

## 📜 License

MIT License — Feel free to use and customize for your video creation workflows!
