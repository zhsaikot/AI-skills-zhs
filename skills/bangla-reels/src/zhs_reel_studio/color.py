"""Color science: SDR/HDR/HLG/PQ detection, adaptive tone mapping, framing, and exposure analysis."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

from .env import require_binary

HDR_TRANSFERS = {"arib-std-b67": "HLG", "smpte2084": "PQ"}


def detect_color_info(video_stream: dict[str, Any]) -> dict[str, Any]:
    """Detect SDR vs HDR (HLG/PQ), dimensions, aspect ratio, and rotation metadata."""
    transfer = str(video_stream.get("color_transfer") or "").lower()
    hdr_kind = HDR_TRANSFERS.get(transfer)
    width = int(video_stream.get("width", 1080))
    height = int(video_stream.get("height", 1920))

    rotation = 0
    for side in video_stream.get("side_data_list", []) or []:
        if "rotation" in side:
            rotation = int(side["rotation"])
    if not rotation and "tags" in video_stream and "rotate" in video_stream["tags"]:
        rotation = int(video_stream["tags"]["rotate"])

    if abs(rotation) in (90, 270):
        display_w, display_h = height, width
    else:
        display_w, display_h = width, height

    return {
        "is_hdr": hdr_kind is not None,
        "hdr_kind": hdr_kind or "SDR",
        "color_transfer": transfer or "unknown",
        "width": width,
        "height": height,
        "display_width": display_w,
        "display_height": display_h,
        "is_landscape": display_w > display_h,
        "rotation": rotation,
    }


def analyze_exposure(source: Path, start: float = 0.0, duration: float = 4.0) -> dict[str, Any]:
    """Estimate mean luma and highlight clipping ratio using FFmpeg signalstats (optional probe)."""
    cmd = [
        require_binary("ffmpeg"),
        "-nostdin",
        "-hide_banner",
        "-ss",
        str(max(0.0, start)),
        "-t",
        str(max(0.5, duration)),
        "-i",
        str(source),
        "-vf",
        "signalstats,metadata=print:file=-",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    yavg_vals = [float(x) for x in re.findall(r"lavfi\.signalstats\.YAVG=([0-9.]+)", proc.stdout + proc.stderr)]
    yhigh_vals = [float(x) for x in re.findall(r"lavfi\.signalstats\.YHIGH=([0-9.]+)", proc.stdout + proc.stderr)]
    mean_y = sum(yavg_vals) / len(yavg_vals) if yavg_vals else None
    high_y = sum(yhigh_vals) / len(yhigh_vals) if yhigh_vals else None
    return {
        "mean_luma": round(mean_y, 2) if mean_y is not None else None,
        "high_luma": round(high_y, 2) if high_y is not None else None,
        "overexposed_risk": bool(high_y is not None and high_y > 235),
        "samples": len(yavg_vals),
    }


def build_framing_filter(
    fps: int,
    zoom: float,
    color_info: dict[str, Any],
    framing: str = "cover",
    focus_x: float = 0.5,
    focus_y: float = 0.39,
    canvas: tuple[int, int] = (1080, 1920),
) -> str:
    """Build portrait/landscape-safe framing filter preserving faces and screen details."""
    focus_x = max(0.0, min(1.0, float(focus_x)))
    focus_y = max(0.0, min(1.0, float(focus_y)))
    width, height = canvas
    w = round(width * zoom / 2) * 2
    h = round(height * zoom / 2) * 2

    if framing in ("contain_blur", "screen"):
        return (
            f"fps={fps},split=2[bg][fg];"
            f"[bg]scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},boxblur=24:2[bgb];"
            f"[fg]scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2[fgs];"
            f"[bgb][fgs]overlay=(W-w)/2:(H-h)*{focus_y:.2f},setsar=1"
        )

    return (
        f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase:force_divisible_by=2,"
        f"crop={width}:{height}:(iw-ow)*{focus_x:.2f}:(ih-oh)*{focus_y:.2f},setsar=1"
    )


def build_color_filter(
    is_hdr: bool,
    theme: dict[str, Any],
    exposure_override: dict[str, Any] | None = None,
) -> str:
    """Build natural cinematic color-correction chain preserving monitor highlights."""
    npl = float(theme.get("hdrNpl", 410))
    peak = float(theme.get("hdrPeak", 4.5))
    sat = float(theme.get("saturation", 1.02))
    gamma = float(theme.get("gamma", 1.03))
    contrast = float(theme.get("contrast", 1.0))

    if exposure_override and exposure_override.get("overexposed_risk"):
        npl = min(650.0, npl + 70.0)
        gamma = min(1.06, gamma + 0.02)

    parts: list[str] = []
    if is_hdr:
        parts.append(
            f"zscale=t=linear:npl={npl:.1f},format=gbrpf32le,zscale=p=bt709,"
            f"tonemap=mobius:param=0.14:desat=0.85:peak={peak:.2f},"
            f"zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
        )
    parts.append(f"eq=gamma={gamma:.3f}:contrast={contrast:.3f}:saturation={sat:.3f}")
    return ",".join(parts)
