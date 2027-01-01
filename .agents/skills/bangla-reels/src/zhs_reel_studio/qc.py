"""Automated Quality Assurance (QC) checks producing qc_report.json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .audio import measure_audio_stats
from .env import ffprobe_json
from .fonts import resolve_font_path


def run_qc(
    output_mp4: Path,
    expected_duration: float,
    expected_frames: int,
    expected_fps: int,
    theme: dict[str, Any],
    graphics_meta: dict[str, Any],
    audio_stats: dict[str, Any] | None = None,
    dest_report: Path | None = None,
    canvas: tuple[int, int] = (1080, 1920),
    overlay_engine: str = "ass",
    chapters_count: int = 0,
    extra_warnings: list[str] | None = None,
) -> dict[str, Any]:
    """Validate rendered output and write a structured QC report."""
    meta = ffprobe_json(output_mp4)
    v_stream = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in meta.get("streams", []) if s.get("codec_type") == "audio"), None)

    issues: list[str] = []
    warnings: list[str] = list(graphics_meta.get("warnings", [])) + list(extra_warnings or [])

    if not v_stream:
        issues.append("Missing video stream.")
    if not a_stream:
        issues.append("Missing audio stream.")

    width = int(v_stream["width"]) if v_stream else 0
    height = int(v_stream["height"]) if v_stream else 0
    nb_frames = int(v_stream.get("nb_frames", 0)) if v_stream else 0
    v_dur = float(v_stream.get("duration", 0.0)) if v_stream else 0.0
    a_dur = float(a_stream.get("duration", 0.0)) if a_stream else 0.0
    av_drift = abs(v_dur - a_dur) if (v_stream and a_stream) else 0.0

    if (width, height) != canvas:
        issues.append(f"Expected {canvas[0]}x{canvas[1]} output, got {width}x{height}.")
    if abs(v_dur - expected_duration) > 0.08:
        issues.append(f"Video duration {v_dur:.3f}s deviates from expected {expected_duration:.3f}s.")
    if expected_frames and nb_frames and nb_frames != expected_frames:
        issues.append(f"Frame count mismatch: expected {expected_frames}, got {nb_frames}.")
    if av_drift > 0.05:
        issues.append(f"Audio/video drift too large: {av_drift:.3f}s.")

    font_path = resolve_font_path(str(theme.get("font", "Hind Siliguri")))
    if font_path is None:
        warnings.append(f"Bundled font for '{theme.get('font')}' not found.")

    a_stats = audio_stats or measure_audio_stats(output_mp4)
    if a_stats.get("clipping_risk"):
        warnings.append(f"Audio clipping risk detected (max_volume={a_stats.get('max_volume_db')} dB).")

    report = {
        "ok": len(issues) == 0,
        "output": str(output_mp4),
        "format": "landscape" if canvas[0] > canvas[1] else "vertical",
        "overlay_engine": overlay_engine,
        "video": {
            "width": width,
            "height": height,
            "fps": expected_fps,
            "frames": nb_frames,
            "duration": round(v_dur, 3),
        },
        "audio": {
            "duration": round(a_dur, 3),
            "av_drift_sec": round(av_drift, 4),
            **a_stats,
        },
        "font_resolved": str(font_path) if font_path else None,
        "captions": graphics_meta.get("captionCount", 0),
        "graphics": graphics_meta.get("graphicsCount", 0),
        "chapters": chapters_count,
        "warnings": warnings,
        "issues": issues,
    }
    if dest_report is not None:
        dest_report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report
