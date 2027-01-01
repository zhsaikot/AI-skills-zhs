"""Real dual-output smoke test plus deterministic director/layout tests."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from zhs_reel_studio.director import direct, add_titles
from zhs_reel_studio.env import run_ffmpeg, ffprobe_json
from zhs_reel_studio.graphics import build_ass_and_srt
from zhs_reel_studio.renderer import render_project
from zhs_reel_studio.schema import validate_project
from zhs_reel_studio.themes import list_themes, load_theme


def sample():
    return {
        "schemaVersion": 2, "source": "input.mp4", "theme": "mint", "look": "studio",
        "fps": 30, "clips": [{"in": 0, "out": .8}, {"in": .8, "out": 1.6, "pushIn": .05}],
        "captions": [[0, .8, "নতুন", .3, "ফোন"], [.8, 1.6, "Gaming", 1.2, "mode"]],
        "graphics": [{"type": "FeatureCard", "start": 0, "end": .78,
                      "tag": "REVIEW", "title": "নতুন ফোন", "wide": {"x": 1010}}],
        "motionBeats": [{"caption": 2, "word": 1, "duration": .6}],
    }


class DualTests(unittest.TestCase):
    def test_all_themes_and_aspects(self):
        for entry in list_themes():
            theme, _ = load_theme(entry["id"], ROOT)
            for ratio, width in (("9:16", 1080), ("16:9", 1920)):
                p = dict(sample(), aspectRatio=ratio)
                with self.subTest(theme=entry["id"], aspect=ratio):
                    ass, srt, _ = build_ass_and_srt(p, theme, 1.6)
                    self.assertIn(f"PlayResX: {width}", ass)
                    self.assertIn("নতুন ফোন", srt)
                    self.assertIn("REVIEW", ass)
                    self.assertIn("Gaming", ass)

    def test_sourced_titles(self):
        p = {"captions": [[0, 2, "GPU", .5, "নতুন"], [4, 6, "ফোন"]], "keywords": ["ফোন"]}
        self.assertEqual([g["title"] for g in add_titles(p, "review")], ["GPU", "ফোন"])
        self.assertEqual(add_titles(p, "review"), [])

    def test_validation(self):
        for change in ({"aspectRatio": "4:3"}, {"look": "missing"},
                       {"broll": [{"source": "file.mp4", "tags": "bad"}]},
                       {"wideLayout": {"captionX": 2000}}):
            self.assertTrue(validate_project(dict(sample(), **change)))
        p = sample()
        p["clips"][0]["brollIndex"] = 4
        self.assertTrue(validate_project(p))

    def test_reference_cutaway_dual_preview_and_render(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            run_ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=480x270:rate=30:duration=2",
                        "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
                        "-c:v", "libx264", "-c:a", "aac", root/"input.mp4"])
            run_ffmpeg(["-f", "lavfi", "-i", "color=c=cyan:s=270x480:r=30:d=1",
                        "-c:v", "libx264", root/"product.mp4"])
            transcript = root/"words.json"
            transcript.write_text(json.dumps({"segments": [{"words": [
                dict(word="GPU", start=0, end=.4), dict(word="নতুন", start=.42, end=.9)
            ]}]}), encoding="utf8")
            direct(root/"input.mp4", root/"raw", transcript=transcript, auto_titles=True)
            raw = json.loads((root/"raw"/"project.json").read_text(encoding="utf8"))
            self.assertEqual(raw["captions"], [[0, .9, "GPU", .42, "নতুন"]])
            self.assertEqual(raw["graphics"][0]["title"], "GPU")
            self.assertEqual(raw["clips"][-1]["out"], 2)
            p = sample()
            p["clips"][0]["framing"] = "contain_blur"
            p["broll"] = [{"source": "product.mp4", "tags": ["ফোন"]}]
            job = root/"job.json"
            job.write_text(json.dumps(p), encoding="utf8")
            report = direct(job, root/"draft", root/"product.mp4")
            self.assertEqual(report["cutaways"][0]["shot"], 1)
            self.assertEqual(report["reference"]["accent"], "#54FFFF")
            draft = root/"draft"/"project.json"
            self.assertNotIn("brollIndex", json.loads(job.read_text())["clips"][0])
            for ratio, dims in (("9:16", (1080, 1920)), ("16:9", (1920, 1080))):
                dest = root / ratio.replace(":", "x")
                proof = render_project(draft, dest/"preview", aspect=ratio, preview=True)
                self.assertEqual(proof["shots"], 2)
                self.assertTrue((dest/"preview"/"shot-002.jpg").exists())
                self.assertFalse((dest/"preview"/"reel.mp4").exists())
                result = render_project(draft, dest/"render", aspect=ratio, before_after=True)
                self.assertTrue(result["qc_ok"], result)
                stream = ffprobe_json(Path(result["output"]))["streams"][0]
                self.assertEqual((stream["width"], stream["height"]), dims)
                self.assertEqual(int(stream["nb_frames"]), 48)
                snapshot = json.loads((dest/"render"/"timeline.json").read_text(encoding="utf8"))
                self.assertEqual(snapshot["aspectRatio"], ratio)
                self.assertTrue((dest/"render"/snapshot["broll"][0]["source"]).is_file())
