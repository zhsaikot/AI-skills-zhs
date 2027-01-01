"""Playwright + headless Chromium transparent motion-graphics overlay renderer (v4.0).

Captures deterministic alpha-channel PNG frames via ``window.__setTime(t, dur)``
using an intelligent sparse-hold schedule (animate enter/data reveal at full FPS,
reuse a single crisp PNG during static hold plateau, animate exit at full FPS)
and emits an ``ffconcat`` manifest ready for lossless FFmpeg alpha compositing.
Falls back cleanly to ASS/libass when Chromium or Playwright is unavailable.
"""

from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

from .env import has_python_module, run_ffmpeg
from .html_templates import HTML_INFOGRAPHIC_TYPES, build_graphic_html, build_showcase_html
from .paths import stable_hash


def find_chromium() -> str | None:
    """Locate an installed Chromium / Google Chrome binary across Linux, macOS, and Windows."""
    for env_key in ("CHROME_BIN", "CHROMIUM_BIN"):
        override = os.getenv(env_key)
        if override and Path(override).is_file():
            return str(Path(override).resolve())
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        found = shutil.which(name)
        if found:
            return str(Path(found).resolve())
    candidates = [
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for path in candidates:
        if Path(path).is_file():
            return path
    return None


def html_engine_available() -> bool:
    """Return True when both Python Playwright and a Chrome/Chromium executable exist."""
    return has_python_module("playwright") and (find_chromium() is not None)


def _launch_browser(playwright_ctx: Any):
    exe = find_chromium()
    args = [
        "--no-sandbox",
        "--disable-setuid-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu-sandbox",
        "--font-render-hinting=none",
    ]
    if exe:
        return playwright_ctx.chromium.launch(executable_path=exe, headless=True, args=args)
    return playwright_ctx.chromium.launch(headless=True, args=args)


def _compute_sample_schedule(duration: float, fps: int, sparse_hold: bool = True, intro_anim: float = 1.15, outro_anim: float = 0.35) -> list[tuple[float, float]]:
    """Return list of (timestamp_sec, hold_duration_sec) covering [0, duration]."""
    dt = 1.0 / max(1, fps)
    if not sparse_hold or duration <= intro_anim + outro_anim + 0.25:
        n = max(1, round(duration * fps))
        return [(i * dt, dt) for i in range(n)]

    schedule: list[tuple[float, float]] = []
    # Enter + data reveal animation frames
    n_in = max(1, round(intro_anim * fps))
    for i in range(n_in):
        schedule.append((i * dt, dt))

    # Static crisp plateau (single frame held!)
    hold_start = n_in * dt
    hold_end = max(hold_start, duration - outro_anim)
    hold_dur = hold_end - hold_start
    if hold_dur > dt * 0.5:
        schedule.append((hold_start, hold_dur))

    # Exit animation frames
    n_out = max(1, round((duration - hold_end) * fps))
    for i in range(n_out):
        schedule.append((min(duration - 0.001, hold_end + i * dt), dt))
    return schedule


def render_html_still(
    html_text: str,
    out_png: Path,
    width: int = 1920,
    height: int = 1080,
    transparent: bool = False,
    t_sec: float = 1.4,
    dur_sec: float = 4.0,
    device_scale_factor: int = 1,
) -> Path:
    """Render a single HTML/SVG graphic frame to PNG."""
    from playwright.sync_api import sync_playwright

    out_png = out_png.resolve()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = _launch_browser(p)
        try:
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=device_scale_factor)
            with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
                tf.write(html_text)
                html_path = Path(tf.name)
            try:
                page.goto(html_path.as_uri(), wait_until="load")
                page.evaluate("() => Promise.all([document.fonts.ready,window.sceneReady,document.fonts.load('700 44px \"Hind Siliguri Local\"')])")
                page.evaluate(f"() => {{ if (window.__setTime) window.__setTime({t_sec:.4f}, {dur_sec:.4f}); }}")
                page.wait_for_timeout(40)
                page.screenshot(path=str(out_png), omit_background=transparent)
            finally:
                html_path.unlink(missing_ok=True)
        finally:
            browser.close()
    return out_png


