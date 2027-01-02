"""Project JSON validation (v1 backward-compatible & v2 modular schema) and migrations."""

from __future__ import annotations

import copy
import re

from .studio import CANVASES, LOOKS, zone_for
from pathlib import Path
from typing import Any

from .motion import push_filter, resolve_beats, validate_beat_layout
from .themes import load_theme

SUPPORTED_SCHEMA_VERSIONS = (1, 2, 3, 4)
SUPPORTED_FPS = (24, 25, 30, 50, 60)

PLATFORM_SAFE_ZONES: dict[str, dict[str, int]] = {
    "reels": {"top": 130, "bottom": 340, "left": 56, "right": 140},
    "shorts": {"top": 140, "bottom": 360, "left": 56, "right": 150},
    "shorts_strict": {"top": 288, "bottom": 672, "left": 48, "right": 192},
    "tiktok": {"top": 140, "bottom": 380, "left": 56, "right": 160},
    "clean": {"top": 64, "bottom": 80, "left": 48, "right": 48},
    "youtube_long": {"top": 64, "bottom": 120, "left": 88, "right": 88},
    "youtube_endscreen": {"top": 80, "bottom": 140, "left": 96, "right": 96},
}

from .scenes import TYPES, required as scene_requirement

VALID_GRAPHICS_TYPES = {
    *TYPES,
    # Legacy v2 components
    "HookTitle", "FeatureCard", "StatCounter", "ComparisonCard", "StepIndicator",
    "TechLogoReveal", "PriceTag", "CodeBlock", "ScreenHighlight", "AnimatedArrow",
    "ProgressBar", "BeforeAfter", "WarningCard", "SocialCTA", "EndCard",
    # Universal v3 Infographic Library (28 components)
    "ProductSpec", "PriceReveal", "FeatureHighlight", "AnimatedStat",
    "PercentageCounter", "BenchmarkChart", "FpsCounter", "BatteryIndicator",
    "CameraSpec", "ProductComparison", "VsScreen", "ProsCons", "RatingCard",
    "KeyboardShortcut", "CursorHighlight", "ScreenMagnifier",
    "TerminalAnimation", "AiPromptViz", "BreakingNews", "TimelineViz",
    "GameTitleReveal", "AchievementToast", "LowerThird", "EndScreen",
    # Rich v4 HTML/SVG Broadcast Infographics
    "LineChart", "DonutGauge", "SpecBento", "ComparisonTable",
    "FlowDiagram", "ChapterCard", "ScreenCallout",
}


def detect_schema_version(project: dict[str, Any]) -> int:
    ver = project.get("schemaVersion")
    if ver in SUPPORTED_SCHEMA_VERSIONS:
        return int(ver)
    return 1


def migrate_v1_to_v2(project: dict[str, Any]) -> dict[str, Any]:
    """Migrate a v1 bangla-reels project.json losslessly to v2 ZHS Reel Studio format."""
    if detect_schema_version(project) >= 2:
        return copy.deepcopy(project)

    v2 = copy.deepcopy(project)
    v2["schemaVersion"] = 2
    v2.setdefault("meta", {"title": "Untitled Reel", "platform": "reels", "version": "v01"})
    v2.setdefault("safeZone", v2["meta"].get("platform", "reels"))
    v2.setdefault("keywords", [])
    v2.setdefault("vocabulary", {})
    v2.setdefault("color", {"mode": v2.get("hdr", "auto"), "sceneAdaptive": True})
    v2.setdefault(
        "audio",
        {
            "targetLufs": -15.0,
            "truePeak": -2.0,
            "denoise": 8,
            "ducking": True,
            "duckDb": -7.0,
            "preferGpu": False,
        },
    )

    graphics = list(v2.get("graphics", []))
    for row in v2.get("cards", []):
        if isinstance(row, list) and len(row) == 4:
            a, b, tag, title = row
            graphics.append({"type": "FeatureCard", "start": a, "end": b, "tag": tag, "title": title})
    v2["graphics"] = graphics
    v2["cards"] = []
    v2.setdefault("broll", [])
    return v2


