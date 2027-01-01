"""Offline reference measurements and editable decisions. No reference pixels exported."""
import colorsys
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

from .arena import inventory
from .footage import collect
from .auto_design import recommend_designs
from .env import ffprobe_json, require_binary
from .paths import resolve_media_path, rewrite_project_paths
from .schema import validate_project
from .themes import load_theme
from .text import normalize_caption_word


def analyze_reference(path: Path):
    if not path.is_file():
        raise FileNotFoundError(path)
    raw = subprocess.check_output([
        require_binary("ffmpeg"), "-nostdin", "-v", "error", "-t", "90", "-i", str(path.resolve()),
        "-an", "-vf", "fps=4:start_time=0,scale=48:48:flags=area", "-frames:v", "360",
        "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1",
    ])
    stride = 48*48*3
    if len(raw) < stride:
        raise ValueError("Reference must have at least one decodable frame at 4 fps")
    hues = Counter()
    previous = None
    changes = []
    light = 0
    for i in range(0, len(raw), stride):
        frame = raw[i:i+stride]
        if previous is not None:
            delta = sum(abs(a-b) for a,b in zip(frame, previous)) / stride
            if delta > 36:
                changes.append(i/stride/4)
        previous = frame
        for r,g,b in zip(frame[::3], frame[1::3], frame[2::3]):
            light += .213*r + .715*g + .072*b
            if max(r,g,b) > 120 and max(r,g,b)-min(r,g,b) > 60:
                hues[round(colorsys.rgb_to_hsv(r,g,b)[0]*36) % 36] += 1
    frames = len(raw)//stride
    pace = len(changes)*4/frames
    brightness = round(light/(frames*48*48*255), 3)
    hue = hues.most_common(1)[0][0]/36 if hues else None
    accent = None
    if hue is not None:
        rgb = colorsys.hsv_to_rgb(hue, .67, 1)
        # Lift dark hues for text on dark panels.
        if sum(c*w for c,w in zip(rgb, (.213,.715,.072))) < .57:
            rgb = colorsys.hsv_to_rgb(hue, .42, 1)
        accent = "#" + "".join(f"{round(v*255):02X}" for v in rgb)
    return dict(samples=frames, brightness=brightness, accent=accent,
                changeTimes=changes, changesPerSecond=round(pace, 3))


def tokens(text):
    return set(re.findall(r"[a-z0-9\u0980-\u09ff]+", text.casefold()))


def add_titles(project, category):
    """Sparse verbatim callouts. Existing editorial timing takes precedence."""
    reserved = [(float(g["start"]), float(g["end"])) for g in project.get("graphics", [])]
    reserved.extend((r[0], r[1]) for r in project.get("cards", []))
    if project.get("motionBeats"):
        return []
    keywords = {s.casefold() for s in project.get("keywords", []) if isinstance(s, str)}
    last = -5
    titles = []
    for row in project.get("captions", []):
        for at, word in zip([row[0], *row[3::2]], row[2::2]):
            clean = normalize_caption_word(word, project.get("vocabulary") or {}).strip("।.,?!: ")
            if not clean or len(clean) > 22 or at < last+4:
                continue
            if clean.casefold() not in keywords and not re.fullmatch(
                r"(?:[A-Z]{2,8}(?:[-.]?[0-9.]+)?|[0-9]+(?:[.][0-9]+)?(?:GB|Hz|FPS|ms|%))", clean
            ):
                continue
            end = min(at+1.5, project["captions"][-1][1])
            if end-at < .6 or any(at < b and a < end for a,b in reserved):
                continue
            titles.append(dict(type="FeatureCard", start=at, end=end,
                               tag=category.replace("-", " ").upper(), title=clean))
            last = at
    project.setdefault("graphics", []).extend(titles)
    return titles


