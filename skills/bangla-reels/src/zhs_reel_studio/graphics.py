"""Modular ASS/SRT/JSON orchestrator wiring Caption, Infographic, Animation, Branding & 20+ Design Systems."""

from __future__ import annotations

import re
from typing import Any

from .animation_engine import ass_entrance_tags, resolve_profile
from .branding_engine import render_branding_watermark
from .caption_engine import render_caption_phrase
from .infographic_engine import render_infographic
from .motion import draw_beats, resolve_beats
from .studio import family, feature, theme_for, zone_for
from .schema import PLATFORM_SAFE_ZONES
from .text import apply_vocabulary, normalize_caption_word, sanitize_ass_text

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def hex_to_ass(color: str) -> str:
    if not HEX_RE.match(color):
        raise ValueError(f"Expected #RRGGBB color, got {color!r}")
    return f"&H{color[5:7]}{color[3:5]}{color[1:3]}&"


def ass_alpha(opacity: float) -> str:
    return f"&H{max(0, min(255, round(255 * (1.0 - opacity)))):02X}&"


def format_timestamp(seconds: float, ass: bool = True) -> str:
    scale = 100 if ass else 1000
    total = max(0, round(seconds * scale))
    sec, rem = divmod(total, scale)
    hours, sec = divmod(sec, 3600)
    minutes, sec = divmod(sec, 60)
    return f"{hours:01}:{minutes:02}:{sec:02}.{rem:02}" if ass else f"{hours:02}:{minutes:02}:{sec:02},{rem:03}"


