"""Automated regression and real FFmpeg rendering tests for ZHS Reel Studio v2."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = SKILL_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from zhs_reel_studio.analysis import detect_fillers_and_repeats, generate_edl, score_hook_candidates
from zhs_reel_studio.env import doctor, find_binary, run_ffmpeg
from zhs_reel_studio.fonts import fit_caption_size, measure_text_width
from zhs_reel_studio.graphics import build_ass_and_srt, select_component_for_text
from zhs_reel_studio.memory import load_memory, save_memory
from zhs_reel_studio.paths import rewrite_project_paths
from zhs_reel_studio.renderer import render_project
from zhs_reel_studio.schema import VALID_GRAPHICS_TYPES, migrate_v1_to_v2, validate_project
from zhs_reel_studio.themes import list_themes, load_theme, validate_theme


class TestZhsReelStudio(unittest.TestCase):
    def test_ten_themes_all_valid(self) -> None:
        themes = list_themes()
        ids = {t["id"] for t in themes}
        self.assertGreaterEqual(len(themes), 10)
        for required in (
            "zhs-signature", "mint", "sunset", "midnight", "apple-minimal",
            "cyber-purple", "glass-pro", "editorial", "cinematic", "creator-pop",
        ):
            self.assertIn(required, ids)
            loaded, _ = load_theme(required, SKILL_ROOT)
            self.assertEqual(validate_theme(loaded, required), [])

    def test_v1_project_validation_and_migration(self) -> None:
        v1 = json.loads((SKILL_ROOT / "project.json").read_text(encoding="utf-8-sig"))
        self.assertEqual(validate_project(v1), [])
        v2 = migrate_v1_to_v2(v1)
        self.assertEqual(v2["schemaVersion"], 2)
        self.assertEqual(validate_project(v2), [])
        self.assertEqual(len(v2["graphics"]), len(v1["cards"]))

    def test_portable_path_rewriting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp) / "job"
            out = job / "export-v01"
            job.mkdir()
            out.mkdir()
            proj = {"source": "input.mp4", "music": "bed.wav", "theme": "custom.json", "clips": []}
            rewritten = rewrite_project_paths(proj, job, out)
            self.assertEqual(rewritten["source"], "../input.mp4")
            self.assertEqual(rewritten["music"], "../bed.wav")
            self.assertEqual(rewritten["theme"], "../custom.json")

    def test_bengali_font_measurement(self) -> None:
        w = measure_text_width("সম্পূর্ণ বাংলা টেক রিল", "Hind Siliguri", 88)
        self.assertGreater(w, 100.0)
        sz, panel_w = fit_caption_size("GPT-6.3 Astra দিয়ে আজকে একটি সম্পূর্ণ গেম বানালাম!", "Hind Siliguri", 89, max_width=800)
        self.assertLessEqual(sz, 89)
        self.assertGreaterEqual(sz, 44)
        self.assertLessEqual(panel_w, 900)

    def test_all_15_graphics_components_generate_ass(self) -> None:
        theme, _ = load_theme("mint", SKILL_ROOT)
        graphics = []
        for idx, gtype in enumerate(sorted(VALID_GRAPHICS_TYPES)):
            graphics.append({"type": gtype, "start": float(idx), "end": float(idx) + 0.8, "tag": "TEST", "title": "বাংলা কার্ড"})
        project = {
            "schemaVersion": 2,
            "source": "input.mp4",
            "theme": "mint",
            "fps": 30,
            "safeZone": "reels",
            "keywords": ["বাংলা"],
            "vocabulary": {"ai": "AI"},
            "clips": [{"in": 0, "out": 15}],
            "captions": [[0.0, 2.0, "বাংলা", 0.7, "ai", 1.3, "রিল"]],
            "cards": [],
            "graphics": graphics,
        }
        ass, srt, meta = build_ass_and_srt(project, theme, 15.0)
        self.assertIn("Dialogue:", ass)
        self.assertIn("বাংলা AI রিল", srt)
        self.assertEqual(meta["graphicsCount"], len(VALID_GRAPHICS_TYPES))

    def test_analysis_helpers(self) -> None:
        segs = [
            {"start": 0.0, "end": 2.5, "text": "আজকে AI দিয়ে একটা নতুন গেম বানাইলাম!", "words": [{"word": "উম", "start": 0.1, "end": 0.3}]},
            {"start": 3.0, "end": 5.0, "text": "আজকে AI দিয়ে একটা নতুন গেম বানাইলাম!", "words": []},
        ]
        issues = detect_fillers_and_repeats(segs)
        self.assertEqual(len(issues["fillers"]), 1)
        self.assertEqual(len(issues["possible_bad_takes"]), 1)
        hooks = score_hook_candidates(segs, top_k=1)
        self.assertGreater(hooks[0]["score"], 0)
        self.assertEqual(select_component_for_text("এটার দাম মাত্র ৫০০ টাকা"), "PriceTag")
        self.assertEqual(select_component_for_text("সাবধান এই ভুল করবেন না"), "WarningCard")

    def test_distinct_theme_layouts_and_placement(self) -> None:
        from zhs_reel_studio.layout import suggest_optimal_placement

        styles_seen = set()
        for tid in ("mint", "zhs-signature", "apple-minimal", "cyber-purple", "glass-pro", "editorial", "cinematic", "creator-pop"):
            t, _ = load_theme(tid, SKILL_ROOT)
            styles_seen.add((t["captionStyle"], t["cardStyle"]))
        self.assertGreaterEqual(len(styles_seen), 8)

        pos = suggest_optimal_placement(None, safe_zone_name="reels", subject_zone="screen_top")
        self.assertGreater(pos["captionY"], pos["cardY"] + 400)

    def test_v3_modular_engines_30_themes_15_captions_28_infographics(self) -> None:
        from zhs_reel_studio.auto_design import recommend_designs
        from zhs_reel_studio.caption_engine import CAPTION_STYLES
        from zhs_reel_studio.infographic_engine import INFOGRAPHIC_TYPES

        # All 30 themes (10 existing + 20 new) valid and loadable
        all_themes = list_themes()
        self.assertGreaterEqual(len(all_themes), 30)
        for item in all_themes:
            loaded, _ = load_theme(item["id"], SKILL_ROOT)
            self.assertEqual(validate_theme(loaded, item["id"]), [])

        # All 15 independent caption styles render valid ASS
        self.assertEqual(len(CAPTION_STYLES), 15)
        theme, _ = load_theme("zhs-elite", SKILL_ROOT)
        for style in CAPTION_STYLES:
            p = {
                "schemaVersion": 2, "source": "x.mp4", "theme": "zhs-elite",
                "captionStyle": style, "fps": 30, "clips": [{"in": 0, "out": 2}],
                "captions": [[0.0, 2.0, "বাংলা", 0.6, "টেক", 1.2, "রিল"]], "cards": [], "graphics": [],
            }
            ass, _, _ = build_ass_and_srt(p, theme, 2.0)
            self.assertIn("Dialogue:", ass, f"Caption style failed: {style}")

        # All 28 tech & gaming infographics render cleanly
        self.assertEqual(len(INFOGRAPHIC_TYPES), 28)
        g_list = [{"type": gt, "start": float(i), "end": float(i) + 0.8, "tag": "TEST", "title": "বাংলা"} for i, gt in enumerate(INFOGRAPHIC_TYPES)]
        p_info = {
            "schemaVersion": 2, "source": "x.mp4", "theme": "zhs-elite", "fps": 30,
            "clips": [{"in": 0, "out": 30}], "captions": [], "cards": [], "graphics": g_list,
        }
        ass_i, _, meta_i = build_ass_and_srt(p_info, theme, 30.0)
        self.assertEqual(meta_i["graphicsCount"], 28)
        self.assertIn("Dialogue:", ass_i)

        # Auto Design Mode returns 3 tailored recommendations
        rec = recommend_designs("আজকে নতুন RTX GPU গেমিং FPS বেঞ্চমার্ক দেখব", footage_type="facecam_gameplay")
        self.assertEqual(len(rec["recommendations"]), 3)

    def test_motion_beats(self) -> None:
        from zhs_reel_studio.motion import push_filter, resolve_beats
        project = {
            "source": "in.mp4", "theme": "mint", "fps": 60,
            "clips": [{"in": 0, "out": 3}],
            "captions": [[0, 2, "এবার", 0.6, "খেলি"]],
            "motionBeats": [{"caption": 1, "word": 2}],
        }
        self.assertEqual(validate_project(project), [])
        self.assertEqual(resolve_beats(project, 3)[0]["start"], 0.6)
        project["captions"][0][3] = 0.9
        self.assertEqual(resolve_beats(project, 3)[0]["start"], 0.9)
        self.assertEqual(push_filter({}, 180, 60), "")
        self.assertIn("fps=60", push_filter({"pushIn": 0.05}, 180, 60))
        for bad in (0, 3, -1, 1.5, True):
            project["motionBeats"][0]["word"] = bad
            self.assertTrue(validate_project(project))
        project["motionBeats"] = [{"caption": 1, "word": 1, "duration": 1}, {"caption": 1, "word": 2}]
        self.assertTrue(validate_project(project))
        project["motionBeats"] = []
        project["clips"][0]["pushIn"] = 0.9
        self.assertTrue(validate_project(project))

    def test_motion_title_uses_caption_vocabulary(self) -> None:
        theme, _ = load_theme("mint", SKILL_ROOT)
        project = {
            "schemaVersion": 2, "source": "in.mp4", "theme": "mint", "fps": 30,
            "clips": [{"in": 0, "out": 3}],
            "captions": [[0, 2, "ANTIGRAVTY", 0.7, "ডেমো"]],
            "vocabulary": {"antigravty": "Antigravity", "ডেমো": "বাংলা ডেমো"},
            "motionBeats": [{"caption": 1, "word": 1, "duration": 0.5},
                            {"caption": 1, "word": 2, "title": "Custom label"}],
        }
        self.assertEqual(validate_project(project), [])
        ass, srt, meta = build_ass_and_srt(project, theme, 3)
        self.assertIn("Antigravity বাংলা ডেমো", srt)
        beats = meta["motionBeats"]
        self.assertEqual((beats[0]["spoken"], beats[0]["title"], beats[0]["start"]),
                         ("Antigravity", "Antigravity", 0.0))
        self.assertEqual((beats[1]["spoken"], beats[1]["title"], beats[1]["start"]),
                         ("বাংলা ডেমো", "Custom label", 0.7))
        titles = [line for line in ass.splitlines() if line.startswith("Dialogue: 7,")]
        self.assertTrue(titles[0].endswith("Antigravity"))
        self.assertTrue(titles[1].endswith("Custom label"))
        self.assertNotIn("ANTIGRAVTY", ass)

    def test_motion_width_preflight_cli_and_renderer(self) -> None:
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp)
            path = job / "project.json"
            (job / "custom.json").write_text(json.dumps({"font": "Hind Siliguri", "safeZone": "tiktok"}))
            project = {
                "schemaVersion": 2, "source": "not-created.mp4", "theme": "custom.json",
                "fps": 30, "clips": [{"in": 0, "out": 3}],
                "captions": [[0, 2, "নতুন"]],
                "motionBeats": [{"caption": 1, "word": 1, "title": "A" * 300}],
            }
            for style in ("impact", "rail"):
                project["motionBeats"][0]["style"] = style
                errors = validate_project(project, project_dir=job)
                self.assertEqual(len(errors), 1)
                self.assertIn("Shorten motion title", errors[0])
                path.write_text(json.dumps(project, ensure_ascii=False), encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, str(SKILL_ROOT / "scripts/zhs_reel.py"), "validate", str(path)],
                    cwd=SKILL_ROOT, capture_output=True, text=True, encoding="utf-8",
                    env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"},
                )
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("Shorten motion title", json.loads(result.stdout)["errors"][0])
                with self.assertRaisesRegex(ValueError, "Shorten motion title"):
                    render_project(path, job / "out")
                self.assertFalse((job / "out").exists())
            project["motionBeats"][0]["title"] = "নতুন ফিচার"
            self.assertEqual(validate_project(project, project_dir=job), [])

    def test_creator_memory_isolated_path(self) -> None:
        import os

        with tempfile.TemporaryDirectory() as tmp:
            mem_file = Path(tmp) / "memory.json"
            old = os.environ.get("ZHS_REEL_MEMORY_PATH")
            os.environ["ZHS_REEL_MEMORY_PATH"] = str(mem_file)
            try:
                save_memory({"default_theme": "zhs-signature", "branding": {"handle": "@zhs"}})
                loaded = load_memory()
                self.assertEqual(loaded["default_theme"], "zhs-signature")
                self.assertEqual(loaded["branding"]["handle"], "@zhs")
            finally:
                if old is None:
                    os.environ.pop("ZHS_REEL_MEMORY_PATH", None)
                else:
                    os.environ["ZHS_REEL_MEMORY_PATH"] = old

    @unittest.skipUnless(find_binary("ffmpeg") and find_binary("ffprobe"), "FFmpeg required for real render test")
    def test_doctor_and_real_ffmpeg_render_with_resume_and_qc(self) -> None:
        report = doctor()
        self.assertTrue(report["ok"], f"Doctor failed: {report}")

        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp) / "job"
            out = job / "export-v01"
            job.mkdir()
            src = job / "input.mp4"
            music = job / "music.wav"
            pop = job / "pop.wav"

            # Synthetic 4s portrait video + music + SFX
            run_ffmpeg([
                "-f", "lavfi", "-i", "color=c=#132238:s=1080x1920:d=4:r=30",
                "-f", "lavfi", "-i", "sine=frequency=440:duration=4",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", src,
            ])
            run_ffmpeg(["-f", "lavfi", "-i", "sine=frequency=220:duration=2", music])
            run_ffmpeg(["-f", "lavfi", "-i", "sine=frequency=880:duration=0.25", pop])

            project = {
                "schemaVersion": 2,
                "source": "input.mp4",
                "theme": "mint",
                "fps": 30,
                "hdr": "auto",
                "safeZone": "reels",
                "music": "music.wav",
                "pop": "pop.wav",
                "whoosh": None,
                "keywords": ["ZHS"],
                "clips": [
                    {"in": 0.0, "out": 1.5, "zoom": 1.06},
                    {"in": 1.8, "out": 3.3, "zoom": 1.09, "pushIn": 0.04},
                ],
                "captions": [
                    [0.0, 1.5, "ZHS", 0.5, "বাংলা", 1.0, "রিল"],
                    [1.5, 3.0, "রেন্ডার", 2.0, "সম্পূর্ণ", 2.5, "হয়েছে!"],
                ],
                "cards": [[0.1, 0.49, "STUDIO V2", "Mint Theme"]],
                "graphics": [
                    {"type": "StatCounter", "start": 1.5, "end": 2.8, "value": "1080p", "label": "Vertical Ready"}
                ],
            }
            proj_path = job / "project.json"
            project["motionBeats"] = [{"caption": 1, "word": 2, "style": "rail"}]
            proj_path.write_text(json.dumps(project, ensure_ascii=False), encoding="utf-8")

            # EDL generation test
            edl = generate_edl(src, job / "edl.json")
            self.assertIn("silences", edl)

            # Full render with before/after
            res = render_project(proj_path, out, before_after=True)
            self.assertTrue(res["qc_ok"], res)
            for name in ("reel.mp4", "captions.srt", "captions.json", "titles.ass", "theme.json", "timeline.json", "review.jpg", "before_after.jpg", "qc_report.json"):
                self.assertTrue((out / name).is_file(), f"Missing artifact: {name}")

            board = json.loads((out / "storyboard.json").read_text(encoding="utf-8"))
            self.assertEqual(board[0]["start"], 0.5)
            self.assertEqual(board[0]["spoken"], "বাংলা")

            # Verify timeline.json paths are rewritten relative to out/
            tl = json.loads((out / "timeline.json").read_text(encoding="utf-8"))
            self.assertEqual(tl["source"], "../input.mp4")

            # Verify resume mode reuses cache cleanly
            res2 = render_project(proj_path, out, resume=True)
            self.assertTrue(res2["qc_ok"])

    def test_v4_longform_chapters_and_html_templates(self) -> None:
        from zhs_reel_studio.html_templates import HTML_INFOGRAPHIC_TYPES, build_graphic_html
        from zhs_reel_studio.longform import export_chapters_txt, resolve_resolution, validate_chapters

        theme, _ = load_theme("mint", SKILL_ROOT)
        self.assertGreaterEqual(len(HTML_INFOGRAPHIC_TYPES), 40)
        self.assertEqual(resolve_resolution({"format": "landscape"}), (1920, 1080))
        self.assertEqual(resolve_resolution({"format": "landscape"}, draft=True), (1280, 720))
        self.assertEqual(resolve_resolution({"format": "landscape", "resolution": [3840, 2160]}), (3840, 2160))

        ch = [{"time": 0.0, "title": "ইন্ট্রো"}, {"time": 35.0, "title": "বেঞ্চমার্ক"}, {"time": 95.0, "title": "সিদ্ধান্ত"}]
        errs, warns = validate_chapters(ch, total_duration=120.0)
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])
        txt = export_chapters_txt(ch, total_duration=120.0)
        self.assertIn("00:00 ইন্ট্রো", txt)
        self.assertIn("01:35 সিদ্ধান্ত", txt)

        doc = build_graphic_html(
            {"type": "BenchmarkChart", "tag": "TEST", "title": "বাংলা <script>x</script>", "bars": [{"label": "A", "value": 90}, {"label": "B", "value": 60}]},
            theme, width=1920, height=1080,
        )
        self.assertIn("বাংলা", doc)
        self.assertNotIn("<script>x</script>", doc)
        self.assertIn("&lt;script&gt;", doc)

        proj_lf = {
            "schemaVersion": 4,
            "format": "landscape",
            "fps": 24,
            "theme": "mint",
            "safeZone": "youtube_long",
            "clips": [
                {"source": "a.mp4", "in": 0, "out": 2},
                {"source": "b.mp4", "in": 0, "out": 2},
            ],
            "chapters": [{"time": 0, "title": "Start"}, {"time": 2, "title": "Part 2"}],
            "graphics": [{"type": "LineChart", "start": 0.5, "end": 3.5, "labels": ["1", "2"], "series": [{"name": "S", "values": [10, 20]}]}],
        }
        self.assertEqual(validate_project(proj_lf), [])

    @unittest.skipUnless(find_binary("ffmpeg") and find_binary("ffprobe"), "FFmpeg required for long-form render test")
    def test_v4_longform_multisource_render_with_outro_and_strict_sync(self) -> None:
        from zhs_reel_studio.motion_renderer import html_engine_available

        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp) / "lf"
            out = job / "export-v01"
            job.mkdir()
            c1 = job / "c1.mp4"
            c2 = job / "c2.mp4"
            run_ffmpeg(["-f", "lavfi", "-i", "color=c=#0B1624:s=1280x720:d=3:r=30", "-f", "lavfi", "-i", "sine=frequency=330:duration=3", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", c1])
            run_ffmpeg(["-f", "lavfi", "-i", "color=c=#12263A:s=1280x720:d=3:r=30", "-f", "lavfi", "-i", "sine=frequency=440:duration=3", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", c2])

            proj = {
                "schemaVersion": 4,
                "format": "landscape",
                "resolution": [1280, 720],
                "theme": "mint",
                "fps": 30,
                "overlayEngine": "html" if html_engine_available() else "ass",
                "safeZone": "youtube_long",
                "clips": [
                    {"source": "c1.mp4", "in": 0.0, "out": 2.0},
                    {"source": "c2.mp4", "in": 0.0, "out": 2.0},
                ],
                "chapters": [{"time": 0.0, "title": "শুরু"}, {"time": 2.0, "title": "চার্ট"}],
                "captions": [[0.2, 1.8, "বাংলা", 0.9, "টেস্ট"]],
                "graphics": [
                    {"type": "BenchmarkChart", "start": 0.3, "end": 1.8, "title": "Sample", "bars": [{"label": "A", "value": 80}, {"label": "B", "value": 50}]}
                ],
                "outro": {"enabled": True, "duration": 5.0, "channelName": "ZHS Tech"},
            }
            pfile = job / "project.json"
            pfile.write_text(json.dumps(proj, ensure_ascii=False, indent=2), encoding="utf-8")
            res = render_project(pfile, out)
            self.assertTrue(res["qc_ok"], res)
            qc = json.loads((out / "qc_report.json").read_text(encoding="utf-8"))
            self.assertEqual((qc["video"]["width"], qc["video"]["height"]), (1280, 720))
            self.assertLessEqual(qc["audio"]["av_drift_sec"], 0.05)
            self.assertTrue((out / "reel.mp4").is_file())
            self.assertTrue((out / "chapters.txt").is_file())


if __name__ == "__main__":
    unittest.main()
