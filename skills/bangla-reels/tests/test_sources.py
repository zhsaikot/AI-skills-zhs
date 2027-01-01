import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from zhs_reel_studio.arena import inventory
from zhs_reel_studio.director import plan
from zhs_reel_studio.paths import rewrite_project_paths


class Sources(unittest.TestCase):
    def test_logo_cache_and_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            p = dict(captions=[[0,2,"Antigravity"],[3,5,"Example"]],arena={"brands":{"Example":{}}})
            pic = Image.new("RGBA",(128,128),"red")
            pic.putpixel((1,1),(0,0,0,0))
            buf = io.BytesIO()
            pic.save(buf,format="PNG")
            with patch("zhs_reel_studio.logos.download",return_value=buf.getvalue()) as req:
                first = inventory(p,folder,fetch=True)
                again = inventory(p,folder,fetch=True)
                self.assertEqual(req.call_count,1)
                self.assertEqual(first,again)
                self.assertEqual(first["missing"],["example.png"])
                self.assertIn("antigravity.google/", first["cues"][0]["sourceUrl"])

    def test_offline_and_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            p = dict(captions=[[0,2,"Steam"]],arena=dict(autoLogos=False))
            with patch("zhs_reel_studio.logos.download",return_value=b"<html>") as req:
                self.assertEqual(inventory(p,folder,fetch=True)["missing"],["steam.png"])
                req.assert_not_called()
                p["arena"]["autoLogos"] = True
                self.assertEqual(inventory(p,folder,fetch=True)["missing"],["steam.png"])
                req.assert_called_once()
                self.assertFalse((folder/"assets"/"steam.png").exists())

    def test_recording_priority_and_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ["own","synced"]:
                (folder/name).mkdir()
                (folder/name/"clip.mp4").touch()
            p = dict(fps=30, source="main.mp4", clips=[{"in":i,"out":i+1} for i in range(3)],
                     gameFootage=[dict(game="Game XYZ", aliases=["খেলা"], folders=["own","synced","absent"])],
                     captions=[[0,1,"খেলা"],[1,2,"খেলা"],[2,3,"খেলা"]])
            with patch("zhs_reel_studio.director.ffprobe_json",
                       return_value={"streams":[{"codec_type":"video","duration":"2"}]}):
                r = plan(p,folder,category="pc-gaming")
            self.assertEqual([a["source"] for a in p["broll"]],["own/clip.mp4","synced/clip.mp4"])
            self.assertEqual([c.get("brollIndex") for c in p["clips"]],[0,1,None])
            self.assertEqual(r["gameFootage"][0]["unmatched"][0]["start"],2)
            new = rewrite_project_paths(p,folder,folder/"draft")
            self.assertEqual(new["gameFootage"][0]["folders"][1],"../synced")
