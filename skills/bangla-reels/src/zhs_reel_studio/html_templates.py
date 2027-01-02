"""Broadcast-grade HTML/CSS/SVG motion graphic & infographic templates (v4.0).

Renders deterministically in headless Chromium/Playwright using offline bundled
Hind Siliguri (400/600/700) fonts for flawless HarfBuzz Bengali conjunct shaping.
All templates expose ``window.__setTime(t, dur)`` for zero-flicker frame capture
and automatically adapt across 9:16 vertical (1080x1920) and 16:9 landscape
(1920x1080 / 3840x2160 via device_scale_factor=2).

Data Integrity Rule: Templates visualize ONLY caller-provided values. Never
fabricate benchmarks, prices, ratings, specs, or percentages.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any

from .env import FONTS_DIR

# Expanded v4 HTML infographic types (superset of v3 ASS types)
from .scenes import TYPES

HTML_INFOGRAPHIC_TYPES: tuple[str, ...] = (
    *TYPES,
    "BenchmarkChart",
    "LineChart",
    "DonutGauge",
    "PercentageCounter",
    "ProductSpec",
    "CameraSpec",
    "SpecBento",
    "ProductComparison",
    "VsScreen",
    "ComparisonTable",
    "ProsCons",
    "FlowDiagram",
    "TimelineViz",
    "CodeBlock",
    "TerminalAnimation",
    "AiPromptViz",
    "LowerThird",
    "ChapterCard",
    "ScreenCallout",
    "CursorHighlight",
    "ScreenMagnifier",
    "AnimatedArrow",
    "PriceReveal",
    "PriceTag",
    "AnimatedStat",
    "StatCounter",
    "RatingCard",
    "BreakingNews",
    "AchievementToast",
    "GameTitleReveal",
    "KeyboardShortcut",
    "FpsCounter",
    "BatteryIndicator",
    "HookTitle",
    "FeatureCard",
    "FeatureHighlight",
    "WarningCard",
    "StepIndicator",
    "ProgressBar",
    "BeforeAfter",
    "TechLogoReveal",
    "SocialCTA",
    "EndScreen",
    "EndCard",
)

# Inline minimal geometric SVG icon set (no emojis, no external CDN)
SVG_ICONS: dict[str, str] = {
    "cpu": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3"/><rect x="10" y="10" width="4" height="4" rx="0.5"/>',
    "gpu": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="9" cy="12" r="3"/><circle cx="17" cy="12" r="2"/>',
    "battery": '<rect x="2" y="7" width="18" height="10" rx="2"/><path d="M22 11v2"/><rect x="5" y="10" width="10" height="4" rx="0.8" fill="currentColor" stroke="none"/>',
    "camera": '<path d="M4 8h3l2-3h6l2 3h3a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2Z"/><circle cx="12" cy="14" r="3.5"/>',
    "display": '<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>',
    "zap": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    "shield": '<path d="M12 2 4 5v6c0 5 3.4 9.7 8 11 4.6-1.3 8-6 8-11V5l-8-3Z"/><path d="m9 12 2 2 4-4"/>',
    "check": '<path d="m5 12 5 5L20 7"/>',
    "cross": '<path d="m6 6 12 12M18 6 6 18"/>',
    "sparkle": '<path d="M12 2l2.1 6.4L20.5 10.5l-6.4 2.1L12 19l-2.1-6.4L3.5 10.5l6.4-2.1L12 2Z"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "storage": '<ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v6c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6"/>',
    "warning": '<path d="M10.3 3.9 2.4 18a2 2 0 0 0 1.7 3h15.8a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4M12 17h.01"/>',
    "bell": '<path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>',
    "code": '<path d="m8 9-4 3 4 3M16 9l4 3-4 3M13.5 6l-3 12"/>',
    "trophy": '<path d="M6 4h12v5a6 6 0 0 1-12 0V4Z"/><path d="M6 6H3v2a3 3 0 0 0 3 3M18 6h3v2a3 3 0 0 1-3 3M12 15v4M8 21h8"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><path d="m2 12 10 5 10-5M2 17l10 5 10-5"/>',
    "trending": '<path d="m3 17 6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "tag": '<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L2 12V2h10l8.6 8.6a2 2 0 0 1 0 2.8Z"/><circle cx="7" cy="7" r="1.5"/>',
    "ram": '<rect x="3" y="7" width="18" height="10" rx="1.5"/><path d="M7 10v4M12 10v4M17 10v4M6 17v2M10 17v2M14 17v2M18 17v2"/>',
}


def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""), quote=True)


def _icon_svg(name: str, color: str = "currentColor", size: int = 24, cls: str = "") -> str:
    inner = SVG_ICONS.get(str(name).lower().strip(), SVG_ICONS["layers"])
    extra = f' class="{_esc(cls)}"' if cls else ""
    return (
        f'<svg{extra} width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="{_esc(color)}" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round">{inner}</svg>'
    )


def _hex_to_rgb(hx: str, fallback: tuple[int, int, int] = (9, 16, 25)) -> tuple[int, int, int]:
    m = re.match(r"^#([0-9a-fA-F]{6})$", str(hx or "").strip())
    if not m:
        return fallback
    s = m.group(1)
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def _luminance(hx: str) -> float:
    r, g, b = _hex_to_rgb(hx)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0


def _rgba(hx: str, alpha: float) -> str:
    r, g, b = _hex_to_rgb(hx)
    return f"rgba({r},{g},{b},{max(0.0, min(1.0, alpha)):.3f})"


def _font_face_css() -> str:
    """Build offline @font-face rules referencing bundled OFL Hind Siliguri weights."""
    fonts_dir = FONTS_DIR.resolve()
    faces: list[str] = []
    specs = [
        ("HindSiliguri-Regular.ttf", 400),
        ("HindSiliguri-SemiBold.ttf", 600),
        ("Hind.ttf", 700),
    ]
    for filename, weight in specs:
        fp = fonts_dir / filename
        if fp.is_file():
            uri = fp.as_uri()
            faces.append(
                f"@font-face {{ font-family: 'Hind Siliguri Local'; src: url('{uri}') format('truetype'); "
                f"font-weight: {weight}; font-style: normal; font-display: block; }}"
            )
    if not faces and (fonts_dir / "Hind.ttf").is_file():
        uri = (fonts_dir / "Hind.ttf").as_uri()
        faces.append(
            f"@font-face {{ font-family: 'Hind Siliguri Local'; src: url('{uri}') format('truetype'); "
            f"font-weight: 400 700; font-style: normal; font-display: block; }}"
        )
    return "\n".join(faces)


def _theme_tokens(theme: dict[str, Any]) -> dict[str, Any]:
    panel = str(theme.get("panel", "#091019"))
    accent = str(theme.get("accent", "#53FFB7"))
    secondary = str(theme.get("secondaryAccent", "#38BDF8"))
    is_light = _luminance(panel) > 0.62
    text = str(theme.get("text", "#0F172A" if is_light else "#F8FAFC"))
    muted = str(theme.get("mutedText", "#475569" if is_light else "#CBD5E1"))
    border = str(theme.get("border", "#CBD5E1" if is_light else "#1E293B"))
    active_txt = str(theme.get("activeTextColor", "#091019" if _luminance(accent) > 0.5 else "#FFFFFF"))
    radius = max(4, min(36, int(theme.get("radius", 22))))
    glow = bool(theme.get("glow", True))
    opacity = float(theme.get("opacity", 0.90))
    return {
        "panel": panel,
        "panel_bg": _rgba(panel, min(0.95, max(0.76, opacity))),
        "panel_bg_deep": _rgba(panel, min(0.97, max(0.84, opacity + 0.06))),
        "accent": accent,
        "accent_soft": _rgba(accent, 0.16),
        "accent_glow": _rgba(accent, 0.38 if glow else 0.18),
        "secondary": secondary,
        "secondary_soft": _rgba(secondary, 0.16),
        "text": text,
        "muted": muted,
        "border": border,
        "hairline": "rgba(15,23,42,0.12)" if is_light else "rgba(255,255,255,0.12)",
        "surface_inner": "rgba(15,23,42,0.05)" if is_light else "rgba(255,255,255,0.055)",
        "shadow": "0 24px 64px rgba(15,23,42,0.18), 0 4px 16px rgba(15,23,42,0.10)"
        if is_light
        else "0 28px 72px rgba(0,0,0,0.58), 0 6px 20px rgba(0,0,0,0.38)",
        "active_txt": active_txt,
        "radius": radius,
        "is_light": is_light,
        "danger": "#FF5D73",
        "danger_soft": "rgba(255,93,115,0.16)",
        "ok": "#34D399" if is_light else "#53FFB7",
        "warn": "#FBBF24",
    }


_PY_TOKENS = re.compile(
    r"(?P<comment>#[^\n]*|//[^\n]*)"
    r"|(?P<string>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)"
    r"|(?P<kw>\b(?:def|class|return|import|from|as|if|elif|else|for|while|in|try|except|with|async|await|const|let|var|function|export|true|false|True|False|None|null|ffmpeg|python3|npm|git)\b)"
    r"|(?P<num>\b\d+(?:\.\d+)?\b)"
)


def _highlight_code_line(line: str, accent: str, secondary: str, muted: str) -> str:
    """Lightweight offline regex syntax highlighter with strict HTML escaping."""
    out: list[str] = []
    pos = 0
    for m in _PY_TOKENS.finditer(line):
        if m.start() > pos:
            out.append(_esc(line[pos : m.start()]))
        tok = _esc(m.group(0))
        kind = m.lastgroup
        if kind == "comment":
            out.append(f'<span style="color:{_esc(muted)};opacity:0.65;font-style:italic">{tok}</span>')
        elif kind == "string":
            out.append(f'<span style="color:{_esc(accent)}">{tok}</span>')
        elif kind == "kw":
            out.append(f'<span style="color:{_esc(secondary)};font-weight:600">{tok}</span>')
        elif kind == "num":
            out.append(f'<span style="color:#FBBF24">{tok}</span>')
        else:
            out.append(tok)
        pos = m.end()
    if pos < len(line):
        out.append(_esc(line[pos:]))
    return "".join(out) or "&nbsp;"


def _card_shell_css(tok: dict[str, Any]) -> str:
    return f"""
{_font_face_css()}
:root {{
  --accent: {tok['accent']};
  --accent-soft: {tok['accent_soft']};
  --accent-glow: {tok['accent_glow']};
  --secondary: {tok['secondary']};
  --secondary-soft: {tok['secondary_soft']};
  --text: {tok['text']};
  --muted: {tok['muted']};
  --panel-bg: {tok['panel_bg']};
  --panel-bg-deep: {tok['panel_bg_deep']};
  --hairline: {tok['hairline']};
  --inner: {tok['surface_inner']};
  --radius: {tok['radius']}px;
  --active-txt: {tok['active_txt']};
  --danger: {tok['danger']};
  --danger-soft: {tok['danger_soft']};
  --warn: {tok['warn']};
  --shadow: {tok['shadow']};
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  background: transparent;
  overflow: hidden;
  font-family: 'Hind Siliguri Local', 'Hind Siliguri', 'Liberation Sans', sans-serif;
  color: var(--text);
  -webkit-font-smoothing: antialiased;
}}
.stage {{
  position: relative;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
}}
.mono {{
  font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace;
}}
.num {{
  font-variant-numeric: tabular-nums;
}}
.glass-card {{
  position: relative;
  background:
    radial-gradient(120% 90% at 0% 0%, var(--accent-soft) 0%, transparent 55%),
    linear-gradient(155deg, var(--panel-bg-deep) 0%, var(--panel-bg) 100%);
  border: 1.5px solid var(--hairline);
  border-radius: var(--radius);
  box-shadow: var(--shadow), inset 0 1px 0 rgba(255,255,255,0.16);
  overflow: hidden;
}}
.glass-card::before {{
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; height: 2.5px;
  background: linear-gradient(90deg, var(--accent), var(--secondary) 60%, transparent 100%);
  opacity: 0.92;
}}
.eyebrow {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--accent);
}}
.eyebrow-dot {{
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 10px var(--accent-glow);
}}
.headline {{
  font-size: 32px;
  font-weight: 700;
  line-height: 1.18;
  letter-spacing: -0.01em;
  color: var(--text);
}}
.subline {{
  font-size: 18px;
  font-weight: 400;
  line-height: 1.35;
  color: var(--muted);
}}
.footnote {{
  font-size: 13px;
  font-weight: 400;
  color: var(--muted);
  opacity: 0.72;
  letter-spacing: 0.02em;
}}
.pill {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  border-radius: 999px;
  font-size: 14px;
  font-weight: 600;
  background: var(--accent-soft);
  color: var(--accent);
  border: 1px solid color-mix(in srgb, var(--accent) 40%, transparent);
}}
"""


def _anim_runtime_js() -> str:
    """Pure deterministic easing + frame controller invoked by Playwright."""
    return r"""
