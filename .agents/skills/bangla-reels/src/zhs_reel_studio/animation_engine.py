"""Animation Engine — easing curves, spring physics, overshoot, mask reveals, and stagger helpers."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class AnimationProfile:
    """Reusable animation language attached independently to any theme or component."""

    name: str
    entrance: str = "slide_left"     # slide_left, slide_up, pop_overshoot, mask_wipe, zoom_in, fade, snap
    duration_ms: int = 180
    overshoot_scale: int = 108       # Used by pop_overshoot/spring
    intensity: float = 1.0           # 0.0 (subtle/off) .. 1.5 (energetic)
    stagger_ms: int = 45
    float_amp: int = 0               # Optional gentle vertical float in px
    use_blur: bool = False


ANIMATION_PROFILES: dict[str, AnimationProfile] = {
    "fluid-glass": AnimationProfile("fluid-glass", "fade", 260, 104, 0.85, 55, float_amp=4),
    "kinetic-snap": AnimationProfile("kinetic-snap", "pop_overshoot", 140, 118, 1.35, 30),
    "esports-impact": AnimationProfile("esports-impact", "snap", 110, 116, 1.4, 25),
    "swiss-grid": AnimationProfile("swiss-grid", "mask_wipe", 220, 100, 0.8, 50),
    "cinema-ease": AnimationProfile("cinema-ease", "fade", 360, 102, 0.65, 70),
    "hud-scan": AnimationProfile("hud-scan", "slide_left", 160, 105, 1.0, 35),
    "luxury-glide": AnimationProfile("luxury-glide", "slide_up", 320, 103, 0.6, 65),
    "retro-step": AnimationProfile("retro-step", "snap", 90, 100, 1.1, 40),
    "manga-slam": AnimationProfile("manga-slam", "zoom_in", 120, 124, 1.5, 25),
    "doc-calm": AnimationProfile("doc-calm", "slide_up", 280, 100, 0.6, 60),
    "zhs-elite": AnimationProfile("zhs-elite", "pop_overshoot", 165, 110, 1.05, 35),
}


def cubic_bezier(t: float, p1x: float, p1y: float, p2x: float, p2y: float) -> float:
    """Evaluate 1D approximation of a cubic-bezier easing curve for t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    u = 1.0 - t
    return 3 * u * u * t * p1y + 3 * u * t * t * p2y + t * t * t


def spring_overshoot(t: float, damping: float = 0.62, stiffness: float = 9.0) -> float:
    """Damped spring curve starting at 0, overshooting slightly above 1, and settling at 1."""
    t = max(0.0, min(1.0, t))
    return 1.0 - math.exp(-damping * stiffness * t) * math.cos(stiffness * t)


def resolve_profile(name_or_dict: str | dict[str, Any] | None) -> AnimationProfile:
    if isinstance(name_or_dict, dict):
        return AnimationProfile(**{k: v for k, v in name_or_dict.items() if k in AnimationProfile.__dataclass_fields__})
    if isinstance(name_or_dict, str) and name_or_dict in ANIMATION_PROFILES:
        return ANIMATION_PROFILES[name_or_dict]
    return ANIMATION_PROFILES["zhs-elite"]


def ass_entrance_tags(
    x: int,
    y: int,
    profile: AnimationProfile,
    w: int = 800,
    h: int = 160,
    speed: float = 1.0,
) -> str:
    """Return ASS override tags for entrance animation without breaking Bengali shaping."""
    dur = max(60, int(round(profile.duration_ms / max(0.25, speed))))
    dist = int(round(48 * profile.intensity))
    mode = profile.entrance

    if mode == "fade":
        return rf"\pos({x},{y})\fad({dur},{max(80, dur // 2)})"
    if mode == "slide_up":
        return rf"\move({x},{y + dist},{x},{y},0,{dur})\fad({min(160, dur)},90)"
    if mode == "pop_overshoot":
        s = profile.overshoot_scale
        half = max(40, dur // 2)
        return rf"\pos({x},{y})\fscx84\fscy84\t(0,{half},\fscx{s}\fscy{s})\t({half},{dur},\fscx100\fscy100)"
    if mode == "zoom_in":
        return rf"\pos({x},{y})\fscx145\fscy145\t(0,{dur},\fscx100\fscy100)\fad(40,60)"
    if mode == "mask_wipe":
        return rf"\pos({x},{y})\clip({x - 80},{y - 90},{x + 1},{y + max(240, h)})\t(0,{dur},\clip({x - 80},{y - 90},{x + max(1080, w) + 40},{y + max(260, h) + 40}))"
    if mode == "snap":
        return rf"\move({x - int(dist * 0.7)},{y},{x},{y},0,{dur})"
    return rf"\move({x - dist},{y},{x},{y},0,{dur})\fad({min(120, dur)},80)"


def ass_glow_tag(enabled: bool = False, strength: float = 1.0) -> str:
    if not enabled:
        return ""
    blur = max(1.0, min(8.0, round(2.5 * strength, 1)))
    return rf"\blur{blur}"
