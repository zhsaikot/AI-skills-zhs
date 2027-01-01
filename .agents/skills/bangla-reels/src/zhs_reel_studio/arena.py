"""Arena: timed local artwork, word-synced typography and a preproduction asset list."""
import json
import re
import unicodedata
from pathlib import Path

from .logos import acquire, provenance, valid_local_image
from .fonts import fit_caption_size
from .text import normalize_caption_word, sanitize_ass_text

NAMES = {
    "GitHub": ["গিটহাব"], "OBS Studio": ["OBS"], "Twitch": ["টুইচ"],
    "Visual Studio Code": ["vs code","vscode"], "Windows": ["উইন্ডোজ"],
    "Spotify": ["স্পটিফাই"], "Telegram": ["টেলিগ্রাম"], "WhatsApp": ["হোয়াটসঅ্যাপ"],
    "Linux": ["লিনাক্স"], "Reddit": ["রেডিট"], "Docker": ["ডকার"],
    "Antigravity": ["anti gravity", "এন্টিক্যাপ্টি", "এন্টিগ্র্যাভিটি", "অ্যান্টিগ্র্যাভিটি", "এন্টিগ্রাভিটি", "অ্যান্টিগ্রাভিটি"],
    "ChatGPT": ["chat gpt", "চ্যাটজিপিটি", "চ্যাট জিপিটি"],
    "YouTube": ["ইউটিউব"], "Steam": ["স্টিম"], "Xbox": ["এক্সবক্স"],
    "PlayStation": ["প্লেস্টেশন"], "Discord": ["ডিসকর্ড"], "NVIDIA": ["এনভিডিয়া"],
    "Valorant": ["ভ্যালোরেন্ট"], "PUBG": ["পাবজি"], "Free Fire": ["ফ্রি ফায়ার"],
    "Fortnite": ["ফোর্টনাইট"], "Minecraft": ["মাইনক্রাফট"], "GTA": ["জিটিএ"],
    "Gemini": ["জেমিনি"], "Claude": ["ক্লড"], "Unity": ["ইউনিটি"],
}
PAD = {"গেম", "গেমিং", "game", "gaming", "gameplay", "গেমপ্লে", "controller", "কন্ট্রোলার"}
UNIT = {"fps":"FPS", "এফপিএস":"FPS", "hz":"Hz", "হার্টজ":"Hz", "ms":"ms", "জিবি":"GB", "gb":"GB", "%":"%"}


def norm(word):
    return unicodedata.normalize("NFC", word.casefold().strip("।,!?;:।()\"'."))


