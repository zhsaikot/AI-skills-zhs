---
name: bangla-reels
description: Edit Bengali tech and gaming videos in 16:9 and 9:16, including YouTube Shorts with ZHS Reel Studio v3 (30 modular themes including 20 distinct flagship/premium design systems, 15 Bengali-safe caption styles, 28 tech & gaming infographic components, 10 separated engines, Auto Design Mode, HDR-to-SDR grading, audio ducking, QC report, and interactive Design Gallery). Use for Bangla or Banglish requests such as reel edit koro, আগের স্টাইলে বানাও, or caption design বদলাও.
license: MIT
metadata:
  version: "3.5.0"
  author: "MD. Ziaul Hasan"
  domain: "ZHS Reel Studio — Universal Tech & Gaming Reels"
---

# ZHS Reel Studio (Bangla Reels v3)

Respond in concise conversational Bengali unless requested otherwise. Always preserve original footage and work in a dedicated per-video job folder. Preserve all existing themes and projects; keep **Mint** as the default theme unless overridden by creator memory or user choice.

## Web development and tech first

Default to tech and web development for this creator. Keep code, terminal output, browser previews and cursor actions readable. Treat gaming as a separate topic. Before sourcing logos check [the shared library](references/library.md). Reuse ZHS Video Assets/Logos from the selected local or synced Drive workspace as arena.assets for new jobs. Respect explicit project paths. Use the web folders for tools, frameworks and databases. Do not request a logo already present there.

## Find assets first

Follow [asset sourcing and Drive](references/sources.md) before requesting assets. Keep the creator's own screen recording as the primary visual. For game-specific cutaways use their local selects and connected Drive game folder, then authorized online sources. Use the automatic logo lookup and search official sources for misses. Ask only for the remaining essential items with timestamps. Respect offline projects.

## Gaming and spoken products

Read [Arena](references/arena.md) first for gaming, benchmarks, logos and speech-driven graphics. On fresh gaming jobs use arena and its kinetic captions. Review the actual transcript for app, brand, game and hardware names. Register missing names and Bengali aliases, run assets, complete the sourcing checks above, and tell the creator in Bengali which files are missing, the exact timestamps and what will be generated. Use existing authorized artwork first. Preview both formats while waiting. Confirm uncertain product names. Do not fill the same moment with duplicate cards.

## Formats and art direction

Read [dual-format production](references/dual.md) for raw inputs, reference analysis, tagged B-roll and rendering. Use look=studio on other new jobs unless directed otherwise. Respect existing designs on revisions. For both formats run render with --aspect both --preview, inspect each layout, correct framing and render --aspect both to a fresh destination. Check each output independently.

## Motion storyboard (optional)

For reference-driven hooks and motion edits read [motion beats](references/motion.md).
Pick a few meaningful words from the final, proofread captions. Use motionBeats and
per-clip pushIn when framing permits. Use visual cutaways for real demonstrations.
Keep existing cuts and audio for design-only edits. Review storyboard.json and
render the hook before polishing. Check against actual speech, faces and HUD elements.

## Quick Commands (`scripts/zhs_reel.py`)

```bash
python3 scripts/zhs_reel.py doctor
python3 scripts/zhs_reel.py themes
python3 scripts/zhs_reel.py auto-design --category pc-gaming --footage facecam_gameplay
python3 scripts/zhs_reel.py layout input.mp4 --safe-zone reels [--subject talking_head]
python3 scripts/zhs_reel.py analyze input.mp4 --out edl.json [--transcribe]
python3 scripts/zhs_reel.py validate project.json
python3 scripts/zhs_reel.py migrate project-v1.json project-v2.json
python3 scripts/zhs_reel.py render project.json export-v01 [--resume] [--gpu] [--before-after]
python3 scripts/zhs_reel.py memory
```

Legacy v1 fallback remains preserved at `scripts/reel.py`.

## Modular Engines (`src/zhs_reel_studio/`)

1. **Theme Engine** (`themes.py`) — 30 validated themes (10 preserved + 20 new distinct architectures).
2. **Layout Engine** (`layout.py`) — adaptive framing across 10 footage types with frame clutter scoring.
3. **Caption Engine** (`caption_engine.py`) — 15 Bengali-Unicode-safe caption styles (never breaks conjuncts).
4. **Animation Engine** (`animation_engine.py`) — easing curves, spring overshoot, mask wipes, glow control.
5. **Infographic Engine** (`infographic_engine.py`) — 28 reusable tech & gaming components (never fabricates data).
6. **Transition Engine** (`transition_engine.py`) — 10 pacing-matched FFmpeg transition presets.
7. **Sound Design Engine** (`sound_engine.py`) — 10 audio profiles with ducking & loudness checks.
8. **Color Grading Engine** (`color.py`) — SDR/HDR/HLG/PQ detection, adaptive tone mapping, exposure probe.
9. **Branding Engine** (`branding_engine.py`) — configurable creator watermark & handle identity.
10. **Content Analysis & Auto Design** (`analysis.py`, `auto_design.py`) — recommends 3 tailored design stacks for any of 20 tech/gaming categories, with manual override at every level.

## Full Delivery Package (After Every Edit)

After finishing any video edit, always deliver the complete upload-ready package tailored strictly to that video:
- **Video & Editable Files:** `1080×1920` (portrait) or `1920×1080` (wide) `reel.mp4` per requested format, `captions.srt`, `review.jpg`, `before_after.jpg`, `qc_report.json`, and portable `timeline.json`/`titles.ass`.
- **YouTube Shorts Copy:** 3 high-CTR Title options, SEO Description (with `[link]` placeholder when applicable), and comma-separated Tags.
- **Instagram Reels Copy:** Engaging Bengali caption + relevant hashtags grounded only in what the video actually shows and says.
- **Premium Thumbnail** Generate a video-specific, high-contrast cover for each requested aspect ratio (recompose titles and portrait for landscape) using `generate_image` (or layered fallback if Bengali text needs correction via `Hind Siliguri` + `libass`): dark obsidian backdrop (`#071019`), glowing theme accent (Mint `#53FFB7` default), tilted frameless app/game UI card derived from the video's real footage, bold compact Bengali hook, and creator portrait cutout preserving exact likeness from local/Drive portrait references. Keep portraits and raw footage strictly outside the public Git repo.

## References & Interactive Preview

- `gallery/index.html` — Interactive Design Gallery (compare, grayscale check, backdrop switcher, custom JSON export)
- `editor/` — React + TypeScript + Vite Live Visual Design Editor
- `references/design-systems.md` — all layout architectures and day-by-day expansion guide
- `references/components.md` — motion-graphics & infographic component reference
- `references/color-audio.md` — HDR tone-mapping and audio engineering targets
- `references/remotion-evaluation.md` — Remotion vs FFmpeg licensing/dependency decision
- `references/roadmap.md` — technical audit and fixed bugs
- `references/troubleshooting.md` — Windows-first setup and diagnostics
