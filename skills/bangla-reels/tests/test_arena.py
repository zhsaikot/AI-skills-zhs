import sys
import tempfile
import unittest
from pathlib import Path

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
            (home/"assets"/"Jet-Drive.webp").touch()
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
