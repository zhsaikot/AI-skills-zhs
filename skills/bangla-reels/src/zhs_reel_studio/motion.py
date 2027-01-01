"""Optional word-anchored storyboard and eased background motion."""
from math import isfinite

from .fonts import fit_caption_size, measure_text_width
from .text import normalize_caption_word, sanitize_ass_text


def resolve_beats(project, duration):
    """Resolve one-based caption/word references on the edited timeline."""
    beats = project.get("motionBeats", [])
    if not isinstance(beats, list):
        raise ValueError("motionBeats must be an array")
    result = []
    for i, beat in enumerate(beats, 1):
        prefix = f"motionBeats #{i}"
        if not isinstance(beat, dict):
            raise ValueError(f"{prefix} must be an object")
        row_id, word_id = beat.get("caption"), beat.get("word")
        if not all(type(v) is int and v > 0 for v in (row_id, word_id)):
            raise ValueError(f"{prefix} requires positive caption and word numbers")
        try:
            row = project["captions"][row_id - 1]
            word = row[word_id * 2]
            start = float(row[0 if word_id == 1 else word_id * 2 - 1])
        except (KeyError, IndexError, TypeError, ValueError):
            raise ValueError(f"{prefix} references a missing caption word") from None
        style = beat.get("style", "impact")
        if style not in ("impact", "rail"):
            raise ValueError(f"{prefix} style must be impact or rail")
        word = normalize_caption_word(word, project.get("vocabulary") or {})
        title = beat.get("title", word)
        if not isinstance(title, str) or not title.strip() or any(c in title for c in "{}\\\r\n"):
            raise ValueError(f"{prefix} requires a plain single-line title")
        length = beat.get("duration", 0.85)
        if type(length) not in (float, int) or not 0.25 <= length <= 5:
            raise ValueError(f"{prefix} duration must be 0.25–5 seconds")
        end = min(start + length, duration)
        if not isfinite(start) or end - start < 0.24999:
            raise ValueError(f"{prefix} needs at least 250 ms before the edit ends")
        if result and start < result[-1]["end"] - 1e-8:
            raise ValueError(f"{prefix} must follow the previous beat without overlap")
        result.append(dict(caption=row_id, word=word_id, spoken=word, title=title.strip(),
                           start=start, end=end, style=style))
    return result


def push_filter(clip, frames, fps, canvas=(1080, 1920)):
    """Zoom after grading and before ASS. One output frame per input frame."""
    if "pushIn" not in clip:
        return ""
    amount = clip["pushIn"]
    if type(amount) not in (int, float) or not 0 <= amount <= 0.15:
        raise ValueError("pushIn must be a fractional zoom from 0 to 0.15")
    if amount == 0:
        return ""
    x, y = (float(clip.get(k, default)) for k, default in (("focusX", 0.5), ("focusY", 0.39)))
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise ValueError("pushIn focusX and focusY must be within 0–1")
    # Oversample for subpixel motion. Clamp progress if the decoder reads ahead.
    z = f"1+{amount}*(1-pow(1-min(1,on/{max(1, frames-1)}),3))"
    return (f"scale={canvas[0]*2}:{canvas[1]*2}:flags=bicubic,format=yuv444p,zoompan=z='{z}':"
            f"x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d=1:s={canvas[0]}x{canvas[1]}:fps={fps},"
            "setsar=1,format=yuv420p,")


def motion_title_size(beat, zone, font):
    """Use the same safe-zone/font fit for preflight and drawing."""
    width = zone.get("width", 1080) - zone["right"] - zone["left"] - 40
    title = beat["title"]
    size, _ = fit_caption_size(title, font, 92 if beat["style"] == "rail" else 140, width - 64)
    if measure_text_width(title, font, size) > width - 64:
        raise ValueError(
            f"motionBeats caption {beat['caption']}, word {beat['word']}: "
            "Shorten motion title to fit the selected font and safe zone."
        )
    return size


def validate_beat_layout(beats, zone, font):
    for beat in beats:
        motion_title_size(beat, zone, sanitize_ass_text(font))


def draw_beats(beats, zone, font, accent, foreground, panel, emit):
    left = zone["left"] + 20
    width = zone.get("width", 1080) - zone["right"] - left - 20
    top = zone["top"] + 40
    for beat in beats:
        a, b, title = beat["start"], beat["end"], beat["title"]
        rail = beat["style"] == "rail"
        size = motion_title_size(beat, zone, font)
        x = left + 40 if rail else left + width // 2
        y = top + 90
        ms = min(250, round((b-a)*550))
        if rail:
            # A separate rising accent and a horizontally settling headline.
            emit(a, b, 6, rf"\an7\pos({left},{top+28})\p1\1c{accent}\fad(0,70)"
                 rf"\fscy8\t(0,{ms},0.45,\fscy100)", "m 0 0 l 10 0 10 124 0 124")
            tags = rf"\an4\move({x-20},{y},{x},{y},0,{ms})\1c{foreground}"
        else:
            tags = rf"\an5\pos({x},{y})\1c{accent}"
        emit(a, b, 7, tags + rf"\fs{size}\3c{panel}\bord5\shad3\fad(0,70)"
             rf"\blur3\fscx88\fscy88\t(0,{ms},0.4,\blur0.35\fscx100\fscy100)", title)
