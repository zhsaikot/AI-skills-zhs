"""Intelligent Auto Design Mode — recommends 3 tailored design stacks for any tech/gaming video."""

from __future__ import annotations

from typing import Any

CONTENT_CATEGORIES: dict[str, dict[str, Any]] = {
    "ai": {"themes": ["zhs-elite", "liquid-glass", "neon-matrix"], "caption": "spotlight", "transition": "slideleft", "sound": "clean-digital", "pace": "medium-fast"},
    "ai-tools": {"themes": ["liquid-glass", "spatial-ui", "bento-grid"], "caption": "highlight-pill", "transition": "dissolve", "sound": "clean-digital", "pace": "medium"},
    "smartphone-review": {"themes": ["swiss-modern", "luxury-black", "minimal-white"], "caption": "floating-words", "transition": "dissolve", "sound": "luxury-soft", "pace": "medium"},
    "gadget-review": {"themes": ["bento-grid", "spatial-ui", "zhs-elite"], "caption": "dual-tone", "transition": "slideleft", "sound": "clean-digital", "pace": "medium-fast"},
    "pc-hardware": {"themes": ["hud-interface", "tech-blueprint", "esports-elite"], "caption": "giant-keyword", "transition": "wipeleft", "sound": "cyber-synth", "pace": "fast"},
    "software-tutorial": {"themes": ["dark-terminal", "bento-grid", "swiss-modern"], "caption": "typewriter", "transition": "cut", "sound": "minimal-click", "pace": "medium"},
    "coding": {"themes": ["dark-terminal", "neon-matrix", "tech-blueprint"], "caption": "typewriter", "transition": "cut", "sound": "minimal-click", "pace": "steady"},
    "pc-gaming": {"themes": ["esports-elite", "aaa-cinematic", "hud-interface"], "caption": "word-pop", "transition": "zoomin", "sound": "esports-hit", "pace": "fast"},
    "mobile-gaming": {"themes": ["esports-elite", "kinetic-bold", "manga-impact"], "caption": "bounce-caption", "transition": "zoomin", "sound": "esports-hit", "pace": "fast"},
    "gaming-highlights": {"themes": ["manga-impact", "esports-elite", "kinetic-bold"], "caption": "giant-keyword", "transition": "fadewhite", "sound": "manga-whoosh", "pace": "very-fast"},
    "game-review": {"themes": ["aaa-cinematic", "esports-elite", "documentary-pro"], "caption": "cinematic-subtitle", "transition": "fadeblack", "sound": "cinematic-sub", "pace": "medium"},
    "tech-news": {"themes": ["newsroom-pro", "kinetic-bold", "zhs-elite"], "caption": "marker-highlight", "transition": "wipeleft", "sound": "news-stinger", "pace": "fast"},
    "comparison": {"themes": ["swiss-modern", "bento-grid", "esports-elite"], "caption": "dual-tone", "transition": "slideleft", "sound": "clean-digital", "pace": "medium-fast"},
    "benchmark": {"themes": ["hud-interface", "tech-blueprint", "newsroom-pro"], "caption": "karaoke", "transition": "wipeleft", "sound": "cyber-synth", "pace": "medium-fast"},
    "unboxing": {"themes": ["luxury-black", "minimal-white", "liquid-glass"], "caption": "floating-words", "transition": "dissolve", "sound": "luxury-soft", "pace": "calm"},
    "tips-tricks": {"themes": ["kinetic-bold", "dynamic-gradient", "retro-pixel"], "caption": "word-pop", "transition": "slideup", "sound": "clean-digital", "pace": "fast"},
    "documentary": {"themes": ["documentary-pro", "aaa-cinematic", "editorial"], "caption": "cinematic-subtitle", "transition": "fadeblack", "sound": "documentary-warm", "pace": "calm"},
    "talking-head": {"themes": ["zhs-elite", "mint", "liquid-glass"], "caption": "highlight-pill", "transition": "cut", "sound": "clean-digital", "pace": "medium"},
    "screen-recording": {"themes": ["dark-terminal", "spatial-ui", "tech-blueprint"], "caption": "sliding-mask", "transition": "cut", "sound": "minimal-click", "pace": "steady"},
    "mixed-footage": {"themes": ["zhs-elite", "bento-grid", "dynamic-gradient"], "caption": "dual-tone", "transition": "dissolve", "sound": "clean-digital", "pace": "medium"},
}


def detect_category(transcript: str) -> str:
    low = transcript.lower()
    if any(k in low for k in ("fps", "gpu", "cpu", "benchmark", "র‍্যাম", "গ্রাফিক্স")):
        return "benchmark"
    if any(k in low for k in ("game", "গেম", "gaming", "esports", "pubg", "valorant", "fps")):
        return "pc-gaming"
    if any(k in low for k in ("code", "কোড", "python", "javascript", "api", "ffmpeg")):
        return "coding"
    if any(k in low for k in ("unbox", "আনবক্স", "বক্স")):
        return "unboxing"
    if any(k in low for k in ("vs", "বনাম", "তুলনা", "compare")):
        return "comparison"
    if any(k in low for k in ("news", "খবর", "আপডেট", "launch")):
        return "tech-news"
    if any(k in low for k in ("phone", "ফোন", "camera", "ক্যামেরা", "battery", "ব্যাটারি")):
        return "smartphone-review"
    if any(k in low for k in ("ai", "gpt", "gemini", "claude", "মডেল")):
        return "ai"
    return "talking-head"


def recommend_designs(
    transcript: str = "",
    category: str | None = None,
    footage_type: str = "talking_head",
) -> dict[str, Any]:
    """Return 3 complete, overridable design stack recommendations for any tech/gaming video."""
    cat = category if category in CONTENT_CATEGORIES else detect_category(transcript)
    spec = CONTENT_CATEGORIES[cat]
    recommendations = [
        {
            "rank": i + 1,
            "theme": theme_id,
            "captionStyle": spec["caption"],
            "transition": spec["transition"],
            "soundProfile": spec["sound"],
            "pace": spec["pace"],
            "graphicDensity": "high" if cat in ("benchmark", "gaming-highlights", "tech-news") else "balanced",
            "colorTreatment": "preserve-highlights-natural" if footage_type in ("mobile_monitor", "screen_recording") else "theme-cinematic",
        }
        for i, theme_id in enumerate(spec["themes"])
    ]
    return {
        "detected_category": cat,
        "footage_type": footage_type,
        "recommendations": recommendations,
        "override_note": "Any module (theme, captionStyle, transition, soundProfile, layout) can be overridden independently.",
    }