def cues(project):
    """Use edited caption times, prefer longer aliases, and yield the screen to manual graphics."""
    cfg = project.get("arena") or {}
    brands = {k: {"aliases": v} for k,v in NAMES.items()}
    for name, fields in cfg.get("brands", {}).items():
        brands[name] = {**brands.get(name, {}), **fields}
    aliases = {}
    for name, fields in brands.items():
        for alias in [name, *fields.get("aliases", [])]:
            aliases[tuple(map(norm, alias.split()))] = name
    vocab = project.get("vocabulary") or {}
    words = [(float(t), norm(part)) for r in project.get("captions", [])
             for t,w in zip([r[0], *r[3::2]], r[2::2])
             for part in normalize_caption_word(w, vocab).split()]
    reserved = [(g["start"], g["end"]) for g in project.get("graphics", [])]
    reserved.extend(r[:2] for r in project.get("cards", []))
    events, seen = [], {}
    end = project["captions"][-1][1] if words else 0
    skip = 0
    for i,(t,w) in enumerate(words):
        if i < skip:
            continue
        obj = None
        for size in range(min(max(map(len, aliases)), len(words)-i), 0, -1):
            name = aliases.get(tuple(v for _,v in words[i:i+size]))
            if name and words[i+size-1][0]-t < 2:
                skip = i+size
                fields = brands[name]
                slug = re.sub(r"[^\w-]+", "-", name.casefold()).strip("-")
                obj = dict(kind="logo", title=name, file=fields.get("file", slug+".png"),
                           label=fields.get("label", "SPOTLIGHT"))
                break
        if not obj:
            match = re.fullmatch(r"(\d{1,4}(?:\.\d{1,2})?)(.*)", w)
            if match:
                unit = match[2]
                if not unit and i+1 < len(words) and words[i+1][0]-t < .85:
                    unit = words[i+1][1]
                if unit in UNIT:
                    obj = dict(kind="stat", title=match[1], label=UNIT[unit])
            elif w in PAD:
                obj = dict(kind="pad", title="GAME", label="PLAY")
        if not obj:
            continue
        key = (obj["kind"], obj["title"], obj["label"])
        if t-seen.get(key, -100) < cfg.get("cooldown", 5):
            continue
        until = min(end, t+cfg.get("hold", 1.65))
        if any(a <= t < b for a,b in reserved):
            continue
        until = min([until] + [a for a,b in reserved if a > t])
        if until-t < .28:
            continue
        if events and events[-1]["end"] > t:
            last = events[-1]
            if t-last["start"] < .48:
                if last["kind"] == "pad" and obj["kind"] != "pad":
                    events.pop()
                else:
                    continue
            else:
                last["end"] = t
        if until-t >= .28:
            events.append(dict(obj, start=t, end=round(until, 3)))
            seen[key] = t
    return events