def render_graphic_overlay_cache(
    item: dict[str, Any],
    theme: dict[str, Any],
    cache_dir: Path,
    width: int = 1920,
    height: int = 1080,
    fps: int = 30,
    resume: bool = True,
    sparse_hold: bool = True,
) -> dict[str, Any]:
    """Render one animated transparent graphic overlay into a cached ``ffconcat`` manifest."""
    from playwright.sync_api import sync_playwright

    start = float(item["start"])
    end = float(item["end"])
    duration = max(0.2, end - start)

    # Support 4K by rendering crisp 1920x1080 logical layout at device_scale_factor=2
    if width >= 3840 and height >= 2160:
        base_w, base_h, dsf = 1920, 1080, 2
    else:
        base_w, base_h, dsf = width, height, 1

    html_text = build_graphic_html(item, theme, width=base_w, height=base_h)
    key = stable_hash({"html": html_text, "fps": fps, "dur": round(duration, 3), "dsf": dsf, "sparse": sparse_hold})
    overlay_dir = cache_dir / "overlays" / f"ov_{key}"
    manifest = overlay_dir / "overlay.ffconcat"

    if resume and manifest.is_file():
        return {"manifest": manifest, "start": start, "end": end, "duration": duration, "key": key, "cached": True}

    overlay_dir.mkdir(parents=True, exist_ok=True)
    schedule = _compute_sample_schedule(duration, fps, sparse_hold=sparse_hold)
    html_file = overlay_dir / "scene.html"
    html_file.write_text(html_text, encoding="utf-8")

    with sync_playwright() as p:
        browser = _launch_browser(p)
        try:
            page = browser.new_page(viewport={"width": base_w, "height": base_h}, device_scale_factor=dsf)
            page.goto(html_file.as_uri(), wait_until="load")
            page.evaluate("() => Promise.all([document.fonts.ready,window.sceneReady,document.fonts.load('700 44px \"Hind Siliguri Local\"')])")
            lines = ["ffconcat version 1.0\n"]
            last_png = ""
            for i, (ts, hold_d) in enumerate(schedule):
                page.evaluate(f"() => window.__setTime({ts:.5f}, {duration:.5f})")
                png_name = f"f_{i:04d}.png"
                page.screenshot(path=str(overlay_dir / png_name), omit_background=True)
                lines.append(f"file {png_name}\n")
                lines.append(f"duration {hold_d:.6f}\n")
                last_png = png_name
            if last_png:
                lines.append(f"file {last_png}\n")
            manifest.write_text("".join(lines), encoding="utf-8")
        finally:
            browser.close()

    return {"manifest": manifest, "start": start, "end": end, "duration": duration, "key": key, "frames": len(schedule), "cached": False}


def render_graphic_to_mp4(
    item: dict[str, Any],
    theme: dict[str, Any],
    out_mp4: Path,
    width: int = 1920,
    height: int = 1080,
    fps: int = 30,
    bg_color: str = "#070D14",
) -> Path:
    """Preview any single infographic card as a standalone H.264 MP4 over a dark backdrop."""
    out_mp4 = out_mp4.resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        ov = render_graphic_overlay_cache(item, theme, Path(tmp), width=width, height=height, fps=fps, resume=False, sparse_hold=True)
        dur = ov["duration"]
        run_ffmpeg(
            [
                "-f", "lavfi", "-i", f"color=c={bg_color}:s={width}x{height}:d={dur:.4f}:r={fps}",
                "-f", "concat", "-safe", "0", "-i", ov["manifest"],
                "-filter_complex", "[0:v][1:v]overlay=0:0:eof_action=pass:shortest=0,format=yuv420p[v]",
                "-map", "[v]",
                "-fps_mode", "cfr", "-r", str(fps),
                "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                "-movflags", "+faststart",
                out_mp4,
            ],
            overwrite=True,
        )
    return out_mp4


def render_showcase_png(
    cards: list[dict[str, Any]],
    theme: dict[str, Any],
    out_png: Path,
    width: int = 1920,
    height: int = 1080,
    heading: str = "ZHS Reel Studio v4 — Infographic Showcase",
) -> Path:
    """Render a multi-card visual showcase sheet via headless Chrome."""
    html_text = build_showcase_html(cards, theme, width=width, height=height, heading=heading)
    return render_html_still(html_text, out_png, width=width, height=height, transparent=False, t_sec=1.5, dur_sec=4.0)


def filter_html_graphics(graphics: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Split graphics list into HTML-supported overlays and legacy ASS fallback items."""
    html_items: list[dict[str, Any]] = []
    ass_items: list[dict[str, Any]] = []
    for g in graphics:
        if str(g.get("type", "")) in HTML_INFOGRAPHIC_TYPES:
            html_items.append(g)
        else:
            ass_items.append(g)
    return html_items, ass_items
