"""Local personal creator memory stored strictly outside the public repository."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

DEFAULT_MEMORY = {
    "default_theme": "mint",
    "platform": "reels",
    "vocabulary": {},
    "color_preferences": {"hdrNpl": 410, "hdrPeak": 4.5, "saturation": 1.02},
    "audio_preferences": {"targetLufs": -15.0, "musicDb": -25.0, "sfxDb": -19.0},
    "branding": {"handle": "", "cta": "Follow for more tech reels"},
    "approved_designs": [],
}


def get_memory_path() -> Path:
    """Resolve local-only memory file path (never inside the public skill repo)."""
    override = os.getenv("ZHS_REEL_MEMORY_PATH")
    if override:
        return Path(override).resolve()
    return Path.home() / ".zhs-reel-studio" / "memory.json"


def load_memory() -> dict[str, Any]:
    path = get_memory_path()
    if not path.is_file():
        return dict(DEFAULT_MEMORY)
    data = json.loads(path.read_text(encoding="utf-8"))
    return {**DEFAULT_MEMORY, **data}


def save_memory(updates: dict[str, Any]) -> Path:
    current = load_memory()
    for key, val in updates.items():
        if isinstance(val, dict) and isinstance(current.get(key), dict):
            current[key] = {**current[key], **val}
        else:
            current[key] = val
    path = get_memory_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(current, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path
