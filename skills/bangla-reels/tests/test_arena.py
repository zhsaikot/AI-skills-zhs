import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from zhs_reel_studio.arena import cues, inventory, prepare, overlay
from zhs_reel_studio.paths import rewrite_project_paths


class ArenaTests(unittest.TestCase):
    def test_spoken_time(self):
        project = {"captions": [[0,1,"আজ",.42,"Anti"],[1,2,"Gravity"],[2,4,"১২০",2.5,"FPS"]]}
        a,b = cues(project)
        self.assertEqual((a["file"],a["start"],a["end"]), ("antigravity.png",.42,2))
        self.assertEqual((b["title"],b["label"]), ("১২০","FPS"))
        self.assertEqual(cues(dict(project,graphics=[dict(start=0,end=2)])), [b])
        self.assertEqual(cues({"captions":[[0,1,"এন্টিক্যাপ্টি"] ]})[0]["title"],"Antigravity")

    def test_missing_and_custom(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            p = {"arena": {"autoLogos":False}, "captions":[[0,2,"Steam"], [2,4,"Jet",2.4,"Drive"]]}
            with self.assertRaisesRegex(ValueError,"steam.png"):
                prepare(p,home,home,home,False)
            self.assertIn("steam.png",(home/"assets.md").read_text(encoding="utf8"))
            (home/"assets").mkdir()
            Image.new("RGBA", (128,128), "navy").save(home/"assets"/"Jet-Drive.webp")
            draft = rewrite_project_paths(p,home,home/"draft")
            result = inventory(draft,home/"draft")
            self.assertEqual(result["missing"], ["steam.png"])
            self.assertTrue(result["cues"][1]["available"])

    def test_multicue_filter(self):
        events = [dict(kind="pad",sprite="demo.png",start=t,end=t+1) for t in [0,1]]
        vf = overlay(events, .5,2,True,{})
        self.assertEqual(vf.count("overlay="),2)
        self.assertNotIn(",[v", vf)
        self.assertIn("gte(t,-0.5)",vf)

    def test_real_arena_multicue_dual_export(self):
        import json
        from zhs_reel_studio.env import run_ffmpeg, ffprobe_json
        from zhs_reel_studio.renderer import render_project
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"assets").mkdir()
            Image.new("RGBA",(128,128),"navy").save(root/"assets"/"steam.png")
            run_ffmpeg(["-f","lavfi","-i","color=c=gray:s=480x270:r=30:d=3",
                        "-f","lavfi","-i","anullsrc=channel_layout=stereo:sample_rate=48000",
                        "-t","3","-c:v","libx264","-c:a","aac",root/"input.mp4"])
            project = {"schemaVersion":2,"source":"input.mp4","theme":"mint","fps":30,
                       "clips":[{"in":0,"out":1.5},{"in":1.5,"out":3}],
                       "captions":[[0,1,"Steam"],[1,2,"gaming"],[2,3,"120",2.2,"FPS"]],
                       "arena":{"autoLogos":False}}
            job = root/"job.json"
            job.write_text(json.dumps(project), encoding="utf8")
            for ratio, dims in (("9:16",(1080,1920)),("16:9",(1920,1080))):
                out = root/ratio.replace(":","x")
                proof = render_project(job,out/"proof",aspect=ratio,preview=True)
                self.assertEqual(proof["shots"],2)
                result = render_project(job,out/"final",aspect=ratio)
                self.assertTrue(result["qc_ok"], result)
                stream = ffprobe_json(Path(result["output"]))["streams"][0]
                self.assertEqual((stream["width"],stream["height"]),dims)
                self.assertEqual(int(stream["nb_frames"]),90)
                report = json.loads((out/"final"/"assets.json").read_text(encoding="utf8"))
                self.assertEqual([c["kind"] for c in report["cues"]],["logo","pad","stat"])
                self.assertEqual(report["missing"],[])
