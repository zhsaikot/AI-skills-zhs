# Prompt Starters — `youtube-video-polish`

Ready-to-paste prompts for **ChatGPT, Claude Web, Gemini Web**, and CLI coding agents.

> **Tip for Web AI users:** Attach `SKILL.md` (and `references/ffmpeg-polish-recipes.md` if using FFmpeg) in a new chat, then paste one of the prompts below.

---

### 1. Non-Destructive Polish Plan for an Existing Channel
```text
Use the youtube-video-polish skill. Inspect my current video editing workflow and recent uploads for [Channel Name / URL or describe your style]. Create a minimal polish plan covering cuts, captions, audio loudness, subtle visual clarity, and a branded subscribe outro — without replacing my working automation or changing my target duration.
```

### 2. Mobile-Safe Captions Specification & Review
```text
Use the youtube-video-polish skill. Review my transcript/SRT captions for accuracy, proper nouns, natural 1–2 line phrase breaks, timing, and mobile-safe placement that avoids YouTube player controls and existing on-screen text. Recommend restrained typography and a single accent color matching my channel branding.
```

### 3. Audio Polish & `-14 LUFS` FFmpeg Recipe
```text
Use the youtube-video-polish skill. Give me safe, non-destructive two-pass FFmpeg commands to normalize my edited YouTube video to approximately -14 LUFS / -1.0 dBTP true peak, apply gentle background noise cleanup only if needed, and keep original video quality intact (preview clip first).
```

### 4. Branded 5–8s Subscribe Outro (End Screen Safe)
```text
Use the youtube-video-polish skill. Design an uncluttered 5–8 second branded subscribe end card for [Channel Name] (brand colors: [colors], tagline: [optional line]). Reserve clean space for YouTube's interactive End Screen cards in the final 5–20 seconds so nothing overlaps or looks cluttered.
```

### 5. Pre-Upload Quality-Control Check
```text
Use the youtube-video-polish skill. Run through the pre-upload QC scorecard for my final render [share runtime, export specs, captions status, and whether description chapters exist]. Flag anything needing human audio/visual review and confirm whether chapter timestamps shifted after dead-air cuts.
```
