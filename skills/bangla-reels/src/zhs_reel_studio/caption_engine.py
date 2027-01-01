"""Independent Caption Engine — 15 Bengali-Unicode-safe animated caption styles."""

from __future__ import annotations

import re
from typing import Any

from .fonts import fit_caption_size

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

CAPTION_STYLES: tuple[str, ...] = (
    "karaoke",
    "word-pop",
    "highlight-pill",
    "kinetic-stack",
    "cinematic-subtitle",
    "sliding-mask",
    "floating-words",
    "bounce-caption",
    "outline-fill",
    "dual-tone",
    "typewriter",
    "spotlight",
    "marker-highlight",
    "giant-keyword",
    "gradient-sweep",
)

# Map legacy v2 style names cleanly to v3 independent styles
LEGACY_STYLE_MAP: dict[str, str] = {
    "pill-highlight": "highlight-pill",
    "split-badge": "dual-tone",
    "underline-clean": "floating-words",
    "bold-box": "word-pop",
    "editorial-rule": "marker-highlight",
    "glass-stroke": "spotlight",
    "neon-terminal": "typewriter",
    "cinema-bar": "cinematic-subtitle",
}


def normalize_caption_style(style: str) -> str:
    s = style.lower().strip()
    s = LEGACY_STYLE_MAP.get(s, s)
    return s if s in CAPTION_STYLES else "highlight-pill"


def _hex_to_ass(color: str) -> str:
    if not HEX_RE.match(color):
        color = "#FFFFFF"
    return f"&H{color[5:7]}{color[3:5]}{color[1:3]}&"


def _ass_alpha(opacity: float) -> str:
    return f"&H{max(0, min(255, round(255 * (1.0 - opacity)))):02X}&"


