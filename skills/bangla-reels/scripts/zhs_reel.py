#!/usr/bin/env python3
"""ZHS Reel Studio v4.0 CLI — Dual Studio, Arena, Shared Library, HTML/SVG Infographics & Long-Form YouTube."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from zhs_reel_studio import __version__
from zhs_reel_studio.analysis import extract_speech_wav, generate_edl, transcribe_bengali
from zhs_reel_studio.auto_design import recommend_designs
from zhs_reel_studio.director import direct
from zhs_reel_studio.env import doctor
from zhs_reel_studio.html_templates import build_graphic_html
from zhs_reel_studio.layout import suggest_optimal_placement
from zhs_reel_studio.longform import export_chapters_txt, validate_chapters
from zhs_reel_studio.memory import load_memory, save_memory
from zhs_reel_studio.motion_renderer import render_graphic_to_mp4, render_html_still
from zhs_reel_studio.renderer import render_project
from zhs_reel_studio.schema import migrate_v1_to_v2, validate_project
from zhs_reel_studio.themes import list_themes, load_theme


def _print_json(data: object) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="zhs_reel.py", description=f"ZHS Reel Studio v{__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Check Python, FFmpeg, filters, codecs, fonts, Chrome/Playwright, and AI tools.")
    sub.add_parser("themes", help="List available modular design themes.")

    library = sub.add_parser("init-library", help="Create the shared web, tech and gaming folder structure.")
    library.add_argument("folder", type=Path)

    assets = sub.add_parser("assets", help="Print a word-timed list of required Arena logos.")
    assets.add_argument("project", type=Path)
    assets.add_argument("--offline", action="store_true", help="Only check local artwork.")

    p_val = sub.add_parser("validate", help="Validate a project.json (v1, v2, v3.5, or v4).")
    p_val.add_argument("project", type=Path)

    p_mig = sub.add_parser("migrate", help="Migrate a v1 project.json losslessly to v2/v4.")
    p_mig.add_argument("project", type=Path)
    p_mig.add_argument("output", type=Path)

    p_ana = sub.add_parser("analyze", help="Detect silences and optionally transcribe Bengali speech to an EDL.")
    p_ana.add_argument("source", type=Path)
    p_ana.add_argument("--out", type=Path, required=True, help="Output EDL JSON path.")
    p_ana.add_argument("--transcribe", action="store_true", help="Run lazy Faster-Whisper Bengali ASR.")
    p_ana.add_argument("--model", default="small", help="Whisper model size (tiny, base, small, medium).")

    p_direct = sub.add_parser("direct", help="Create an editable design draft and match tagged B-roll.")
    p_direct.add_argument("project", type=Path, help="Timed project JSON or raw video.")
    p_direct.add_argument("--transcript", type=Path, help="Word-timed transcript JSON for raw video.")
    p_direct.add_argument("out_dir", type=Path)
    p_direct.add_argument("--reference", type=Path)
    p_direct.add_argument("--category")
    p_direct.add_argument("--auto-titles", action="store_true", help="Suggest sparse verbatim keyword cards.")
    p_direct.add_argument("--footage", default="talking_head")

    p_ren = sub.add_parser("render", help="Render native portrait, landscape, or 4K MP4 with QC.")
    p_ren.add_argument("--aspect", choices=["9:16", "16:9", "both"])
    p_ren.add_argument("--preview", action="store_true", help="Render one proof image per shot only.")
    p_ren.add_argument("--draft", action="store_true", help="Fast 720p/540p draft preview encode.")
    p_ren.add_argument("--preview-sec", type=float, default=None, help="Render only the first N seconds.")
    p_ren.add_argument("--engine", choices=["auto", "html", "ass"], default=None, help="Override overlay engine.")
    p_ren.add_argument("project", type=Path)
    p_ren.add_argument("out_dir", type=Path)
    p_ren.add_argument("--resume", action="store_true", help="Reuse cached shots & overlays in out_dir/.cache.")
    p_ren.add_argument("--gpu", action="store_true", help="Prefer hardware H.264 encoder when available.")
    p_ren.add_argument("--before-after", action="store_true", help="Save side-by-side before_after.jpg.")

    p_gfx = sub.add_parser("render-graphic", help="Render a single HTML/SVG infographic JSON spec to PNG or MP4.")
    p_gfx.add_argument("spec_json", type=Path, help="JSON file defining one infographic object.")
    p_gfx.add_argument("output", type=Path, help="Output .png or .mp4 path.")
    p_gfx.add_argument("--theme", default="mint")
    p_gfx.add_argument("--format", choices=["vertical", "landscape"], default="landscape")
    p_gfx.add_argument("--fps", type=int, default=30)

    p_ch = sub.add_parser("chapters", help="Validate and export YouTube chapters.txt from a project.json.")
    p_ch.add_argument("project", type=Path)
    p_ch.add_argument("--out", type=Path, default=None, help="Optional chapters.txt output path.")

    p_mem = sub.add_parser("memory", help="Read or update local personal creator memory (outside repo).")
    p_mem.add_argument("--set-theme", help="Update default_theme preference.")
    p_mem.add_argument("--set-handle", help="Update creator social handle.")

    p_lay = sub.add_parser("layout", help="Suggest clean video-aware card/caption coordinates.")
    p_lay.add_argument("source", type=Path, help="Input video file.")
    p_lay.add_argument("--safe-zone", default="reels", choices=["reels", "shorts", "shorts_strict", "tiktok", "clean", "youtube_long", "youtube_endscreen"])
    p_lay.add_argument("--subject", default=None, choices=["talking_head", "mobile_monitor", "fullscreen_gameplay", "desktop_screen", "mobile_screen", "product_closeup", "facecam_gameplay", "landscape", "vertical", "multicam", "screen_top", "screen_full", "center", "lower_subject"])
    p_lay.add_argument("--sample-time", type=float, default=1.0)

    p_ad = sub.add_parser("auto-design", help="Recommend 3 tailored design stacks for any tech/gaming video.")
    p_ad.add_argument("--category", default=None)
    p_ad.add_argument("--footage", default="talking_head")
    p_ad.add_argument("--transcript", default="")

    args = parser.parse_args(argv)

    if args.command == "doctor":
        report = doctor()
        _print_json(report)
        return 0 if report["ok"] else 1

    if args.command == "themes":
        _print_json(list_themes())
        return 0

    if args.command == "validate":
        data = json.loads(args.project.read_text(encoding="utf-8-sig"))
        errors = validate_project(data, project_dir=args.project.resolve().parent)
        _print_json({"ok": len(errors) == 0, "errors": errors})
        return 0 if not errors else 1

    if args.command == "migrate":
        data = json.loads(args.project.read_text(encoding="utf-8-sig"))
        v2 = migrate_v1_to_v2(data)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(v2, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        _print_json({"ok": True, "output": str(args.output), "schemaVersion": v2["schemaVersion"]})
        return 0

    if args.command == "analyze":
        segments = None
        if args.transcribe:
            wav = args.out.with_suffix(".speech.wav")
            extract_speech_wav(args.source, wav)
            tx = transcribe_bengali(wav, model_size=args.model, use_vad=True)
            segments = tx["segments"]
        edl = generate_edl(args.source, args.out, segments=segments)
        _print_json({"ok": True, "edl": str(args.out), "silences": len(edl["silences"]), "hooks": len(edl["hook_candidates"])})
        return 0

    if args.command == "init-library":
        from zhs_reel_studio.library import initialize
        _print_json(initialize(args.folder))
        return 0

    if args.command == "assets":
        from zhs_reel_studio.arena import inventory
        data = json.loads(args.project.read_text(encoding="utf-8-sig"))
        errors = validate_project(data, project_dir=args.project.resolve().parent)
        if errors:
            _print_json({"ok": False, "errors": errors})
            return 1
        _print_json(inventory(data, args.project.resolve().parent, fetch=not args.offline))
        return 0

    if args.command == "direct":
        _print_json(direct(args.project, args.out_dir, args.reference, args.category, args.footage, args.auto_titles, args.transcript))
        return 0

    if args.command == "render":
        both = args.aspect == "both"
        results = {}
        for ratio in (["9:16", "16:9"] if both else [args.aspect]):
            dest = args.out_dir / ratio.replace(":", "x") if both else args.out_dir
            results[ratio or "project"] = render_project(
                args.project, dest, resume=args.resume, prefer_gpu=args.gpu,
                before_after=args.before_after, aspect=ratio, preview=args.preview,
                draft=args.draft, preview_sec=args.preview_sec, overlay_engine=args.engine,
            )
        _print_json(results if both else next(iter(results.values())))
        return 0 if all(item.get("qc_ok", True) for item in results.values()) else 1

    if args.command == "render-graphic":
        spec = json.loads(args.spec_json.read_text(encoding="utf-8-sig"))
        from zhs_reel_studio.scenes import TYPES, bind
        if spec.get("type") in TYPES:
            spec = bind(spec,args.spec_json.resolve().parent)
        spec.setdefault("start", 0.0)
        spec.setdefault("end", 4.0)
        w, h = (1920, 1080) if args.format == "landscape" else (1080, 1920)
        theme, _ = load_theme(args.theme, args.spec_json.parent)
        if args.output.suffix.lower() == ".mp4":
            out = render_graphic_to_mp4(spec, theme, args.output, width=w, height=h, fps=args.fps)
        else:
            html_doc = build_graphic_html(spec, theme, width=w, height=h)
            out = render_html_still(html_doc, args.output, width=w, height=h, transparent=True)
        _print_json({"ok": True, "output": str(out), "format": args.format, "theme": args.theme})
        return 0

    if args.command == "chapters":
        data = json.loads(args.project.read_text(encoding="utf-8-sig"))
        chapters = data.get("chapters", [])
        errs, warns = validate_chapters(chapters)
        txt = export_chapters_txt(chapters)
        if args.out and not errs:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt, encoding="utf-8")
        _print_json({"ok": len(errs) == 0, "errors": errs, "warnings": warns, "chapters": txt.strip()})
        return 0 if not errs else 1

    if args.command == "memory":
        updates = {}
        if args.set_theme:
            updates["default_theme"] = args.set_theme
        if args.set_handle:
            updates["branding"] = {"handle": args.set_handle}
        if updates:
            path = save_memory(updates)
            _print_json({"updated": str(path), "memory": load_memory()})
        else:
            _print_json(load_memory())
        return 0

    if args.command == "layout":
        rec = suggest_optimal_placement(
            args.source,
            safe_zone_name=args.safe_zone,
            subject_zone=args.subject,
            sample_time=args.sample_time,
        )
        _print_json(rec)
        return 0

    if args.command == "auto-design":
        _print_json(recommend_designs(transcript=args.transcript, category=args.category, footage_type=args.footage))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
