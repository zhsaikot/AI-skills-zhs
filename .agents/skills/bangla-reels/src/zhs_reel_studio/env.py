"""Environment, FFmpeg/FFprobe, codec, and hardware capability detection."""

from __future__ import annotations

import importlib.util
import json
import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[2]
FONTS_DIR = SKILL_ROOT / "assets" / "fonts"
THEMES_DIR = SKILL_ROOT / "themes"

REQUIRED_FILTERS = ("ass", "zscale", "tonemap", "loudnorm", "afftdn", "silencedetect", "highpass")
REQUIRED_ENCODERS = ("libx264", "aac")
HW_ENCODERS = ("h264_nvenc", "h264_qsv", "h264_amf", "h264_videotoolbox")


def find_binary(name: str) -> str | None:
    """Locate ffmpeg/ffprobe across env vars, PATH, and optional Windows OmniGet bin."""
    env_key = f"{name.upper()}_BIN"
    override = os.getenv(env_key)
    if override and Path(override).is_file():
        return str(Path(override).resolve())

    exe = name + (".exe" if os.name == "nt" else "")
    found = shutil.which(exe) or shutil.which(name)
    if found:
        return str(Path(found).resolve())

    appdata = os.getenv("APPDATA", "")
    if appdata:
        omniget = Path(appdata) / "wtf.tonho.omniget" / "bin" / exe
        if omniget.is_file():
            return str(omniget.resolve())
    return None


def require_binary(name: str) -> str:
    path = find_binary(name)
    if not path:
        raise RuntimeError(
            f"Missing required binary '{name}'. Install FFmpeg (with libass, zscale, libx264) "
            f"or set {name.upper()}_BIN."
        )
    return path


def run_ffmpeg(args: list[str | Path], cwd: Path | None = None, overwrite: bool = False) -> subprocess.CompletedProcess[str]:
    """Run FFmpeg with captured stderr for clear diagnostics."""
    flag = "-y" if overwrite else "-n"
    cmd = [require_binary("ffmpeg"), "-nostdin", "-hide_banner", "-loglevel", "error", flag, *map(str, args)]
    proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg failed ({proc.returncode}):\n{proc.stderr.strip()}")
    return proc


def ffprobe_json(media_path: Path) -> dict[str, Any]:
    """Inspect media streams and format metadata using ffprobe."""
    cmd = [
        require_binary("ffprobe"),
        "-v",
        "error",
        "-show_streams",
        "-show_format",
        "-of",
        "json",
        str(media_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFprobe failed for {media_path}: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def _list_ffmpeg_capability(kind: str) -> set[str]:
    ffmpeg = find_binary("ffmpeg")
    if not ffmpeg:
        return set()
    proc = subprocess.run([ffmpeg, "-hide_banner", f"-{kind}"], capture_output=True, text=True)
    if proc.returncode != 0:
        return set()
    items: set[str] = set()
    for line in proc.stdout.splitlines():
        parts = line.strip().split()
        if len(parts) >= 2 and parts[0] not in ("Filters:", "Encoders:", "------", "V.....", "A....."):
            items.add(parts[1])
    return items


def select_video_encoder(prefer_gpu: bool = False) -> str:
    """Choose an available hardware H.264 encoder when requested, else safe CPU libx264."""
    encoders = _list_ffmpeg_capability("encoders")
    if prefer_gpu:
        for enc in HW_ENCODERS:
            if enc in encoders:
                return enc
    if "libx264" in encoders:
        return "libx264"
    raise RuntimeError("No supported H.264 encoder found in FFmpeg (expected libx264).")


def has_python_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def doctor() -> dict[str, Any]:
    """Run non-destructive environment diagnostics and return structured JSON."""
    ffmpeg = find_binary("ffmpeg")
    ffprobe = find_binary("ffprobe")
    filters = _list_ffmpeg_capability("filters") if ffmpeg else set()
    encoders = _list_ffmpeg_capability("encoders") if ffmpeg else set()
    font_files = sorted(p.name for p in FONTS_DIR.glob("*.ttf")) if FONTS_DIR.is_dir() else []

    ffmpeg_version = None
    if ffmpeg:
        out = subprocess.run([ffmpeg, "-version"], capture_output=True, text=True)
        if out.returncode == 0 and out.stdout:
            ffmpeg_version = out.stdout.splitlines()[0].strip()

    missing_filters = [f for f in REQUIRED_FILTERS if f not in filters]
    missing_encoders = [e for e in REQUIRED_ENCODERS if e not in encoders]
    available_hw = [e for e in HW_ENCODERS if e in encoders]

    from .motion_renderer import find_chromium, html_engine_available

    chrome_bin = find_chromium()
    has_pw = has_python_module("playwright")
    checks = {
        "python": {
            "version": platform.python_version(),
            "ok": tuple(map(int, platform.python_version_tuple()[:2])) >= (3, 10),
        },
        "platform": platform.platform(),
        "ffmpeg": {"path": ffmpeg, "version": ffmpeg_version, "ok": bool(ffmpeg)},
        "ffprobe": {"path": ffprobe, "ok": bool(ffprobe)},
        "filters": {"missing": missing_filters, "ok": bool(ffmpeg) and not missing_filters},
        "encoders": {"missing": missing_encoders, "gpu_candidates": available_hw, "ok": bool(ffmpeg) and not missing_encoders},
        "fonts": {"bundled": font_files, "ok": "Hind.ttf" in font_files},
        "html_motion_engine": {
            "chromium": chrome_bin,
            "playwright": has_pw,
            "available": html_engine_available(),
            "fallback": "ASS/libass",
        },
        "optional_ai": {
            "pillow": has_python_module("PIL"),
            "faster_whisper": has_python_module("faster_whisper"),
            "whisper": has_python_module("whisper"),
            "silero_vad_or_torch": has_python_module("torch"),
            "numpy": has_python_module("numpy"),
            "node": shutil.which("node") is not None,
        },
    }
    checks["ok"] = all(
        checks[k]["ok"] for k in ("python", "ffmpeg", "ffprobe", "filters", "encoders", "fonts")
    )
    return checks
