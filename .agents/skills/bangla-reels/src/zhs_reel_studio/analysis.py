"""Smart video analysis: silence detection, lazy Faster-Whisper + Silero VAD, filler/hook scoring, EDL."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

from .env import has_python_module, require_binary, run_ffmpeg
from .graphics import select_component_for_text

BENGALI_FILLERS = {"উম", "আম", "আহ", "মানে", "ইয়ে", "ধরুন", "actually", "um", "uh", "like"}
HOOK_TRIGGERS = (
    "কিন্তু",
    "আসল",
    "নতুন",
    "ভুল",
    "ফ্রি",
    "সত্যি",
    "সবচেয়ে",
    "secre",
    "secret",
    "best",
    "free",
    "fastest",
    "gpt",
    "ai",
    "একটা",
    "দেখুন",
    "আজকে",
)


def detect_silences(source: Path, noise_db: int = -36, min_duration: float = 0.16) -> list[dict[str, float]]:
    """Detect pause intervals via FFmpeg silencedetect."""
    cmd = [
        require_binary("ffmpeg"),
        "-nostdin",
        "-hide_banner",
        "-i",
        str(source),
        "-vn",
        "-af",
        f"silencedetect=n={noise_db}dB:d={min_duration}",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    output = proc.stdout + proc.stderr
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", output)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", output)]
    return [
        {"start": round(s, 3), "end": round(e, 3), "duration": round(e - s, 3)}
        for s, e in zip(starts, ends)
        if e > s
    ]


def extract_speech_wav(source: Path, dest_wav: Path) -> Path:
    """Extract mono 16kHz WAV for local Bengali ASR."""
    run_ffmpeg(["-i", source, "-vn", "-ac", "1", "-ar", "16000", dest_wav], overwrite=True)
    return dest_wav


def transcribe_bengali(
    wav_path: Path,
    model_size: str = "small",
    use_vad: bool = True,
) -> dict[str, Any]:
    """Lazily run Faster-Whisper with Bengali word timestamps and optional Silero VAD."""
    if not has_python_module("faster_whisper"):
        raise RuntimeError(
            "faster-whisper is not installed. Install optional AI extras with: "
            "pip install faster-whisper"
        )
    from faster_whisper import WhisperModel  # Lazy import

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments_iter, info = model.transcribe(
        str(wav_path),
        language="bn",
        word_timestamps=True,
        vad_filter=use_vad,
    )
    segments = []
    for seg in segments_iter:
        words = [
            {"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
            for w in (seg.words or [])
            if w.word.strip()
        ]
        segments.append(
            {
                "start": round(seg.start, 3),
                "end": round(seg.end, 3),
                "text": seg.text.strip(),
                "words": words,
            }
        )
    return {"language": info.language, "duration": round(info.duration, 3), "segments": segments}


def detect_fillers_and_repeats(segments: list[dict[str, Any]]) -> dict[str, Any]:
    """Identify filler words and repeated/duplicate sentence candidates (never auto-deletes blindly)."""
    fillers: list[dict[str, Any]] = []
    repeats: list[dict[str, Any]] = []
    seen_norm: dict[str, int] = {}

    for idx, seg in enumerate(segments):
        text = seg.get("text", "").strip()
        norm = re.sub(r"[^\w\u0980-\u09FF]+", " ", text.lower()).strip()
        if norm and norm in seen_norm:
            repeats.append({"segment_index": idx, "duplicate_of": seen_norm[norm], "text": text, "start": seg["start"]})
        elif norm:
            seen_norm[norm] = idx

        for word_obj in seg.get("words", []):
            token = word_obj.get("word", "").strip("!?.,:;।").lower()
            if token in BENGALI_FILLERS:
                fillers.append(word_obj)

    return {"fillers": fillers, "possible_bad_takes": repeats}


def score_hook_candidates(segments: list[dict[str, Any]], top_k: int = 3) -> list[dict[str, Any]]:
    """Score spoken segments for strongest short-form hook potential."""
    scored: list[dict[str, Any]] = []
    for idx, seg in enumerate(segments):
        text = seg.get("text", "")
        low = text.lower()
        dur = max(0.2, float(seg["end"]) - float(seg["start"]))
        score = 0.0
        for trig in HOOK_TRIGGERS:
            if trig in low:
                score += 1.5
        if re.search(r"\d", low):
            score += 1.2
        if "?" in text or "!" in text:
            score += 1.0
        if 1.5 <= dur <= 5.0:
            score += 1.0
        scored.append(
            {
                "segment_index": idx,
                "start": seg["start"],
                "end": seg["end"],
                "score": round(score, 2),
                "text": text,
                "suggested_component": select_component_for_text(text),
            }
        )
    return sorted(scored, key=lambda item: item["score"], reverse=True)[:top_k]


def generate_edl(source: Path, dest_json: Path, segments: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Generate a reviewable Edit Decision List JSON with silences, hook candidates, and graphic cues."""
    silences = detect_silences(source)
    segs = segments or []
    issues = detect_fillers_and_repeats(segs) if segs else {"fillers": [], "possible_bad_takes": []}
    hooks = score_hook_candidates(segs) if segs else []
    edl = {
        "source": str(source),
        "silences": silences,
        "hook_candidates": hooks,
        "review_flags": issues,
        "segments": segs,
    }
    dest_json.parent.mkdir(parents=True, exist_ok=True)
    dest_json.write_text(json.dumps(edl, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return edl