def _round_rect(w: int, h: int, r: int = 18) -> str:
    r = max(2, min(r, w // 2, h // 2))
    return (
        f"m {r} 0 l {w - r} 0 b {w} 0 {w} 0 {w} {r} "
        f"l {w} {h - r} b {w} {h} {w} {h} {w - r} {h} "
        f"l {r} {h} b 0 {h} 0 {h} 0 {h - r} "
        f"l 0 {r} b 0 0 0 0 {r} 0"
    )


def render_caption_phrase(
    *,
    idx: int,
    a: float,
    b: float,
    words: list[str],
    times: list[float],
    theme: dict[str, Any],
    safe_zone: dict[str, int],
    keywords: set[str],
    add_event,
    caption_style_override: str | None = None,
) -> tuple[dict[str, Any], list[str]]:
    """Render one Bengali-safe phrase using any of the 15 caption styles (never breaks conjuncts)."""
    style = normalize_caption_style(caption_style_override or str(theme.get("captionStyle", "highlight-pill")))
    accent = _hex_to_ass(theme["accent"])
    secondary = _hex_to_ass(theme.get("secondaryAccent", "#38BDF8"))
    fg = _hex_to_ass(theme["text"])
    muted = _hex_to_ass(theme.get("mutedText", "#CBD5E1"))
    panel_col = _hex_to_ass(theme["panel"])
    border_col = _hex_to_ass(theme.get("border", "#1E293B"))
    active_txt = _hex_to_ass(theme.get("activeTextColor", "#091019"))
    opacity = float(theme.get("opacity", 0.87))
    radius = int(theme.get("radius", 20))
    font = str(theme["font"])
    cx = int(theme["captionX"])
    cy = int(theme["captionY"])
    speed = float(theme.get("animSpeed", 1.0))
    glow = r"\blur2" if theme.get("glow", False) else ""

    phrase = " ".join(words)
    cw, ch = safe_zone.get("width", 1080), safe_zone.get("height", 1920)
    max_panel_w = cw - safe_zone["left"] - safe_zone["right"]
    size, panel_w = fit_caption_size(
        phrase,
        font_family=font,
        preferred_size=int(theme["captionSize"]),
        max_width=max(420, min(880, max_panel_w - 48)),
    )
    panel_h = max(130, int(size * 1.68))
    if style == "kinetic-stack":
        panel_h = max(210, int(size * 2.5))
    elif style == "cinematic-subtitle":
        panel_w = min(980, max(panel_w + 130, 780))
        panel_h = max(116, int(size * 1.52))
    elif style == "typewriter":
        panel_w = min(960, panel_w + 64)

    panel_w = min(panel_w, max_panel_w)
    px = max(safe_zone["left"], min(cw - panel_w - safe_zone["right"], cx - panel_w // 2))
    py = max(safe_zone["top"], min(ch - panel_h - 40, cy - panel_h // 2))
    warnings: list[str] = []
    if py + panel_h > ch - safe_zone["bottom"]:
        warnings.append(f"Caption #{idx} enters bottom safe zone.")

    mid_x = px + panel_w // 2
    mid_y = py + panel_h // 2
    anim_ms = max(60, round(180 / max(0.3, speed)))

    # --- Container / Structural Backdrop per caption style ---
    def draw_box(fill: str, op: float, r: int, stroke: str | None = None, bw: int = 0) -> None:
        st = rf"\3c{stroke}\bord{bw}" if stroke and bw > 0 else r"\bord0"
        add_event(a, b, 0, rf"\pos({px},{py})\an7\1c{fill}\1a{_ass_alpha(op)}{st}\shad0\p1", _round_rect(panel_w, panel_h, r))

    def draw_bar(x: int, y: int, w: int, h: int, color: str, grow: bool = False) -> None:
        fx = rf"\pos({x},{y})\an7\1c{color}\bord0\shad0"
        if grow:
            ms = max(100, round((b - a) * 1000))
            fx += rf"\fscx0\t(0,{ms},\fscx100)"
        add_event(a, b, 2, fx + r"\p1", f"m 0 0 l {w} 0 {w} {h} 0 {h}")

    if style == "highlight-pill":
        draw_box(panel_col, opacity, max(20, radius))
    elif style == "karaoke":
        draw_box(panel_col, min(0.84, opacity), max(14, radius), border_col, 2)
        draw_bar(px + 20, py + panel_h - 10, panel_w - 40, 5, accent, grow=True)
    elif style == "word-pop":
        draw_box(panel_col, min(0.95, opacity), max(14, radius), accent, 5)
    elif style == "kinetic-stack":
        draw_box(panel_col, min(0.88, opacity), 6)
        draw_bar(px, py, 14, panel_h, accent)
    elif style == "cinematic-subtitle":
        draw_box(panel_col, 0.72, 4)
        draw_bar(px, py, panel_w, 3, accent)
        draw_bar(px, py + panel_h - 3, panel_w, 3, border_col)
    elif style == "sliding-mask":
        draw_box(panel_col, opacity, 8, border_col, 2)
    elif style == "floating-words":
        # Boxless ultra-clean typography + subtle accent underline
        draw_bar(px + 40, py + panel_h - 12, panel_w - 80, 4, accent, grow=True)
    elif style == "bounce-caption":
        draw_box(panel_col, min(0.9, opacity), 28, accent, 3)
    elif style == "outline-fill":
        draw_box(panel_col, 0.35, 16, accent, 2)
    elif style == "dual-tone":
        draw_box(panel_col, opacity, radius, border_col, 2)
        draw_bar(px, py + 16, 12, panel_h - 32, accent)
    elif style == "typewriter":
        draw_box(panel_col, 0.92, 6, accent, 3)
        add_event(a, b, 2, rf"\pos({px + 26},{mid_y})\an4\fs{max(28, size // 2)}\1c{accent}", "//", style="Mono")
    elif style == "spotlight":
        draw_box(panel_col, 0.70, max(24, radius), accent, 2)
    elif style == "marker-highlight":
        draw_box(panel_col, 0.90, 4)
        draw_bar(px, py + panel_h - 18, panel_w, 12, accent)
    elif style == "giant-keyword":
        draw_box(panel_col, 0.86, 12, border_col, 2)
    elif style == "gradient-sweep":
        draw_box(panel_col, 0.84, 24, secondary, 2)
        draw_bar(px + 24, py + 6, panel_w - 48, 4, accent, grow=True)

    # --- Per-word Bengali-safe timing & animation ---
    word_entries = []
    tx = mid_x + (18 if style == "typewriter" else 0)
    for j, word in enumerate(words):
        t0, t1 = times[j], times[j + 1]
        word_entries.append({"word": word, "start": round(t0, 3), "end": round(t1, 3)})

        if style == "typewriter":
            # Whole-word progressive reveal — NEVER splits Bengali grapheme clusters!
            visible = words[: j + 1]
            msg = " ".join(rf"{{\1c{accent if k == j else fg}}}{w}" for k, w in enumerate(visible))
            add_event(t0, t1, 3, rf"\pos({tx},{mid_y})\an5\fs{size}\bord2\shad1", msg)
            continue

        if style == "kinetic-stack" and len(words) >= 2:
            # Two-line stacked kinetic presentation
            top_line = " ".join(rf"{{\1c{accent if k == j else fg}}}{w}" for k, w in enumerate(words[:-1]))
            bot_word = words[-1]
            bot_col = accent if j == len(words) - 1 else secondary
            add_event(t0, t1, 3, rf"\pos({mid_x},{py + int(panel_h * 0.36)})\an5\fs{max(40, size - 8)}\bord2", top_line)
            add_event(t0, t1, 3, rf"\pos({mid_x},{py + int(panel_h * 0.72)})\an5\fs{min(96, size + 12)}\1c{bot_col}\bord3{glow}", bot_word)
            continue

        tokens = []
        for k, val in enumerate(words):
            active = j == k
            is_kw = val.lower().strip("!?.,:;।") in keywords
            if style == "word-pop" and active:
                tokens.append(rf"{{\1c{accent}\3c{active_txt}\bord4\fscx110\fscy110}}{val}{{\rA\fs{size}\bord3\shad2}}")
            elif style == "bounce-caption" and active:
                tokens.append(rf"{{\1c{accent}\fscx112\fscy112\t(0,{anim_ms},\fscx100\fscy100)}}{val}{{\rA\fs{size}\bord3}}")
            elif style == "outline-fill":
                c = accent if active else fg
                bord = 2 if active else 4
                alpha = r"\1a&H00&" if active else r"\1a&H99&"
                tokens.append(rf"{{\1c{c}\3c{accent}\bord{bord}{alpha}}}{val}{{\rA\fs{size}\bord3}}")
            elif style == "spotlight":
                c = accent if active else (secondary if is_kw else muted)
                tokens.append(rf"{{\1c{c}\1a&H{'00' if active else '70'}&}}{val}")
            elif style == "marker-highlight" and active:
                tokens.append(rf"{{\1c{active_txt}\3c{accent}\bord6\shad0}}{val}{{\rA\1c{fg}\fs{size}\bord0\shad0}}")
            elif style == "giant-keyword" and (active or is_kw):
                tokens.append(rf"{{\1c{accent}\fscx116\fscy116}}{val}{{\rA\fs{size}\bord3}}")
            elif style == "dual-tone":
                c = accent if active else (secondary if k % 2 == 1 else fg)
                tokens.append(rf"{{\1c{c}}}{val}")
            elif style == "gradient-sweep":
                c = accent if k <= j else (secondary if k == j + 1 else fg)
                tokens.append(rf"{{\1c{c}}}{val}")
            else:
                c = accent if active else (secondary if is_kw else fg)
                tokens.append(rf"{{\1c{c}}}{val}")

        fx = rf"\pos({tx},{mid_y})\an5\fs{size}\bord{0 if style == 'marker-highlight' else (4 if style == 'floating-words' else 3)}\shad{0 if style == 'marker-highlight' else 2}{glow}"
        if style == "sliding-mask":
            fx = rf"\pos({tx},{mid_y})\clip({px},{py},{px + 10},{py + panel_h})\t(0,{anim_ms},\clip({px},{py},{px + panel_w},{py + panel_h}))\an5\fs{size}\bord3\shad2"
        add_event(t0, t1, 3, fx, " ".join(tokens))

    return {"index": idx, "start": a, "end": b, "style": style, "text": phrase, "words": word_entries}, warnings
