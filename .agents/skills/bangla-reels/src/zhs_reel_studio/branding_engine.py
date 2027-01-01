"""Branding Engine — reusable creator watermark, handle badge, and outro identity."""

from __future__ import annotations

from typing import Any


def render_branding_watermark(
    duration: float,
    branding: dict[str, Any] | None,
    accent_ass: str,
    fg_ass: str,
    add_event,
    width=1080,
) -> None:
    """Render subtle non-obstructive creator handle watermark when configured."""
    if not branding:
        return
    handle = str(branding.get("handle", "")).strip()
    if not handle:
        return
    pos = str(branding.get("position", "top-right"))
    x, y, an = (width - 90, 92, 9) if pos == "top-right" else (90, 92, 7)
    add_event(
        0.0,
        duration,
        4,
        rf"\pos({x},{y})\an{an}\fs26\1c{fg_ass}\1a&H66&\3c{accent_ass}\bord0\shad1",
        handle,
    )