function clamp(v, lo=0, hi=1) { return Math.max(lo, Math.min(hi, v)); }
function easeOutCubic(t) { t = clamp(t); return 1 - Math.pow(1 - t, 3); }
function easeOutExpo(t) { t = clamp(t); return t === 1 ? 1 : 1 - Math.pow(2, -10 * t); }
function easeOutBack(t) {
  t = clamp(t);
  const c1 = 1.45, c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
}
function enterExit(t, dur, inDur=0.52, outDur=0.32) {
  if (dur <= 0.4) { inDur = dur * 0.4; outDur = dur * 0.3; }
  const pIn = easeOutCubic(t / Math.max(0.05, inDur));
  const pOut = t > dur - outDur ? easeOutCubic((dur - t) / Math.max(0.05, outDur)) : 1;
  return { pIn, pOut, vis: Math.min(pIn, pOut), tIn: clamp(t / Math.max(0.05, inDur)) };
}
window.__setTime = function(t, dur) {
  const { pIn, pOut, vis, tIn } = enterExit(t, dur, window.__IN_DUR || 0.55, window.__OUT_DUR || 0.32);
  const root = document.getElementById('gfx-root');
  if (root) {
    const mode = root.dataset.enter || 'rise';
    let tx = 0, ty = 0, sc = 1;
    if (mode === 'rise') {
      ty = (1 - easeOutBack(tIn)) * 28 - (1 - pOut) * 16;
      sc = 0.965 + 0.035 * pIn;
    } else if (mode === 'slide-left') {
      tx = -(1 - easeOutExpo(tIn)) * 64 - (1 - pOut) * 40;
    } else if (mode === 'slide-right') {
      tx = (1 - easeOutExpo(tIn)) * 64 + (1 - pOut) * 40;
    } else if (mode === 'zoom') {
      sc = 0.88 + 0.12 * easeOutBack(tIn) - (1 - pOut) * 0.06;
    } else if (mode === 'fade') {
      sc = 0.99 + 0.01 * pIn;
    }
    root.style.opacity = vis.toFixed(4);
    root.style.transform = `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) scale(${sc.toFixed(4)})`;
  }

  // Animated bars (width %)
  document.querySelectorAll('[data-bar-pct]').forEach((el) => {
    const delay = parseFloat(el.dataset.delay || '0.14');
    const span = parseFloat(el.dataset.span || '0.68');
    const pct = parseFloat(el.dataset.barPct || '0');
    const p = easeOutExpo((t - delay) / span);
    el.style.width = `${(pct * p).toFixed(2)}%`;
  });

  // Animated SVG strokes (path draw-on)
  document.querySelectorAll('[data-draw-len]').forEach((el) => {
    const delay = parseFloat(el.dataset.delay || '0.15');
    const span = parseFloat(el.dataset.span || '0.78');
    const len = parseFloat(el.dataset.drawLen || '100');
    const p = easeOutCubic((t - delay) / span);
    el.style.strokeDasharray = `${len}`;
    el.style.strokeDashoffset = `${(len * (1 - p)).toFixed(2)}`;
  });

  // Animated donut ring
  document.querySelectorAll('[data-ring-circ]').forEach((el) => {
    const delay = parseFloat(el.dataset.delay || '0.12');
    const span = parseFloat(el.dataset.span || '0.85');
    const circ = parseFloat(el.dataset.ringCirc || '100');
    const pct = parseFloat(el.dataset.ringPct || '0') / 100;
    const p = easeOutExpo((t - delay) / span);
    el.style.strokeDasharray = `${circ}`;
    el.style.strokeDashoffset = `${(circ * (1 - pct * p)).toFixed(2)}`;
  });

  // Animated numeric count-up
  document.querySelectorAll('[data-count-to]').forEach((el) => {
    const delay = parseFloat(el.dataset.delay || '0.12');
    const span = parseFloat(el.dataset.span || '0.82');
    const to = parseFloat(el.dataset.countTo || '0');
    const decimals = parseInt(el.dataset.decimals || '0', 10);
    const prefix = el.dataset.prefix || '';
    const suffix = el.dataset.suffix || '';
    const p = easeOutExpo((t - delay) / span);
    const val = to * p;
    el.textContent = prefix + val.toFixed(decimals) + suffix;
  });

  // Staggered items
  document.querySelectorAll('[data-stagger]').forEach((el) => {
    const delay = parseFloat(el.dataset.delay || '0.10');
    const span = parseFloat(el.dataset.span || '0.38');
    const p = easeOutCubic((t - delay) / span);
    el.style.opacity = p.toFixed(4);
    el.style.transform = `translate3d(0, ${((1 - p) * 18).toFixed(2)}px, 0)`;
  });

  // Grapheme-safe typewriter using Intl.Segmenter when available
  document.querySelectorAll('[data-type-text]').forEach((el) => {
    const full = el.dataset.typeText || '';
    const delay = parseFloat(el.dataset.delay || '0.12');
    const maxSpan = parseFloat(el.dataset.span || '0.78');
    const chars = (typeof Intl !== 'undefined' && Intl.Segmenter)
      ? Array.from(new Intl.Segmenter('bn', { granularity: 'grapheme' }).segment(full), s => s.segment)
      : Array.from(full);
    const count = Math.floor(clamp((t - delay) / Math.max(0.15, maxSpan)) * chars.length);
    el.textContent = chars.slice(0, count).join('');
  });

  // Code line spotlight reveal
  document.querySelectorAll('[data-focus-line]').forEach((el) => {
    const delay = parseFloat(el.dataset.delay || '0.28');
    const p = easeOutCubic((t - delay) / 0.35);
    el.style.opacity = p.toFixed(4);
  });

  // Optional pulsing dots
  document.querySelectorAll('[data-pulse]').forEach((el) => {
    const phase = parseFloat(el.dataset.pulse || '0');
    const s = 1 + 0.14 * Math.sin(t * 5.2 + phase);
    el.style.transform = `scale(${s.toFixed(3)})`;
  });

  // Blinking cursor
  document.querySelectorAll('[data-blink]').forEach((el) => {
    el.style.opacity = (Math.floor(t * 2.2) % 2 === 0) ? '1' : '0.15';
  });

  // Progress bar line sweep
  document.querySelectorAll('[data-rule-grow]').forEach((el) => {
    const delay = parseFloat(el.dataset.delay || '0.15');
    const span = parseFloat(el.dataset.span || '0.65');
    const p = easeOutExpo((t - delay) / span);
    el.style.transform = `scaleX(${p.toFixed(4)})`;
  });

  if (typeof window.__customTick === 'function') {
    window.__customTick(t, dur);
  }
};
"""


def _nice_ceil(val: float) -> float:
    """Round chart axis upper bound up to a clean human-readable number."""
    if val <= 0:
        return 10.0
    import math
    exp = math.floor(math.log10(val))
    base = 10 ** exp
    frac = val / base
    for step in (1.0, 1.2, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0):
        if frac <= step:
            return step * base
    return 10.0 * base


def _nice_floor(val: float) -> float:
    if val <= 0:
        return 0.0
    import math
    exp = math.floor(math.log10(val))
    base = 10 ** exp
    return math.floor(val / base) * base


def _fmt_tick(val: float, span: float) -> str:
    if abs(val) < 1e-6:
        return "0"
    if span < 5:
        return f"{val:.1f}"
    return f"{round(val):d}"


def _wrap_doc(body_html: str, extra_css: str, tok: dict[str, Any], enter_mode: str = "rise", custom_js: str = "", in_dur: float = 0.55, out_dur: float = 0.32) -> str:
    return f"""<!DOCTYPE html>
