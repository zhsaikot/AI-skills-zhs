"""Context routing for the twelve v4.1 editorial motion scenes."""
import base64
import json
import math
import re
from pathlib import Path

from .motion import resolve_beats
from .paths import portable_relative
from .text import normalize_caption_word

TYPES = ("FloatingBrowser","CinematicCode","SwissGrid","ClayAPI","HoloLogo","ExplodedCPU",
         "LayeredType","InkFlow","EditorialTrend","GlassCompare","BundleRing","NetworkTrace")
RULES = (
    (12, r"waterfall|network timing|dns|tls|লোড টাইম|load time|network request"),
    (11, r"bundle|বান্ডেল|breakdown|বণ্টন|distribution"),
    (10, r"before|আগে|versus|\bvs\b|তুলনা|compare|benchmark|বেঞ্চমার্ক"),
    (9, r"trend|growth|বৃদ্ধি|build time|গ্রোথ|প্রবণতা"),
    (3, r"css grid|grid-template|সিএসএস গ্রিড|গ্রিড লেআউট"),
    (6, r"\bcpu\b|processor|সিপিইউ|প্রসেসর"),
    (8, r"client.*server|ক্লায়েন্ট.*সার্ভার|ক্লায়েন্ট.*সার্ভার|architecture|আর্কিটেকচার"),
    (4, r"\bapi\b|endpoint|এপিআই|এ পি আই"),
    (2, r"function|ফাংশন|কোড|code|console\.log|=>|const |return "),
    (1, r"website|responsive|ওয়েবসাইট|ওয়েবসাইট|ওয়েব সাইট|রেসপনসিভ|landing page|portfolio"),
    (7, r"মনে রাখ|খেয়াল|খেয়াল|জানেন|secret|watch this|ভুল|দেখুন|দেখো"),
)


def required(g):
    n = TYPES.index(g["type"])+1
    vals = g.get("values")
    labels = g.get("labels")
    if n == 2 and (not isinstance(g.get("code"),str) or not g["code"].strip()):
        return "exact code snippet"
    if n == 5 and not g.get("image"):
        return "verified logo"
    if n == 7 and not g.get("title"):
        return "headline"
    if n in (6,8) and labels is not None and (not isinstance(labels,list) or len(labels)!=3):
        return "three flow labels"
    if n < 9:
        return ""
    if not isinstance(vals,list) or not 2 <= len(vals) <= (100 if n==9 else 5) or not all(
            type(v) in (int,float) and math.isfinite(v) for v in vals):
        return "numeric values"
    if n == 9:
        return ""
    if not isinstance(labels,list) or len(labels)!=len(vals) or not all(isinstance(s,str) and s.strip() for s in labels):
        return "one label per value"
    if min(vals)<0 or max(vals)<=0 or (n==10 and len(vals)!=2):
        return "two non-negative comparison values" if n==10 else "non-negative data with positive total"
    starts = g.get("starts")
    if n==12 and (not isinstance(starts,list) or len(starts)!=len(vals) or not all(
            type(v) in (int,float) and math.isfinite(v) and v>=0 for v in starts)):
        return "one start offset per network duration"
    return ""


