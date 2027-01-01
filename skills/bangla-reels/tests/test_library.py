import tempfile
import io
from unittest.mock import patch
from types import SimpleNamespace
import unittest
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from zhs_reel_studio.library import initialize
from zhs_reel_studio.arena import inventory
from zhs_reel_studio.paths import rewrite_project_paths
from zhs_reel_studio.logos import acquire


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

    def test_optional_svg_converter_falls_back_to_raster(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            img = Image.new("RGBA",(128,128),"navy")
            img.putpixel((1,1),(0,0,0,0))
            buf = io.BytesIO()
            img.save(buf,format="PNG")
            png = buf.getvalue()
            # Failed native import should still try the mapped raster catalog.
            with patch.dict(sys.modules, {"resvg_py":None}), patch(
                "zhs_reel_studio.logos.download", return_value=png
            ) as download:
                result = acquire("React",root/"react.png",{})
                self.assertIn("dashboard-icons",result["sourceUrl"])
                download.assert_called_once()
            # A converter with an incompatible API should also fall back.
            def invalid(**kwargs):
                raise TypeError("incompatible converter")
            with patch.dict(sys.modules,{"resvg_py":SimpleNamespace(svg_to_bytes=invalid)}), patch(
                "zhs_reel_studio.logos.download",
                side_effect=[b'<svg xmlns="http://www.w3.org/2000/svg"></svg>',png]
            ) as download:
                result = acquire("React",root/"react2.png",{})
                self.assertIn("dashboard-icons",result["sourceUrl"])
                self.assertEqual(download.call_count,2)
            # Unsafe SVG must never reach the converter.
            with patch.dict(sys.modules,{"resvg_py":SimpleNamespace(svg_to_bytes=invalid)}), patch(
                "zhs_reel_studio.logos.download",
                side_effect=[b'<svg><image href="https://invalid.example/image.png"/></svg>',png]
            ) as download:
                result = acquire("React",root/"react3.png",{})
                self.assertIn("dashboard-icons",result["sourceUrl"])
                self.assertEqual(download.call_count,2)

    def test_real_svg_conversion_when_available(self):
        try:
            from resvg_py import svg_to_bytes
        except (ImportError,OSError):
            self.skipTest("optional resvg-py is not installed")
        from PIL import Image
        import json, hashlib
        with tempfile.TemporaryDirectory() as tmp:
            icon = Path(tmp)/"react.png"
            svg = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="35" fill="#222222"/><path d="M25 50 L50 25 L75 50" fill="none" stroke="#33cccc" stroke-width="5"/></svg>'
            with patch("zhs_reel_studio.logos.download",return_value=svg) as download:
                result = acquire("React",icon,{})
            self.assertIn("/devicons/devicon/",result["sourceUrl"])
            download.assert_called_once()
            with Image.open(icon) as im:
                self.assertEqual(im.size,(512,512))
            source = json.loads(icon.with_name(icon.name+".source.json").read_text(encoding="utf8"))
            self.assertEqual(source["sha256"],hashlib.sha256(icon.read_bytes()).hexdigest())
