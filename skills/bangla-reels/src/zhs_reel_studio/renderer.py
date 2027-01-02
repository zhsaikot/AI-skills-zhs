"""Unified incremental cached FFmpeg + Playwright HTML/SVG renderer (ZHS Reel Studio v4.0).

Combines ALL v3.5.0 features:
- Dual-format `--aspect 9:16 | 16:9 | both` & `--preview` midpoint proof sheets (`shots.json`)
- Word-anchored `motionBeats` (`storyboard.json`) & per-clip eased `pushIn`
- Tagged `brollIndex` cutaways & `Arena` illustrated/logo overlays (`assets.json`/`assets.md`)
- Exact final-frame preservation (no `-shortest` dropping last video packet)

With ALL v4.0.0 features:
- Broadcast-grade HTML/SVG/CSS transparent infographic overlays via Playwright/Chromium
  (automatic fallback to ASS/libass when unavailable; override with `--engine auto|html|ass`)
- Multi-source clips (`clips[].source` falling back to top-level `source`)
- 4K resolution support (`resolution: [3840, 2160]`) and `24/25/30/50/60` fps
- YouTube `chapters.txt` export + collision-free `ChapterCard` bumpers
- YouTube Studio safe-zone `EndScreen` outro (`outro.enabled`)
- Optional webcam PiP overlay (`pip`)
- Fast `--draft` (720p/540p) and `--preview-sec` modes
- Strict A/V sync clamping (`av_drift_sec <= 0.05s`)
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from .arena import overlay as arena_overlay, prepare as arena_prepare
from .audio import build_and_mix_audio
from .color import build_color_filter, build_framing_filter, detect_color_info
from .env import FONTS_DIR, ffprobe_json, run_ffmpeg, select_video_encoder
from .graphics import build_ass_and_srt
from .longform import (
    auto_chapter_graphics,
    build_metadata_template,
    build_outro_graphic,
    export_chapters_txt,
    resolve_resolution,
    validate_chapters,
)
from .scenes import TYPES, bind, route
from .motion import push_filter
from .motion_renderer import filter_html_graphics, html_engine_available, render_graphic_overlay_cache
from .paths import file_fingerprint, resolve_media_path, rewrite_project_paths, stable_hash
from .qc import run_qc
from .schema import migrate_v1_to_v2, validate_project
from .studio import CANVASES
from .themes import load_theme


def _build_shot_tuples(
    project: dict[str, Any],
    project_dir: Path,
    default_source: Path | None,
    preview_sec: float | None = None,
) -> tuple[list[tuple[float, float, int, float, float]], list[Path], int, float]:
    """Build exact frame-rounded shot tuples paired with per-clip resolved source paths."""
    fps = int(project["fps"])
    shots: list[tuple[float, float, int, float, float]] = []
    shot_sources: list[Path] = []
    duration_cache: dict[Path, float] = {}
    max_frames = round(preview_sec * fps) if (preview_sec and preview_sec > 0) else None
    acc_frames = 0

    for clip in project["clips"]:
        src_ref = clip.get("source")
        src_path = resolve_media_path(src_ref, project_dir) if src_ref else default_source
        if src_path is None or not src_path.is_file():
            raise FileNotFoundError(f"Source video not found: {src_ref or project.get('source')}")
        if src_path not in duration_cache:
            meta = ffprobe_json(src_path)
            duration_cache[src_path] = float(meta["format"]["duration"])
        media_duration = duration_cache[src_path]

        a = float(clip["in"])
        v = float(clip.get("visual", a))
        z = float(clip.get("zoom", 1.0))
        frames = round((float(clip["out"]) - a) * fps)
        if max_frames is not None:
            remaining = max_frames - acc_frames
            if remaining <= 0:
                break
            frames = min(frames, remaining)
        if frames < 3:
            if max_frames is not None:
                break
            raise ValueError(f"Clip too short ({frames} frames): {clip}")
        if max(a, v) + frames / fps > media_duration + 0.05:
            raise ValueError(f"Clip exceeds source duration ({media_duration:.2f}s): {clip}")
        shots.append((a, v, frames, frames / fps, z))
        shot_sources.append(src_path)
        acc_frames += frames
        if max_frames is not None and acc_frames >= max_frames:
            break

    total_frames = sum(x[2] for x in shots)
    return shots, shot_sources, total_frames, total_frames / fps


def _select_overlay_engine(requested: str | None) -> str:
    req = str(requested or "auto").lower()
    if req == "ass":
        return "ass"
    if req == "html":
        if not html_engine_available():
            raise RuntimeError("overlayEngine='html' requested, but Playwright or Chrome/Chromium is not installed.")
        return "html"
    return "html" if html_engine_available() else "ass"


def render_project(
    project_path: Path,
    out_dir: Path,
    resume: bool = False,
    prefer_gpu: bool = False,
    before_after: bool = False,
    aspect: str | None = None,
    preview: bool = False,
    draft: bool = False,
    preview_sec: float | None = None,
    overlay_engine: str | None = None,
) -> dict[str, Any]:
    """Render a v1/v2/v3.5/v4 project into portrait or landscape/4K H.264/AAC with QC report."""
    project_path = project_path.resolve()
    project_dir = project_path.parent
    raw_project = json.loads(project_path.read_text(encoding="utf-8-sig"))

    # Keep v3.5 aspectRatio and v4 format synchronized
    if aspect:
        raw_project["aspectRatio"] = aspect
        raw_project["format"] = "landscape" if aspect == "16:9" else "vertical"
    elif "format" in raw_project and "aspectRatio" not in raw_project:
        raw_project["aspectRatio"] = "16:9" if str(raw_project["format"]).lower() == "landscape" else "9:16"
    elif "aspectRatio" in raw_project and "format" not in raw_project:
        raw_project["format"] = "landscape" if raw_project["aspectRatio"] == "16:9" else "vertical"

    errors = validate_project(raw_project, project_dir=project_dir)
    if errors:
        raise ValueError("Project validation failed:\n- " + "\n- ".join(errors))

    project = migrate_v1_to_v2(raw_project)
    fmt = str(project.get("format", "landscape" if project.get("aspectRatio") == "16:9" else "vertical")).lower()
    if "resolution" in project or draft:
        width, height = resolve_resolution(project, draft=draft)
        canvas = (width, height)
    else:
        canvas = CANVASES[project.get("aspectRatio", "16:9" if fmt == "landscape" else "9:16")]
        width, height = canvas

    thumb = "400:225" if width > height else "225:400"
    half = f"{width // 2}:{height // 2}"
    fps = int(project["fps"])

    default_source = resolve_media_path(project.get("source"), project_dir) if project.get("source") else None
    shots, shot_sources, main_frames, main_duration = _build_shot_tuples(
        project, project_dir, default_source, preview_sec=preview_sec
    )

    stream_cache: dict[Path, dict[str, Any]] = {}
    for sp in set(shot_sources):
        meta = ffprobe_json(sp)
        v_s = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), None)
        a_s = next((s for s in meta.get("streams", []) if s.get("codec_type") == "audio"), None)
        if not v_s:
            raise ValueError(f"Source file has no video stream: {sp}")
        if not a_s:
            raise ValueError(f"Source file has no audio stream: {sp}")
        stream_cache[sp] = {"color": detect_color_info(v_s), "video": v_s, "audio": a_s}

    source = shot_sources[0]
    color_info = stream_cache[source]["color"]

    theme, theme_id = load_theme(project["theme"], project_dir)
    hdr_setting = project.get("hdr", "auto")
    is_hdr = color_info["is_hdr"] if hdr_setting == "auto" else bool(hdr_setting)

    # Validate chapters and optional safe-zone outro
    chapters = [c for c in project.get("chapters", []) if float(c.get("time", 0.0)) < main_duration]
    chapter_errs, chapter_warns = validate_chapters(chapters, total_duration=main_duration)
    if chapter_errs:
        raise ValueError("Chapter validation failed:\n- " + "\n- ".join(chapter_errs))

    outro_cfg = project.get("outro") or {}
    outro_enabled = bool(outro_cfg.get("enabled")) and (preview_sec is None) and (not preview)
    outro_dur_req = max(5.0, min(20.0, float(outro_cfg.get("duration", 6.0)))) if outro_enabled else 0.0
    outro_frames = round(outro_dur_req * fps) if outro_enabled else 0
    outro_dur = outro_frames / fps

    total_frames = main_frames + outro_frames
    total_duration = total_frames / fps

    scene_report = {}
    if project.get("autoScenes"):
        from .arena import inventory
        logo_report = inventory(project,project_dir,fetch=True)
        scene_report = route(project,project_dir,logo_report,main_duration)
    has_scenes = any(g.get("type") in TYPES for g in project.get("graphics",[]))

    # Determine overlay engine: keep ASS for pure v3.5 Arena/motionBeats/preview-only unless html requested or rich graphics present
    requested_engine = overlay_engine or project.get("overlayEngine", "auto")
    if not has_scenes and requested_engine == "auto" and ("arena" in project or project.get("look", "classic") != "classic"):
        active_engine = "ass"
    else:
        active_engine = _select_overlay_engine(requested_engine)

    # Re-validate timeline timing against exact rounded duration when not slicing preview_sec
    if preview_sec is None:
        errors = validate_project(project, duration_limit=main_duration, project_dir=project_dir, theme=theme)
        if errors:
            raise ValueError("Timeline timing validation failed:\n- " + "\n- ".join(errors))

    scoped_project = dict(project)
    if preview_sec is not None:
        scoped_project["captions"] = [c for c in project.get("captions", []) if float(c[1]) <= main_duration + 0.05]
        scoped_project["cards"] = [c for c in project.get("cards", []) if float(c[1]) <= main_duration + 0.05]
        scoped_project["graphics"] = [
            {**g, "end": min(float(g["end"]), main_duration)}
            for g in project.get("graphics", [])
            if float(g["start"]) < main_duration - 0.1
        ]

    all_graphics = list(scoped_project.get("graphics", []))
    if chapters and bool(project.get("autoChapterCards", fmt == "landscape")):
        for cg in auto_chapter_graphics(chapters, existing_graphics=all_graphics):
            if cg["start"] < main_duration - 0.4:
                cg["end"] = min(cg["end"], main_duration)
                all_graphics.append(cg)

    html_graphics: list[dict[str, Any]] = []
    ass_project = dict(scoped_project)
    if has_scenes and "arena" in scoped_project:
        ass_project["arena"] = {"captionY":1418,"wideCaptionY":930,**scoped_project["arena"]}
    if active_engine == "html":
        html_graphics, ass_remaining = filter_html_graphics(all_graphics)
        html_graphics = [bind(g,project_dir) if g["type"] in TYPES else g for g in html_graphics]
        ass_project["graphics"] = ass_remaining
    else:
        ass_project["graphics"] = [
            dict(g,type="FeatureCard",title=g.get("title") or g["type"],tag="TECH")
            if g["type"] in TYPES else g for g in all_graphics
        ]
    late_titles = bool(has_scenes and html_graphics and not preview)

    out_dir = out_dir.resolve()
    if out_dir.exists() and not resume:
        raise FileExistsError(f"Output directory already exists: {out_dir}. Pass --resume to reuse cache.")
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = out_dir / ".cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    if has_scenes or scene_report:
        scene_report["engine"] = active_engine
        scene_report["timeline"] = [{k:g[k] for k in ("start","end","type")}
                                    for g in all_graphics if g["type"] in TYPES]
        if has_scenes and active_engine != "html":
            scene_report["warning"] = "Basic fallback only. Install Playwright and Chrome for scene motion."
            chapter_warns.append(scene_report["warning"])
        (out_dir/"scenes.json").write_text(json.dumps(scene_report,ensure_ascii=False,indent=2),encoding="utf8")
    fonts_cache = cache_dir / "fonts"
    if not fonts_cache.exists():
        shutil.copytree(FONTS_DIR, fonts_cache)

    arena = arena_prepare(scoped_project, project_dir, out_dir, cache_dir, preview) if "arena" in scoped_project else []
    ass_text, srt_text, graphics_meta = build_ass_and_srt(ass_project, theme, main_duration)
    graphics_meta["graphicsCount"] = graphics_meta.get("graphicsCount", 0) + len(html_graphics)
    (out_dir / "storyboard.json").write_text(
        json.dumps(graphics_meta["motionBeats"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "titles.ass").write_text(ass_text, encoding="utf-8-sig")
    (cache_dir / "titles.ass").write_text(ass_text, encoding="utf-8-sig")
    (out_dir / "captions.srt").write_text(srt_text, encoding="utf-8")
    (out_dir / "captions.json").write_text(json.dumps(graphics_meta["captions"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "theme.json").write_text(json.dumps(theme, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    chapters_txt = export_chapters_txt(chapters, total_duration=total_duration)
    if chapters_txt:
        (out_dir / "chapters.txt").write_text(chapters_txt, encoding="utf-8")

    meta_scaffold = build_metadata_template(project, chapters_txt=chapters_txt, total_duration=total_duration)
    (out_dir / "metadata_template.json").write_text(json.dumps(meta_scaffold, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    snapshot = raw_project
    if project.get("autoScenes"):
        snapshot = dict(project,autoScenes=False)
    portable_timeline = rewrite_project_paths(snapshot, project_dir, out_dir)
    (out_dir / "timeline.json").write_text(json.dumps(portable_timeline, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    audio_stats: dict[str, Any] = {}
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
            project=scoped_project,
            theme=theme,
            music_path=music_path,
            pop_path=pop_path,
            whoosh_path=whoosh_path,
            shot_sources=shot_sources,
        )

    encoder = select_video_encoder(prefer_gpu=prefer_gpu or bool((project.get("audio") or {}).get("preferGpu", False)))
    if encoder == "libx264":
        crf = 23 if draft else int(theme.get("crf", 16))
        preset = "ultrafast" if draft else "veryfast"
        enc_opts = ["-c:v", encoder, "-crf", str(crf), "-preset", preset]
    else:
        enc_opts = ["-c:v", encoder, "-b:v", "6M" if draft else ("24M" if width >= 3840 else "14M")]

    visuals: dict[Path, tuple[dict[str, Any], float]] = {}
    ass_hash = stable_hash([ass_text, arena, project.get("arena"),late_titles])

    shot_files: list[str] = []
    previews = []
    comparison = None
    frame_offset = 0
    for idx, (clip, (_a, v, n, _d, z), clip_src) in enumerate(zip(project["clips"], shots, shot_sources)):
        framing = str(clip.get("framing", "cover"))
        focus_x = float(clip.get("focusX", 0.5))
        focus_y = float(clip.get("focusY", 0.39))
        picture = clip_src
        info = stream_cache[clip_src]["color"]
        if "brollIndex" in clip:
            asset = project["broll"][clip["brollIndex"]]
            picture = resolve_media_path(asset["source"], project_dir)
            if picture is None or not picture.is_file():
                raise FileNotFoundError(f"Missing B-roll for shot {idx + 1}: {picture}")
            if picture not in visuals:
                data = ffprobe_json(picture)
                video = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
                if not video:
                    raise ValueError(f"No video stream in {picture}")
                visuals[picture] = (detect_color_info(video), float(video.get("duration") or data["format"]["duration"]))
            info, available = visuals[picture]
            v = float(asset.get("in", 0))
            if v + n / fps > available + 0.001:
                raise ValueError(f"B-roll too short for shot {idx + 1}")
        if frame_offset <= main_frames // 2 < frame_offset + n:
            comparison = (picture, v + (main_frames // 2 - frame_offset) / fps)
        shot_is_hdr = info["is_hdr"] if picture != source else is_hdr
        grade_filter = build_color_filter(is_hdr=shot_is_hdr, theme=theme)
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
            proof_layer = ""
            if preview:
                from .motion_renderer import render_html_still, build_graphic_html
                mid = (frame_offset+n//2)/fps
                for j,g in enumerate(html_graphics):
                    if g["start"] <= mid < g["end"]:
                        png = f"proof_{idx}_{j}.png"
                        render_html_still(build_graphic_html(g,theme,width,height),cache_dir/png,
                                          width,height,True,mid-g["start"],g["end"]-g["start"])
                        proof_layer = proof_layer.rstrip(",")+f"[s{j}];movie={png}[phtml{j}];[s{j}][phtml{j}]overlay=0:0,"
            titles_filter = "" if late_titles else "ass=titles.ass:fontsdir=fonts:shaping=complex,"
            vf = (
                f"{frame_vf},{grade_filter},{push}"
                f"setpts=PTS-STARTPTS{arena_overlay(arena, frame_offset / fps, (frame_offset + n) / fps, width > height, project.get('arena', {}))}"
                f"setpts=PTS-STARTPTS{proof_layer or ','}settb=1/{fps},setpts=PTS-STARTPTS+{frame_offset},"
                f"{titles_filter}"
                f"setpts=PTS-STARTPTS"
            )
            if preview:
                name = f"shot-{idx + 1:03d}.jpg"
                mid_frame = n // 2
                run_ffmpeg(
                    ["-ss", f"{v:.4f}", "-i", picture, "-vf", vf + f",select=eq(n\\,{mid_frame}),scale={half}",
                     "-frames:v", 1, "-q:v", 2, out_dir / name],
                    cwd=cache_dir,
                    overwrite=True,
                )
                if not (out_dir / name).is_file():
                    raise ValueError(f"Missing preview frame for shot {idx + 1}")
                previews.append({"image": name, "time": (frame_offset + mid_frame) / fps,
                                 "shot": idx + 1, "brollIndex": clip.get("brollIndex")})
                frame_offset += n
                continue
            run_ffmpeg(
                [
                    "-ss", f"{v:.4f}", "-i", picture, "-vf", vf, "-an",
                    "-frames:v", n, "-fps_mode", "cfr", "-r", str(fps),
                    *enc_opts, "-pix_fmt", "yuv420p",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-map_metadata", -1, shot_name,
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

    # Append clean dark canvas for branded YouTube End Screen outro (if enabled)
    if outro_enabled and outro_frames > 0:
        outro_key = stable_hash({"outro": outro_cfg, "canvas": canvas, "fps": fps, "n": outro_frames, "panel": theme.get("panel")})
        outro_name = f"outro_{outro_key}.mp4"
        outro_path = cache_dir / outro_name
        if not (resume and outro_path.is_file()):
            bg_hex = str(theme.get("panel", "#091019"))
            run_ffmpeg(
                [
                    "-f", "lavfi", "-i", f"color=c={bg_hex}:s={width}x{height}:d={outro_dur:.4f}:r={fps}",
                    "-frames:v", outro_frames, "-fps_mode", "cfr", "-r", str(fps),
                    *enc_opts, "-pix_fmt", "yuv420p",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-map_metadata", -1, outro_name,
                ],
                cwd=cache_dir,
                overwrite=True,
            )
        shot_files.append(outro_name)
        html_graphics.append(build_outro_graphic(outro_cfg, main_duration, theme))

    concat_list = cache_dir / "list.txt"
    concat_list.write_text("".join(f"file {name}\n" for name in shot_files), encoding="utf-8")

    # Render HTML/SVG infographic overlays (cached transparent PNG ffconcat sequences)
    overlay_items: list[dict[str, Any]] = []
    if html_graphics and html_engine_available():
        for g_item in html_graphics:
            if float(g_item["start"]) >= total_duration:
                continue
            ov = render_graphic_overlay_cache(
                g_item,
                theme,
                cache_dir=cache_dir,
                width=width,
                height=height,
                fps=fps,
                resume=resume,
                sparse_hold=True,
            )
            overlay_items.append(ov)

    pip_cfg = project.get("pip") or None
    pip_src = resolve_media_path(pip_cfg.get("source"), project_dir) if (pip_cfg and pip_cfg.get("source")) else None

    final_mp4 = out_dir / "reel.mp4"
    if overlay_items or (pip_src and pip_src.is_file()):
        inputs: list[str | Path] = ["-f", "concat", "-safe", 0, "-i", "list.txt", "-i", "audio.wav"]
        graph: list[str] = []
        last_v = "0:v"
        in_idx = 1

        if pip_src and pip_src.is_file() and pip_cfg:
            in_idx += 1
            pw = int(pip_cfg.get("width", max(220, int(width * 0.19))))
            corner = str(pip_cfg.get("corner", "bottom_right"))
            margin = int(pip_cfg.get("margin", 36))
            xy = {
                "top_left": f"{margin}:{margin}",
                "top_right": f"W-w-{margin}:{margin}",
                "bottom_left": f"{margin}:H-h-{margin}",
                "bottom_right": f"W-w-{margin}:H-h-{margin}",
            }.get(corner, f"W-w-{margin}:H-h-{margin}")
            inputs += ["-i", pip_src]
            graph.append(f"[{in_idx}:v]fps={fps},scale={pw}:-2:force_divisible_by=2,setpts=PTS-STARTPTS[pipv]")
            graph.append(f"[{last_v}][pipv]overlay={xy}:eof_action=pass:shortest=0[v_pip]")
            last_v = "v_pip"

        for k, ov in enumerate(overlay_items):
            in_idx += 1
            st = float(ov["start"])
            en = min(total_duration, float(ov["end"]))
            inputs += ["-f", "concat", "-safe", 0, "-i", ov["manifest"]]
            graph.append(f"[{in_idx}:v]setpts=PTS-STARTPTS+{st:.4f}/TB[ov{k}]")
            out_lbl = f"vo{k}"
            graph.append(f"[{last_v}][ov{k}]overlay=0:0:enable='between(t,{st:.4f},{en:.4f})':eof_action=pass:shortest=0[{out_lbl}]")
            last_v = out_lbl

        if late_titles:
            graph.append(f"[{last_v}]ass=titles.ass:fontsdir=fonts:shaping=complex[subbed]")
            last_v = "subbed"
        graph.append(f"[{last_v}]format=yuv420p[vout]")
        run_ffmpeg(
            [
                *inputs,
                "-filter_complex", ";".join(graph),
                "-map", "[vout]", "-map", "1:a",
                "-map_metadata", -1,
                "-fps_mode", "cfr", "-r", str(fps), "-frames:v", total_frames,
                *enc_opts, "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-af", f"aresample=48000:async=1:first_pts=0,atrim=0:{total_duration:.6f},asetpts=PTS-STARTPTS",
                "-c:a", "aac", "-b:a", "224k",
                # Both streams are already bounded to the exact timeline. -shortest can
                # discard the final video packet depending on AAC interleaving.
                "-movflags", "+faststart",
                final_mp4,
            ],
            cwd=cache_dir,
            overwrite=True,
        )
    else:
        run_ffmpeg(
            [
                "-f", "concat", "-safe", 0, "-i", "list.txt", "-i", "audio.wav",
                "-map", "0:v", "-map", "1:a", "-map_metadata", -1,
                "-c:v", "copy",
                "-af", f"aresample=48000:async=1:first_pts=0,atrim=0:{total_duration:.6f},asetpts=PTS-STARTPTS",
                "-c:a", "aac", "-b:a", "224k",
                # Both streams are already bounded to the exact timeline. -shortest can
                # discard the final video packet depending on AAC interleaving.
                "-movflags", "+faststart",
                final_mp4,
            ],
            cwd=cache_dir,
            overwrite=True,
        )

    review_jpg = out_dir / "review.jpg"
    sample_fps = max(0.05, 8.0 / max(0.5, total_duration))
    run_ffmpeg(
        ["-i", final_mp4, "-vf", f"fps={sample_fps:.4f},scale={thumb},tile=4x2", "-frames:v", 1, review_jpg],
        overwrite=True,
    )

    if before_after and comparison:
        ba_path = out_dir / "before_after.jpg"
        mid = max(0.0, main_duration / 2.0)
        run_ffmpeg(
            [
                "-ss", f"{comparison[1]:.3f}", "-i", comparison[0],
                "-ss", f"{mid:.3f}", "-i", final_mp4,
                "-filter_complex",
                f"[0:v]scale={half}:force_original_aspect_ratio=increase,crop={half}[b];"
                f"[1:v]scale={half}[a];[b][a]hstack=inputs=2",
                "-frames:v", 1, ba_path,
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
        overlay_engine=active_engine,
        chapters_count=len(chapters),
        extra_warnings=chapter_warns,
    )
    return {
        "output": str(final_mp4),
        "review": str(review_jpg),
        "format": fmt,
        "resolution": f"{width}x{height}",
        "theme": theme_id,
        "overlay_engine": active_engine,
        "overlays_rendered": len(overlay_items),
        "chapters": len(chapters),
        "encoder": encoder,
        "hdr_detected": color_info["hdr_kind"],
        "qc_ok": qc_report["ok"],
        "qc_report": str(out_dir / "qc_report.json"),
    }
