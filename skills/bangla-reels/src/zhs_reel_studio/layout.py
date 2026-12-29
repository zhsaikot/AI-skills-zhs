"""Smart video-aware placement optimizer for captions and info cards."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

from .env import has_python_module, run_ffmpeg
from .schema import PLATFORM_SAFE_ZONES

# Preset vertical slots (in 1080x1920 playres coordinates) keyed by subject location
SUBJECT_ZONE_SLOTS: dict[str, dict[str, int]] = {
    "talking_head": {"cardY": 164, "captionY": 1340},
    "mobile_monitor": {"cardY": 146, "captionY": 1440},
    "fullscreen_gameplay": {"cardY": 136, "captionY": 1480},
    "desktop_screen": {"cardY": 146, "captionY": 1440},
    "mobile_screen": {"cardY": 142, "captionY": 1490},
    "product_closeup": {"cardY": 154, "captionY": 1450},
    "facecam_gameplay": {"cardY": 140, "captionY": 1160},
    "landscape": {"cardY": 160, "captionY": 1420},
    "vertical": {"cardY": 164, "captionY": 1340},
    "multicam": {"cardY": 152, "captionY": 1380},
    # Legacy aliases
    "screen_top": {"cardY": 146, "captionY": 1440},
    "screen_full": {"cardY": 142, "captionY": 1480},
    "center": {"cardY": 158, "captionY": 1410},
    "lower_subject": {"cardY": 176, "captionY": 520},
}


def _zone_busyness_score(image_path: Path, y_start: int, y_end: int) -> float:
    """Estimate visual clutter (edge + variance energy) inside a horizontal band using Pillow."""
    from PIL import Image, ImageFilter, ImageStat

    img = Image.open(image_path).convert("L")
    w, h = img.size
    top = max(0, int((y_start / 1920.0) * h))
    bot = min(h, max(top + 8, int((y_end / 1920.0) * h)))
    crop = img.crop((int(w * 0.08), top, int(w * 0.92), bot))
    edges = crop.filter(ImageFilter.FIND_EDGES)
    edge_mean = ImageStat.Stat(edges).mean[0]
    luma_std = ImageStat.Stat(crop).stddev[0]
    return float(edge_mean * 1.4 + luma_std * 0.6)


def suggest_optimal_placement(
    source: Path | None,
    safe_zone_name: str = "reels",
    subject_zone: str | None = None,
    sample_time: float = 1.0,
) -> dict[str, Any]:
    """Recommend clean, non-overlapping cardY and captionY avoiding busy frame regions."""
    sz = PLATFORM_SAFE_ZONES.get(safe_zone_name, PLATFORM_SAFE_ZONES["reels"])
    min_card_y = sz["top"] + 16
    max_caption_y = 1920 - sz["bottom"] - 90

    if subject_zone and subject_zone in SUBJECT_ZONE_SLOTS:
        preset = SUBJECT_ZONE_SLOTS[subject_zone]
        return {
            "cardY": max(min_card_y, preset["cardY"]),
            "captionY": min(max_caption_y, preset["captionY"]),
            "cardX": sz["left"] + 14,
            "captionX": 540,
            "strategy": f"preset:{subject_zone}",
            "safeZone": safe_zone_name,
        }

    if source and source.is_file() and has_python_module("PIL"):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                frame = Path(tmp) / "probe.png"
                run_ffmpeg(
                    ["-ss", f"{max(0.0, sample_time):.2f}", "-i", source, "-vf", "scale=270:480", "-frames:v", "1", frame],
                    overwrite=True,
                )
                card_candidates = [min_card_y, min_card_y + 90, min_card_y + 180]
                cap_candidates = [1320, 1400, 1470, 1220]
                cap_candidates = [y for y in cap_candidates if y <= max_caption_y] or [max_caption_y]

                best_card_y = min(card_candidates, key=lambda y: _zone_busyness_score(frame, y, y + 170))
                best_cap_y = min(
                    [y for y in cap_candidates if y > best_card_y + 260] or [max_caption_y],
                    key=lambda y: _zone_busyness_score(frame, y - 80, y + 80),
                )
                return {
                    "cardY": int(best_card_y),
                    "captionY": int(best_cap_y),
                    "cardX": sz["left"] + 14,
                    "captionX": 540,
                    "strategy": "frame-density-auto",
                    "safeZone": safe_zone_name,
                }
        except Exception:
            pass

    return {
        "cardY": max(min_card_y, 164),
        "captionY": min(max_caption_y, 1340),
        "cardX": sz["left"] + 14,
        "captionX": 508,
        "strategy": "default-safe-zone",
        "safeZone": safe_zone_name,
    }
