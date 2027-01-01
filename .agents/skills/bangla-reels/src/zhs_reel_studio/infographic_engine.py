"""Dynamic Infographic Engine — 28 reusable tech & gaming ASS components (no fabricated data)."""

from __future__ import annotations

from typing import Any

INFOGRAPHIC_TYPES: tuple[str, ...] = (
    "ProductSpec",
    "PriceReveal",
    "FeatureHighlight",
    "AnimatedStat",
    "PercentageCounter",
    "BenchmarkChart",
    "FpsCounter",
    "BatteryIndicator",
    "CameraSpec",
    "ProductComparison",
    "VsScreen",
    "ProsCons",
    "RatingCard",
    "StepIndicator",
    "KeyboardShortcut",
    "CursorHighlight",
    "ScreenMagnifier",
    "AnimatedArrow",
    "CodeBlock",
    "TerminalAnimation",
    "AiPromptViz",
    "BreakingNews",
    "TimelineViz",
    "GameTitleReveal",
    "AchievementToast",
    "LowerThird",
    "SocialCTA",
    "EndScreen",
)


def render_infographic(
    *,
    item: dict[str, Any],
    idx: int,
    x: int,
    y: int,
    w: int,
    theme: dict[str, Any],
    accent: str,
    secondary: str,
    fg: str,
    muted: str,
    panel_col: str,
    border_col: str,
    draw_panel,
    draw_bar,
    add_event,
    move_tag,
    clean,
) -> bool:
    """Render any of the 28 tech & gaming infographic types. Returns True if handled."""
    gtype = str(item.get("type", ""))
    if gtype not in INFOGRAPHIC_TYPES:
        return False

    a, b = float(item["start"]), float(item["end"])
    title = clean(item.get("title", ""))
    subtitle = clean(item.get("subtitle", ""))
    tag = clean(item.get("tag", gtype.upper()))
    tag_sz = int(theme.get("cardTagSize", 30))
    title_sz = int(theme.get("cardTitleSize", 58))

    def _card(h: int = 164, fill: str | None = None, stroke: str | None = None, bw: int = 2, r: int = 16) -> None:
        draw_panel(a, b, x, y, w, h, slide=True, fill=fill, op=None, r=r, stroke=stroke, bw=bw, layer=1)

    if gtype in ("ProductSpec", "CameraSpec"):
        rows = list(item.get("specs", []))[:3]
        h = max(168, 96 + len(rows) * 44)
        _card(h, stroke=accent, bw=2, r=int(theme.get("radius", 18)))
        add_event(a, b, 2, move_tag(x + 34, y + 40, True) + rf"\an4\fs{tag_sz}\1c{accent}", tag)
        for r_i, pair in enumerate(rows):
            k, v = clean(pair[0]), clean(pair[1])
            ry = y + 92 + r_i * 42
            add_event(a, b, 2, move_tag(x + 34, ry, True) + rf"\an4\fs32\1c{muted}", k)
            add_event(a, b, 2, move_tag(x + w - 34, ry, True) + rf"\an6\fs34\1c{fg}", v)
        if not rows and title:
            add_event(a, b, 2, move_tag(x + 34, y + 104, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
        return True

    if gtype == "BenchmarkChart":
        bars = list(item.get("bars", []))[:3]
        h = max(180, 96 + len(bars) * 52)
        _card(h, stroke=border_col, bw=2)
        add_event(a, b, 2, move_tag(x + 34, y + 40, True) + rf"\an4\fs{tag_sz}\1c{accent}", title or tag)
        max_val = max((float(b_item.get("value", 1)) for b_item in bars), default=1.0) or 1.0
        for r_i, b_item in enumerate(bars):
            lbl = clean(b_item.get("label", ""))
            val = float(b_item.get("value", 0))
            ry = y + 84 + r_i * 50
            bw_px = max(24, int((val / max_val) * (w - 280)))
            add_event(a, b, 2, move_tag(x + 34, ry + 14, True) + rf"\an4\fs28\1c{fg}", lbl)
            draw_bar(a, b, x + 220, ry + 4, bw_px, 22, accent if r_i == 0 else secondary, animate_grow=True)
            add_event(a, b, 2, move_tag(x + w - 28, ry + 14, True) + rf"\an6\fs28\1c{accent}", f"{val:g}")
        return True

    if gtype == "FpsCounter":
        fps_val = clean(item.get("value", title))
        fx, fy = int(item.get("x", 990)), int(item.get("y", 160))
        draw_panel(a, b, fx - 210, fy, 210, 96, slide=False, fill=panel_col, op=0.88, r=10, stroke=accent, bw=2, layer=1)
        add_event(a, b, 2, rf"\pos({fx - 105},{fy + 38})\an5\fs46\1c{accent}", fps_val, style="Mono")
        add_event(a, b, 2, rf"\pos({fx - 105},{fy + 74})\an5\fs22\1c{muted}", "AVG FPS", style="Mono")
        return True

    if gtype == "BatteryIndicator":
        pct = max(0, min(100, int(item.get("percent", 0))))
        _card(136, stroke=border_col, bw=2)
        add_event(a, b, 2, move_tag(x + 34, y + 40, True) + rf"\an4\fs28\1c{muted}", title or "BATTERY")
        draw_bar(a, b, x + 34, y + 68, w - 180, 34, border_col)
        draw_bar(a, b, x + 34, y + 68, int((w - 180) * (pct / 100.0)), 34, accent, animate_grow=True)
        add_event(a, b, 2, move_tag(x + w - 34, y + 84, True) + rf"\an6\fs46\1c{accent}", f"{pct}%")
        return True

    if gtype == "ProsCons":
        pros = clean(item.get("pros", title))
        cons = clean(item.get("cons", subtitle))
        half = (w - 16) // 2
        draw_panel(a, b, x, y, half, 152, slide=True, stroke=accent, bw=2, r=14, layer=1)
        draw_panel(a, b, x + half + 16, y, half, 152, slide=True, stroke=border_col, bw=2, r=14, layer=1)
        add_event(a, b, 2, move_tag(x + 26, y + 42, True) + rf"\an4\fs28\1c{accent}", "+ PROS")
        add_event(a, b, 2, move_tag(x + 26, y + 98, True) + rf"\an4\fs38\1c{fg}", pros)
        add_event(a, b, 2, move_tag(x + half + 42, y + 42, True) + rf"\an4\fs28\1c{secondary}", "- CONS")
        add_event(a, b, 2, move_tag(x + half + 42, y + 98, True) + rf"\an4\fs38\1c{fg}", cons)
        return True

    if gtype == "RatingCard":
        score = clean(item.get("score", title))
        out_of = clean(item.get("outOf", "10"))
        _card(156, stroke=accent, bw=3)
        add_event(a, b, 2, move_tag(x + 34, y + 46, True) + rf"\an4\fs28\1c{muted}", tag)
        add_event(a, b, 2, move_tag(x + 34, y + 106, True) + rf"\an4\fs68\1c{accent}", f"{score}/{out_of}")
        add_event(a, b, 2, move_tag(x + w - 34, y + 100, True) + rf"\an6\fs42\1c{fg}", title)
        return True

    if gtype == "KeyboardShortcut":
        keys = clean(item.get("keys", title))
        draw_panel(a, b, x, y, min(w, 600), 118, slide=True, stroke=accent, bw=2, r=14, layer=1)
        add_event(a, b, 2, move_tag(x + 34, y + 58, True) + rf"\an4\fs42\1c{accent}", f"[ {keys} ]", style="Mono")
        if subtitle:
            add_event(a, b, 2, move_tag(x + 34, y + 96, True) + rf"\an4\fs24\1c{muted}", subtitle)
        return True

    if gtype == "BreakingNews":
        _card(154, stroke=accent, bw=3, r=4)
        draw_bar(a, b, x, y, 220, 44, accent)
        add_event(a, b, 2, move_tag(x + 110, y + 22, True) + rf"\an5\fs24\1c{panel_col}", "BREAKING")
        add_event(a, b, 2, move_tag(x + 28, y + 102, True) + rf"\an4\fs50\1c{fg}", title)
        return True

    if gtype == "AchievementToast":
        _card(136, stroke=accent, bw=2, r=18)
        draw_panel(a, b, x + 24, y + 28, 80, 80, slide=True, fill=accent, op=0.22, r=40, layer=1)
        add_event(a, b, 2, move_tag(x + 64, y + 68, True) + rf"\an5\fs40\1c{accent}", "★")
        add_event(a, b, 2, move_tag(x + 124, y + 46, True) + rf"\an4\fs24\1c{accent}", tag or "UNLOCKED")
        add_event(a, b, 2, move_tag(x + 124, y + 92, True) + rf"\an4\fs42\1c{fg}", title)
        return True

    if gtype == "GameTitleReveal":
        cx, cy = (960, 500) if theme.get("_wide") else (540, 850)
        draw_panel(a, b, cx - 460, cy - 130, 920, 260, slide=False, stroke=accent, bw=3, r=12, layer=1)
        add_event(a, b, 2, rf"\pos({cx},{cy-40})\an5\fs34\1c{accent}", tag)
        add_event(a, b, 2, rf"\pos({cx},{cy+40})\an5\fs76\1c{fg}", title)
        return True

    if gtype in ("TerminalAnimation", "AiPromptViz"):
        _card(162, stroke=accent, bw=2, r=8)
        prefix = "$ " if gtype == "TerminalAnimation" else "PROMPT > "
        add_event(a, b, 2, move_tag(x + 30, y + 40, True) + rf"\an4\fs26\1c{secondary}", tag, style="Mono")
        add_event(a, b, 2, move_tag(x + 30, y + 102, True) + rf"\an4\fs34\1c{fg}", prefix + title, style="Mono")
        return True

    if gtype in ("ProductComparison", "VsScreen"):
        half = (w - 40) // 2
        draw_panel(a, b, x, y, half, 162, slide=True, stroke=accent, bw=2, r=14, layer=1)
        draw_panel(a, b, x + half + 40, y, half, 162, slide=True, stroke=secondary, bw=2, r=14, layer=1)
        add_event(a, b, 2, move_tag(x + half // 2, y + 81, True) + rf"\an5\fs46\1c{fg}", clean(item.get("leftValue", title)))
        add_event(a, b, 2, move_tag(x + half + 20, y + 81, True) + rf"\an5\fs36\1c{accent}", "VS")
        add_event(a, b, 2, move_tag(x + half + 40 + half // 2, y + 81, True) + rf"\an5\fs46\1c{fg}", clean(item.get("rightValue", subtitle)))
        return True

    if gtype == "TimelineViz":
        steps = list(item.get("steps", []))[:4] or [title]
        _card(148, stroke=border_col, bw=2)
        draw_bar(a, b, x + 48, y + 60, w - 96, 4, border_col)
        draw_bar(a, b, x + 48, y + 60, w - 96, 4, accent, animate_grow=True)
        seg = (w - 96) // max(1, len(steps) - 1) if len(steps) > 1 else 0
        for s_i, label in enumerate(steps):
            px = x + 48 + s_i * seg
            draw_panel(a, b, px - 12, y + 50, 24, 24, slide=False, fill=accent, op=1.0, r=12, layer=2)
            add_event(a, b, 2, rf"\pos({px},{y + 106})\an5\fs26\1c{fg}", clean(label))
        return True

    if gtype in ("PriceReveal", "AnimatedStat", "PercentageCounter"):
        val = clean(item.get("value", item.get("price", title)))
        lbl = clean(item.get("label", subtitle or tag))
        _card(162, stroke=accent, bw=2)
        add_event(a, b, 2, move_tag(x + 36, y + 48, True) + rf"\an4\fs28\1c{muted}", lbl)
        add_event(a, b, 2, move_tag(x + 36, y + 108, True) + rf"\an4\fs74\1c{accent}", val)
        return True

    if gtype in ("CursorHighlight", "ScreenMagnifier"):
        bw = int(item.get("width", 260))
        bh = int(item.get("height", 140))
        add_event(a, b, 2, rf"\pos({x},{y})\an7\1a&HFF&\3c{accent}\bord4\shad0\p1", f"m 0 0 l {bw} 0 {bw} {bh} 0 {bh}")
        if title:
            add_event(a, b, 2, rf"\pos({x},{max(36, y - 34)})\an7\fs30\1c{accent}", title)
        return True

    if gtype in ("FeatureHighlight", "LowerThird", "EndScreen", "SocialCTA", "StepIndicator", "CodeBlock", "AnimatedArrow"):
        _card(150, stroke=accent, bw=2)
        add_event(a, b, 2, move_tag(x + 34, y + 46, True) + rf"\an4\fs{tag_sz}\1c{accent}", tag)
        add_event(a, b, 2, move_tag(x + 34, y + 100, True) + rf"\an4\fs{title_sz}\1c{fg}", title)
        return True

    return False