def rounded_rect_path(w: int, h: int, r: int = 20) -> str:
    r = max(2, min(r, w // 2, h // 2))
    return (
        f"m {r} 0 l {w - r} 0 b {w} 0 {w} 0 {w} {r} "
        f"l {w} {h - r} b {w} {h} {w} {h} {w - r} {h} "
        f"l {r} {h} b 0 {h} 0 {h} 0 {h - r} "
        f"l 0 {r} b 0 0 0 0 {r} 0"
    )


def select_component_for_text(text: str) -> str:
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
    if any(w in low for w in ("fps", "benchmark", "বেঞ্চমার্ক")):
        return "BenchmarkChart"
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
    theme = theme_for(project, theme)
    accent = hex_to_ass(theme["accent"])
    secondary = hex_to_ass(theme.get("secondaryAccent", "#38BDF8"))
    fg = hex_to_ass(theme["text"])
    muted = hex_to_ass(theme.get("mutedText", "#CBD5E1"))
    panel_col = hex_to_ass(theme["panel"])
    border_col = hex_to_ass(theme.get("border", "#1E293B"))
    active_txt = hex_to_ass(theme.get("activeTextColor", "#091019"))
    warn_col = hex_to_ass("#F59E0B")
    danger_col = hex_to_ass("#EF4444")
    opacity = float(theme.get("opacity", 0.87))
    radius = int(theme.get("radius", 20))
    slide_ms = int(theme.get("slideMs", 150))
    anim_speed = float(theme.get("animSpeed", 1.0))
    anim_profile = resolve_profile(theme.get("animationProfile", "zhs-elite"))
    font = sanitize_ass_text(theme["font"])
    safe_zone_name = project.get("safeZone", theme.get("safeZone", "reels"))
    safe_zone = PLATFORM_SAFE_ZONES.get(safe_zone_name, PLATFORM_SAFE_ZONES["reels"])
    safe_zone = zone_for(project, safe_zone)
    cw, ch = safe_zone["width"], safe_zone["height"]
    vocab = project.get("vocabulary") or {}
    keywords = {str(k).lower() for k in (project.get("keywords") or [])}
    card_style = str(theme.get("cardStyle", "numbered-underline"))

    look = family(project.get("look", theme.get("look", "classic")), card_style)
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {cw}
PlayResY: {ch}
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: A,{font},88,&H00FFFFFF,&H00FFFFFF,&H00140C08,&H80000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Mono,DejaVu Sans Mono,36,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0,0,4,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""

    events: list[str] = []
    srt_lines: list[str] = []
    caption_json: list[dict[str, Any]] = []
    layout_warnings: list[str] = []

    def add_event(a: float, b: float, layer: int, fx: str, text: str, style: str = "A") -> None:
        events.append(f"Dialogue: {layer},{format_timestamp(a)},{format_timestamp(b)},{style},,0,0,0,,{{{fx}}}{text}")

    def move_tag(x: int, y: int, slide: bool = False, dx: int = -42) -> str:
        if not slide:
            return rf"\pos({x},{y})"
        return ass_entrance_tags(x, y, anim_profile, speed=anim_speed) if dx == -42 else rf"\move({x + dx},{y},{x},{y},0,{slide_ms})"

    def draw_panel(
        a: float, b: float, x: int, y: int, w: int, h: int,
        slide: bool = False, fill: str | None = None, op: float | None = None,
        r: int | None = None, stroke: str | None = None, bw: int = 0, layer: int = 0,
    ) -> None:
        st = rf"\3c{stroke}\bord{bw}" if stroke and bw > 0 else r"\bord0"
        add_event(
            a, b, layer,
            move_tag(x, y, slide) + rf"\an7\1c{fill or panel_col}\1a{ass_alpha(opacity if op is None else op)}{st}\shad0\p1",
            rounded_rect_path(w, h, radius if r is None else r),
        )

    def draw_poly(a: float, b: float, x: int, y: int, path: str, fill: str, op: float = 0.9, stroke: str | None = None, bw: int = 0, layer: int = 1, slide: bool = True) -> None:
        st = rf"\3c{stroke}\bord{bw}" if stroke and bw > 0 else r"\bord0"
        add_event(a, b, layer, move_tag(x, y, slide) + rf"\an7\1c{fill}\1a{ass_alpha(op)}{st}\shad0\p1", path)

    def draw_bar(a: float, b: float, x: int, y: int, w: int, h: int, color: str, animate_grow: bool = False) -> None:
        fx = rf"\pos({x},{y})\an7\1c{color}\bord0\shad0"
        if animate_grow:
            ms = max(100, round((b - a) * 1000))
            fx += rf"\fscx0\t(0,{ms},\fscx100)"
        add_event(a, b, 2, fx + r"\p1", f"m 0 0 l {w} 0 {w} {h} 0 {h}")

    # --- Optional Creator Branding Watermark ---
    render_branding_watermark(duration, project.get("branding"), accent, fg, add_event, cw)

    # --- Independent Caption Engine (15 Bengali-safe styles) ---
    cap_override = project.get("captionStyle")
    for idx, row in enumerate(project.get("captions", []), 1):
        a, b = float(row[0]), float(row[1])
        raw_words = [normalize_caption_word(w, vocab) for w in row[2::2]]
        times = [a, *[float(t) for t in row[3::2]], b]
        srt_lines.append(f"{idx}\n{format_timestamp(a, False)} --> {format_timestamp(b, False)}\n{' '.join(raw_words)}\n")
        if "arena" in project:
            from .arena import caption
            caption_json.append(caption(idx, raw_words, times, theme["_wide"], add_event, project["arena"]))
            continue
        entry, warns = render_caption_phrase(
            idx=idx, a=a, b=b, words=raw_words, times=times,
            theme=theme, safe_zone=safe_zone, keywords=keywords,
            add_event=add_event, caption_style_override=cap_override,
        )
        caption_json.append(entry)
        layout_warnings.extend(warns)

    # --- Unified Graphics List (preserving legacy cards[]) ---
    graphics: list[dict[str, Any]] = []
    if theme.get("cards", True):
        for i, row in enumerate(project.get("cards", []), 1):
            a, b, tag, title = row
            graphics.append({"type": "FeatureCard", "start": float(a), "end": float(b), "number": f"{i:02}", "tag": sanitize_ass_text(tag), "title": sanitize_ass_text(title)})
        graphics.extend(project.get("graphics", []))

    gx = int(theme.get("cardX", 70))
    gy = int(theme.get("cardY", 164))
    gw = int(theme.get("cardWidth", 810))
    tag_sz = int(theme.get("cardTagSize", 32))
    title_sz = int(theme.get("cardTitleSize", 60))

    for i, g in enumerate(graphics, 1):
        if theme["_wide"]:
            g = {**g, **g.get("wide", {})}
        gtype = g.get("type", "FeatureCard")
        x = int(g.get("x", gx))
        y = int(g.get("y", gy))
        w = int(g.get("width", gw))

        # Delegate 28 universal tech & gaming infographics first
        if render_infographic(
            item=g, idx=i, x=x, y=y, w=w, theme=theme,
            accent=accent, secondary=secondary, fg=fg, muted=muted,
            panel_col=panel_col, border_col=border_col,
            draw_panel=draw_panel, draw_bar=draw_bar,
            add_event=add_event, move_tag=move_tag, clean=sanitize_ass_text,
        ):
            continue

        a, b = float(g["start"]), float(g["end"])
        tag = sanitize_ass_text(g.get("tag", gtype.upper()))
        title = sanitize_ass_text(g.get("title", ""))
        subtitle = sanitize_ass_text(g.get("subtitle", ""))
        num = sanitize_ass_text(g.get("number", f"{i:02}"))

        if gtype == "FeatureCard":
            # === 20 NEW FLAGSHIP & PREMIUM ARCHITECTURES + 9 CLASSIC STYLES ===
            treatment = family(g.get("look", look), card_style)
            if treatment != "classic":
                feature(treatment, a, b, x, y, w, tag, title, num, theme,
                        (accent, secondary, fg, panel_col), add_event, rounded_rect_path)
            elif card_style == "liquid-glass":
                # Frosted luminous curved lens + top specular highlight + floating icon orb
                draw_panel(a, b, x, y, w, 178, True, panel_col, 0.52, 40, accent, 2, 1)
                draw_bar(a, b, x + 56, y + 6, w - 112, 3, fg)
                draw_panel(a, b, x + 28, y + 40, 98, 98, True, accent, 0.22, 49, fg, 1, 2)
                add_event(a, b, 3, move_tag(x + 77, y + 89, True) + rf"\an5\fs38\1c{fg}", num)
                add_event(a, b, 3, move_tag(x + 150, y + 60, True) + rf"\an4\fs26\1c{accent}", f"○  {tag}")
                add_event(a, b, 3, move_tag(x + 150, y + 114, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "spatial-ui":
                # Layered floating depth cards (shadow card offset behind main frosted plane)
                draw_panel(a, b, x + 18, y + 20, w, 162, True, hex_to_ass("#000000"), 0.42, 34, None, 0, 1)
                draw_panel(a, b, x, y, w, 162, True, panel_col, 0.72, 34, border_col, 2, 2)
                draw_panel(a, b, x + 28, y + 26, 200, 38, True, accent, 0.25, 19, accent, 1, 3)
                add_event(a, b, 4, move_tag(x + 128, y + 45, True) + rf"\an5\fs22\1c{fg}", tag)
                add_event(a, b, 4, move_tag(x + 32, y + 112, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "kinetic-bold":
                # High-impact slanted parallelogram energy banner + giant numeral
                slanted = f"m 36 0 l {w} 0 l {w - 36} 168 l 0 168"
                draw_poly(a, b, x + 10, y + 10, slanted, hex_to_ass("#000000"), 0.55, None, 0, 1)
                draw_poly(a, b, x, y, slanted, accent, 1.0, active_txt, 0, 2)
                add_event(a, b, 3, move_tag(x + 56, y + 52, True) + rf"\an4\fs28\1c{active_txt}", tag)
                add_event(a, b, 3, move_tag(x + 52, y + 112, True) + rf"\an4\fs{min(68, title_sz + 6)}\1c{active_txt}", title)
            elif card_style == "neon-matrix":
                # Dark grid-like cyber box + double glowing border + monospace > prompt
                draw_panel(a, b, x, y, w, 164, True, panel_col, 0.92, 4, accent, 3, 1)
                draw_bar(a, b, x + 18, y + 18, 8, 128, secondary)
                add_event(a, b, 3, move_tag(x + 44, y + 50, True) + rf"\an4\fs26\1c{accent}", f"SYS://{tag}", style="Mono")
                add_event(a, b, 3, move_tag(x + 44, y + 110, True) + rf"\an4\fs{title_sz}\1c{fg}", f"> {title}")
            elif card_style == "esports-elite":
                # Chamfered hexagonal gaming crest + sharp aggressive wing bar
                chamfer = f"m 0 28 l 28 0 l {w} 0 l {w} 136 l {w - 28} 164 l 0 164"
                draw_poly(a, b, x, y, chamfer, panel_col, 0.94, accent, 3, 1)
                draw_poly(a, b, x, y, "m 0 28 l 28 0 l 140 0 l 112 164 l 0 164", accent, 1.0, None, 0, 2)
                add_event(a, b, 3, move_tag(x + 62, y + 82, True) + rf"\an5\fs54\1c{active_txt}", num)
                add_event(a, b, 3, move_tag(x + 158, y + 50, True) + rf"\an4\fs28\1c{accent}", f"▲ {tag}")
                add_event(a, b, 3, move_tag(x + 158, y + 110, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "aaa-cinematic":
                # Widescreen letterbox framing bar + subtle centered brass/gold rule
                draw_bar(a, b, x, y + 10, w, 2, accent)
                draw_panel(a, b, x, y + 16, w, 134, True, panel_col, 0.72, 2, None, 0, 1)
                draw_bar(a, b, x, y + 154, w, 2, accent)
                add_event(a, b, 3, move_tag(x + w // 2, y + 54, True) + rf"\an5\fs26\1c{accent}", f"—  {tag}  —")
                add_event(a, b, 3, move_tag(x + w // 2, y + 108, True) + rf"\an5\fs{title_sz}\1c{fg}", title)
            elif card_style == "hud-interface":
                # Tactical targeting reticle brackets at all 4 corners + telemetry line
                draw_panel(a, b, x, y, w, 158, True, panel_col, 0.74, 2, border_col, 1, 1)
                for cx_b, cy_b in ((x, y), (x + w - 34, y), (x, y + 152), (x + w - 34, y + 152)):
                    draw_bar(a, b, cx_b, cy_b, 34, 6, accent)
                for cx_b, cy_b in ((x, y), (x + w - 6, y), (x, y + 124), (x + w - 6, y + 124)):
                    draw_bar(a, b, cx_b, cy_b, 6, 34, accent)
                add_event(a, b, 3, move_tag(x + 36, y + 48, True) + rf"\an4\fs24\1c{accent}", f"HUD.{num} // {tag}", style="Mono")
                add_event(a, b, 3, move_tag(x + 36, y + 106, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "swiss-modern":
                # Stark international-typographic grid block: solid square index + crisp rule
                draw_panel(a, b, x, y, w, 168, True, panel_col, 0.96, 0, None, 0, 1)
                draw_panel(a, b, x, y, 168, 168, True, accent, 1.0, 0, None, 0, 2)
                add_event(a, b, 3, move_tag(x + 84, y + 84, True) + rf"\an5\fs64\1c{active_txt}", num)
                draw_bar(a, b, x + 196, y + 62, w - 224, 3, fg)
                add_event(a, b, 3, move_tag(x + 196, y + 36, True) + rf"\an4\fs24\1c{muted}", tag)
                add_event(a, b, 3, move_tag(x + 196, y + 114, True) + rf"\an4\fs{min(56, title_sz)}\1c{fg}", title)
            elif card_style == "luxury-black":
                # Deep matte card + razor-thin double champagne frame
                draw_panel(a, b, x, y, w, 168, True, panel_col, 0.95, 2, accent, 2, 1)
                draw_panel(a, b, x + 10, y + 10, w - 20, 148, True, panel_col, 0.95, 2, border_col, 1, 2)
                add_event(a, b, 3, move_tag(x + w // 2, y + 54, True) + rf"\an5\fs24\1c{accent}", f"◆  {tag}  ◆")
                add_event(a, b, 3, move_tag(x + w // 2, y + 112, True) + rf"\an5\fs{title_sz}\1c{fg}", title)
            elif card_style == "tech-blueprint":
                # Engineering schematic card with crosshair index + technical dimension bar
                draw_panel(a, b, x, y, w, 166, True, panel_col, 0.90, 2, fg, 2, 1)
                draw_bar(a, b, x, y + 52, w, 2, accent)
                draw_bar(a, b, x + 120, y, 2, 52, accent)
                add_event(a, b, 3, move_tag(x + 60, y + 26, True) + rf"\an5\fs24\1c{accent}", f"#{num}", style="Mono")
                add_event(a, b, 3, move_tag(x + 144, y + 26, True) + rf"\an4\fs24\1c{fg}", f"SPEC :: {tag}", style="Mono")
                add_event(a, b, 3, move_tag(x + 32, y + 110, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "bento-grid":
                # Two-tile asymmetric bento layout (left metric tile + right headline tile)
                left_w = 190
                draw_panel(a, b, x, y, left_w, 162, True, accent, 0.92, 26, None, 0, 1)
                draw_panel(a, b, x + left_w + 18, y, w - left_w - 18, 162, True, panel_col, 0.88, 26, border_col, 2, 1)
                add_event(a, b, 3, move_tag(x + left_w // 2, y + 68, True) + rf"\an5\fs52\1c{active_txt}", num)
                add_event(a, b, 3, move_tag(x + left_w // 2, y + 122, True) + rf"\an5\fs20\1c{active_txt}", "TOPIC")
                add_event(a, b, 3, move_tag(x + left_w + 48, y + 52, True) + rf"\an4\fs26\1c{accent}", tag)
                add_event(a, b, 3, move_tag(x + left_w + 48, y + 108, True) + rf"\an4\fs{min(56, title_sz)}\1c{fg}", title)
            elif card_style == "newsroom-pro":
                # Broadcast ticker card with solid top red/accent ribbon + bottom rule
                draw_panel(a, b, x, y + 40, w, 126, True, panel_col, 0.95, 2, None, 0, 1)
                draw_panel(a, b, x, y, 250, 44, True, accent, 1.0, 2, None, 0, 2)
                draw_bar(a, b, x, y + 162, w, 6, accent)
                add_event(a, b, 3, move_tag(x + 125, y + 22, True) + rf"\an5\fs24\1c{fg}", f"● {tag}")
                add_event(a, b, 3, move_tag(x + 30, y + 104, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "retro-pixel":
                # Hard offset 8-bit shadow block + chunky square border
                draw_panel(a, b, x + 14, y + 14, w, 154, True, hex_to_ass("#000000"), 0.85, 0, None, 0, 1)
                draw_panel(a, b, x, y, w, 154, True, panel_col, 1.0, 0, accent, 6, 2)
                add_event(a, b, 3, move_tag(x + 32, y + 44, True) + rf"\an4\fs26\1c{secondary}", f"LVL.{num} [{tag}]", style="Mono")
                add_event(a, b, 3, move_tag(x + 32, y + 104, True) + rf"\an4\fs{min(56, title_sz)}\1c{fg}", title)
            elif card_style == "holographic":
                # Dual-offset prismatic stacked strokes
                draw_panel(a, b, x - 6, y - 6, w, 160, True, secondary, 0.22, 26, secondary, 2, 1)
                draw_panel(a, b, x + 6, y + 6, w, 160, True, accent, 0.22, 26, accent, 2, 1)
                draw_panel(a, b, x, y, w, 160, True, panel_col, 0.78, 26, fg, 1, 2)
                add_event(a, b, 3, move_tag(x + 36, y + 50, True) + rf"\an4\fs26\1c{accent}", f"✦ {tag}")
                add_event(a, b, 3, move_tag(x + 36, y + 108, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "minimal-white":
                # Bright crisp paper card with dark ink typography (high daylight contrast!)
                draw_panel(a, b, x, y, w, 156, True, panel_col, 0.96, 18, border_col, 2, 1)
                draw_bar(a, b, x + 28, y + 32, 6, 92, accent)
                add_event(a, b, 3, move_tag(x + 56, y + 52, True) + rf"\an4\fs24\1c{accent}", tag)
                add_event(a, b, 3, move_tag(x + 56, y + 106, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "dark-terminal":
                # macOS/Unix terminal window bar with 3 window dots + monospace header
                draw_panel(a, b, x, y, w, 174, True, panel_col, 0.95, 14, border_col, 2, 1)
                draw_bar(a, b, x, y + 42, w, 2, border_col)
                for d_i, d_hex in enumerate(("#EF4444", "#F59E0B", "#22C55E")):
                    draw_panel(a, b, x + 22 + d_i * 26, y + 14, 14, 14, True, hex_to_ass(d_hex), 1.0, 7, None, 0, 2)
                add_event(a, b, 3, move_tag(x + 114, y + 22, True) + rf"\an4\fs20\1c{muted}", f"~/zhs/{tag.lower()}", style="Mono")
                add_event(a, b, 3, move_tag(x + 30, y + 108, True) + rf"\an4\fs{min(52, title_sz)}\1c{accent}", f"$ {title}", style="Mono")
            elif card_style == "manga-impact":
                # Hard comic offset shadow + starburst-style thick dark/white comic frame
                draw_panel(a, b, x + 16, y + 16, w, 158, True, hex_to_ass("#000000"), 1.0, 0, None, 0, 1)
                draw_panel(a, b, x, y, w, 158, True, accent, 1.0, 0, hex_to_ass("#000000"), 6, 2)
                add_event(a, b, 3, move_tag(x + 36, y + 46, True) + rf"\an4\fs28\1c{active_txt}", f"★ {tag}!")
                add_event(a, b, 3, move_tag(x + 36, y + 108, True) + rf"\an4\fs{min(68, title_sz + 4)}\1c{active_txt}", title)
            elif card_style == "documentary-pro":
                # Quiet archival lower-third bar with vertical marker + understated spacing
                draw_bar(a, b, x, y + 20, 8, 120, accent)
                draw_panel(a, b, x + 16, y + 20, w - 16, 120, True, panel_col, 0.78, 0, None, 0, 1)
                add_event(a, b, 3, move_tag(x + 42, y + 54, True) + rf"\an4\fs24\1c{muted}", f"CHAPTER {num}  |  {tag}")
                add_event(a, b, 3, move_tag(x + 42, y + 104, True) + rf"\an4\fs{min(54, title_sz)}\1c{fg}", title)
            elif card_style == "dynamic-gradient":
                # Layered two-tone gradient-feel pill bar with floating glow accent
                draw_panel(a, b, x, y, w, 162, True, secondary, 0.88, 32, None, 0, 1)
                draw_panel(a, b, x + 8, y + 8, w - 16, 146, True, panel_col, 0.88, 26, accent, 2, 2)
                add_event(a, b, 3, move_tag(x + 42, y + 54, True) + rf"\an4\fs26\1c{accent}", f"● {tag}")
                add_event(a, b, 3, move_tag(x + 42, y + 110, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "zhs-elite":
                # Signature flagship: chamfered luxury frame + crown emblem + dual-accent underline + index
                cham = f"m 0 0 l {w - 28} 0 l {w} 28 l {w} 176 l 28 176 l 0 148"
                draw_poly(a, b, x + 8, y + 10, cham, hex_to_ass("#000000"), 0.5, None, 0, 1)
                draw_poly(a, b, x, y, cham, panel_col, 0.94, accent, 3, 2)
                draw_panel(a, b, x + 28, y + 28, 76, 38, True, accent, 1.0, 6, None, 0, 3)
                add_event(a, b, 4, move_tag(x + 66, y + 47, True) + rf"\an5\fs22\1c{active_txt}", f"ZHS")
                add_event(a, b, 4, move_tag(x + 122, y + 47, True) + rf"\an4\fs26\1c{secondary}", f"{num}  //  {tag}")
                add_event(a, b, 4, move_tag(x + 30, y + 114, True) + rf"\an4\fs{min(64, title_sz + 2)}\1c{fg}", title)
                draw_bar(a, b, x + 30, y + 162, w - 60, 4, accent, animate_grow=True)
            # === Existing v2.1 styles preserved untouched ===
            elif card_style == "pill-badge":
                draw_panel(a, b, x, y, w, 172, True, panel_col, opacity, radius, border_col, 2, 1)
                draw_bar(a, b, x, y + 22, 10, 128, accent)
                pw = min(320, max(150, len(tag) * 17 + 44))
                draw_panel(a, b, x + 36, y + 24, pw, 44, True, accent, 0.18, 22, accent, 1, 2)
                add_event(a, b, 3, move_tag(x + 36 + pw // 2, y + 46, True) + rf"\an5\fs26\1c{accent}", tag)
                add_event(a, b, 3, move_tag(x + 36, y + 116, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "minimal-chip":
                cw = min(w, max(440, len(title) * 32 + 170))
                draw_panel(a, b, x, y + 18, cw, 112, True, panel_col, min(0.78, opacity), 56, border_col, 2, 1)
                draw_panel(a, b, x + 34, y + 58, 32, 32, True, accent, 1.0, 16, None, 0, 2)
                add_event(a, b, 3, move_tag(x + 86, y + 74, True) + rf"\an4\fs{min(54, title_sz)}\1c{fg}", title)
            elif card_style == "sticker-bold":
                draw_panel(a, b, x, y + 28, w, 142, True, panel_col, opacity, 20, accent, 5, 1)
                tw = min(300, max(160, len(tag) * 18 + 44))
                draw_panel(a, b, x + 28, y, tw, 46, True, accent, 1.0, 14, None, 0, 2)
                add_event(a, b, 3, move_tag(x + 28 + tw // 2, y + 23, True) + rf"\an5\fs26\1c{active_txt}", tag)
                add_event(a, b, 3, move_tag(x + 42, y + 104, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "editorial-header":
                draw_panel(a, b, x, y, w, 158, True, panel_col, opacity, 2, None, 0, 1)
                draw_bar(a, b, x, y, 12, 158, accent)
                draw_bar(a, b, x + 32, y + 58, w - 64, 2, accent)
                draw_bar(a, b, x + 32, y + 140, w - 64, 2, border_col)
                add_event(a, b, 3, move_tag(x + 32, y + 32, True) + rf"\an4\fs28\1c{accent}", f"{num}  —  {tag}")
                add_event(a, b, 3, move_tag(x + 32, y + 104, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "glass-frame":
                draw_panel(a, b, x, y, w, 156, True, panel_col, 0.68, 28, accent, 2, 1)
                add_event(a, b, 3, move_tag(x + 40, y + 48, True) + rf"\an4\fs{tag_sz}\1c{accent}", f"◆  {tag}")
                add_event(a, b, 3, move_tag(x + 40, y + 104, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "terminal-brackets":
                draw_panel(a, b, x, y, w, 160, True, panel_col, opacity, 6, accent, 3, 1)
                draw_bar(a, b, x, y, 28, 6, secondary)
                draw_bar(a, b, x + w - 28, y + 154, 28, 6, secondary)
                add_event(a, b, 3, move_tag(x + 34, y + 46, True) + rf"\an4\fs28\1c{secondary}", f"[ {num} ] {tag}", style="Mono")
                add_event(a, b, 3, move_tag(x + 34, y + 106, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "cinema-lower":
                bw = min(940, max(w, 860))
                draw_panel(a, b, x, y, bw, 148, True, panel_col, 0.78, 6, None, 0, 1)
                draw_bar(a, b, x, y, bw, 4, accent)
                add_event(a, b, 3, move_tag(x + 38, y + 44, True) + rf"\an4\fs{tag_sz}\1c{accent}", f"{tag}   •   {num}")
                add_event(a, b, 3, move_tag(x + 38, y + 102, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            elif card_style == "midnight-rail":
                draw_panel(a, b, x, y, w, 152, True, panel_col, opacity, 14, border_col, 2, 1)
                draw_bar(a, b, x + 22, y + 24, 6, 104, accent)
                add_event(a, b, 3, move_tag(x + 52, y + 46, True) + rf"\an4\fs{tag_sz}\1c{accent}", f"● {tag}")
                add_event(a, b, 3, move_tag(x + 52, y + 104, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
            else:
                draw_panel(a, b, x, y, w, 155, True, layer=1)
                add_event(a, b, 2, move_tag(x + 76, y + 77, True) + rf"\an5\fs56\1c{accent}", num)
                add_event(a, b, 2, move_tag(x + 145, y + 45, True) + rf"\an4\fs{tag_sz}\1c{accent}", tag)
                add_event(a, b, 2, move_tag(x + 145, y + 101, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
                draw_bar(a, b, x + 30, y + 144, w - 60, 4, accent, animate_grow=True)
        elif gtype == "HookTitle":
            draw_panel(a, b, x, y, w, 190, True, layer=1)
            draw_bar(a, b, x + 28, y + 26, 10, 138, accent)
            add_event(a, b, 2, move_tag(x + 58, y + 54, True) + rf"\an4\fs{tag_sz}\1c{accent}", tag)
            add_event(a, b, 2, move_tag(x + 58, y + 124, True) + rf"\an4\fs{min(76, title_sz + 8)}\1c{fg}", title)
        elif gtype == "StatCounter":
            draw_panel(a, b, x, y, w, 170, True, layer=1)
            add_event(a, b, 2, move_tag(x + 44, y + 72, True) + rf"\an4\fs86\1c{accent}", sanitize_ass_text(g.get("value", title)))
            add_event(a, b, 2, move_tag(x + 44, y + 132, True) + rf"\an4\fs34\1c{muted}", sanitize_ass_text(g.get("label", subtitle or tag)))
            draw_bar(a, b, x + 44, y + 158, w - 88, 4, secondary, animate_grow=True)
        elif gtype in ("ComparisonCard", "BeforeAfter"):
            half = (w - 18) // 2
            draw_panel(a, b, x, y, half, 165, True, layer=1)
            draw_panel(a, b, x + half + 18, y, half, 165, True, layer=1)
            add_event(a, b, 2, move_tag(x + 28, y + 48, True) + rf"\an4\fs28\1c{muted}", sanitize_ass_text(g.get("leftLabel", "BEFORE" if gtype == "BeforeAfter" else "A")))
            add_event(a, b, 2, move_tag(x + 28, y + 108, True) + rf"\an4\fs48\1c{fg}", sanitize_ass_text(g.get("leftValue", title)))
            add_event(a, b, 2, move_tag(x + half + 46, y + 48, True) + rf"\an4\fs28\1c{accent}", sanitize_ass_text(g.get("rightLabel", "AFTER" if gtype == "BeforeAfter" else "B")))
            add_event(a, b, 2, move_tag(x + half + 46, y + 108, True) + rf"\an4\fs48\1c{accent}", sanitize_ass_text(g.get("rightValue", subtitle)))
        elif gtype == "TechLogoReveal":
            draw_panel(a, b, x, y, w, 152, True, layer=1)
            draw_panel(a, b, x + 24, y + 26, 100, 100, True, accent, 0.18, 24, layer=1)
            add_event(a, b, 2, move_tag(x + 74, y + 76, True) + rf"\an5\fs46\1c{accent}", sanitize_ass_text(g.get("badge", tag[:2] or "AI")))
            add_event(a, b, 2, move_tag(x + 148, y + 54, True) + rf"\an4\fs30\1c{secondary}", tag)
            add_event(a, b, 2, move_tag(x + 148, y + 104, True) + rf"\an4\fs58\1c{fg}", title)
        elif gtype == "PriceTag":
            draw_panel(a, b, x, y, min(w, 640), 156, True, layer=1)
            draw_bar(a, b, x, y, 12, 156, accent)
            add_event(a, b, 2, move_tag(x + 38, y + 52, True) + rf"\an4\fs30\1c{muted}", sanitize_ass_text(g.get("note", subtitle or tag)))
            add_event(a, b, 2, move_tag(x + 38, y + 110, True) + rf"\an4\fs70\1c{accent}", sanitize_ass_text(g.get("price", title)))
        elif gtype == "ScreenHighlight":
            add_event(a, b, 2, rf"\pos({x},{y})\an7\1a&HFF&\3c{accent}\bord5\shad0\p1", rounded_rect_path(int(g.get("width", 420)), int(g.get("height", 200)), 18))
            if title:
                add_event(a, b, 2, rf"\pos({x},{max(40, y - 40)})\an7\fs34\1c{accent}\bord2", title)
        elif gtype == "ProgressBar":
            py = int(g.get("y", safe_zone["top"] - 24))
            draw_bar(a, b, 60, max(20, py), cw - 120, 8, border_col)
            draw_bar(a, b, 60, max(20, py), cw - 120, 8, accent, animate_grow=True)
        elif gtype == "WarningCard":
            c_col = danger_col if g.get("severity") == "error" else warn_col
            draw_panel(a, b, x, y, w, 152, True, layer=1)
            draw_bar(a, b, x, y, 14, 152, c_col)
            add_event(a, b, 2, move_tag(x + 38, y + 48, True) + rf"\an4\fs30\1c{c_col}", f"! {tag}")
            add_event(a, b, 2, move_tag(x + 38, y + 104, True) + rf"\an4\fs52\1c{fg}", title)
        elif gtype == "EndCard":
            ey = int(g.get("y", ch//2 - 160))
            draw_panel(a, b, cw//2 - 450, ey, 900, 320, False, layer=1)
            add_event(a, b, 2, rf"\pos({cw//2},{ey + 95})\an5\fs36\1c{accent}", tag or "THANKS FOR WATCHING")
            add_event(a, b, 2, rf"\pos({cw//2},{ey + 175})\an5\fs68\1c{fg}", title or "Follow for more")
            if subtitle:
                add_event(a, b, 2, rf"\pos({cw//2},{ey + 250})\an5\fs36\1c{muted}", subtitle)

    beats = resolve_beats(project, duration)
    for beat in beats:
        if any(float(g["start"]) < beat["end"] and float(g["end"]) > beat["start"] for g in graphics):
            layout_warnings.append(f"Review possible graphic overlap at {beat['start']:.2f}s")
    draw_beats(beats, safe_zone, font, accent, fg, panel_col, add_event)
    meta = {"motionBeats": beats, "captionCount": len(caption_json), "graphicsCount": len(graphics), "warnings": layout_warnings, "captions": caption_json}
    return header + "\n" + "\n".join(events) + "\n", "\n".join(srt_lines), meta