<html lang="bn">
<head>
<meta charset="utf-8"/>
<style>
{_card_shell_css(tok)}
{extra_css}
</style>
</head>
<body>
<div class="stage">
{body_html}
</div>
<script>
window.__IN_DUR = {in_dur:.3f};
window.__OUT_DUR = {out_dur:.3f};
{_anim_runtime_js()}
{custom_js}
window.__setTime({in_dur + 0.9:.3f}, {max(2.0, in_dur + 2.0):.3f});
</script>
</body>
</html>"""


def _resolve_placement(item: dict[str, Any], width: int, height: int, default_pos: str = "auto") -> tuple[str, int]:
    """Return CSS anchor positioning string and recommended card width."""
    is_land = width > height
    slot = str(item.get("slot") or default_pos)
    if "x" in item and "y" in item and str(item.get("type")) not in ("ScreenCallout", "CursorHighlight", "ScreenMagnifier", "AnimatedArrow"):
        cw = int(item.get("width", 780 if is_land else 932))
        return f"position:absolute; left:{int(item['x'])}px; top:{int(item['y'])}px; width:{cw}px;", cw

    if is_land:
        if slot == "center":
            cw = int(item.get("width", 1120))
            return f"position:absolute; left:50%; top:50%; margin-left:{-cw//2}px; transform-origin:center; width:{cw}px; margin-top:-240px;", cw
        if slot == "top_left":
            cw = int(item.get("width", 660))
            return f"position:absolute; left:88px; top:76px; width:{cw}px;", cw
        if slot == "top_right":
            cw = int(item.get("width", 640))
            return f"position:absolute; right:88px; top:76px; width:{cw}px;", cw
        if slot == "bottom_left":
            cw = int(item.get("width", 660))
            return f"position:absolute; left:88px; bottom:148px; width:{cw}px;", cw
        if slot == "side_right":
            cw = int(item.get("width", 640))
            return f"position:absolute; right:88px; top:140px; width:{cw}px;", cw
        cw = int(item.get("width", 1040))
        return f"position:absolute; left:50%; bottom:128px; margin-left:{-cw//2}px; width:{cw}px;", cw

    # Vertical 9:16 (1080x1920)
    if slot == "center":
        cw = int(item.get("width", 944))
        return f"position:absolute; left:{(width - cw)//2}px; top:660px; width:{cw}px;", cw
    if slot == "bottom":
        cw = int(item.get("width", 920))
        return f"position:absolute; left:68px; top:1120px; width:{cw}px;", cw
    cw = int(item.get("width", 940))
    return f"position:absolute; left:64px; top:156px; width:{cw}px;", cw


def build_graphic_html(
    item: dict[str, Any],
    theme: dict[str, Any],
    width: int = 1080,
    height: int = 1920,
) -> str:
    """Build standalone animated HTML/SVG document for any supported infographic type."""
    if item.get("type") in TYPES:
        from .scenes import document
        return document(item,width,height,_font_face_css())
    gtype = str(item.get("type", "FeatureCard"))
    tok = _theme_tokens(theme)
    is_land = width > height
    title = str(item.get("title", ""))
    subtitle = str(item.get("subtitle", ""))
    tag = str(item.get("tag", gtype.upper()))
    source_note = str(item.get("source", item.get("sourceNote", "")))
    accent = tok["accent"]
    secondary = tok["secondary"]
    muted = tok["muted"]

    def _header(eye: str = "", ttl: str = "", sub: str = "", icon: str = "") -> str:
        eye_html = ""
        if eye:
            ico = _icon_svg(icon, accent, 18) if icon else '<span class="eyebrow-dot"></span>'
            eye_html = f'<div class="eyebrow">{ico}<span>{_esc(eye)}</span></div>'
        t_html = f'<div class="headline" style="margin-top:8px">{_esc(ttl)}</div>' if ttl else ""
        s_html = f'<div class="subline" style="margin-top:4px">{_esc(sub)}</div>' if sub else ""
        return f"<div>{eye_html}{t_html}{s_html}</div>"

    def _foot(note: str) -> str:
        return f'<div class="footnote" style="margin-top:16px;padding-top:10px;border-top:1px solid {tok["hairline"]}">{_esc(note)}</div>' if note else ""

    # 1. BenchmarkChart (real axis gridlines, clean rounded ticks, lead badge, count-up)
    if gtype == "BenchmarkChart":
        bars = list(item.get("bars", []))[:6]
        unit = str(item.get("unit", ""))
        raw_max = float(item.get("maxValue") or max((float(b.get("value", 0)) for b in bars), default=1.0) or 1.0)
        max_val = float(item["maxValue"]) if item.get("maxValue") else _nice_ceil(raw_max)
        best_val = max((float(b.get("value", 0)) for b in bars), default=0.0)
        default_slot = "side_right" if (is_land and item.get("slot") == "side_right") else ("center" if is_land else "top")
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        rows_html = []
        for idx, b in enumerate(bars):
            val = float(b.get("value", 0))
            lbl = str(b.get("label", f"Item {idx+1}"))
            pct = max(2.0, min(100.0, (val / max_val) * 100.0))
            is_best = (val == best_val and len(bars) > 1 and best_val > 0)
            bar_color = f"linear-gradient(90deg, {accent}, {secondary})" if is_best else f"linear-gradient(90deg, {_rgba(secondary, 0.72)}, {_rgba(secondary, 0.46)})"
            badge = f'<span class="pill" style="padding:2px 9px;font-size:12px;margin-left:8px">{_icon_svg("trophy", accent, 13)} LEAD</span>' if is_best else ""
            delay = 0.16 + idx * 0.10
            decimals = 1 if (val % 1 != 0) else 0
            rows_html.append(f"""
            <div data-stagger data-delay="{delay:.2f}" style="margin-top:18px">
              <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:7px;gap:12px">
                <div style="font-size:21px;font-weight:600;display:flex;align-items:center">{_esc(lbl)}{badge}</div>
                <div class="num" style="font-size:24px;font-weight:700;color:{accent if is_best else tok['text']}"
                     data-count-to="{val}" data-decimals="{decimals}" data-suffix=" {_esc(unit)}" data-delay="{delay:.2f}" data-span="0.78">0</div>
              </div>
              <div style="position:relative;height:20px;border-radius:999px;background:{tok['surface_inner']};overflow:hidden;border:1px solid {tok['hairline']}">
                <div data-bar-pct="{pct:.2f}" data-delay="{delay:.2f}" data-span="0.78"
                     style="height:100%;width:0%;border-radius:999px;background:{bar_color};box-shadow:{'0 0 18px ' + tok['accent_glow'] if is_best else 'none'}"></div>
              </div>
            </div>""")
        ticks_html = "".join(
            f'<span>{_fmt_tick(max_val * k / 4, max_val)}</span>' for k in range(5)
        )
        grid = f"""
        <div style="position:relative;margin-top:8px">
          <div style="position:absolute;inset:0;pointer-events:none;display:flex;justify-content:space-between;opacity:0.18">
            <div style="width:1px;background:{muted}"></div><div style="width:1px;background:{muted}"></div>
            <div style="width:1px;background:{muted}"></div><div style="width:1px;background:{muted}"></div>
            <div style="width:1px;background:{muted}"></div>
          </div>
          {''.join(rows_html)}
          <div class="num" style="display:flex;justify-content:space-between;margin-top:14px;font-size:13px;color:{muted};opacity:0.7">{ticks_html}</div>
        </div>"""
        body = f'<div id="gfx-root" class="glass-card" data-enter="rise" style="{pos_css}padding:30px 34px">{_header(tag, title, subtitle, "trending")}{grid}{_foot(source_note)}</div>'
        return _wrap_doc(body, "", tok)

    # 2. LineChart (smooth SVG line + area gradient + clean rounded ticks)
    if gtype == "LineChart":
        series = list(item.get("series", []))
        labels = list(item.get("labels", []))
        if not series and item.get("values"):
            series = [{"name": item.get("label", "Series"), "values": item["values"]}]
        all_vals = [float(v) for s in series for v in s.get("values", [])]
        y_min = float(item["yMin"]) if "yMin" in item else _nice_floor(min(all_vals) * 0.85 if all_vals else 0)
        y_max = float(item["yMax"]) if "yMax" in item else _nice_ceil(max(all_vals) * 1.06 if all_vals else 100)
        if y_max <= y_min:
            y_max = y_min + 10.0
        y_span = y_max - y_min
        default_slot = "center" if is_land else "top"
        pos_css, cw = _resolve_placement(item, width, height, default_slot)
        svg_w = max(560, cw - 80)
        svg_h = 280 if is_land else 260
        pad_l, pad_r, pad_t, pad_b = 54, 24, 22, 34
        plot_w = svg_w - pad_l - pad_r
        plot_h = svg_h - pad_t - pad_b
        grid_lines = []
        for g in range(5):
            gy = pad_t + plot_h * (g / 4.0)
            gv = y_max - y_span * (g / 4.0)
            grid_lines.append(
                f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{svg_w - pad_r}" y2="{gy:.1f}" stroke="{muted}" stroke-opacity="0.2" stroke-dasharray="5 6"/>'
                f'<text x="{pad_l - 10}" y="{gy + 5:.1f}" text-anchor="end" fill="{muted}" font-size="13" font-family="Hind Siliguri Local, sans-serif">{_fmt_tick(gv, y_span)}</text>'
            )
        paths_svg = []
        legend_html = []
        palette = [accent, secondary, "#FBBF24", "#FB7185"]
        for s_idx, s in enumerate(series[:4]):
            vals = [float(v) for v in s.get("values", [])]
            if len(vals) < 2:
                continue
            col = str(s.get("color") or palette[s_idx % len(palette)])
            pts = []
            for i, v in enumerate(vals):
                px = pad_l + (i / (len(vals) - 1)) * plot_w
                py = pad_t + (1.0 - (v - y_min) / (y_max - y_min)) * plot_h
                pts.append((px, py))
            d_line = f"M {pts[0][0]:.1f} {pts[0][1]:.1f} " + " ".join(f"L {p[0]:.1f} {p[1]:.1f}" for p in pts[1:])
            d_area = d_line + f" L {pts[-1][0]:.1f} {pad_t + plot_h:.1f} L {pts[0][0]:.1f} {pad_t + plot_h:.1f} Z"
            approx_len = sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in zip(pts, pts[1:])) + 20
            paths_svg.append(f"""
            <defs><linearGradient id="area{s_idx}" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="{col}" stop-opacity="0.34"/>
              <stop offset="100%" stop-color="{col}" stop-opacity="0.0"/>
            </linearGradient></defs>
            <path d="{d_area}" fill="url(#area{s_idx})" data-stagger data-delay="{0.35 + s_idx*0.12:.2f}" data-span="0.7"/>
            <path d="{d_line}" fill="none" stroke="{col}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"
                  data-draw-len="{approx_len:.1f}" data-delay="{0.18 + s_idx*0.14:.2f}" data-span="0.9"/>
            <circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="7" fill="{col}" stroke="{tok['panel']}" stroke-width="3"
                    data-stagger data-delay="{0.75 + s_idx*0.1:.2f}"/>""")
            legend_html.append(
                f'<span style="display:inline-flex;align-items:center;gap:8px;font-size:16px;font-weight:600">'
                f'<span style="width:12px;height:12px;border-radius:3px;background:{col}"></span>{_esc(s.get("name", f"S{s_idx+1}"))}</span>'
            )
        x_labels = "".join(
            f'<text x="{pad_l + (i / max(1, len(labels)-1)) * plot_w:.1f}" y="{svg_h - 8}" text-anchor="middle" fill="{muted}" font-size="13">{_esc(lbl)}</text>'
            for i, lbl in enumerate(labels)
        )
        svg = f'<svg width="100%" viewBox="0 0 {svg_w} {svg_h}" style="margin-top:16px;display:block">{"".join(grid_lines)}{"".join(paths_svg)}{x_labels}</svg>'
        leg = f'<div style="display:flex;gap:22px;flex-wrap:wrap;margin-top:12px">{"".join(legend_html)}</div>' if legend_html else ""
        body = f'<div id="gfx-root" class="glass-card" data-enter="rise" style="{pos_css}padding:30px 34px">{_header(tag, title, subtitle, "trending")}{leg}{svg}{_foot(source_note)}</div>'
        return _wrap_doc(body, "", tok)

    # 3. DonutGauge / PercentageCounter
    if gtype in ("DonutGauge", "PercentageCounter", "BatteryIndicator"):
        pct = max(0.0, min(100.0, float(item.get("percent", item.get("value", 0) if str(item.get("value", "")).replace(".", "", 1).isdigit() else 0))))
        r = 72
        circ = 2 * 3.14159265 * r
        default_slot = "top_right" if is_land else "top"
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        lbl = str(item.get("label", subtitle or tag))
        metrics = list(item.get("metrics", []))[:3]
        metric_rows = "".join(
            f'<div data-stagger data-delay="{0.26 + i*0.1:.2f}" style="display:flex;justify-content:space-between;padding:8px 12px;border-radius:10px;background:{tok["surface_inner"]};margin-top:8px">'
            f'<span style="font-size:16px;color:{muted}">{_esc(m[0])}</span>'
            f'<span class="num" style="font-size:17px;font-weight:700;color:{tok["text"]}">{_esc(m[1])}</span></div>'
            for i, m in enumerate(metrics)
        )
        ico_name = "battery" if gtype == "BatteryIndicator" else "zap"
        body = f"""
        <div id="gfx-root" class="glass-card" data-enter="zoom" style="{pos_css}padding:28px 32px;display:flex;align-items:center;gap:30px">
          <div style="position:relative;width:190px;height:190px;flex-shrink:0">
            <svg width="190" height="190" viewBox="0 0 190 190" style="transform:rotate(-90deg)">
              <circle cx="95" cy="95" r="{r}" fill="none" stroke="{tok['surface_inner']}" stroke-width="16"/>
              <circle cx="95" cy="95" r="{r}" fill="none" stroke="{accent}" stroke-width="16" stroke-linecap="round"
                      data-ring-circ="{circ:.2f}" data-ring-pct="{pct:.2f}" data-delay="0.14" data-span="0.90"
                      style="filter:drop-shadow(0 0 10px {tok['accent_glow']})"/>
            </svg>
            <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center">
              <div class="num" style="font-size:46px;font-weight:700;color:{accent};line-height:1"
                   data-count-to="{pct}" data-decimals="{1 if pct % 1 else 0}" data-suffix="%" data-delay="0.14" data-span="0.88">0%</div>
              <div style="font-size:13px;color:{muted};letter-spacing:0.1em;margin-top:4px">{_esc(lbl[:16].upper())}</div>
            </div>
          </div>
          <div style="flex:1;min-width:0">
            {_header(tag, title, subtitle, ico_name)}
            {metric_rows}
            {_foot(source_note)}
          </div>
        </div>"""
        return _wrap_doc(body, "", tok)

    # 4. ProductSpec / CameraSpec / SpecBento (staggered 2-col Bento cards with crisp SVG icons)
    if gtype in ("ProductSpec", "CameraSpec", "SpecBento"):
        specs = list(item.get("specs", []))[:6]
        cols = 3 if (is_land and len(specs) >= 3) else 2
        default_slot = "center" if is_land else "top"
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        cells = []
        default_icons = ["cpu", "display", "battery", "camera", "ram", "storage"]
        for i, row in enumerate(specs):
            if isinstance(row, dict):
                k, v, ic = row.get("label", ""), row.get("value", ""), row.get("icon", default_icons[i % len(default_icons)])
            else:
                k, v = row[0], row[1]
                ic = row[2] if len(row) > 2 else default_icons[i % len(default_icons)]
            cells.append(f"""
            <div data-stagger data-delay="{0.14 + i*0.08:.2f}"
                 style="padding:18px 20px;border-radius:16px;background:{tok['surface_inner']};border:1px solid {tok['hairline']};display:flex;align-items:flex-start;gap:14px">
              <div style="width:42px;height:42px;border-radius:12px;background:{tok['accent_soft']};display:flex;align-items:center;justify-content:center;flex-shrink:0">
                {_icon_svg(ic, accent, 22)}
              </div>
              <div style="min-width:0">
                <div style="font-size:13px;font-weight:600;color:{muted};letter-spacing:0.08em;text-transform:uppercase">{_esc(k)}</div>
                <div class="num" style="font-size:24px;font-weight:700;color:{tok['text']};line-height:1.2;margin-top:2px">{_esc(v)}</div>
              </div>
            </div>""")
        grid_html = f'<div style="display:grid;grid-template-columns:repeat({cols},minmax(0,1fr));gap:14px;margin-top:20px">{"".join(cells)}</div>'
        body = f'<div id="gfx-root" class="glass-card" data-enter="rise" style="{pos_css}padding:30px 34px">{_header(tag, title, subtitle, "cpu" if gtype != "CameraSpec" else "camera")}{grid_html}{_foot(source_note)}</div>'
        return _wrap_doc(body, "", tok)

    # 5. ProductComparison / VsScreen / ComparisonTable
    if gtype in ("ProductComparison", "VsScreen", "ComparisonTable"):
        left_name = str(item.get("leftName", item.get("leftValue", "Option A")))
        right_name = str(item.get("rightName", item.get("rightValue", "Option B")))
        rows = list(item.get("rows", []))[:5]
        default_slot = "center" if is_land else "top"
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        rows_html = []
        for i, r in enumerate(rows):
            lbl = r.get("label", "")
            lv = r.get("left", "")
            rv = r.get("right", "")
            win = r.get("winner", "")
            lc = accent if win == "left" else tok["text"]
            rc = secondary if win == "right" else tok["text"]
            rows_html.append(f"""
            <div data-stagger data-delay="{0.22 + i*0.09:.2f}"
                 style="display:grid;grid-template-columns:1fr 180px 1fr;align-items:center;padding:13px 16px;border-radius:12px;background:{tok['surface_inner']};margin-top:10px;border:1px solid {tok['hairline']}">
              <div class="num" style="font-size:21px;font-weight:700;color:{lc};text-align:left">{_esc(lv)}</div>
              <div style="font-size:14px;font-weight:600;color:{muted};text-align:center;letter-spacing:0.06em;text-transform:uppercase">{_esc(lbl)}</div>
              <div class="num" style="font-size:21px;font-weight:700;color:{rc};text-align:right">{_esc(rv)}</div>
            </div>""")
        head_vs = f"""
        <div style="display:grid;grid-template-columns:1fr 78px 1fr;align-items:center;gap:12px;margin-top:18px">
          <div style="padding:14px 18px;border-radius:14px;background:{tok['accent_soft']};border:1px solid {_rgba(accent, 0.45)};font-size:24px;font-weight:700;text-align:center">{_esc(left_name)}</div>
          <div style="width:62px;height:62px;margin:0 auto;border-radius:999px;background:linear-gradient(135deg,{accent},{secondary});color:{tok['active_txt']};font-size:22px;font-weight:700;display:flex;align-items:center;justify-content:center;box-shadow:0 0 24px {tok['accent_glow']}">VS</div>
          <div style="padding:14px 18px;border-radius:14px;background:{tok['secondary_soft']};border:1px solid {_rgba(secondary, 0.45)};font-size:24px;font-weight:700;text-align:center">{_esc(right_name)}</div>
        </div>"""
        body = f'<div id="gfx-root" class="glass-card" data-enter="zoom" style="{pos_css}padding:30px 34px">{_header(tag, title, subtitle, "layers")}{head_vs}{"".join(rows_html)}{_foot(source_note)}</div>'
        return _wrap_doc(body, "", tok)

    # 6. ProsCons (dual panel with drawn check/cross SVG paths)
    if gtype == "ProsCons":
        pros = item.get("pros", [])
        cons = item.get("cons", [])
        if isinstance(pros, str):
            pros = [pros]
        if isinstance(cons, str):
            cons = [cons]
        default_slot = "center" if is_land else "top"
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        p_items = "".join(
            f'<div data-stagger data-delay="{0.18 + i*0.09:.2f}" style="display:flex;align-items:flex-start;gap:12px;margin-top:12px;font-size:20px;line-height:1.35">'
            f'<span style="width:28px;height:28px;border-radius:999px;background:{tok["accent_soft"]};display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;margin-top:2px">{_icon_svg("check", accent, 16)}</span><span>{_esc(p)}</span></div>'
            for i, p in enumerate(pros[:5])
        )
        c_items = "".join(
            f'<div data-stagger data-delay="{0.24 + i*0.09:.2f}" style="display:flex;align-items:flex-start;gap:12px;margin-top:12px;font-size:20px;line-height:1.35">'
            f'<span style="width:28px;height:28px;border-radius:999px;background:{tok["danger_soft"]};display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;margin-top:2px">{_icon_svg("cross", tok["danger"], 16)}</span><span>{_esc(c)}</span></div>'
            for i, c in enumerate(cons[:5])
        )
        cols_css = "1fr 1fr" if is_land else "1fr"
        body = f"""
        <div id="gfx-root" class="glass-card" data-enter="rise" style="{pos_css}padding:30px 34px">
          {_header(tag, title, subtitle, "shield")}
          <div style="display:grid;grid-template-columns:{cols_css};gap:18px;margin-top:18px">
            <div style="padding:20px 22px;border-radius:16px;background:{tok['surface_inner']};border-top:3px solid {accent}">
              <div style="font-size:15px;font-weight:700;letter-spacing:0.12em;color:{accent}">PROS · ভালো দিক</div>
              {p_items}
            </div>
            <div style="padding:20px 22px;border-radius:16px;background:{tok['surface_inner']};border-top:3px solid {tok['danger']}">
              <div style="font-size:15px;font-weight:700;letter-spacing:0.12em;color:{tok['danger']}">CONS · সীমাবদ্ধতা</div>
              {c_items}
            </div>
          </div>
          {_foot(source_note)}
        </div>"""
        return _wrap_doc(body, "", tok)

    # 7. FlowDiagram (connected architecture/process nodes with animated SVG arrows)
    if gtype == "FlowDiagram":
        nodes = list(item.get("nodes", item.get("steps", [])))[:5]
        default_slot = "center" if is_land else "top"
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        parts = []
        use_row = is_land or (str(item.get("layout", "")).lower() == "row")
        for i, n in enumerate(nodes):
            if isinstance(n, dict):
                n_lbl = n.get("title", n.get("label", ""))
                n_sub = n.get("subtitle", "")
                n_ico = n.get("icon", "layers")
            else:
                n_lbl, n_sub, n_ico = str(n), "", "layers"
            parts.append(f"""
            <div data-stagger data-delay="{0.14 + i*0.14:.2f}"
                 style="flex:1;min-width:120px;padding:18px 16px;border-radius:16px;background:{tok['surface_inner']};border:1.5px solid {_rgba(accent, 0.45 if i == len(nodes)-1 else 0.16)};text-align:center">
              <div style="width:46px;height:46px;border-radius:14px;background:{tok['accent_soft']};margin:0 auto 10px;display:flex;align-items:center;justify-content:center">{_icon_svg(n_ico, accent, 24)}</div>
              <div style="font-size:12px;font-weight:700;color:{accent};letter-spacing:0.1em">0{i+1}</div>
              <div style="font-size:19px;font-weight:700;line-height:1.25;margin-top:4px">{_esc(n_lbl)}</div>
              {f'<div style="font-size:13px;color:{muted};margin-top:4px">{_esc(n_sub)}</div>' if n_sub else ''}
            </div>""")
            if i < len(nodes) - 1:
                if use_row:
                    parts.append(
                        f'<svg width="38" height="24" viewBox="0 0 38 24" style="flex-shrink:0">'
                        f'<path d="M2 12 H34" stroke="{accent}" stroke-width="2.5" stroke-dasharray="4 4" data-draw-len="36" data-delay="{0.22 + i*0.14:.2f}" data-span="0.35"/>'
                        f'<path d="M26 5 L34 12 L26 19" fill="none" stroke="{accent}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" data-stagger data-delay="{0.38 + i*0.14:.2f}"/></svg>'
                    )
                else:
                    parts.append(
                        f'<svg width="24" height="28" viewBox="0 0 24 28" style="flex-shrink:0;margin:0 auto;display:block">'
                        f'<path d="M12 2 V24" stroke="{accent}" stroke-width="2.5" data-draw-len="24" data-delay="{0.22 + i*0.14:.2f}" data-span="0.3"/>'
                        f'<path d="M6 18 L12 24 L18 18" fill="none" stroke="{accent}" stroke-width="2.5" stroke-linecap="round"/></svg>'
                    )
        flex_dir = "row" if use_row else "column"
        body = f'<div id="gfx-root" class="glass-card" data-enter="rise" style="{pos_css}padding:30px 34px">{_header(tag, title, subtitle, "layers")}<div style="display:flex;flex-direction:{flex_dir};align-items:center;gap:10px;margin-top:22px">{"".join(parts)}</div>{_foot(source_note)}</div>'
        return _wrap_doc(body, "", tok)

    # 8. TimelineViz (horizontal on 16:9, vertical on 9:16)
    if gtype == "TimelineViz":
        steps = list(item.get("steps", []))[:5]
        default_slot = "center" if is_land else "top"
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        nodes_html = []
        for i, st in enumerate(steps):
            if isinstance(st, dict):
                when = st.get("time", st.get("date", f"STEP {i+1}"))
                lbl = st.get("title", st.get("label", ""))
                desc = st.get("detail", "")
            else:
                when, lbl, desc = f"0{i+1}", str(st), ""
            if is_land:
                nodes_html.append(f"""
                <div data-stagger data-delay="{0.18 + i*0.14:.2f}" style="flex:1;position:relative;padding-top:46px;text-align:center">
                  <div style="position:absolute;top:0;left:50%;margin-left:-12px;width:24px;height:24px;border-radius:50%;background:{accent};border:4px solid {tok['panel']};box-shadow:0 0 18px {tok['accent_glow']}"></div>
                  <div class="num" style="font-size:13px;font-weight:700;color:{accent};letter-spacing:0.1em">{_esc(when)}</div>
                  <div style="font-size:19px;font-weight:700;margin-top:4px;line-height:1.25">{_esc(lbl)}</div>
                  {f'<div style="font-size:14px;color:{muted};margin-top:4px">{_esc(desc)}</div>' if desc else ''}
                </div>""")
            else:
                nodes_html.append(f"""
                <div data-stagger data-delay="{0.18 + i*0.14:.2f}" style="display:flex;align-items:flex-start;gap:18px;margin-top:18px">
                  <div style="width:20px;height:20px;border-radius:50%;background:{accent};margin-top:6px;flex-shrink:0;box-shadow:0 0 14px {tok['accent_glow']}"></div>
                  <div><div class="num" style="font-size:13px;font-weight:700;color:{accent};letter-spacing:0.1em">{_esc(when)}</div>
                  <div style="font-size:21px;font-weight:700">{_esc(lbl)}</div>
                  {f'<div style="font-size:15px;color:{muted}">{_esc(desc)}</div>' if desc else ''}</div>
                </div>""")
        if is_land:
            track = f"""
            <div style="position:relative;margin-top:28px">
              <div style="position:absolute;top:11px;left:6%;right:6%;height:3px;background:{tok['hairline']};border-radius:4px"></div>
              <div data-rule-grow data-delay="0.16" data-span="0.8" style="position:absolute;top:11px;left:6%;right:6%;height:3px;transform-origin:left;background:linear-gradient(90deg,{accent},{secondary});border-radius:4px"></div>
              <div style="display:flex;gap:14px">{"".join(nodes_html)}</div>
            </div>"""
        else:
            track = f'<div style="border-left:2px solid {_rgba(accent, 0.35)};margin-left:10px;padding-left:18px;margin-top:14px">{"".join(nodes_html)}</div>'
        body = f'<div id="gfx-root" class="glass-card" data-enter="rise" style="{pos_css}padding:30px 34px">{_header(tag, title, subtitle, "clock")}{track}{_foot(source_note)}</div>'
        return _wrap_doc(body, "", tok)

    # 9. CodeBlock (IDE chrome, syntax highlighting, line spotlight)
    if gtype == "CodeBlock":
        code = str(item.get("code", title or "# code"))
        filename = str(item.get("filename", tag or "snippet.py"))
        highlight_lines = set(int(x) for x in item.get("highlightLines", []))
        default_slot = "center" if is_land else "top"
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        code_lines = []
        for idx, raw_line in enumerate(code.splitlines()[:12], 1):
            is_hl = idx in highlight_lines
            hl_bg = f"background:{tok['accent_soft']};box-shadow:inset 3px 0 0 {accent};" if is_hl else ""
            code_lines.append(
                f'<div {"data-focus-line" if is_hl else ""} style="display:flex;gap:18px;padding:3px 16px;font-size:{20 if is_land else 19}px;line-height:1.58;{hl_bg}">'
                f'<span class="mono num" style="color:{muted};opacity:0.42;min-width:26px;text-align:right;user-select:none">{idx}</span>'
                f'<span class="mono" style="white-space:pre">{_highlight_code_line(raw_line, accent, secondary, muted)}</span></div>'
            )
        body = f"""
        <div id="gfx-root" class="glass-card" data-enter="rise" style="{pos_css}padding:0">
          <div style="display:flex;align-items:center;justify-content:space-between;padding:14px 20px;border-bottom:1px solid {tok['hairline']};background:{tok['surface_inner']}">
            <div style="display:flex;align-items:center;gap:8px">
              <span style="width:12px;height:12px;border-radius:50%;background:#FF5F56"></span>
              <span style="width:12px;height:12px;border-radius:50%;background:#FFBD2E"></span>
              <span style="width:12px;height:12px;border-radius:50%;background:#27C93F"></span>
              <span class="mono" style="margin-left:14px;font-size:14px;color:{muted}">{_esc(filename)}</span>
            </div>
            <span class="pill" style="font-size:12px;padding:2px 10px">{_icon_svg("code", accent, 14)} CODE</span>
          </div>
          <div style="padding:16px 0 20px">{"".join(code_lines)}</div>
        </div>"""
        return _wrap_doc(body, "", tok)

    # 10. TerminalAnimation (typing prompt + stdout reveal)
    if gtype == "TerminalAnimation":
        cmd_text = str(item.get("command", title))
        outputs = list(item.get("outputs", []))[:5]
        default_slot = "center" if is_land else "top"
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        out_html = "".join(
            f'<div data-stagger data-delay="{0.65 + i*0.18:.2f}" class="mono" style="font-size:18px;color:{accent if i == len(outputs)-1 else muted};margin-top:6px">{_esc(line)}</div>'
            for i, line in enumerate(outputs)
        )
        body = f"""
        <div id="gfx-root" class="glass-card" data-enter="rise" style="{pos_css}padding:0">
          <div style="display:flex;align-items:center;gap:8px;padding:13px 20px;border-bottom:1px solid {tok['hairline']};background:{tok['surface_inner']}">
            <span style="width:11px;height:11px;border-radius:50%;background:#FF5F56"></span>
            <span style="width:11px;height:11px;border-radius:50%;background:#FFBD2E"></span>
            <span style="width:11px;height:11px;border-radius:50%;background:#27C93F"></span>
            <span class="mono" style="margin-left:12px;font-size:13px;color:{muted}">{_esc(tag)}</span>
          </div>
          <div style="padding:22px 26px">
            <div class="mono" style="font-size:21px;color:{tok['text']};display:flex;align-items:center;gap:8px">
              <span style="color:{accent};font-weight:700">$</span>
              <span data-type-text="{_esc(cmd_text)}" data-delay="0.12" data-cps="42"></span>
              <span data-blink style="display:inline-block;width:10px;height:22px;background:{accent}"></span>
            </div>
            {out_html}
          </div>
        </div>"""
        return _wrap_doc(body, "", tok)

    # 11. AiPromptViz
    if gtype == "AiPromptViz":
        prompt_text = str(item.get("prompt", title))
        response_text = str(item.get("response", subtitle))
        model_badge = str(item.get("model", tag or "AI MODEL"))
        default_slot = "center" if is_land else "top"
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        resp_html = (
            f'<div data-stagger data-delay="0.62" style="margin-top:16px;padding:16px 20px;border-radius:14px;background:{tok["accent_soft"]};border-left:3px solid {accent};font-size:20px;line-height:1.45">{_esc(response_text)}</div>'
            if response_text
            else ""
        )
        body = f"""
        <div id="gfx-root" class="glass-card" data-enter="rise" style="{pos_css}padding:28px 32px">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <div class="eyebrow">{_icon_svg("sparkle", accent, 18)}<span>AI PROMPT</span></div>
            <span class="pill">{_esc(model_badge)}</span>
          </div>
          <div style="margin-top:16px;padding:18px 20px;border-radius:14px;background:{tok['surface_inner']};border:1px solid {tok['hairline']};font-size:22px;line-height:1.45;min-height:68px">
            <span data-type-text="{_esc(prompt_text)}" data-delay="0.12" data-cps="46"></span><span data-blink style="color:{accent}">▍</span>
          </div>
          {resp_html}
        </div>"""
        return _wrap_doc(body, "", tok)

    # 12. LowerThird (broadcast MKBHD/Vox strap)
    if gtype == "LowerThird":
        handle = str(item.get("handle", ""))
        default_slot = "bottom_left" if is_land else "bottom"
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        body = f"""
        <div id="gfx-root" class="glass-card" data-enter="slide-left" style="{pos_css}padding:18px 26px 18px 22px;display:flex;align-items:center;gap:18px;border-radius:14px">
          <div style="width:6px;height:62px;border-radius:4px;background:linear-gradient(180deg,{accent},{secondary});box-shadow:0 0 18px {tok['accent_glow']};flex-shrink:0"></div>
          <div style="min-width:0;flex:1">
            <div style="font-size:13px;font-weight:700;letter-spacing:0.14em;color:{accent};text-transform:uppercase">{_esc(tag)}</div>
            <div style="font-size:28px;font-weight:700;line-height:1.18">{_esc(title)}</div>
            {f'<div style="font-size:17px;color:{muted}">{_esc(subtitle)}</div>' if subtitle else ''}
          </div>
          {f'<span class="pill mono">{_esc(handle)}</span>' if handle else ''}
        </div>"""
        return _wrap_doc(body, "", tok, in_dur=0.42, out_dur=0.28)

    # 13. ChapterCard (section bumper for 16:9 long-form & 9:16 series)
    if gtype == "ChapterCard":
        num_str = str(item.get("number", "01"))
        if is_land:
            pos_css = "position:absolute;left:96px;top:50%;margin-top:-130px;width:1100px;"
        else:
            pos_css = "position:absolute;left:64px;top:720px;width:952px;"
        body = f"""
        <div id="gfx-root" data-enter="slide-left" style="{pos_css}display:flex;align-items:center;gap:34px;padding:34px 40px;border-radius:26px;background:linear-gradient(125deg,{tok['panel_bg_deep']} 0%,{_rgba(tok['panel'], 0.62)} 100%);border:1.5px solid {tok['hairline']};box-shadow:{tok['shadow']}">
          <div class="num" style="font-size:{112 if is_land else 86}px;font-weight:700;line-height:0.9;color:transparent;-webkit-text-stroke:3px {accent};text-shadow:0 0 28px {tok['accent_glow']};flex-shrink:0">{_esc(num_str)}</div>
          <div style="min-width:0;flex:1">
            <div class="eyebrow"><span class="eyebrow-dot"></span><span>{_esc(tag)}</span></div>
            <div style="font-size:{46 if is_land else 40}px;font-weight:700;line-height:1.15;margin-top:8px">{_esc(title)}</div>
            <div data-rule-grow data-delay="0.18" data-span="0.58" style="height:4px;width:100%;max-width:420px;margin-top:16px;transform-origin:left;border-radius:4px;background:linear-gradient(90deg,{accent},{secondary})"></div>
            {f'<div class="subline" style="margin-top:12px">{_esc(subtitle)}</div>' if subtitle else ''}
          </div>
        </div>"""
        return _wrap_doc(body, "", tok, in_dur=0.48, out_dur=0.35)

    # 14. ScreenCallout / CursorHighlight / ScreenMagnifier / AnimatedArrow
    if gtype in ("ScreenCallout", "CursorHighlight", "ScreenMagnifier", "AnimatedArrow"):
        bx = int(item.get("x", 480 if is_land else 220))
        by = int(item.get("y", 300 if is_land else 620))
        bw = int(item.get("width", 420 if is_land else 540))
        bh = int(item.get("height", 210 if is_land else 260))
        dim = bool(item.get("dimBackground", gtype == "ScreenCallout"))
        lbl_x = min(width - 420, max(36, bx))
        lbl_y = max(36, by - 72) if by > 110 else min(height - 96, by + bh + 20)
        mask_html = (
            f'<svg style="position:absolute;inset:0;width:100%;height:100%" viewBox="0 0 {width} {height}">'
            f'<defs><mask id="spot"><rect width="{width}" height="{height}" fill="white"/>'
            f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="18" fill="black"/></mask></defs>'
            f'<rect width="{width}" height="{height}" fill="rgba(5,9,16,0.52)" mask="url(#spot)"/></svg>'
            if dim
            else ""
        )
        arrow_svg = (
            f'<svg style="position:absolute;left:{bx - 120}px;top:{by - 80}px" width="140" height="100" viewBox="0 0 140 100">'
            f'<path d="M12 12 Q78 8 118 76" fill="none" stroke="{accent}" stroke-width="5" stroke-linecap="round" data-draw-len="155" data-delay="0.16" data-span="0.5"/>'
            f'<path d="M100 68 L119 78 L120 56" fill="none" stroke="{accent}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" data-stagger data-delay="0.48"/></svg>'
            if gtype == "AnimatedArrow"
            else ""
        )
        body = f"""
        <div id="gfx-root" data-enter="fade" style="position:absolute;inset:0">
          {mask_html}
          <div style="position:absolute;left:{bx}px;top:{by}px;width:{bw}px;height:{bh}px;border-radius:18px;border:3.5px solid {accent};box-shadow:0 0 0 6px {_rgba(accent, 0.16)}, 0 0 32px {tok['accent_glow']}"></div>
          {arrow_svg}
          {f'<div class="glass-card" style="position:absolute;left:{lbl_x}px;top:{lbl_y}px;padding:10px 18px;border-radius:12px;font-size:20px;font-weight:700;color:{accent}">{_esc(title)}</div>' if title else ''}
        </div>"""
        return _wrap_doc(body, "", tok, in_dur=0.38, out_dur=0.25)

    # 15. PriceReveal / PriceTag / AnimatedStat / StatCounter
    if gtype in ("PriceReveal", "PriceTag", "AnimatedStat", "StatCounter"):
        val_raw = str(item.get("value", item.get("price", title)))
        old_val = str(item.get("oldValue", item.get("oldPrice", "")))
        lbl = str(item.get("label", subtitle or tag))
        num_m = re.match(r"^([^0-9\-]*)([0-9]+(?:\.[0-9]+)?)(.*)$", val_raw.strip())
        if num_m:
            pref, num_s, suff = num_m.groups()
            dec = len(num_s.split(".")[1]) if "." in num_s else 0
            val_html = (
                f'<div class="num" style="font-size:{74 if is_land else 68}px;font-weight:700;color:{accent};line-height:1.0;text-shadow:0 0 28px {tok["accent_glow"]}" '
                f'data-count-to="{float(num_s)}" data-decimals="{dec}" data-prefix="{_esc(pref)}" data-suffix="{_esc(suff)}" data-delay="0.14" data-span="0.82">{_esc(val_raw)}</div>'
            )
        else:
            val_html = f'<div class="num" style="font-size:66px;font-weight:700;color:{accent};line-height:1.05">{_esc(val_raw)}</div>'
        old_html = f'<span style="font-size:26px;color:{muted};text-decoration:line-through;opacity:0.65;margin-left:16px">{_esc(old_val)}</span>' if old_val else ""
        default_slot = "top_right" if is_land else "top"
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        ico = "tag" if "Price" in gtype else "zap"
        body = f"""
        <div id="gfx-root" class="glass-card" data-enter="zoom" style="{pos_css}padding:28px 34px">
          <div class="eyebrow">{_icon_svg(ico, accent, 18)}<span>{_esc(tag)}</span></div>
          <div style="display:flex;align-items:baseline;flex-wrap:wrap;margin-top:10px">{val_html}{old_html}</div>
          <div style="font-size:22px;font-weight:600;color:{tok['text']};margin-top:8px">{_esc(lbl)}</div>
          {_foot(source_note)}
        </div>"""
        return _wrap_doc(body, "", tok)

    # 16. RatingCard
    if gtype == "RatingCard":
        score = float(item.get("score", 0))
        out_of = float(item.get("outOf", 10)) or 10.0
        pct = max(0.0, min(100.0, (score / out_of) * 100.0))
        r = 56
        circ = 2 * 3.14159265 * r
        default_slot = "top_right" if is_land else "top"
        pos_css, _cw = _resolve_placement(item, width, height, default_slot)
        body = f"""
        <div id="gfx-root" class="glass-card" data-enter="zoom" style="{pos_css}padding:26px 32px;display:flex;align-items:center;gap:24px">
          <div style="position:relative;width:140px;height:140px;flex-shrink:0">
            <svg width="140" height="140" viewBox="0 0 140 140" style="transform:rotate(-90deg)">
              <circle cx="70" cy="70" r="{r}" fill="none" stroke="{tok['surface_inner']}" stroke-width="13"/>
              <circle cx="70" cy="70" r="{r}" fill="none" stroke="{accent}" stroke-width="13" stroke-linecap="round"
                      data-ring-circ="{circ:.2f}" data-ring-pct="{pct:.2f}" data-delay="0.12" data-span="0.85"/>
            </svg>
            <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center">
              <span class="num" style="font-size:34px;font-weight:700;color:{accent};line-height:1">{score:g}</span>
              <span class="num" style="font-size:13px;color:{muted}">/ {out_of:g}</span>
            </div>
          </div>
          <div style="min-width:0;flex:1">{_header(tag, title, subtitle, "trophy")}{_foot(source_note)}</div>
        </div>"""
        return _wrap_doc(body, "", tok)

    # 17. EndScreen (16:9 YouTube Studio Safe-Zone compliant — NO fake clickable buttons!)
    if gtype in ("EndScreen", "EndCard"):
        channel = str(item.get("channelName", title or "ZHS Tech"))
        tagline = str(item.get("tagline", subtitle))
        handle = str(item.get("handle", ""))
        show_guides = bool(item.get("showGuides", False))
        border_style = f"2px dashed {_rgba(accent, 0.55)}" if show_guides else f"1.5px solid {_rgba(accent, 0.25)}"
        slot_label = (lambda s: f'<div style="font-size:14px;font-weight:600;color:{muted};letter-spacing:0.1em;opacity:0.75">{s}</div>') if show_guides else (lambda _s: "")
        if is_land:
            # Exact safe-zone slots leaving room for YouTube Studio 2 videos + 1 subscribe circle
            body = f"""
            <div id="gfx-root" data-enter="fade" style="position:absolute;inset:0;background:radial-gradient(circle at 20% 20%,{_rgba(accent,0.14)},transparent 46%),radial-gradient(circle at 82% 85%,{_rgba(secondary,0.14)},transparent 46%),{_rgba(tok['panel'], 0.94)}">
              <div style="position:absolute;left:96px;top:76px;right:96px;display:flex;justify-content:space-between;align-items:center">
                <div>
                  <div class="eyebrow"><span class="eyebrow-dot"></span><span>{_esc(tag if tag != "ENDSCREEN" else "THANKS FOR WATCHING")}</span></div>
                  <div style="font-size:50px;font-weight:700;line-height:1.1;margin-top:6px">{_esc(channel)}</div>
                  {f'<div class="subline" style="margin-top:6px">{_esc(tagline)}</div>' if tagline else ''}
                </div>
                {f'<div class="pill mono" style="font-size:18px;padding:8px 18px">{_esc(handle)}</div>' if handle else ''}
              </div>
              <div style="position:absolute;left:96px;top:290px;width:540px;height:304px;border-radius:18px;border:{border_style};background:{tok['surface_inner']};display:flex;align-items:center;justify-content:center">{slot_label("NEXT VIDEO SLOT 1")}</div>
              <div style="position:absolute;left:96px;top:634px;width:540px;height:304px;border-radius:18px;border:{border_style};background:{tok['surface_inner']};display:flex;align-items:center;justify-content:center">{slot_label("RECOMMENDED SLOT 2")}</div>
              <div style="position:absolute;right:190px;top:430px;width:270px;height:270px;border-radius:50%;border:{border_style};background:{tok['surface_inner']};display:flex;align-items:center;justify-content:center;text-align:center">{slot_label("YOUTUBE<br/>SUBSCRIBE<br/>ELEMENT")}</div>
            </div>"""
            return _wrap_doc(body, "", tok, in_dur=0.55, out_dur=0.25)

    # 18. Generic rich cards: HookTitle, FeatureCard, FeatureHighlight, WarningCard, BreakingNews, AchievementToast, KeyboardShortcut, FpsCounter, GameTitleReveal, StepIndicator, ProgressBar, BeforeAfter, TechLogoReveal, SocialCTA
    icon_map = {
        "WarningCard": "warning",
        "BreakingNews": "zap",
        "AchievementToast": "trophy",
        "HookTitle": "sparkle",
        "SocialCTA": "bell",
        "FpsCounter": "gpu",
        "KeyboardShortcut": "code",
    }
    border_col = tok["danger"] if gtype == "WarningCard" else (tok["warn"] if gtype == "BreakingNews" else accent)
    if gtype == "FpsCounter":
        fx = int(item.get("x", width - 250))
        fy = int(item.get("y", 72))
        body = f"""
        <div id="gfx-root" class="glass-card" data-enter="zoom" style="position:absolute;left:{fx}px;top:{fy}px;width:200px;padding:14px 18px;text-align:center;border-color:{_rgba(accent,0.5)}">
          <div class="num mono" style="font-size:44px;font-weight:700;color:{accent};line-height:1">{_esc(item.get('value', title))}</div>
          <div class="mono" style="font-size:12px;letter-spacing:0.14em;color:{muted};margin-top:4px">{_esc(item.get('label', 'AVG FPS'))}</div>
        </div>"""
        return _wrap_doc(body, "", tok, in_dur=0.32, out_dur=0.25)

    if gtype == "KeyboardShortcut":
        keys = str(item.get("keys", title)).split("+")
        key_chips = "".join(
            f'<span class="mono" style="padding:10px 18px;border-radius:12px;background:{tok["surface_inner"]};border:1.5px solid {_rgba(accent, 0.55)};box-shadow:0 4px 0 {_rgba(accent,0.28)};font-size:24px;font-weight:700;color:{accent}">{_esc(k.strip())}</span>'
            for k in keys
        )
        pos_css, _cw = _resolve_placement(item, width, height, "bottom_left" if is_land else "top")
        body = f"""
        <div id="gfx-root" class="glass-card" data-enter="rise" style="{pos_css}padding:22px 26px;display:inline-flex;flex-direction:column;gap:10px">
          <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">{key_chips}</div>
          {f'<div class="subline">{_esc(subtitle)}</div>' if subtitle else ''}
        </div>"""
        return _wrap_doc(body, "", tok)

    if gtype == "SocialCTA":
        pos_css, _cw = _resolve_placement(item, width, height, "bottom_left" if is_land else "bottom")
        body = f"""
        <div id="gfx-root" class="glass-card" data-enter="rise" style="{pos_css}padding:18px 26px;display:flex;align-items:center;justify-content:space-between;gap:20px;border-radius:999px">
          <div style="display:flex;align-items:center;gap:14px">
            <span data-pulse="0" style="width:48px;height:48px;border-radius:50%;background:{tok['accent_soft']};display:flex;align-items:center;justify-content:center">{_icon_svg("bell", accent, 24)}</span>
            <div>
              <div style="font-size:23px;font-weight:700">{_esc(title or 'Subscribe করুন')}</div>
              {f'<div style="font-size:15px;color:{muted}">{_esc(subtitle)}</div>' if subtitle else ''}
            </div>
          </div>
          <span class="pill" style="background:{accent};color:{tok['active_txt']};padding:9px 20px;font-size:15px;font-weight:700">{_esc(tag if tag != 'SOCIALCTA' else 'FOLLOW')}</span>
        </div>"""
        return _wrap_doc(body, "", tok)

    pos_css, _cw = _resolve_placement(item, width, height, "top" if not is_land else "top_left")
    ico = icon_map.get(gtype, "layers")
    body = f"""
    <div id="gfx-root" class="glass-card" data-enter="rise" style="{pos_css}padding:26px 32px;border-left:5px solid {border_col}">
      <div class="eyebrow" style="color:{border_col}">{_icon_svg(ico, border_col, 18)}<span>{_esc(tag)}</span></div>
      <div class="headline" style="margin-top:8px;font-size:{38 if gtype in ('HookTitle', 'GameTitleReveal') else 32}px">{_esc(title)}</div>
      {f'<div class="subline" style="margin-top:6px">{_esc(subtitle)}</div>' if subtitle else ''}
      {_foot(source_note)}
    </div>"""
    return _wrap_doc(body, "", tok)


def build_caption_html(
    words: list[str],
    word_starts: list[float],
    phrase_end: float,
    theme: dict[str, Any],
    width: int = 1080,
    height: int = 1920,
    keywords: set[str] | None = None,
) -> str:
    """Build Bengali-safe frosted-glass word-by-word caption overlay HTML."""
    tok = _theme_tokens(theme)
    is_land = width > height
    kw = {k.lower() for k in (keywords or set())}
    spans = []
    for i, w in enumerate(words):
        t0 = float(word_starts[i])
        t1 = float(word_starts[i + 1]) if i + 1 < len(word_starts) else float(phrase_end)
        is_kw = w.strip(".,!?।:").lower() in kw
        spans.append(
            f'<span class="cap-w{" kw" if is_kw else ""}" data-w0="{t0:.3f}" data-w1="{t1:.3f}">{_esc(w)}</span>'
        )
    font_sz = int(theme.get("captionSize", 44 if is_land else 62))
    if is_land:
        font_sz = min(50, max(32, font_sz if font_sz <= 54 else 40))
    else:
        font_sz = min(74, max(44, font_sz))
    bottom_px = 68 if is_land else max(380, height - int(theme.get("captionY", 1340)) - 60)
    css = f"""
    .cap-wrap {{
      position:absolute; left:50%; transform:translateX(-50%);
      bottom:{bottom_px}px; max-width:{int(width * 0.84)}px;
      padding:{'14px 28px' if is_land else '18px 30px'};
      border-radius:{'16px' if is_land else '24px'};
      background:{_rgba(tok['panel'], 0.84)};
      border:1.5px solid {tok['hairline']};
      box-shadow:0 16px 40px rgba(0,0,0,0.45);
      display:flex; flex-wrap:wrap; justify-content:center; align-items:center;
      gap:{'8px 12px' if is_land else '8px 14px'};
      text-align:center;
    }}
    .cap-w {{
      display:inline-block;
      font-size:{font_sz}px; font-weight:700; line-height:1.25;
      padding:2px 10px; border-radius:12px;
      color:{tok['text']};
      transition:none;
    }}
    .cap-w.kw {{ color:{tok['accent']}; }}
    .cap-w.active {{
      background:{tok['accent']};
      color:{tok['active_txt']};
      box-shadow:0 0 22px {tok['accent_glow']};
    }}
    """
    js = r"""
    window.__customTick = function(t, dur) {
      document.querySelectorAll('.cap-w').forEach((el) => {
        const w0 = parseFloat(el.dataset.w0 || '0');
        const w1 = parseFloat(el.dataset.w1 || '99');
        const active = (t >= w0 && t < w1);
        el.classList.toggle('active', active);
        el.style.transform = active ? 'scale(1.06)' : 'scale(1)';
        el.style.opacity = t >= w0 ? '1' : '0.62';
      });
    };
    """
    body = f'<div id="gfx-root" class="cap-wrap" data-enter="fade">{"".join(spans)}</div>'
    return _wrap_doc(body, css, tok, custom_js=js, in_dur=0.14, out_dur=0.14)


def build_showcase_html(
    cards: list[dict[str, Any]],
    theme: dict[str, Any],
    width: int = 1920,
    height: int = 1080,
    heading: str = "ZHS Reel Studio v4 — Infographic Showcase",
    subheading: str = "Playwright + Chromium HarfBuzz Bengali Rendering · Sample Fixture Data",
) -> str:
    """Build a multi-card grid showcase sheet to visually verify templates at once."""
    tok = _theme_tokens(theme)
    cols = 3 if width > height else 2
    panels = []
    for item in cards:
        # Render inner HTML of each card centered inside a compact cell using iframe srcdoc
        sub_item = dict(item)
        sub_item.setdefault("slot", "center")
        srcdoc = build_graphic_html(sub_item, theme, width=1280 if width > height else 1080, height=720 if width > height else 960)
        panels.append(
            f'<div class="cell">'
            f'<div class="cell-tag mono">{_esc(item.get("type", ""))}</div>'
            f'<iframe srcdoc="{_esc(srcdoc)}" style="width:{1280 if width > height else 1080}px;height:{720 if width > height else 960}px;'
            f'transform:scale({0.46 if width > height else 0.44});transform-origin:top left;border:0;pointer-events:none;background:transparent"></iframe>'
            f'</div>'
        )
    css = f"""
    html, body {{
      width:{width}px; height:{height}px; overflow:hidden;
      background:
        radial-gradient(circle at 12% 18%, {_rgba(tok['accent'], 0.14)}, transparent 36%),
        radial-gradient(circle at 88% 82%, {_rgba(tok['secondary'], 0.14)}, transparent 36%),
        #070D14;
      font-family: 'Hind Siliguri Local', sans-serif; color:{tok['text']};
    }}
    .wrap {{ padding:34px 40px; height:100%; display:flex; flex-direction:column; gap:18px; }}
    .grid {{ display:grid; grid-template-columns:repeat({cols},1fr); gap:18px; flex:1; }}
    .cell {{
      position:relative; border-radius:18px; overflow:hidden;
      background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08);
      height:{332 if width > height else 420}px;
    }}
    .cell-tag {{
      position:absolute; top:10px; left:14px; z-index:5; font-size:11px;
      padding:3px 9px; border-radius:999px; background:{tok['accent_soft']}; color:{tok['accent']};
    }}
    """
    return f"""<!DOCTYPE html><html lang="bn"><head><meta charset="utf-8"/><style>{_font_face_css()}{css}</style></head>
<body><div class="wrap">
  <div style="display:flex;justify-content:space-between;align-items:flex-end">
    <div><div style="font-size:30px;font-weight:700;color:{tok['text']}">{_esc(heading)}</div>
    <div style="font-size:15px;color:{tok['muted']}">{_esc(subheading)}</div></div>
    <div class="mono" style="font-size:13px;color:{tok['accent']}">Theme: {_esc(theme.get('name', 'Mint'))}</div>
  </div>
  <div class="grid">{"".join(panels)}</div>
</div></body></html>"""
