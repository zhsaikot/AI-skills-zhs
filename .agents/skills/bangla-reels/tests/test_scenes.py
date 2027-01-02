"""Exercise context choices and metadata without relying on an external network."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from zhs_reel_studio.html_templates import build_graphic_html
from zhs_reel_studio.motion_renderer import filter_html_graphics
from zhs_reel_studio.scenes import TYPES, route, required


class SceneTests(unittest.TestCase):
    def test_twelve(self):
        texts = ["ওয়েবসাইট", "কোড", "CSS Grid", "এপিআই", "React", "প্রসেসর", "দেখুন",
                 "client server", "growth", "আগে ৮০০ ms এখন ৪০০ ms", "bundle", "DNS"]
        project = dict(captions=[[3*i,3*i+2.5,s] for i,s in enumerate(texts)],
                       sceneInputs={"2":{"code":"return value"},
                                    "9":{"values":[9,5,7]},
                                    "11":{"values":[20,80],"labels":["CSS","JS"]},
                                    "12":{"values":[20,50],"labels":["DNS","TLS"],"starts":[0,20]}})
        media = dict(folder=".", cues=[dict(title="React",kind="logo",available=True,start=12,file="react.png")])
        result = route(project,Path.cwd(),media,36)
        self.assertEqual([s["type"] for s in result["selected"]],list(TYPES))
        self.assertEqual(project["graphics"][9]["values"],[800,400])
        self.assertEqual(filter_html_graphics(project["graphics"])[1],[])
        for g in project["graphics"]:
            for w,h in ((1080,1920),(1920,1080)):
                doc = build_graphic_html(g,{},w,h)
                self.assertIn(f'width="{w}" height="{h}"',doc)
                self.assertIn("window.__setTime",doc)
        self.assertEqual(route(project,Path.cwd(),media,36)["selected"],[])

    def test_no_invented_measurement(self):
        p = dict(captions=[[0,2,"benchmark"],[3,5,"CSS Grid"],[6,8,"API"]],sceneInputs={"3":False},
                 graphics=[dict(type="FeatureCard",start=2,end=5)])
        result = route(p,Path.cwd(),{},8)
        self.assertEqual(result["selected"],[])
        self.assertEqual(result["needs"][0]["type"],"GlassCompare")
        self.assertTrue(required(dict(type="NetworkTrace",values=[1,2],starts=[0],labels=["A","B"])))
        self.assertTrue(required(dict(type="BundleRing",values=[-1,5],labels=["A","B"])))

    def test_escape(self):
        doc=build_graphic_html(dict(type="CinematicCode",code="</script><script>bad()"),{})
        self.assertNotIn("</script><script>bad()",doc)

    def test_bangla_intervening_word_compare(self):
        p = dict(captions=[[0, 2.8, "আগে 800 ms লাগতো, এখন 400 ms লাগছে।"]])
        result = route(p, Path.cwd(), {}, 5)
        self.assertEqual(len(result["selected"]), 1)
        self.assertEqual(result["selected"][0]["type"], "GlassCompare")
        self.assertEqual(p["graphics"][0]["values"], [800.0, 400.0])
        self.assertEqual(p["graphics"][0]["unit"], " ms")

