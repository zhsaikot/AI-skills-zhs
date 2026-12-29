"""Modular design-system theme loader, validator, and non-destructive version saver."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .env import THEMES_DIR
from .paths import resolve_media_path

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

THEME_DEFAULTS: dict[str, Any] = {
    "name": "Custom",
    "font": "Hind Siliguri",
    "accent": "#53FFB7",
    "secondaryAccent": "#38BDF8",
    "text": "#FFFFFF",
    "mutedText": "#CBD5E1",
    "panel": "#091019",
    "border": "#1E293B",
    "opacity": 0.87,
    "radius": 20,
    "captionSize": 89,
    "captionX": 508,
    "captionY": 1340,
    "cardX": 70,
    "cardY": 164,
    "cardWidth": 810,
    "cardTitleSize": 64,
    "cardTagSize": 33,
    "slideMs": 150,
    "highlight": True,
    "cards": True,
    "musicDb": -25,
    "sfxDb": -19,
    "hdrNpl": 410,
    "hdrPeak": 4.5,
    "saturation": 1.02,
    "gamma": 1.03,
    "contrast": 1.0,
    "crf": 16,
    "safeZone": "reels",
    "captionStyle": "pill-highlight",
    "cardStyle": "numbered-underline",
    "borderWidth": 0,
    "activeTextColor": "#091019",
    "showAccentBar": True,
    "animationProfile": "zhs-elite",
    "soundProfile": "clean-digital",
    "transition": "cut",
    "glow": False,
    "animSpeed": 1.0,
}

REQUIRED_THEME_KEYS = ("font", "accent", "text", "panel", "opacity", "captionSize", "captionX", "captionY")


def validate_theme(theme: dict[str, Any], name: str = "<theme>") -> list[str]:
    """Validate theme design tokens and return a list of actionable errors."""
    errors: list[str] = []
    for key in REQUIRED_THEME_KEYS:
        if key not in theme:
            errors.append(f"{name}: missing required key '{key}'")

    for color_key in ("accent", "secondaryAccent", "text", "mutedText", "panel", "border"):
        if color_key in theme and not (isinstance(theme[color_key], str) and HEX_RE.match(theme[color_key])):
            errors.append(f"{name}: '{color_key}' must be #RRGGBB, got {theme.get(color_key)!r}")

    opacity = theme.get("opacity", 0.87)
    if not isinstance(opacity, (int, float)) or not (0.0 <= opacity <= 1.0):
        errors.append(f"{name}: 'opacity' must be between 0 and 1, got {opacity!r}")

    font = theme.get("font", "")
    if not isinstance(font, str) or not font.strip() or "," in font:
        errors.append(f"{name}: 'font' must be a single non-empty family name without commas")

    for coord in ("captionX", "captionY", "cardX", "cardY"):
        if coord in theme and not (0 <= float(theme[coord]) <= 1920):
            errors.append(f"{name}: '{coord}' out of bounds (0..1920): {theme[coord]}")

    crf = theme.get("crf", 16)
    if not isinstance(crf, (int, float)) or not (0 <= crf <= 51):
        errors.append(f"{name}: 'crf' must be between 0 and 51, got {crf!r}")

    return errors


def list_themes() -> list[dict[str, Any]]:
    """List all built-in JSON themes sorted cleanly with Mint highlighted."""
    items: list[dict[str, Any]] = []
    if not THEMES_DIR.is_dir():
        return items
    for path in sorted(THEMES_DIR.glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8-sig"))
        merged = {**THEME_DEFAULTS, **raw}
        items.append(
            {
                "id": path.stem,
                "name": merged.get("name", path.stem.replace("-", " ").title()),
                "accent": merged["accent"],
                "panel": merged["panel"],
                "path": str(path),
            }
        )
    return items


def load_theme(theme_ref: str | dict[str, Any], project_dir: Path) -> tuple[dict[str, Any], str]:
    """Load a theme by built-in id, relative/absolute .json path, or inline dict."""
    if isinstance(theme_ref, dict):
        merged = {**THEME_DEFAULTS, **theme_ref}
        errs = validate_theme(merged, "inline-theme")
        if errs:
            raise ValueError("; ".join(errs))
        return merged, str(merged.get("name", "inline"))

    if not isinstance(theme_ref, str) or not theme_ref.strip():
        raise ValueError("Theme reference must be a theme name or path to a .json file.")

    if theme_ref.endswith(".json"):
        path = resolve_media_path(theme_ref, project_dir)
        theme_id = path.stem if path else theme_ref
    else:
        path = THEMES_DIR / f"{theme_ref}.json"
        theme_id = theme_ref

    if path is None or not path.is_file():
        available = ", ".join(t["id"] for t in list_themes())
        raise FileNotFoundError(f"Theme '{theme_ref}' not found. Available built-ins: {available}")

    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    merged = {**THEME_DEFAULTS, **raw}
    if "name" not in raw:
        merged["name"] = theme_id.replace("-", " ").title()
    errs = validate_theme(merged, theme_id)
    if errs:
        raise ValueError("; ".join(errs))
    return merged, theme_id


def save_theme_version(theme_data: dict[str, Any], dest_path: Path, overwrite: bool = False) -> Path:
    """Save a new validated theme JSON without overwriting existing versions unless requested."""
    merged = {**THEME_DEFAULTS, **theme_data}
    errs = validate_theme(merged, dest_path.stem)
    if errs:
        raise ValueError("; ".join(errs))
    if dest_path.exists() and not overwrite:
        raise FileExistsError(f"Refusing to overwrite existing theme file: {dest_path}")
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    dest_path.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return dest_path
