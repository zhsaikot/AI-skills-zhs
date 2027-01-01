"""Incremental cached FFmpeg renderer with resume support and portable project snapshots."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from .arena import overlay, prepare
from .audio import build_and_mix_audio
from .color import build_color_filter, build_framing_filter, detect_color_info
from .env import FONTS_DIR, ffprobe_json, run_ffmpeg, select_video_encoder
from .graphics import build_ass_and_srt
from .motion import push_filter
from .paths import file_fingerprint, resolve_media_path, rewrite_project_paths, stable_hash
from .qc import run_qc
from .schema import migrate_v1_to_v2, validate_project
from .studio import CANVASES
from .themes import load_theme


def _build_shot_tuples(project: dict[str, Any], media_duration: float) -> tuple[list[tuple[float, float, int, float, float]], int, float]:
    fps = int(project["fps"])
    shots: list[tuple[float, float, int, float, float]] = []
    for clip in project["clips"]:
        a = float(clip["in"])
        v = float(clip.get("visual", a))
        z = float(clip.get("zoom", 1.0))
        frames = round((float(clip["out"]) - a) * fps)
        if frames < 3:
            raise ValueError(f"Clip too short ({frames} frames): {clip}")
        if max(a, v) + frames / fps > media_duration + 0.05:
            raise ValueError(f"Clip exceeds source duration ({media_duration:.2f}s): {clip}")
        shots.append((a, v, frames, frames / fps, z))
    total_frames = sum(x[2] for x in shots)
    return shots, total_frames, total_frames / fps


def render_project(
    project_path: Path,
    out_dir: Path,
    resume: bool = False,
    prefer_gpu: bool = False,
    before_after: bool = False,
    aspect: str | None = None,
    preview: bool = False,
) -> dict[str, Any]:
    """Render a v1 or v2 project into portrait or landscape H.264/AAC with portable artifacts and qc_report.json."""
    project_path = project_path.resolve()
    project_dir = project_path.parent
    raw_project = json.loads(project_path.read_text(encoding="utf-8-sig"))

    if aspect:
        raw_project["aspectRatio"] = aspect

    # Validate before touching disk
    errors = validate_project(raw_project, project_dir=project_dir)
    if errors:
        raise ValueError("Project validation failed:\n- " + "\n- ".join(errors))

    project = migrate_v1_to_v2(raw_project)
    canvas = CANVASES[project.get("aspectRatio", "9:16")]
    width, height = canvas
    thumb = "400:225" if width > height else "225:400"
    half = f"{width//2}:{height//2}"
    source = resolve_media_path(project["source"], project_dir)
    if source is None or not source.is_file():
        raise FileNotFoundError(f"Source video not found: {project['source']}")

    meta = ffprobe_json(source)
    v_stream = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in meta.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v_stream:
        raise ValueError("Source file has no video stream.")
    if not a_stream:
        raise ValueError("Source file has no audio stream.")

    color_info = detect_color_info(v_stream)
    media_duration = float(meta["format"]["duration"])
    shots, total_frames, total_duration = _build_shot_tuples(project, media_duration)

    theme, theme_id = load_theme(project["theme"], project_dir)
    hdr_setting = project.get("hdr", "auto")
    is_hdr = color_info["is_hdr"] if hdr_setting == "auto" else bool(hdr_setting)

    # Re-validate captions/cards against exact rounded duration
    errors = validate_project(project, duration_limit=total_duration, project_dir=project_dir, theme=theme)
    if errors:
        raise ValueError("Timeline timing validation failed:\n- " + "\n- ".join(errors))

    out_dir = out_dir.resolve()
    if out_dir.exists() and not resume:
        raise FileExistsError(f"Output directory already exists: {out_dir}. Pass --resume to reuse cache.")
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = out_dir / ".cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    # Copy fonts into cache for predictable libass shaping on Windows/Linux
    fonts_cache = cache_dir / "fonts"
    if not fonts_cache.exists():
        shutil.copytree(FONTS_DIR, fonts_cache)

    arena = prepare(project, project_dir, out_dir, cache_dir, preview) if "arena" in project else []
    ass_text, srt_text, graphics_meta = build_ass_and_srt(project, theme, total_duration)
    (out_dir / "storyboard.json").write_text(
        json.dumps(graphics_meta["motionBeats"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "titles.ass").write_text(ass_text, encoding="utf-8-sig")
    (cache_dir / "titles.ass").write_text(ass_text, encoding="utf-8-sig")
    (out_dir / "captions.srt").write_text(srt_text, encoding="utf-8")
    (out_dir / "captions.json").write_text(json.dumps(graphics_meta["captions"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "theme.json").write_text(json.dumps(theme, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Fix BUG-01: rewrite relative paths relative to out_dir so timeline.json is truly portable!
    portable_timeline = rewrite_project_paths(raw_project, project_dir, out_dir)
    (out_dir / "timeline.json").write_text(json.dumps(portable_timeline, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if not preview:
        music_path = resolve_media_path(project.get("music"), project_dir)
        pop_path = resolve_media_path(project.get("pop"), project_dir)
        whoosh_path = resolve_media_path(project.get("whoosh"), project_dir)
        audio_wav = cache_dir / "audio.wav"
        audio_stats = build_and_mix_audio(
            source=source,
            dest_wav=audio_wav,
            shots=shots,
            total_duration=total_duration,
            project=project,
            theme=theme,
            music_path=music_path,
            pop_path=pop_path,
            whoosh_path=whoosh_path,
        )

    encoder = select_video_encoder(prefer_gpu=prefer_gpu or bool((project.get("audio") or {}).get("preferGpu", False)))
    enc_opts = ["-c:v", encoder, "-crf", str(int(theme.get("crf", 16)))] if encoder == "libx264" else ["-c:v", encoder, "-b:v", "12M"]
    if encoder == "libx264":
        enc_opts += ["-preset", "veryfast"]

    visuals = {}
    ass_hash = stable_hash([ass_text, arena, project.get("arena")])
    fps = int(project["fps"])

    shot_files: list[str] = []
    previews = []
    comparison = None
    frame_offset = 0
    for idx, (clip, (_a, v, n, _d, z)) in enumerate(zip(project["clips"], shots)):
        framing = str(clip.get("framing", "cover"))
        focus_x = float(clip.get("focusX", 0.5))
        focus_y = float(clip.get("focusY", 0.39))
        picture = source
        info = color_info
        if "brollIndex" in clip:
            asset = project["broll"][clip["brollIndex"]]
            picture = resolve_media_path(asset["source"], project_dir)
            if picture is None or not picture.is_file():
                raise FileNotFoundError(f"Missing B-roll for shot {idx+1}: {picture}")
            if picture not in visuals:
                data = ffprobe_json(picture)
                video = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
                if not video:
                    raise ValueError(f"No video stream in {picture}")
                visuals[picture] = (detect_color_info(video), float(video.get("duration") or data["format"]["duration"]))
            info, available = visuals[picture]
            v = float(asset.get("in", 0))
            if v + n/fps > available + 0.001:
                raise ValueError(f"B-roll too short for shot {idx+1}")
        if frame_offset <= total_frames // 2 < frame_offset + n:
            comparison = (picture, v + (total_frames // 2 - frame_offset)/fps)
        grade_filter = build_color_filter(is_hdr=info["is_hdr"] if picture != source else is_hdr, theme=theme)
        push = push_filter(clip, n, fps, canvas)
        key = stable_hash(
            {
                "src": file_fingerprint(picture),
                "canvas": canvas,
                "v": v,
                "n": n,
                "z": z,
                "fps": fps,
                "framing": framing,
                "focus": [focus_x, focus_y],
                "grade": grade_filter,
                **({"push": push} if push else {}),
                "enc": enc_opts,
                "offset": frame_offset,
                "ass": ass_hash,
            }
        )
        shot_name = f"shot_{idx:03d}_{key}.mp4"
        shot_path = cache_dir / shot_name
        if preview or not (resume and shot_path.is_file()):
            frame_vf = build_framing_filter(fps, z, info, framing=framing, focus_x=focus_x, focus_y=focus_y, canvas=canvas)
            vf = (
                f"{frame_vf},{grade_filter},{push}"
                f"setpts=PTS-STARTPTS{overlay(arena,frame_offset/fps,(frame_offset+n)/fps,width>height,project.get('arena',{}))}"
                f"settb=1/{fps},setpts=PTS-STARTPTS+{frame_offset},"
                f"ass=titles.ass:fontsdir=fonts:shaping=complex,"
                f"setpts=PTS-STARTPTS"
            )
            if preview:
                name = f"shot-{idx+1:03d}.jpg"
                mid_frame = n // 2
                run_ffmpeg(["-ss", f"{v:.4f}", "-i", picture, "-vf",
                            vf + f",select=eq(n\\,{mid_frame}),scale={half}", "-frames:v", 1,
                            "-q:v", 2, out_dir / name], cwd=cache_dir, overwrite=True)
                if not (out_dir / name).is_file():
                    raise ValueError(f"Missing preview frame for shot {idx+1}")
                previews.append({"image": name, "time": (frame_offset+mid_frame)/fps,
                                 "shot": idx+1, "brollIndex": clip.get("brollIndex")})
                frame_offset += n
                continue
            run_ffmpeg(
                [
                    "-ss",
                    f"{v:.4f}",
                    "-i",
                    picture,
                    "-vf",
                    vf,
                    "-an",
                    "-frames:v",
                    n,
                    "-fps_mode",
                    "cfr",
                    "-r",
                    str(fps),
                    *enc_opts,
                    "-pix_fmt",
                    "yuv420p",
                    "-colorspace",
                    "bt709",
                    "-color_primaries",
                    "bt709",
                    "-color_trc",
                    "bt709",
                    "-map_metadata",
                    -1,
                    shot_name,
                ],
                cwd=cache_dir,
                overwrite=True,
            )
        shot_files.append(shot_name)
        frame_offset += n

    if preview:
        report = out_dir / "shots.json"
        report.write_text(json.dumps(previews, indent=2), encoding="utf-8")
        return {"shots": len(previews), "manifest": str(report), "warnings": graphics_meta["warnings"]}

    concat_list = cache_dir / "list.txt"
    concat_list.write_text("".join(f"file {name}\n" for name in shot_files), encoding="utf-8")

    final_mp4 = out_dir / "reel.mp4"
    run_ffmpeg(
        [
            "-f",
            "concat",
            "-safe",
            0,
            "-i",
            "list.txt",
            "-i",
            "audio.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map_metadata",
            -1,
            "-c:v",
            "copy",
            "-af",
            f"aresample=48000:async=1:first_pts=0,atrim=0:{total_duration:.6f},asetpts=PTS-STARTPTS",
            "-c:a",
            "aac",
            "-b:a",
            "224k",
            # Both streams are already bounded to the exact timeline. -shortest can
            # discard the final video packet depending on AAC interleaving.
            "-movflags",
            "+faststart",
            final_mp4,
        ],
        cwd=cache_dir,
        overwrite=True,
    )

    review_jpg = out_dir / "review.jpg"
    sample_fps = 8.0 / total_duration
    run_ffmpeg(
        ["-i", final_mp4, "-vf", f"fps={sample_fps:.4f},scale={thumb},tile=4x2", "-frames:v", 1, review_jpg],
        overwrite=True,
    )

    if before_after:
        ba_path = out_dir / "before_after.jpg"
        mid = max(0.0, total_duration / 2.0)
        run_ffmpeg(
            [
                "-ss",
                f"{comparison[1]:.3f}",
                "-i",
                comparison[0],
                "-ss",
                f"{mid:.3f}",
                "-i",
                final_mp4,
                "-filter_complex",
                f"[0:v]scale={half}:force_original_aspect_ratio=increase,crop={half}[b];"
                f"[1:v]scale={half}[a];[b][a]hstack=inputs=2",
                "-frames:v",
                1,
                ba_path,
            ],
            overwrite=True,
        )

    qc_report = run_qc(
        output_mp4=final_mp4,
        expected_duration=total_duration,
        expected_frames=total_frames,
        expected_fps=fps,
        canvas=canvas,
        theme=theme,
        graphics_meta=graphics_meta,
        audio_stats=audio_stats,
        dest_report=out_dir / "qc_report.json",
    )
    return {
        "output": str(final_mp4),
        "review": str(review_jpg),
        "theme": theme_id,
        "encoder": encoder,
        "hdr_detected": color_info["hdr_kind"],
        "qc_ok": qc_report["ok"],
        "qc_report": str(out_dir / "qc_report.json"),
    }