def plan(project, folder, profile=None, category=None, footage="talking_head", auto_titles=False):
    captions = project.get("captions", [])
    vocab = project.get("vocabulary") or {}
    transcript = " ".join(normalize_caption_word(word, vocab) for row in captions for word in row[2::2])
    report = recommend_designs(transcript, category, footage)
    best = report["recommendations"][0]
    theme, _ = load_theme(best["theme"], folder)
    project.update(theme=theme, look="studio", captionStyle=best["captionStyle"])
    if profile:
        report["reference"] = profile
        fast = profile["changesPerSecond"] >= .75
        light = profile["brightness"] > .58
        project["look"] = "signal" if fast else ("folio" if light else "orbit")
        theme.update(animSpeed=1.28 if fast else .92, panel="#0B1220", text="#F8FAFF",
                     activeTextColor="#08111B", opacity=.94 if light else .89)
        theme["accent"] = profile["accent"] or "#74ECD7"
    library = collect(project, folder)
    if library:
        report["gameFootage"] = library
    assets = project.get("broll", [])
    taken = {c["brollIndex"] for c in project["clips"] if "brollIndex" in c}
    matches = []
    fps = project["fps"]
    offset = 0
    for idx, clip in enumerate(project["clips"]):
        start = offset/fps
        offset += round((clip["out"]-clip["in"])*fps)
        end = offset/fps
        if "visual" in clip or "brollIndex" in clip or not clip.get("allowBroll", True):
            continue
        spoken = set()
        for row in captions:
            for time, word in zip([row[0], *row[3::2]], row[2::2]):
                if start <= time < end:
                    spoken.update(tokens(normalize_caption_word(word, vocab)))
        requested = [r for r,group in zip(library,project.get("gameFootage",[]))
                     if any(tokens(tag) and tokens(tag) <= spoken for tag in [group["game"],*group.get("aliases",[])])]
        candidates = []
        for j, asset in enumerate(assets):
            if j in taken:
                continue
            tags = [tag for tag in asset.get("tags", []) if tokens(tag) and tokens(tag) <= spoken]
            if tags:
                candidates.append((-len(tags), j, tags))
        for _, j, tags in sorted(candidates):
            path = resolve_media_path(assets[j]["source"], folder)
            if not path or not path.is_file():
                continue
            try:
                data = ffprobe_json(path)
                stream = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
                length = float(stream.get("duration") or data["format"]["duration"]) if stream else 0
            except (RuntimeError, ValueError, KeyError, OSError, TypeError):
                report.setdefault("unreadableAssets", []).append(j)
                continue
            if length >= end-start+assets[j].get("in",0):
                clip["brollIndex"] = j
                taken.add(j)
                matches.append(dict(shot=idx+1, tags=tags, asset=j))
                break
        for r in requested:
            chosen = assets[clip["brollIndex"]] if "brollIndex" in clip else {}
            applied = chosen.get("game") == r["game"] or any(
                tokens(tag) == tokens(r["game"]) for tag in chosen.get("tags", []))
            r["shots" if applied else "unmatched"].append(dict(shot=idx+1,start=start,end=end))
    matched = inventory(project, folder)["cues"]
    if matched or report["detected_category"] in ("pc-gaming","mobile-gaming","game-review","gaming-highlights","benchmark"):
        project.setdefault("arena", {})
    if project.get("autoScenes", True):
        from .scenes import route
        media = inventory(project, folder, fetch=True) if matched else {}
        report["scenes"] = route(project,folder,media,offset/fps)
        project["autoScenes"] = False
    if auto_titles and not matched:
        report["suggestedTitles"] = add_titles(project, report["detected_category"])
    report["cutaways"] = matches
    report["look"] = project["look"]
    return report


def raw_project(path, transcript=None):
    """Build a continuous, frame-aligned draft with editable shot boundaries."""
    from tempfile import TemporaryDirectory
    from .analysis import extract_speech_wav, transcribe_bengali

    info = ffprobe_json(path)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    duration = float(video.get("duration") or info["format"]["duration"])
    fps = 30
    frames = round(duration*fps)
    if transcript:
        data = json.loads(transcript.read_text(encoding="utf-8-sig"))
    else:
        with TemporaryDirectory() as tmp:
            data = transcribe_bengali(extract_speech_wav(path, Path(tmp)/"voice.wav"))
    words = []
    for seg in data["segments"]:
        for item in seg.get("words", []):
            word = item["word"].strip()
            if not word:
                continue
            a, b = float(item["start"]), float(item["end"])
            if not (0 <= a < frames/fps and a <= b <= duration+.1) or (words and a < words[-1][0]):
                raise ValueError(f"Check transcript timestamps near {word!r} at {a}s")
            if words and words[-1][0] == a:
                words[-1][1] = max(words[-1][1], b)
                words[-1][2] += " " + word
            else:
                words.append([a, b, word])
    if not words:
        raise ValueError("Supply a transcript with word timestamps or a manually timed project.")
    rows, cuts = [], [0]
    for i, (a, b, word) in enumerate(words):
        if not rows or len(rows[-1]) >= 9 or a-rows[-1][1] > .35 or a-rows[-1][0] >= 2:
            rows.append([a, b, word])
            frame = round(a*fps)
            if frame-cuts[-1] >= 3*fps and frames-frame >= fps:
                cuts.append(frame)
        else:
            rows[-1].extend([a, word])
        limit = words[i+1][0] if i+1 < len(words) else frames/fps
        rows[-1][1] = min(limit, max(a+.06, b))
    clips = [{"in": a/fps, "out": b/fps, "framing": "contain_blur"}
             for a,b in zip(cuts, cuts[1:]+[frames])]
    return dict(schemaVersion=2, source=str(path), fps=fps, theme="mint", clips=clips, captions=rows)


def direct(path, out, reference=None, category=None, footage="talking_head", auto_titles=False, transcript=None):
    path = path.resolve()
    if path.suffix.lower() == ".json":
        if transcript:
            raise ValueError("--transcript requires a video input")
        project = json.loads(path.read_text(encoding="utf-8-sig"))
    else:
        project = raw_project(path, transcript)
    errors = validate_project(project, project_dir=path.parent)
    if errors:
        raise ValueError("; ".join(errors))
    profile = analyze_reference(reference) if reference else None
    report = plan(project, path.parent, profile, category, footage, auto_titles)
    errors = validate_project(project, project_dir=path.parent)
    if errors:
        raise ValueError("; ".join(errors))
    out.mkdir(parents=True, exist_ok=False)
    if "arena" in project:
        report["assets"] = inventory(project, path.parent, out, fetch=True)
    for name, data in (("project", rewrite_project_paths(project, path.parent, out)), ("direction", report),
                      ("style", dict(project["theme"], look=project["look"], captionStyle=project["captionStyle"]))):
        (out / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    return report
