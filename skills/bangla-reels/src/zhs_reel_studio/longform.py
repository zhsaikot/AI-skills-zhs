"""Long-form YouTube (16:9 / 1920x1080 & 4K) helpers: chapters, safe zones, outro, metadata."""

from __future__ import annotations

from typing import Any

# Exact YouTube Studio End Screen safe-zone rectangles on 1920x1080 canvas
# (matches the open frames rendered by html_templates.py EndScreen)
YOUTUBE_ENDSCREEN_ZONES_1080P: dict[str, tuple[int, int, int, int]] = {
    "video_slot_1": (96, 290, 540, 304),
    "video_slot_2": (96, 634, 540, 304),
    "subscribe_circle": (1460, 430, 270, 270),
}


def format_yt_timestamp(seconds: float, include_hours: bool = False) -> str:
    """Format seconds as YouTube chapter timestamp (MM:SS or H:MM:SS)."""
    total = max(0, int(round(seconds)))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    if include_hours or h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def validate_chapters(chapters: list[dict[str, Any]], total_duration: float | None = None) -> tuple[list[str], list[str]]:
    """Validate YouTube chapter rules: starts at 0:00, >=3 items, >=10s apart."""
    errors: list[str] = []
    warnings: list[str] = []
    if not chapters:
        return errors, warnings

    if len(chapters) < 3:
        warnings.append("YouTube requires at least 3 chapters for timeline markers to activate.")

    times: list[float] = []
    for idx, ch in enumerate(chapters, 1):
        if not isinstance(ch, dict) or "time" not in ch or not str(ch.get("title", "")).strip():
            errors.append(f"Chapter #{idx} must be an object with 'time' and non-empty 'title'.")
            continue
        t = float(ch["time"])
        if t < 0:
            errors.append(f"Chapter #{idx} has negative time {t}.")
        if total_duration is not None and t > total_duration + 0.05:
            errors.append(f"Chapter #{idx} time {t:.2f}s exceeds video duration {total_duration:.2f}s.")
        times.append(t)

    if times and abs(times[0]) > 0.5:
        warnings.append(f"First chapter starts at {times[0]:.1f}s; YouTube expects the first chapter at 00:00.")

    for prev, curr in zip(times, times[1:]):
        if curr <= prev:
            errors.append(f"Chapters must be strictly increasing ({prev:.2f}s -> {curr:.2f}s).")
        elif curr - prev < 10.0:
            warnings.append(f"Chapter gap {curr - prev:.1f}s is under YouTube's 10-second minimum.")

    return errors, warnings


def export_chapters_txt(chapters: list[dict[str, Any]], total_duration: float | None = None) -> str:
    """Render YouTube description-ready chapters.txt lines."""
    if not chapters:
        return ""
    sorted_ch = sorted(chapters, key=lambda c: float(c.get("time", 0.0)))
    max_t = total_duration if total_duration is not None else float(sorted_ch[-1].get("time", 0.0))
    use_hours = max_t >= 3600.0
    lines = []
    for ch in sorted_ch:
        ts = format_yt_timestamp(float(ch.get("time", 0.0)), include_hours=use_hours)
        title = str(ch.get("title", "")).strip()
        lines.append(f"{ts} {title}")
    return "\n".join(lines) + "\n"


def auto_chapter_graphics(
    chapters: list[dict[str, Any]],
    bumper_duration: float = 3.2,
    existing_graphics: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Convert chapters[] into subtle ChapterCard overlay events without colliding with existing graphics."""
    items: list[dict[str, Any]] = []
    sorted_ch = sorted(chapters, key=lambda c: float(c.get("time", 0.0)))
    existing = list(existing_graphics or [])
    for idx, ch in enumerate(sorted_ch, 1):
        t = float(ch.get("time", 0.0))
        if idx == 1 and t < 0.5 and not ch.get("showCard", False):
            continue
        if ch.get("showCard", True) is False:
            continue
        end_t = t + float(ch.get("cardDuration", bumper_duration))
        # Avoid overlapping user-placed graphics in the same time window
        skip = False
        for g in existing:
            gs, ge = float(g.get("start", 0.0)), float(g.get("end", 0.0))
            if gs <= t < ge:
                skip = True
                break
            if t < gs < end_t:
                end_t = gs - 0.12
        if skip or (end_t - t) < 1.1:
            continue
        items.append(
            {
                "type": "ChapterCard",
                "start": round(t, 3),
                "end": round(end_t, 3),
                "number": f"{idx:02d}",
                "tag": str(ch.get("tag", "CHAPTER")),
                "title": str(ch.get("title", "")),
                "subtitle": str(ch.get("subtitle", "")),
            }
        )
    return items


def build_outro_graphic(outro_cfg: dict[str, Any], start_time: float, theme: dict[str, Any]) -> dict[str, Any]:
    """Create a YouTube Studio End Screen overlay event adhering to safe-zone rules."""
    dur = max(5.0, min(20.0, float(outro_cfg.get("duration", 6.0))))
    return {
        "type": "EndScreen",
        "start": round(start_time, 3),
        "end": round(start_time + dur, 3),
        "tag": str(outro_cfg.get("tag", "THANKS FOR WATCHING")),
        "channelName": str(outro_cfg.get("channelName", "ZHS Tech")),
        "tagline": str(outro_cfg.get("tagline", "")),
        "handle": str(outro_cfg.get("handle", "")),
        "showGuides": bool(outro_cfg.get("showGuides", False)),
    }


def resolve_resolution(project: dict[str, Any], draft: bool = False) -> tuple[int, int]:
    """Determine target (width, height) from project format/resolution and draft flag."""
    fmt = str(project.get("format", "vertical")).lower()
    raw_res = project.get("resolution")
    if isinstance(raw_res, (list, tuple)) and len(raw_res) == 2:
        w, h = int(raw_res[0]), int(raw_res[1])
    elif fmt == "landscape":
        w, h = 1920, 1080
    else:
        w, h = 1080, 1920

    if draft:
        if w > h:
            return 1280, 720
        return 540, 960
    return w, h


def build_metadata_template(project: dict[str, Any], chapters_txt: str = "", total_duration: float = 0.0) -> dict[str, Any]:
    """Generate structured metadata scaffold for YouTube long-form or Shorts delivery."""
    meta = project.get("meta") or {}
    fmt = str(project.get("format", "vertical")).lower()
    title = str(meta.get("title", "Untitled Video"))
    return {
        "format": fmt,
        "duration_sec": round(total_duration, 2),
        "working_title": title,
        "thumbnail_spec": "1280x720 (16:9)" if fmt == "landscape" else "1080x1920 (9:16)",
        "loudness_target": "-14.0 LUFS / -1.0 dBTP" if fmt == "landscape" else "-15.0 LUFS / -2.0 dBTP",
        "chapters_text": chapters_txt.strip(),
        "title_options_todo": [
            f"[Option 1] {title}",
            "[Option 2] Curiosity/outcome hook (no clickbait)",
            "[Option 3] Direct Bengali+English SEO title",
        ],
        "description_template": (
            f"{title}\n\n"
            + (f"Chapters:\n{chapters_txt.strip()}\n\n" if chapters_txt.strip() else "")
            + "Links & Sources: [link]\n"
        ),
    }