def _validate_sources(project: dict[str, Any]) -> list[str]:
    """Validate source configurations against the documented JSON types before I/O."""
    errors = []
    def nonempty(value):
        return isinstance(value, str) and bool(value.strip())
    def strings(value):
        return isinstance(value, list) and all(nonempty(x) for x in value)
    groups = project.get("gameFootage", [])
    if not isinstance(groups, list):
        errors.append("gameFootage must be an array")
    else:
        for i, group in enumerate(groups, 1):
            if (not isinstance(group, dict) or not nonempty(group.get("game"))
                or not strings(group.get("folders")) or not group["folders"]
                or not strings(group.get("aliases", []))):
                errors.append(f"gameFootage #{i}: specify game, folders and optional aliases")
    if "arena" not in project:
        return errors
    arena = project["arena"]
    if not isinstance(arena, dict):
        return errors + ["arena must be an object"]
    if "assets" in arena and not nonempty(arena["assets"]):
        errors.append("arena.assets must be a nonempty path")
    if "autoLogos" in arena and type(arena["autoLogos"]) is not bool:
        errors.append("arena.autoLogos must be boolean")
    for key, minimum in (("hold", .28), ("cooldown", 0)):
        if key in arena and (type(arena[key]) not in (int, float) or not minimum <= arena[key] < float("inf")):
            errors.append(f"arena.{key} must be a finite number >= {minimum}")
    if arena.get("wideSide", "right") not in ("left", "right"):
        errors.append("arena.wideSide must be left or right")
    for key, maximum in (("captionY", 1920), ("wideCaptionY", 1080)):
        if key in arena and (type(arena[key]) is not int or not 1 <= arena[key] <= maximum):
            errors.append(f"arena.{key} must be an integer from 1 to {maximum}")
    brands = arena.get("brands", {})
    if not isinstance(brands, dict):
        return errors + ["arena.brands must be an object"]
    for name, fields in brands.items():
        if not nonempty(name) or not isinstance(fields, dict):
            errors.append("arena.brands needs nonempty names and objects")
            continue
        if not strings(fields.get("aliases", [])):
            errors.append(f"arena.brands[{name}].aliases must be a list of nonempty strings")
        for key in ("file", "label"):
            if key in fields and not nonempty(fields[key]):
                errors.append(f"arena.brands[{name}].{key} must be a nonempty string")
        if "catalog" in fields and (not isinstance(fields["catalog"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", fields["catalog"])):
            errors.append(f"arena.brands[{name}].catalog must be a catalog slug")
        if "download" in fields and type(fields["download"]) is not bool:
            errors.append(f"arena.brands[{name}].download must be boolean")
    return errors


def validate_project(
    project: dict[str, Any], duration_limit: float | None = None, *,
    project_dir: Path | None = None, theme: dict[str, Any] | None = None,
) -> list[str]:
    """Validate v1 or v2 project dictionary and return human-readable error strings."""
    errors: list[str] = []
    if not isinstance(project, dict):
        return ["Project must be a JSON object."]

    errors.extend(_validate_sources(project))
    if type(project.get("autoScenes",False)) is not bool:
        errors.append("autoScenes must be boolean")
    inputs = project.get("sceneInputs",{})
    if not isinstance(inputs,dict):
        errors.append("sceneInputs must map caption numbers to settings")
    else:
        for key,options in inputs.items():
            if options is False:
                continue
            if not str(key).isdigit() or int(key)<1 or not isinstance(options,dict):
                errors.append("Use positive caption numbers and objects in sceneInputs")
                continue
            if "type" in options and options["type"] not in TYPES:
                errors.append(f"Unknown scene type for caption {key}")
            if "values" in options and not isinstance(options["values"],list):
                errors.append(f"Use a list of values for caption {key}")
            duration = options.get("duration",2)
            if type(duration) not in (float,int) or not .65<=duration<=60:
                errors.append(f"Use scene duration 0.65 to 60 seconds at caption {key}")

    for required in ("theme", "fps", "clips"):
        if required not in project:
            errors.append(f"Missing required project field '{required}'.")

    fmt = str(project.get("format", "landscape" if project.get("aspectRatio") == "16:9" else "vertical")).lower()
    if fmt not in ("vertical", "landscape"):
        errors.append(f"'format' must be 'vertical' or 'landscape', got {fmt!r}.")

    res = project.get("resolution")
    if res is not None:
        if not (isinstance(res, list) and len(res) == 2 and all(isinstance(x, int) and x >= 320 for x in res)):
            errors.append(f"'resolution' must be [width, height] integers >= 320, got {res!r}.")

    overlay_engine = project.get("overlayEngine", "auto")
    if overlay_engine not in ("auto", "html", "ass"):
        errors.append(f"'overlayEngine' must be 'auto', 'html', or 'ass', got {overlay_engine!r}.")

    if project.get("aspectRatio", "9:16") not in tuple(CANVASES):
        errors.append("aspectRatio must be 9:16 or 16:9")
    if project.get("look", "classic") not in LOOKS:
        errors.append("Unsupported studio look")
    layout = project.get("wideLayout", {})
    limits = {"captionX": 1920, "captionY": 1080, "captionSize": 128,
              "cardX": 1920, "cardY": 1080, "cardWidth": 1700}
    if not isinstance(layout, dict) or any(k not in limits or type(v) is not int or
            not 0 < v <= limits[k] for k, v in layout.items()):
        errors.append("Invalid wideLayout coordinates")
    if not isinstance(project.get("broll", []), list):
        errors.append("broll must be an array")
    else:
        for item in project.get("broll", []):
            if not isinstance(item, dict) or not isinstance(item.get("source"), str) or not item["source"].strip():
                errors.append("Every B-roll asset needs a local source")
                continue
            tags = item.get("tags", [])
            if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
                errors.append("B-roll tags must be a list of strings")
            if type(item.get("in", 0)) not in (int, float) or not 0 <= item.get("in", 0) < float("inf"):
                errors.append("B-roll in must be a nonnegative number")
    fps = project.get("fps")
    if fps not in SUPPORTED_FPS:
        errors.append(f"'fps' must be one of {SUPPORTED_FPS}, got {fps!r}.")

    hdr = project.get("hdr", "auto")
    if hdr not in ("auto", True, False):
        errors.append(f"'hdr' must be 'auto', true, or false, got {hdr!r}.")

    top_source = project.get("source")
    clips = project.get("clips", [])
    if not isinstance(clips, list) or not clips:
        errors.append("'clips' must be a non-empty list.")
        total_duration = 0.0
        if not top_source:
            errors.append("Missing required project field 'source'.")
    else:
        total_duration = 0.0
        for idx, clip in enumerate(clips):
            if not isinstance(clip, dict) or "in" not in clip or "out" not in clip:
                errors.append(f"Clip #{idx + 1} must be an object with 'in' and 'out'.")
                continue
            if not (clip.get("source") or top_source):
                errors.append(f"Clip #{idx + 1} missing 'source' and no top-level 'source' set.")
            if "allowBroll" in clip and type(clip["allowBroll"]) is not bool:
                errors.append(f"Clip #{idx + 1} allowBroll must be boolean")
            if "brollIndex" in clip:
                index = clip["brollIndex"]
                if (type(index) is not int or not isinstance(project.get("broll"), list)
                        or not 0 <= index < len(project["broll"])):
                    errors.append(f"Clip #{idx + 1} has an invalid brollIndex")
            a = float(clip["in"])
            b = float(clip["out"])
            v = float(clip.get("visual", a))
            z = float(clip.get("zoom", 1.0))
            if a < 0 or v < 0 or b <= a:
                errors.append(f"Clip #{idx + 1} has invalid range in={a}, out={b}, visual={v}.")
            if not (1.0 <= z <= 1.5):
                errors.append(f"Clip #{idx + 1} zoom={z} must be between 1.0 and 1.5.")
            if fps in SUPPORTED_FPS:
                frames = round((b - a) * fps)
                if frames < 3:
                    errors.append(f"Clip #{idx + 1} is shorter than 3 frames ({frames}).")
                total_duration += frames / fps
                try:
                    push_filter(clip, frames, fps)
                except (TypeError, ValueError) as exc:
                    errors.append(f"Clip #{idx + 1}: {exc}")

    max_end = (duration_limit if duration_limit is not None else total_duration) + 0.05

    captions = project.get("captions", [])
    if not isinstance(captions, list):
        errors.append("'captions' must be a list.")
    else:
        prev = 0.0
        for idx, row in enumerate(captions, 1):
            if not isinstance(row, list) or len(row) < 3 or len(row) % 2 == 0:
                errors.append(f"Caption #{idx} must be [start, end, word1, t2, word2, ...].")
                continue
            a, b = float(row[0]), float(row[1])
            if not (prev <= a < b <= max_end):
                errors.append(f"Caption #{idx} invalid timing ({a}..{b}, prev={prev}, max={max_end:.2f}).")
            words = row[2::2]
            times = [a, *[float(x) for x in row[3::2]], b]
            if not all(isinstance(w, str) and w.strip() for w in words):
                errors.append(f"Caption #{idx} contains empty or non-string word.")
            if not all(x < y for x, y in zip(times, times[1:])):
                errors.append(f"Caption #{idx} word timestamps must strictly increase.")
            prev = b

    cards = project.get("cards", [])
    if not isinstance(cards, list):
        errors.append("'cards' must be a list.")
    else:
        prev = 0.0
        for idx, row in enumerate(cards, 1):
            if not isinstance(row, list) or len(row) != 4:
                errors.append(f"Card #{idx} must be [start, end, TAG, title].")
                continue
            a, b = float(row[0]), float(row[1])
            if not (prev <= a < b <= max_end):
                errors.append(f"Card #{idx} invalid or overlapping timing ({a}..{b}, prev={prev}, max={max_end:.2f}).")
            prev = b

    graphics = project.get("graphics", [])
    if not isinstance(graphics, list):
        errors.append("'graphics' must be a list.")
    else:
        for idx, item in enumerate(graphics, 1):
            if not isinstance(item, dict):
                errors.append(f"Graphic #{idx} must be an object.")
                continue
            wide = item.get("wide", {})
            if not isinstance(wide, dict) or any(
                k not in ("x", "y", "width", "height") or type(v) is not int or v < 0
                or v > (1920 if k in ("x", "width") else 1080) for k, v in wide.items()
            ):
                errors.append(f"Graphic #{idx} invalid wide placement")
            if item.get("look", "classic") not in LOOKS:
                errors.append(f"Graphic #{idx} has invalid look")
            gtype = item.get("type")
            if gtype in TYPES and scene_requirement(item):
                errors.append(f"Graphic #{idx} needs {scene_requirement(item)}")
            if gtype not in VALID_GRAPHICS_TYPES:
                errors.append(f"Graphic #{idx} unknown type '{gtype}'.")
            a = float(item.get("start", -1))
            b = float(item.get("end", -1))
            if not (0.0 <= a < b <= max_end):
                errors.append(f"Graphic #{idx} ({gtype}) invalid timing ({a}..{b}, max={max_end:.2f}).")

    chapters = project.get("chapters", [])
    if not isinstance(chapters, list):
        errors.append("'chapters' must be a list.")
    else:
        from .longform import validate_chapters
        ch_errs, _ch_warns = validate_chapters(chapters, total_duration=duration_limit)
        errors.extend(ch_errs)

    safe_zone = project.get("safeZone", "youtube_long" if fmt == "landscape" else "reels")
    if safe_zone not in PLATFORM_SAFE_ZONES:
        errors.append(f"Unknown safeZone '{safe_zone}'. Valid: {', '.join(sorted(PLATFORM_SAFE_ZONES))}.")

    if not errors:
        try:
            beats = resolve_beats(project, duration_limit if duration_limit is not None else total_duration)
            if beats:
                resolved_theme = theme if theme is not None else load_theme(project["theme"], project_dir or Path.cwd())[0]
                effective = migrate_v1_to_v2(project)
                zone_name = effective.get("safeZone", resolved_theme.get("safeZone", "reels"))
                zone = PLATFORM_SAFE_ZONES.get(zone_name, PLATFORM_SAFE_ZONES["reels"])
                validate_beat_layout(beats, zone_for(project, zone), resolved_theme["font"])
        except (OSError, ValueError, TypeError, KeyError) as exc:
            errors.append(str(exc))
    return errors
