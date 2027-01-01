import tempfile
import unittest
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from zhs_reel_studio.library import initialize
from zhs_reel_studio.arena import inventory
from zhs_reel_studio.paths import rewrite_project_paths


class LibraryTests(unittest.TestCase):
    def test_nested_logo_and_aliases(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            project = initialize(home)
            icon = home/"Logos/Web Development/Frontend/Next.js.webp"
            Image.new("RGB",(128,128),"orange").save(icon)
            initialize(home)
            project["captions"] = [[0,2,"নেক্সট",.4,"জেএস"],[2,4,"নোড",2.5,"জেএস"],
                                   [4,6,"Git",4.4,"Hub"],[6,8,"রিঅ্যাক্ট"]]
            original = inventory(project,home)
            self.assertTrue(original["cues"][0]["available"])
            self.assertEqual([c["file"] for c in original["cues"]],[
                "Web Development/Frontend/Next.js.webp","Web Development/Backend/nodejs.png",
                "Web Development/Tools/github.png","Web Development/Frontend/react.png"])
            draft = rewrite_project_paths(project,home,home/"draft")
            self.assertEqual(original,inventory(draft,home/"draft"))

    def test_custom_and_flat_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            p = {"captions":[[0,2,"React"],[2,4,"Steam"]]}
            self.assertEqual(inventory(p,home)["missing"],["react.png","steam.png"])
            p.update(initialize(home))
            p["arena"]["brands"] = {"React":{"file":"custom.png"}}
            self.assertEqual(inventory(p,home)["missing"],["Gaming/steam.png","custom.png"])
