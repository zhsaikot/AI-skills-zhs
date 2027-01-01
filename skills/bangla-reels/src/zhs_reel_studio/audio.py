"""Audio engineering: multi-source cut narration, cleanup, LUFS normalization, ducking, SFX/music mix, and clipping check."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

from .env import require_binary, run_ffmpeg


def measure_audio_stats(audio_path: Path) -> dict[str, Any]:
    """Measure peak level and clipping risk using FFmpeg volumedetect."""
    cmd = [
        require_binary("ffmpeg"),
        "-nostdin",
        "-hide_banner",
        "-i",
        str(audio_path),
        "-af",
        "volumedetect",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    text = proc.stdout + proc.stderr
    mean_m = re.search(r"mean_volume:\s*([-0-9.]+)\s*dB", text)
    max_m = re.search(r"max_volume:\s*([-0-9.]+)\s*dB", text)
    mean_db = float(mean_m.group(1)) if mean_m else None
    max_db = float(max_m.group(1)) if max_m else None
    return {
        "mean_volume_db": mean_db,
        "max_volume_db": max_db,
        "clipping_risk": bool(max_db is not None and max_db >= -0.2),
    }


def build_and_mix_audio(
    source: Path,
    dest_wav: Path,
    shots: list[tuple[float, float, int, float, float]],
    total_duration: float,
    project: dict[str, Any],
    theme: dict[str, Any],
    music_path: Path | None = None,
    pop_path: Path | None = None,
    whoosh_path: Path | None = None,
    shot_sources: list[Path] | None = None,
) -> dict[str, Any]:
    """Assemble single or multi-source cut narration, denoise, EQ, loudnorm, duck music, and mix SFX."""
    is_wide = project.get("aspectRatio") == "16:9" or str(project.get("format", "")).lower() == "landscape"
    audio_cfg = project.get("audio") or {}
    default_lufs = -14.0 if is_wide else -15.0
    default_tp = -1.0 if is_wide else -2.0
    target_lufs = float(audio_cfg.get("targetLufs", default_lufs))
    true_peak = float(audio_cfg.get("truePeak", default_tp))
    denoise = float(audio_cfg.get("denoise", 8))
    ducking = bool(audio_cfg.get("ducking", True))
    music_db = float(theme.get("musicDb", -27.0 if is_wide else -25.0))
    sfx_db = float(theme.get("sfxDb", -20.0 if is_wide else -19.0))

    resolved_sources = shot_sources if (shot_sources and len(shot_sources) == len(shots)) else [source] * len(shots)

    # Deduplicate FFmpeg -i inputs across multi-source clips
    input_map: dict[Path, int] = {}
    args: list[str | Path] = []
    for sp in resolved_sources:
        rp = sp.resolve()
        if rp not in input_map:
            input_map[rp] = len(input_map)
            args += ["-i", rp]

    graph: list[str] = []
    mix_inputs = ["[voice_out]" if (music_path and ducking) else "[voice]"]

    for i, ((a, _v, _n, d, _z), sp) in enumerate(zip(shots, resolved_sources)):
        idx_in = input_map[sp.resolve()]
        fade_out_d = min(0.017, max(0.004, d * 0.25))
        fade_in_d = min(0.009, max(0.003, d * 0.2))
        fade_out_st = max(0.0, d - fade_out_d - 0.001)
        graph.append(
            f"[{idx_in}:a:0]atrim=start={a:.6f}:duration={d:.6f},asetpts=PTS-STARTPTS,"
            f"aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,"
            f"apad=whole_dur={d:.6f},atrim=0:{d:.6f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:d={fade_in_d:.4f},afade=t=out:st={fade_out_st:.4f}:d={fade_out_d:.4f}[a{i}]"
        )

    concat_in = "".join(f"[a{i}]" for i in range(len(shots)))
    graph.append(
        f"{concat_in}concat=n={len(shots)}:v=0:a=1,"
        f"highpass=f=80,afftdn=nr={denoise:.1f}:nf=-40,"
        f"equalizer=f=3000:t=q:w=1:g=1.5,"
        f"loudnorm=I={target_lufs:.1f}:LRA=7:TP={true_peak:.1f},"
        f"aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,"
        f"apad=whole_dur={total_duration:.6f},atrim=0:{total_duration:.6f},asetpts=PTS-STARTPTS[voice]"
    )

    input_idx = len(input_map) - 1
    if music_path and music_path.is_file():
        input_idx += 1
        args += ["-stream_loop", "-1", "-i", music_path]
        fade_len = 1.2 if is_wide else 0.5
        fade_st = max(0.0, total_duration - fade_len)
        graph.append(
            f"[{input_idx}:a]aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,"
            f"atrim=0:{total_duration:.6f},asetpts=PTS-STARTPTS,volume={music_db:.1f}dB,"
            f"afade=t=out:st={fade_st:.4f}:d={fade_len:.2f}[bed_raw]"
        )
        if ducking:
            graph.append("[voice]asplit=2[voice_out][voice_sc]")
            graph.append("[bed_raw][voice_sc]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=250[bed]")
        else:
            graph.append("[bed_raw]anull[bed]")
        mix_inputs.append("[bed]")

    cue_rows: list[list[float]] = list(project.get("cards", []))
    if not cue_rows and project.get("graphics"):
        cue_rows = [[float(g["start"]), float(g["end"])] for g in project["graphics"] if float(g["start"]) < total_duration]
    for ch in project.get("chapters", []):
        ct = float(ch.get("time", 0.0))
        if 0.5 < ct < total_duration:
            cue_rows.append([ct, min(total_duration, ct + 1.0)])

    if cue_rows and theme.get("cards", True):
        for kind, cue_path in (("pop", pop_path), ("whoosh", whoosh_path)):
            if not cue_path or not cue_path.is_file():
                continue
            input_idx += 1
            args += ["-i", cue_path]
            gain = sfx_db - (4.0 if kind == "whoosh" else 0.0)
            for j, row in enumerate(cue_rows):
                if kind == "whoosh" and j % 2 == 0:
                    continue
                ms = max(0, round(float(row[0]) * 1000) - (170 if kind == "whoosh" else 0))
                if ms >= total_duration * 1000:
                    continue
                label = f"[{kind}{j}]"
                graph.append(
                    f"[{input_idx}:a]aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,"
                    f"atrim=duration=0.6,afade=t=out:st=0.42:d=0.17,volume={gain:.1f}dB,adelay={ms}:all=1{label}"
                )
                mix_inputs.append(label)

    # Clamp final audio strictly to exact video duration after loudnorm/alimiter to prevent tail drift
    graph.append(
        "".join(mix_inputs)
        + f"amix=inputs={len(mix_inputs)}:duration=first:normalize=0,"
        f"alimiter=limit=0.91:level=0:latency=1,"
        f"aresample=48000:async=1:first_pts=0,"
        f"apad=whole_dur={total_duration:.6f},"
        f"atrim=0:{total_duration:.6f},asetpts=PTS-STARTPTS[a]"
    )
    run_ffmpeg([*args, "-filter_complex", ";".join(graph), "-map", "[a]", "-t", f"{total_duration:.6f}", dest_wav], overwrite=True)
    return measure_audio_stats(dest_wav)
