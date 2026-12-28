"""Bengali caption engine and 15 reusable ASS motion-graphics components."""

from __future__ import annotations

import re
from typing import Any

from .fonts import fit_caption_size
from .schema import PLATFORM_SAFE_ZONES

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def hex_to_ass(color: str) -> str:
    """Convert #RRGGBB to ASS BGR color &HBBGGRR&."""
    if not HEX_RE.match(color):
        raise ValueError(f"Expected #RRGGBB color, got {color!r}")
    return f"&H{color[5:7]}{color[3:5]}{color[1:3]}&"


def ass_alpha(opacity: float) -> str:
    """Convert opacity (0..1) to ASS alpha hex &HXX& (00=opaque, FF=transparent)."""
    alpha = max(0, min(255, round(255 * (1.0 - opacity))))
    return f"&H{alpha:02X}&"


def format_timestamp(seconds: float, ass: bool = True) -> str:
    """Format seconds as ASS (H:MM:SS.cc) or SRT (HH:MM:SS,mmm)."""
    scale = 100 if ass else 1000
    total = max(0, round(seconds * scale))
    sec, rem = divmod(total, scale)
    hours, sec = divmod(sec, 3600)
    minutes, sec = divmod(sec, 60)
    if ass:
        return f"{hours:01}:{minutes:02}:{sec:02}.{rem:02}"
    return f"{hours:02}:{minutes:02}:{sec:02},{rem:03}"


def sanitize_ass_text(text: Any) -> str:
    s = str(text)
    if any(ch in s for ch in "{}\\\r\n"):
        s = s.replace("{", "(").replace("}", ")").replace("\\", "/").replace("\r", " ").replace("\n", " ")
    return s.strip()


def apply_vocabulary(word: str, vocab: dict[str, str]) -> str:
    """Apply creator technical-term spelling corrections (exact or case-insensitive)."""
    if not vocab:
        return word
    if word in vocab:
        return vocab[word]
    lower = word.lower()
    for k, v in vocab.items():
        if k.lower() == lower:
            return v
    return word


