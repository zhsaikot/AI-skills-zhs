"""Sound Design Engine — theme-matched audio profiles (authorized local assets only)."""

from __future__ import annotations

SOUND_PROFILES: dict[str, dict[str, object]] = {
    "clean-digital": {"musicDb": -25, "sfxDb": -19, "targetLufs": -15.0, "cueStyle": "soft-pop"},
    "cyber-synth": {"musicDb": -23, "sfxDb": -17, "targetLufs": -14.5, "cueStyle": "glitch-blip"},
    "cinematic-sub": {"musicDb": -24, "sfxDb": -18, "targetLufs": -14.0, "cueStyle": "sub-whoosh"},
    "esports-hit": {"musicDb": -21, "sfxDb": -15, "targetLufs": -13.5, "cueStyle": "punch-hit"},
    "minimal-click": {"musicDb": -28, "sfxDb": -23, "targetLufs": -16.0, "cueStyle": "micro-click"},
    "retro-blip": {"musicDb": -24, "sfxDb": -18, "targetLufs": -15.0, "cueStyle": "8bit-blip"},
    "news-stinger": {"musicDb": -26, "sfxDb": -18, "targetLufs": -15.0, "cueStyle": "news-ping"},
    "luxury-soft": {"musicDb": -27, "sfxDb": -22, "targetLufs": -15.5, "cueStyle": "silk-sweep"},
    "manga-whoosh": {"musicDb": -22, "sfxDb": -15, "targetLufs": -14.0, "cueStyle": "fast-slash"},
    "documentary-warm": {"musicDb": -27, "sfxDb": -23, "targetLufs": -16.0, "cueStyle": "warm-swell"},
}


def resolve_sound_profile(name: str | None) -> dict[str, object]:
    return dict(SOUND_PROFILES.get(name or "clean-digital", SOUND_PROFILES["clean-digital"]))
