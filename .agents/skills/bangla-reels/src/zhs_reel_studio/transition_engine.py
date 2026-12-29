"""Transition Engine — modular FFmpeg transition presets matched to video pacing."""

from __future__ import annotations

TRANSITIONS: dict[str, dict[str, object]] = {
    "cut": {"xfade": None, "duration": 0.0, "feel": "sharp"},
    "dissolve": {"xfade": "fade", "duration": 0.25, "feel": "smooth"},
    "fadeblack": {"xfade": "fadeblack", "duration": 0.30, "feel": "cinematic"},
    "fadewhite": {"xfade": "fadewhite", "duration": 0.22, "feel": "impact"},
    "slideleft": {"xfade": "smoothleft", "duration": 0.24, "feel": "energetic"},
    "slideright": {"xfade": "smoothright", "duration": 0.24, "feel": "energetic"},
    "slideup": {"xfade": "slideup", "duration": 0.22, "feel": "editorial"},
    "wipeleft": {"xfade": "wipeleft", "duration": 0.24, "feel": "tech"},
    "zoomin": {"xfade": "zoomin", "duration": 0.20, "feel": "gaming"},
    "circleopen": {"xfade": "circleopen", "duration": 0.28, "feel": "reveal"},
}


def get_transition(name: str) -> dict[str, object]:
    return dict(TRANSITIONS.get(name, TRANSITIONS["cut"]))