def route(project, folder, inventory, duration):
    """Use the edited dialogue and optional caption-indexed evidence, never sample data."""
    graphics = project.setdefault("graphics", [])
    occupied = [(g["start"],g["end"]) for g in graphics + resolve_beats(project,duration)]
    occupied += [row[:2] for row in project.get("cards",[])]
    logos = [c for c in inventory.get("cues",[]) if c["kind"]=="logo" and c.get("available")]
    report = {"selected":[], "needs":[]}
    last = {}
    for i,row in enumerate(project.get("captions",[]),1):
        extra = project.get("sceneInputs",{}).get(str(i),{})
        if extra is False:
            continue
        a,b = row[:2]
        words = [normalize_caption_word(w,project.get("vocabulary",{})) for w in row[2::2]]
        text = " ".join(words)
        name = extra.get("type")
        # A short caption break often splits a phrase such as "CSS / Grid".
        next_row = project["captions"][i] if i<len(project["captions"]) else None
        phrase = text
        if next_row and next_row[0]-b <= .35 and re.search(r"(?:css|সিএসএস|client|আগে|before)\b",text,re.I):
            phrase += " "+" ".join(next_row[2::2])
        logo = next((c for c in logos if a <= c["start"] < b),None)
        n = next((k for k,p in RULES if re.search(p,phrase,re.I)),0)
        if name:
            n = TYPES.index(name)+1
        elif "starts" in extra:
            n = 12
        elif "values" in extra and n not in (9,10,11,12):
            n = 10 if len(extra["values"])==2 and extra.get("labels") else 9
        elif extra.get("code"):
            n = 2
        elif extra.get("image") and not n:
            n = 1
        elif logo and (not n or (n==2 and not extra.get("code"))):
            n = 5
        if not n:
            continue
        if n==5 and logo:
            a = logo["start"]
            extra = dict({"image":portable_relative(Path(inventory["folder"])/logo["file"],folder),
                          "title":logo["title"]},**extra)
        if not name and a-last.get(n,-10)<6:
            continue
        end = min(duration,a+float(extra.get("duration",2.35 if n!=7 else 1.45)))
        end = min([end]+[x for x,y in occupied if x>a])
        if end-a<.65 or any(x<=a<y for x,y in occupied):
            continue
        g = dict(extra,type=TYPES[n-1],start=a,end=round(end,4))
        if n==7:
            g.setdefault("title"," ".join(words[:5]))
        if n==2 and re.search(r"=>|console\.log|const |return ",text):
            g.setdefault("code",text)
        if n==10 and "values" not in g:
            pair = re.search(
                r"(?:আগে|before)\s*(\d+(?:\.\d+)?)\s*(ms|s|fps|gb|%)"
                r"(?:\s+(?:লাগতো|লাগত|লাগছে|ছিল|হতো|হত|নেয়|নেয়|was|took|takes))?\s*[,।;–—-]?\s*"
                r"(?:এখন|পরে|after|now)\s*(\d+(?:\.\d+)?)\s*\2(?!\w)",
                phrase,
                re.I,
            )
            if pair:
                g.update(values=[float(pair[1]),float(pair[3])],labels=["Before","After"],unit=" "+pair[2])
        reason = required(g)
        if reason:
            report["needs"].append(dict(caption=i,type=g["type"],missing=reason))
            continue
        graphics.append(g)
        occupied.append((a,end))
        last[n]=a
        report["selected"].append(dict(caption=i,type=g["type"],start=a,end=g["end"]))
    return report


def bind(g,folder):
    """Embed only validated local raster media into the private HTML cache."""
    g = dict(g)
    for key in ("image","mobile","cutout"):
        if g.get(key):
            path = (folder/g[key]).resolve()
            ext = path.suffix.lower()
            if ext not in (".png",".webp",".jpg",".jpeg") or path.stat().st_size > 16000000:
                raise ValueError(f"Use local PNG, JPEG or WebP under 16 MB for {key}")
            g[key] = "data:image/"+ext[1:].replace("jpg","jpeg")+";base64,"+base64.b64encode(path.read_bytes()).decode()
    return g


def document(item,width,height,fonts):
    error = required(item)
    if error:
        raise ValueError(item["type"]+" needs "+error)
    data = json.dumps(item,ensure_ascii=False,allow_nan=False).replace("<","\\u003c")
    js = Path(__file__).with_name("scenes.js").read_text(encoding="utf8")
    return (f'<!doctype html><meta charset="utf-8"><style>{fonts}body{{margin:0;overflow:hidden}}</style>'
            f'<canvas width="{width}" height="{height}"></canvas><script>const spec={data},'
            f'scene={TYPES.index(item["type"])+1};\n'+js+'</script>')
