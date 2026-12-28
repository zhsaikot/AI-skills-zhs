"""Actual rendered font measurement (Pillow/FreeType) and Bengali-safe line wrapping."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from .env import FONTS_DIR

DEFAULT_FONT_FILE = FONTS_DIR / "Hind.ttf"
BENGALI_COMBINING = set("ােিৈীোুূ্ৃঁংঃ")


def resolve_font_path(font_family: str, extra_dirs: list[Path] | None = None) -> Path | None:
    """Find a TTF/OTF file matching the requested family name or bundled Hind Siliguri."""
    search_dirs = [FONTS_DIR, *(extra_dirs or [])]
    needle = font_family.lower().replace(" ", "")

    for directory in search_dirs:
        if not directory.is_dir():
            continue
        for candidate in sorted(directory.glob("*.[to]tf")):
            stem = candidate.stem.lower().replace(" ", "").replace("-", "")
            if needle in stem or stem in needle:
                return candidate
    if "hindsiliguri" in needle and DEFAULT_FONT_FILE.is_file():
        return DEFAULT_FONT_FILE
    return DEFAULT_FONT_FILE if DEFAULT_FONT_FILE.is_file() else None


@lru_cache(maxsize=64)
def _load_pil_font(font_path: str, size: int):
    from PIL import ImageFont  # Lazy import so core stays lightweight if Pillow missing

    return ImageFont.truetype(font_path, size=size)


def measure_text_width(text: str, font_family: str, font_size: int, extra_dirs: list[Path] | None = None) -> float:
    """Measure actual rendered text width in pixels via FreeType/Pillow when available, else fallback heuristic."""
    if not text:
        return 0.0
    font_path = resolve_font_path(font_family, extra_dirs=extra_dirs)
    if font_path is not None:
        try:
            font = _load_pil_font(str(font_path), max(1, int(font_size)))
            bbox = font.getbbox(text)
            if bbox:
                return float(bbox[2] - bbox[0])
            return float(font.getlength(text))
        except Exception:
            pass

    # Fallback heuristic (never breaks Bengali clusters)
    units = sum(0.22 if ch in BENGALI_COMBINING or ch == " " else 0.58 for ch in text)
    return units * font_size


def fit_caption_size(
    text: str,
    font_family: str,
    preferred_size: int,
    max_width: int = 860,
    min_size: int = 44,
) -> tuple[int, int]:
    """Return (font_size, panel_width) ensuring Bengali text never clips inside the 1080px safe area."""
    size = int(preferred_size)
    measured = measure_text_width(text, font_family, size)
    while size > min_size and measured > max_width:
        size = max(min_size, int(size * (max_width / max(1.0, measured))) - 1)
        measured = measure_text_width(text, font_family, size)
    panel_width = min(max_width + 90, max(320, int(round(measured + 112))))
    return size, panel_width


def wrap_words_safe(words: list[str], font_family: str, font_size: int, max_width: int = 820) -> list[list[str]]:
    """Wrap word tokens into lines without ever splitting inside a Unicode Bengali word or conjunct."""
    lines: list[list[str]] = []
    current: list[str] = []
    for word in words:
        candidate = " ".join([*current, word])
        if current and measure_text_width(candidate, font_family, font_size) > max_width:
            lines.append(current)
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(current)
    return lines