def rounded_rect_path(w: int, h: int, r: int = 20) -> str:
    r = max(2, min(r, w // 2, h // 2))
    return (
        f"m {r} 0 l {w - r} 0 b {w} 0 {w} 0 {w} {r} "
        f"l {w} {h - r} b {w} {h} {w} {h} {w - r} {h} "
        f"l {r} {h} b 0 {h} 0 {h} 0 {h - r} "
        f"l 0 {r} b 0 0 0 0 {r} 0"
    )


def select_component_for_text(text: str) -> str:
    """Suggest an appropriate motion-graphics component based on spoken Bengali/English content."""
    low = text.lower()
    if any(w in low for w in ("সাবধান", "ভুল", "warning", "সতর্ক", "avoid", "ঝুঁকি")):
        return "WarningCard"
    if any(w in low for w in ("দাম", "টাকা", "৳", "$", "price", "cost", "ফ্রি", "free")):
        return "PriceTag"
    if any(w in low for w in ("vs", "বনাম", "তুলনা", "পার্থক্য", "compare", "better")):
        return "ComparisonCard"
    if any(w in low for w in ("আগে", "পরে", "before", "after")):
        return "BeforeAfter"
    if any(w in low for w in ("ধাপ", "step", "প্রথমে", "দ্বিতীয়", "তৃতীয়")):
        return "StepIndicator"
    if any(w in low for w in ("কোড", "code", "command", "কমান্ড", "script", "python", "ffmpeg")):
        return "CodeBlock"
    if any(w in low for w in ("সাবস্ক্রাইব", "ফলো", "like", "comment", "শেয়ার", "subscribe", "follow")):
        return "SocialCTA"
    if re.search(r"\d+\s*(%|x|×|fps|ms|gb|mb|k|m)", low):
        return "StatCounter"
    return "FeatureCard"


def build_ass_and_srt(
    project: dict[str, Any],
    theme: dict[str, Any],
    duration: float,
) -> tuple[str, str, dict[str, Any]]:
    """Build complete ASS script, SRT subtitles, and structured caption JSON exports."""
    accent = hex_to_ass(theme["accent"])
    secondary = hex_to_ass(theme.get("secondaryAccent", "#38BDF8"))
    fg = hex_to_ass(theme["text"])
    muted = hex_to_ass(theme.get("mutedText", "#CBD5E1"))
    panel_col = hex_to_ass(theme["panel"])
    border_col = hex_to_ass(theme.get("border", "#1E293B"))
    warn_col = hex_to_ass("#F59E0B")
    danger_col = hex_to_ass("#EF4444")
    opacity = float(theme.get("opacity", 0.87))
    radius = int(theme.get("radius", 20))
    slide_ms = int(theme.get("slideMs", 150))
    font = sanitize_ass_text(theme["font"])
    safe_zone_name = project.get("safeZone", theme.get("safeZone", "reels"))
    safe_zone = PLATFORM_SAFE_ZONES.get(safe_zone_name, PLATFORM_SAFE_ZONES["reels"])
    vocab = project.get("vocabulary") or {}
    keywords = {str(k).lower() for k in (project.get("keywords") or [])}

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: A,{font},88,&H00FFFFFF,&H00FFFFFF,&H00140C08,&H80000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Mono,DejaVu Sans Mono,38,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0,0,4,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""

    events: list[str] = []
    srt_lines: list[str] = []
    caption_json: list[dict[str, Any]] = []
    layout_warnings: list[str] = []

    def add_event(a: float, b: float, layer: int, fx: str, text: str, style: str = "A") -> None:
        events.append(f"Dialogue: {layer},{format_timestamp(a)},{format_timestamp(b)},{style},,0,0,0,,{{{fx}}}{text}")

    def move_tag(x: int, y: int, slide: bool = False, dx: int = -42) -> str:
        return rf"\move({x + dx},{y},{x},{y},0,{slide_ms})" if slide and slide_ms > 0 else rf"\pos({x},{y})"

    def draw_panel(
        a: float,
        b: float,
        x: int,
        y: int,
        w: int,
        h: int,
        slide: bool = False,
        fill: str | None = None,
        op: float | None = None,
        r: int | None = None,
        layer: int = 0,
    ) -> None:
        add_event(
            a,
            b,
            layer,
            move_tag(x, y, slide)
            + rf"\an7\1c{fill or panel_col}\1a{ass_alpha(opacity if op is None else op)}\bord0\shad0\p1",
            rounded_rect_path(w, h, radius if r is None else r),
        )

    def draw_bar(a: float, b: float, x: int, y: int, w: int, h: int, color: str, animate_grow: bool = False) -> None:
        fx = rf"\pos({x},{y})\an7\1c{color}\bord0\shad0"
        if animate_grow:
            ms = max(100, round((b - a) * 1000))
            fx += rf"\fscx0\t(0,{ms},\fscx100)"
        add_event(a, b, 2, fx + r"\p1", f"m 0 0 l {w} 0 {w} {h} 0 {h}")

    # --- Style tokens for genuinely distinct layout architectures ---
    caption_style = str(theme.get("captionStyle", "pill-highlight"))
    card_style = str(theme.get("cardStyle", "numbered-underline"))
    border_w = int(theme.get("borderWidth", 0))
    active_text_col = hex_to_ass(theme.get("activeTextColor", "#091019"))

    def draw_outlined_panel(
        a: float,
        b: float,
        x: int,
        y: int,
        w: int,
        h: int,
        slide: bool = False,
        fill: str | None = None,
        op: float | None = None,
        r: int | None = None,
        stroke: str | None = None,
        stroke_w: int = 0,
        layer: int = 0,
    ) -> None:
        bord_tag = rf"\3c{stroke}\bord{stroke_w}" if stroke and stroke_w > 0 else r"\bord0"
        add_event(
            a,
            b,
            layer,
            move_tag(x, y, slide)
            + rf"\an7\1c{fill or panel_col}\1a{ass_alpha(opacity if op is None else op)}{bord_tag}\shad0\p1",
            rounded_rect_path(w, h, radius if r is None else r),
        )

    # --- Captions (word-by-word with real font measurement + distinct layout systems) ---
    cx = int(theme["captionX"])
    cy = int(theme["captionY"])
    max_panel_w = 1080 - safe_zone["left"] - safe_zone["right"]
    for idx, row in enumerate(project.get("captions", []), 1):
        a, b = float(row[0]), float(row[1])
        raw_words = [apply_vocabulary(sanitize_ass_text(w), vocab) for w in row[2::2]]
        times = [a, *[float(t) for t in row[3::2]], b]
        phrase = " ".join(raw_words)
        size, panel_w = fit_caption_size(
            phrase,
            font_family=font,
            preferred_size=int(theme["captionSize"]),
            max_width=max(420, min(860, max_panel_w - 60)),
        )
        panel_h = max(132, int(size * 1.66))
        if caption_style == "cinema-bar":
            panel_w = min(980, max(panel_w + 120, 760))
            panel_h = max(124, int(size * 1.58))
        elif caption_style == "neon-terminal":
            panel_w = min(960, panel_w + 56)

        px = max(20, min(1080 - panel_w - 20, cx - panel_w // 2))
        py = max(safe_zone["top"], min(1920 - panel_h - 40, cy - panel_h // 2))
        if py + panel_h > 1920 - safe_zone["bottom"]:
            layout_warnings.append(f"Caption #{idx} enters bottom safe zone ({safe_zone_name}).")

        if caption_style == "underline-clean":
            # No heavy box! Floating typography + sleek animated accent underline
            draw_bar(a, b, px + 36, py + panel_h - 14, panel_w - 72, 5, accent, animate_grow=True)
        elif caption_style == "split-badge":
            draw_outlined_panel(a, b, px, py, panel_w, panel_h, r=radius, stroke=border_col, stroke_w=2, layer=0)
            draw_bar(a, b, px, py + 18, 10, panel_h - 36, accent)
        elif caption_style == "bold-box":
            draw_outlined_panel(a, b, px, py, panel_w, panel_h, r=max(14, radius), stroke=accent, stroke_w=max(4, border_w), layer=0)
        elif caption_style == "editorial-rule":
            draw_outlined_panel(a, b, px, py, panel_w, panel_h, r=4, layer=0)
            draw_bar(a, b, px, py, 10, panel_h, accent)
            draw_bar(a, b, px + 10, py + panel_h - 3, panel_w - 10, 3, border_col)
        elif caption_style == "glass-stroke":
            draw_outlined_panel(a, b, px, py, panel_w, panel_h, op=min(0.74, opacity), r=max(24, radius), stroke=accent, stroke_w=2, layer=0)
        elif caption_style == "neon-terminal":
            draw_outlined_panel(a, b, px, py, panel_w, panel_h, r=6, stroke=accent, stroke_w=3, layer=0)
            add_event(a, b, 2, rf"\pos({px + 28},{py + panel_h // 2})\an4\fs{max(28, size // 2)}\1c{accent}", "//", style="Mono")
        elif caption_style == "cinema-bar":
            draw_outlined_panel(a, b, px, py, panel_w, panel_h, op=0.80, r=6, layer=0)
            draw_bar(a, b, px, py, panel_w, 3, accent)
        else:
            # pill-highlight (default Mint)
            draw_panel(a, b, px, py, panel_w, panel_h, slide=False, layer=0)

        srt_lines.append(f"{idx}\n{format_timestamp(a, False)} --> {format_timestamp(b, False)}\n{phrase}\n")

        word_entries = []
        text_x = px + panel_w // 2 + (16 if caption_style == "neon-terminal" else 0)
        for j, word in enumerate(raw_words):
            t0, t1 = times[j], times[j + 1]
            word_entries.append({"word": word, "start": round(t0, 3), "end": round(t1, 3)})
            tokens = []
            for k, val in enumerate(raw_words):
                is_active = bool(theme.get("highlight", True)) and j == k
                is_keyword = val.lower().strip("!?.,:;।") in keywords
                if caption_style == "bold-box" and is_active:
                    tokens.append(rf"{{\1c{accent}\3c{active_text_col}\bord4\fscx108\fscy108}}{val}{{\rA\fs{size}\bord3\shad2}}")
                else:
                    col = accent if is_active else (secondary if is_keyword else fg)
                    tokens.append(rf"{{\1c{col}}}{val}")
            bord = 5 if caption_style == "underline-clean" else 3
            add_event(t0, t1, 3, rf"\pos({text_x},{py + panel_h // 2})\an5\fs{size}\bord{bord}\shad2", " ".join(tokens))

        caption_json.append({"index": idx, "start": a, "end": b, "text": phrase, "words": word_entries})

    # --- Build unified graphics list (preserving legacy cards[]) ---
    graphics: list[dict[str, Any]] = []
    if theme.get("cards", True):
        for i, row in enumerate(project.get("cards", []), 1):
            a, b, tag, title = row
            graphics.append(
                {
                    "type": "FeatureCard",
                    "start": float(a),
                    "end": float(b),
                    "number": f"{i:02}",
                    "tag": sanitize_ass_text(tag),
                    "title": sanitize_ass_text(title),
                }
            )
        graphics.extend(project.get("graphics", []))

    # --- Render all 15 motion-graphics components ---
    gx = int(theme.get("cardX", 70))
    gy = int(theme.get("cardY", 164))
    gw = int(theme.get("cardWidth", 810))
    tag_sz = int(theme.get("cardTagSize", 33))
    title_sz = int(theme.get("cardTitleSize", 64))

    for i, g in enumerate(graphics, 1):
        gtype = g.get("type", "FeatureCard")
        a, b = float(g["start"]), float(g["end"])
        x = int(g.get("x", gx))
        y = int(g.get("y", gy))
        w = int(g.get("width", gw))
        tag = sanitize_ass_text(g.get("tag", gtype.upper()))
        title = sanitize_ass_text(g.get("title", ""))
        subtitle = sanitize_ass_text(g.get("subtitle", ""))

        if gtype == "HookTitle":
            h = 190
            draw_panel(a, b, x, y, w, h, slide=True, layer=1)
            draw_bar(a, b, x + 28, y + 26, 10, h - 52, accent)
            add_event(a, b, 2, move_tag(x + 58, y + 54, True) + rf"\an4\fs{tag_sz}\1c{accent}", tag)
            add_event(a, b, 2, move_tag(x + 58, y + 124, True) + rf"\an4\fs{min(76, title_sz + 8)}\1c{fg}", title)

        elif gtype == "FeatureCard":
            num = sanitize_ass_text(g.get("number", f"{i:02}"))
            if card_style == "pill-badge":
                # ZHS Signature: Eyebrow pill + left dual-tone bar + crisp bordered card
                h = 172
                draw_outlined_panel(a, b, x, y, w, h, slide=True, r=radius, stroke=border_col, stroke_w=2, layer=1)
                draw_bar(a, b, x, y + 22, 10, h - 44, accent)
                pill_w = min(320, max(150, len(tag) * 17 + 44))
                draw_outlined_panel(a, b, x + 36, y + 24, pill_w, 44, slide=True, fill=accent, op=0.18, r=22, stroke=accent, stroke_w=1, layer=2)
                add_event(a, b, 3, move_tag(x + 36 + pill_w // 2, y + 46, True) + rf"\an5\fs26\1c{accent}", tag)
                add_event(a, b, 3, move_tag(x + 36, y + 116, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "minimal-chip":
                # Apple Minimal: Ultra-compact floating pill chip + dot indicator
                chip_w = min(w, max(440, len(title) * 32 + 170))
                h = 112
                draw_outlined_panel(a, b, x, y + 18, chip_w, h, slide=True, op=min(0.78, opacity), r=56, stroke=border_col, stroke_w=2, layer=1)
                draw_outlined_panel(a, b, x + 34, y + 58, 32, 32, slide=True, fill=accent, op=1.0, r=16, layer=2)
                add_event(a, b, 3, move_tag(x + 86, y + 74, True) + rf"\an4\fs{min(54, title_sz)}\1c{fg}", title)
            elif card_style == "sticker-bold":
                # Creator Pop: Accent top tab + thick bright border card
                h = 160
                draw_outlined_panel(a, b, x, y + 28, w, h - 18, slide=True, r=20, stroke=accent, stroke_w=5, layer=1)
                tab_w = min(300, max(160, len(tag) * 18 + 44))
                draw_outlined_panel(a, b, x + 28, y, tab_w, 46, slide=True, fill=accent, op=1.0, r=14, layer=2)
                add_event(a, b, 3, move_tag(x + 28 + tab_w // 2, y + 23, True) + rf"\an5\fs26\1c{active_text_col}", tag)
                add_event(a, b, 3, move_tag(x + 42, y + 104, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "editorial-header":
                # Editorial: Sharp magazine layout with double horizontal rules
                h = 158
                draw_outlined_panel(a, b, x, y, w, h, slide=True, r=2, layer=1)
                draw_bar(a, b, x, y, 12, h, accent)
                draw_bar(a, b, x + 32, y + 58, w - 64, 2, accent)
                draw_bar(a, b, x + 32, y + h - 18, w - 64, 2, border_col)
                add_event(a, b, 3, move_tag(x + 32, y + 32, True) + rf"\an4\fs28\1c{accent}", f"{num}  —  {tag}")
                add_event(a, b, 3, move_tag(x + 32, y + 104, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "glass-frame":
                # Glass Pro: Frosted luminous glass card with crisp bright outline
                h = 156
                draw_outlined_panel(a, b, x, y, w, h, slide=True, op=0.68, r=28, stroke=accent, stroke_w=2, layer=1)
                add_event(a, b, 3, move_tag(x + 40, y + 48, True) + rf"\an4\fs{tag_sz}\1c{accent}", f"◆  {tag}")
                add_event(a, b, 3, move_tag(x + 40, y + 104, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "terminal-brackets":
                # Cyber Purple: Sharp neon frame + monospace [01] tag + corner ticks
                h = 160
                draw_outlined_panel(a, b, x, y, w, h, slide=True, r=6, stroke=accent, stroke_w=3, layer=1)
                draw_bar(a, b, x, y, 28, 6, secondary)
                draw_bar(a, b, x + w - 28, y + h - 6, 28, 6, secondary)
                add_event(a, b, 3, move_tag(x + 34, y + 46, True) + rf"\an4\fs28\1c{secondary}", f"[ {num} ] {tag}", style="Mono")
                add_event(a, b, 3, move_tag(x + 34, y + 106, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "cinema-lower":
                # Cinematic / Sunset: Wide sleek strip with thin top hairline + clean tracking
                band_w = min(940, max(w, 860))
                h = 148
                draw_outlined_panel(a, b, x, y, band_w, h, slide=True, op=0.78, r=6, layer=1)
                draw_bar(a, b, x, y, band_w, 4, accent)
                add_event(a, b, 3, move_tag(x + 38, y + 44, True) + rf"\an4\fs{tag_sz}\1c{accent}", f"{tag}   •   {num}")
                add_event(a, b, 3, move_tag(x + 38, y + 102, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "midnight-rail":
                # Midnight: Thin vertical glow rail + status dot
                h = 152
                draw_outlined_panel(a, b, x, y, w, h, slide=True, r=14, stroke=border_col, stroke_w=2, layer=1)
                draw_bar(a, b, x + 22, y + 24, 6, h - 48, accent)
                add_event(a, b, 3, move_tag(x + 52, y + 46, True) + rf"\an4\fs{tag_sz}\1c{accent}", f"● {tag}")
                add_event(a, b, 3, move_tag(x + 52, y + 104, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            else:
                # numbered-underline (classic Mint default!)
                h = 155
                draw_panel(a, b, x, y, w, h, slide=True, layer=1)
                add_event(a, b, 2, move_tag(x + 76, y + 77, True) + rf"\an5\fs56\1c{accent}", num)
                add_event(a, b, 2, move_tag(x + 145, y + 45, True) + rf"\an4\fs{tag_sz}\1c{accent}", tag)
                add_event(a, b, 2, move_tag(x + 145, y + 101, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
                draw_bar(a, b, x + 30, y + 144, w - 60, 4, accent, animate_grow=True)

        elif gtype == "StatCounter":
            value = sanitize_ass_text(g.get("value", title))
            label = sanitize_ass_text(g.get("label", subtitle or tag))
            h = 170
            draw_panel(a, b, x, y, w, h, slide=True, layer=1)
            add_event(a, b, 2, move_tag(x + 44, y + 72, True) + rf"\an4\fs86\1c{accent}", value)
            add_event(a, b, 2, move_tag(x + 44, y + 132, True) + rf"\an4\fs34\1c{muted}", label)
            draw_bar(a, b, x + 44, y + 158, w - 88, 4, secondary, animate_grow=True)

        elif gtype in ("ComparisonCard", "BeforeAfter"):
            left_label = sanitize_ass_text(g.get("leftLabel", "BEFORE" if gtype == "BeforeAfter" else "A"))
            left_val = sanitize_ass_text(g.get("leftValue", title))
            right_label = sanitize_ass_text(g.get("rightLabel", "AFTER" if gtype == "BeforeAfter" else "B"))
            right_val = sanitize_ass_text(g.get("rightValue", subtitle))
            half = (w - 18) // 2
            h = 165
            draw_panel(a, b, x, y, half, h, slide=True, layer=1)
            draw_panel(a, b, x + half + 18, y, half, h, slide=True, layer=1)
            add_event(a, b, 2, move_tag(x + 28, y + 48, True) + rf"\an4\fs28\1c{muted}", left_label)
            add_event(a, b, 2, move_tag(x + 28, y + 108, True) + rf"\an4\fs48\1c{fg}", left_val)
            add_event(a, b, 2, move_tag(x + half + 46, y + 48, True) + rf"\an4\fs28\1c{accent}", right_label)
            add_event(a, b, 2, move_tag(x + half + 46, y + 108, True) + rf"\an4\fs48\1c{accent}", right_val)

        elif gtype == "StepIndicator":
            step = int(g.get("step", i))
            total = max(step, int(g.get("total", max(step, 3))))
            h = 148
            draw_panel(a, b, x, y, w, h, slide=True, layer=1)
            add_event(a, b, 2, move_tag(x + 36, y + 44, True) + rf"\an4\fs30\1c{accent}", f"STEP {step} / {total}")
            add_event(a, b, 2, move_tag(x + 36, y + 96, True) + rf"\an4\fs52\1c{fg}", title)
            seg_w = (w - 72 - (total - 1) * 10) // total
            for s_idx in range(total):
                draw_bar(a, b, x + 36 + s_idx * (seg_w + 10), y + 132, seg_w, 6, accent if s_idx < step else border_col)

        elif gtype == "TechLogoReveal":
            badge = sanitize_ass_text(g.get("badge", tag[:2] or "AI"))
            h = 152
            draw_panel(a, b, x, y, w, h, slide=True, layer=1)
            draw_panel(a, b, x + 24, y + 26, 100, 100, slide=True, fill=accent, op=0.18, r=24, layer=1)
            add_event(a, b, 2, move_tag(x + 74, y + 76, True) + rf"\an5\fs46\1c{accent}", badge)
            add_event(a, b, 2, move_tag(x + 148, y + 54, True) + rf"\an4\fs30\1c{secondary}", tag)
            add_event(a, b, 2, move_tag(x + 148, y + 104, True) + rf"\an4\fs58\1c{fg}", title)

        elif gtype == "PriceTag":
            price = sanitize_ass_text(g.get("price", title))
            note = sanitize_ass_text(g.get("note", subtitle or tag))
            h = 156
            draw_panel(a, b, x, y, min(w, 640), h, slide=True, layer=1)
            draw_bar(a, b, x, y, 12, h, accent)
            add_event(a, b, 2, move_tag(x + 38, y + 52, True) + rf"\an4\fs30\1c{muted}", note)
            add_event(a, b, 2, move_tag(x + 38, y + 110, True) + rf"\an4\fs70\1c{accent}", price)

        elif gtype == "CodeBlock":
            code_line = sanitize_ass_text(g.get("code", title))
            h = 152
            draw_panel(a, b, x, y, w, h, slide=True, fill=hex_to_ass("#0B0F17"), op=0.94, r=16, layer=1)
            add_event(a, b, 2, move_tag(x + 30, y + 36, True) + rf"\an4\fs26\1c{accent}", tag or "CODE")
            add_event(a, b, 2, move_tag(x + 30, y + 98, True) + rf"\an4\fs36\1c{fg}", code_line, style="Mono")

        elif gtype == "ScreenHighlight":
            bw = int(g.get("width", 420))
            bh = int(g.get("height", 200))
            add_event(
                a,
                b,
                2,
                rf"\pos({x},{y})\an7\1a&HFF&\3c{accent}\bord5\shad0\p1",
                rounded_rect_path(bw, bh, 18),
            )
            if title:
                add_event(a, b, 2, rf"\pos({x},{max(40, y - 40)})\an7\fs34\1c{accent}\bord2", title)

        elif gtype == "AnimatedArrow":
            label = sanitize_ass_text(g.get("title", ""))
            add_event(a, b, 2, rf"\move({x - 24},{y},{x},{y},0,220)\an4\fs68\1c{accent}\bord2", f"➜ {label}".strip())

        elif gtype == "ProgressBar":
            py = int(g.get("y", safe_zone["top"] - 24))
            draw_bar(a, b, 60, max(20, py), 960, 8, border_col)
            draw_bar(a, b, 60, max(20, py), 960, 8, accent, animate_grow=True)

        elif gtype == "WarningCard":
            h = 152
            c_col = danger_col if g.get("severity") == "error" else warn_col
            draw_panel(a, b, x, y, w, h, slide=True, layer=1)
            draw_bar(a, b, x, y, 14, h, c_col)
            add_event(a, b, 2, move_tag(x + 38, y + 48, True) + rf"\an4\fs30\1c{c_col}", f"! {tag}")
            add_event(a, b, 2, move_tag(x + 38, y + 104, True) + rf"\an4\fs52\1c{fg}", title)

        elif gtype == "SocialCTA":
            handle = sanitize_ass_text(g.get("handle", subtitle))
            h = 136
            cta_y = int(g.get("y", 1560))
            draw_panel(a, b, x, cta_y, min(w, 720), h, slide=True, layer=1)
            add_event(a, b, 2, move_tag(x + 36, cta_y + 46, True) + rf"\an4\fs42\1c{accent}", title or "Subscribe / Follow")
            if handle:
                add_event(a, b, 2, move_tag(x + 36, cta_y + 98, True) + rf"\an4\fs30\1c{muted}", handle)

        elif gtype == "EndCard":
            ey = int(g.get("y", 720))
            draw_panel(a, b, 90, ey, 900, 320, slide=False, layer=1)
            add_event(a, b, 2, rf"\pos(540,{ey + 95})\an5\fs36\1c{accent}", tag or "THANKS FOR WATCHING")
            add_event(a, b, 2, rf"\pos(540,{ey + 175})\an5\fs68\1c{fg}", title or "Follow for more")
            if subtitle:
                add_event(a, b, 2, rf"\pos(540,{ey + 250})\an5\fs36\1c{muted}", subtitle)

    meta = {"captionCount": len(caption_json), "graphicsCount": len(graphics), "warnings": layout_warnings, "captions": caption_json}
    return header + "\n" + "\n".join(events) + "\n", "\n".join(srt_lines), meta