def inventory(project, folder, out=None, *, fetch=False):
    cfg = project.get("arena") or {}
    root = (folder / cfg.get("assets", "assets")).resolve()
    # A file named after a product also registers it, even without a dictionary entry.
    brands = dict(cfg.get("brands", {}))
    names = {n.casefold():n for n in [*NAMES, *brands]}
    if root.is_dir():
        for f in sorted(root.iterdir()):
            if f.suffix.lower() in (".png", ".webp") and f.is_file():
                key = f.stem.replace("-", " ").replace("_", " ")
                name = names.get(key.casefold(), key)
                brands[name] = {"file": f.name, **brands.get(name,{})}
    items = cues(dict(project, arena=dict(cfg, brands=brands)))
    missing = []
    checked = {}
    for item in items:
        if "file" not in item:
            continue
        path = (root / item["file"]).resolve()
        if root not in path.parents or path.suffix.lower() not in (".png",".webp"):
            raise ValueError("Use local PNG/WebP files inside arena.assets")
        settings = brands.get(item["title"], {})
        if path not in checked:
            if path.is_file():
                if valid_local_image(path):
                    source = provenance(path)
                    checked[path] = {"sourceUrl":source} if source else {}
                    checked[path]["available"] = True
                else:
                    checked[path] = {"reason":"local image invalid; replace it manually", "available":False}
            elif fetch and cfg.get("autoLogos", True) and settings.get("download", True):
                checked[path] = acquire(item["title"], path, settings)
            else:
                checked[path] = {"reason":"local only"}
            if "available" not in checked[path]:
                checked[path]["available"] = path.is_file() and valid_local_image(path)
        item.update(checked[path])
        if not item["available"]:
            missing.append(item["file"])
    report = dict(folder=str(root), missing=sorted(set(missing)), cues=items)
    if out:
        lines = ["# ভিডিওর জন্য প্রয়োজনীয় ফাইল", "", str(root), "",
                 "লোগো বা কাটআউট • স্বচ্ছ PNG / WebP • 512×512 বা বড় হলে ভালো", ""]
        for c in items:
            status = ("আছে" if c.get("available") else "দিতে হবে") if "file" in c else "নিজে তৈরি হবে"
            lines.append(f"- {c['start']:.2f}–{c['end']:.2f}s — {c['title']} {c['label']} · {status} {c.get('file','')}")
            if c.get("sourceUrl"):
                lines.append("  - উৎস " + c["sourceUrl"])
            if c.get("reason"):
                lines.append("  - " + c["reason"])
        (out/"assets.md").write_text("\n".join(lines)+"\n", encoding="utf8")
        (out/"assets.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    return report


def caption(idx, words, times, wide, emit, cfg):
    """Two-line kinetic lettering with a deep purple extrusion and a moving lime focus."""
    x, y = (960, 850) if wide else (505, 1320)
    y = int(cfg.get("wideCaptionY" if wide else "captionY", y))
    limit = 1190 if wide else 835
    groups = [list(range(i,min(i+4,len(words)))) for i in range(0,len(words),4)]
    for group in groups:
        lines = [group] if len(group)<2 else [group[:len(group)//2], group[len(group)//2:]]
        for k in group:
            for j,line in enumerate(lines):
                main = j == len(lines)-1
                size = (126 if wide else 150) if main else (85 if wide else 98)
                size = fit_caption_size(" ".join(words[p] for p in line), "Hind Siliguri", size, limit, 22)[0]
                cy = y if main else y-(86 if wide else 104)
                if len(lines)==1:
                    cy -= 28
                text = " ".join((r"{\1c&H54FFDB&}" if p==k else r"{\1c&HFFFFFF&}")+
                                sanitize_ass_text(words[p]) for p in line)
                fx = rf"\an5\fs{size}\b1\frz{2 if main else 0}\bord6\3c&H17091A&\4c&H9B29AC&\xshad2\yshad7"
                if k in line:
                    fx += rf"\move({x},{cy+8},{x},{cy},0,85)\fscx94\fscy94\t(0,80,\fscx100\fscy100)"
                else:
                    fx += rf"\pos({x},{cy})"
                emit(times[k],times[k+1],10,fx,text)
    return dict(index=idx,start=times[0],end=times[-1],style="arena",text=" ".join(words),
                words=[dict(word=w,start=a,end=b) for w,a,b in zip(words,times,times[1:])])

def prepare(project, folder, out, cache, preview):
    from .arena_art import paint
    from .paths import stable_hash, file_fingerprint
    report = inventory(project, folder, out, fetch=True)
    if report["missing"] and not preview:
        raise ValueError("Missing Arena assets. See assets.md or use --preview. Supply " + ", ".join(report["missing"]))
    root = Path(report["folder"])
    for c in report["cues"]:
        source = file_fingerprint(root/c["file"]) if c.get("available") else None
        sprite = "arena"+stable_hash([4,source,{k:v for k,v in c.items() if k not in ("start","end")}])+".png"
        if not (cache/sprite).exists():
            paint(c,root,cache/sprite)
        c["sprite"] = sprite
    return report["cues"]


def overlay(items, start, end, wide, cfg):
    filters = ""
    side = cfg.get("wideSide" if wide else "side", "right" if wide else "center")
    size = 600 if wide else 820
    y = 48 if wide else 155
    for i,c in enumerate(items):
        if c["start"] >= end or c["end"] <= start:
            continue
        if c["kind"]=="stat" and wide:
            x = 1920-size-76+128 if side=="right" else 76-128
        else:
            x = (1920-size-76 if side=="right" else 76) if wide else 94
        a,b = round(c["start"]-start,5), round(c["end"]-start,5)
        # Local PTS after each cut, including the remainder of an entrance across cuts.
        filters = filters.rstrip(",") + (f"[v{i}];movie={c['sprite']},scale={size}:-1,format=rgba[p{i}];"
                    f"[v{i}][p{i}]overlay=x='{x}+90*pow(max(0,1-(t-({a}))/.21),3)':"
                    f"y='{y}+35*pow(max(0,1-(t-({a}))/.22),2)-12*sin((t-({a}))*4)':"
                    f"enable='gte(t,{a})*lt(t,{b})':eof_action=repeat,")
    return filters or ","
