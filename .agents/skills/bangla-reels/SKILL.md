---
name: bangla-reels
description: Edit Bengali tech, web development, and gaming videos in 9:16, 16:9, and 4K with ZHS Reel Studio v4 (Playwright HTML/SVG animated infographics, 30 modular themes, 15 Bengali-safe caption styles, Dual Studio, Arena, shared logo library, motionBeats, multi-source cuts, chapters.txt, End Screen safe zones, HDR-to-SDR grading, audio ducking, and QC). Use for Bangla or Banglish requests such as reel edit koro, long video edit koro, infographic dao, or আগের স্টাইলে বানাও.
license: MIT
metadata:
  version: "4.1.0"
  author: "MD. Ziaul Hasan"
  domain: "ZHS Reel Studio — Tech, Web Dev & Gaming (9:16 / 16:9 / 4K)"
---

# ZHS Reel Studio (Bangla Reels v4.1)

Respond in concise conversational Bengali unless requested otherwise. Always preserve original raw footage and work in a dedicated per-video job folder. Preserve all 30 existing themes and v1/v2/v3.5 projects; keep **Mint** (`#53FFB7`) as the default theme unless overridden by creator memory or user choice. Never fabricate benchmarks, prices, specs, or ratings.

## Context-aware motion design

Read [12 motion designs](references/context-scenes.md) on new edits. Use direct for automatic selection. For web and tech jobs inspect footage and captions together, populate sceneInputs with real code, logo images, cutouts, UI screenshots and confirmed chart data as needed. Resolve scenes.needs in direction.json without inventing figures. Use --engine html and review both layouts when requested. Preserve hand-timed revisions.

## Web development and tech first

Default to tech and web development for this creator. Keep code, terminal output, browser previews and cursor actions readable. Treat gaming as a separate topic. Before sourcing logos check [the shared library](references/library.md). Reuse `ZHS Video Assets/Logos` from the selected local or synced Drive workspace as `arena.assets` for new jobs. Respect explicit project paths. Use the web folders for tools, frameworks and databases. Do not request a logo already present there.

## Find assets first

Follow [asset sourcing and Drive](references/sources.md) before requesting assets. Keep the creator's own screen recording as the primary visual. For game-specific cutaways use their local selects and connected Drive game folder, then authorized online sources. Use the automatic logo lookup and search official sources for misses. Ask only for the remaining essential items with timestamps. Respect offline projects.

## Gaming and spoken products (Arena)

Read [Arena](references/arena.md) first for gaming, benchmarks, logos and speech-driven graphics. On fresh gaming jobs use `arena` and its kinetic captions. Review the actual transcript for app, brand, game and hardware names, register missing names and Bengali aliases, run `assets`, and preview both formats while waiting.

## Formats, long-form & art direction

Read [dual-format production](references/dual.md) for raw inputs, reference analysis, tagged B-roll and `--aspect both --preview`. Read [long-form YouTube guide](references/longform.md) for `16:9` / `4K` multi-source edits, `chapters.txt`, `-14.0 LUFS / -1.0 dBTP` loudness, webcam `pip`, and YouTube Studio End Screen safe zones. Read [motion beats](references/motion.md) for word-anchored `motionBeats` and per-clip `pushIn`.

## Rich HTML/SVG Infographics (v4.0)

Read [HTML/SVG infographics](references/infographics.md) for Playwright + headless Chromium transparent overlays (`BenchmarkChart`, `LineChart`, `DonutGauge`, `SpecBento`, `ProductComparison`, `ProsCons`, `FlowDiagram`, `TimelineViz`, `CodeBlock`, `TerminalAnimation`, `AiPromptViz`, `LowerThird`, `ChapterCard`, `ScreenCallout`, `PriceReveal`, `RatingCard`, `SocialCTA`, `EndScreen`) rendered offline with bundled **Hind Siliguri (400/600/700)** HarfBuzz Bengali shaping and sparse-hold caching. Automatic fallback to ASS/libass when Chromium/Playwright is unavailable.

## Quick Commands (`scripts/zhs_reel.py`)

```bash
python3 scripts/zhs_reel.py doctor
python3 scripts/zhs_reel.py init-library "ZHS Video Assets"
python3 scripts/zhs_reel.py assets job/project.json [--offline]
python3 scripts/zhs_reel.py direct raw.mp4 draft --transcript words.json --auto-titles
python3 scripts/zhs_reel.py render-graphic spec.json preview.mp4 --theme mint --format landscape
python3 scripts/zhs_reel.py chapters project.json --out chapters.txt
python3 scripts/zhs_reel.py render project.json proof --aspect both --preview
python3 scripts/zhs_reel.py render project.json export-draft --draft --preview-sec 30
python3 scripts/zhs_reel.py render project.json export-v01 [--aspect 9:16|16:9|both] [--resume] [--gpu] [--before-after] [--engine auto|html|ass]
```

Legacy v1 fallback remains preserved at `scripts/reel.py`.

## Full Delivery Package (After Every Edit)

- **Video & Editable Files:** `1080×1920` (portrait) or `1920×1080`/`4K` (wide) `reel.mp4` per requested format, `captions.srt`, `chapters.txt` (when chapters exist), `metadata_template.json`, `storyboard.json`, `review.jpg`, `before_after.jpg`, `qc_report.json`, and portable `timeline.json`/`titles.ass`.
- **Platform Copy:** YouTube Title (3 options) / Description (with verified timestamps) / Tags, plus Instagram caption & hashtags for vertical Reels.
- **Premium Thumbnail:** Video-specific high-contrast cover per requested aspect ratio using `generate_image` with saved local/Drive creator portrait references (kept strictly outside Git).

## References & Interactive Preview

- `references/library.md`, `references/sources.md`, `references/arena.md`, `references/dual.md`, `references/motion.md`
- `references/infographics.md`, `references/longform.md`, `references/design-systems.md`, `references/components.md`, `references/color-audio.md`, `references/remotion-evaluation.md`, `references/roadmap.md`, `references/troubleshooting.md`
- `gallery/index.html` — Interactive Design Gallery
- `editor/` — React + TypeScript + Vite Live Visual Design Editor
