# Installation & Troubleshooting (Windows-First + Linux/macOS)

## Quick Diagnostics
```bash
python3 scripts/zhs_reel.py doctor
```

## Windows Setup (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip Pillow
# Optional Bengali ASR (lazy-loaded only when transcribing):
# python -m pip install faster-whisper
winget install Gyan.FFmpeg
python scripts/zhs_reel.py doctor
```

## Linux / macOS Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip Pillow
# Optional: pip install faster-whisper
sudo apt-get install -y ffmpeg   # or: brew install ffmpeg
python3 scripts/zhs_reel.py doctor
```

## Live Visual Editor (Optional)
```bash
cd editor
npm install
npm run dev
```

## Common Issues
- **`Missing required binary 'ffmpeg'`**: Add FFmpeg `bin/` to `PATH` or set `FFMPEG_BIN` and `FFPROBE_BIN`.
- **Missing `zscale` or `libass` filter**: Install a full FFmpeg build (e.g., `Gyan.FFmpeg` on Windows or distro `ffmpeg` on Ubuntu 24.04).
- **GPU encoder unavailable**: Pass without `--gpu`; `zhs_reel.py` automatically falls back to CPU `libx264`.
- **Personal creator memory**: Stored at `~/.zhs-reel-studio/memory.json` (never committed to git). Override with `ZHS_REEL_MEMORY_PATH`.
