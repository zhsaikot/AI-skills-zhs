# Changelog — ZHS Reel Studio (`bangla-reels`)

## [4.1.0]

- Added twelve Canvas motion designs and a seekable, two-format gallery.
- Added caption-based scene routing to direct, explicit sceneInputs and missing-data reports.
- Included HTML graphics in shot proofs and composited subtitles above full-frame motion scenes.

## [4.0.0] - 2027-01-01

### Added (merged cleanly on top of 3.5.0)
- **Broadcast-grade HTML/SVG Infographic Engine (`html_templates.py`, `motion_renderer.py`)**: Playwright + headless Chromium alpha-channel PNG overlays composited via FFmpeg `overlay` with sparse-hold caching and content-hash reuse (zero Remotion license fees; automatic fallback to ASS/libass; `--engine auto|html|ass`).
- **Offline Bengali font hierarchy**: bundled OFL `HindSiliguri-Regular.ttf` (400) and `HindSiliguri-SemiBold.ttf` (600) alongside `Hind.ttf` (700) for HarfBuzz shaping.
- **18+ rich data-viz & editorial infographic templates**: `BenchmarkChart`, `LineChart`, `DonutGauge`, `SpecBento`, `ProductComparison`/`VsScreen`, `ProsCons`, `FlowDiagram`, `TimelineViz`, `CodeBlock`, `TerminalAnimation`, `AiPromptViz`, `LowerThird`, `ChapterCard`, `ScreenCallout`/`AnimatedArrow`, `PriceReveal`, `RatingCard`, `KeyboardShortcut`, `FpsCounter`, `SocialCTA`, and safe-zone-compliant `EndScreen`.
- **Long-Form YouTube Pipeline (`longform.py`)**: `format: "landscape"` (`1920×1080` & `3840×2160` 4K), `24/25/30/50/60` FPS, multi-source `clips[].source`, `chapters[]` validation & `chapters.txt` export, collision-free `ChapterCard` bumpers, optional webcam `pip`, `-14.0 LUFS / -1.0 dBTP` defaults for widescreen, `metadata_template.json`, `--draft`, `--preview-sec`, `render-graphic`, and `chapters` CLI commands.
- **Chromium/Playwright diagnostics** inside `doctor()` (`html_motion_engine`).
- New references: `references/infographics.md` and `references/longform.md`, plus showcase previews in `gallery/`.

### Preserved from 3.5.0
- Dual-format `--aspect 9:16|16:9|both`, `--preview` (`shots.json`), `direct`, `motionBeats` (`storyboard.json`), `pushIn`, `Arena` mode, `init-library`, `assets` (`--offline`), `gameFootage`, and final-frame-preserving mux.

## [3.5.0]

- Preserve raster fallback when the optional SVG converter is missing or incompatible.

- Added a reusable categorized logo library, web tool pronunciation matching and optional Devicon rendering.
- Added light backgrounds for dark artwork. Existing flat asset folders remain supported.

## [3.4.0]

- Added local-first Arena logo resolution, downloaded image checks, source records and offline controls.
- Added ordered game recording folders, including synced Drive, and a shot-level list of gaps.
- Added host instructions for connected Drive and verified online fallback before asking for missing media.
- Validate source configuration before reading files; flag corrupt or transparent local logos without overwriting them.
- Apply caption vocabulary corrections to logo cues, B-roll matching and automatic titles.
- Added real multi-cue Arena portrait/landscape render tests.
- Preserve every frame when muxing already duration-bounded narration and video; avoid intermittent final-frame truncation.

## [3.3.0]

- Added Arena controller illustration, numeric dials, artwork from local PNG/WebP files and stacked Bengali caption animation.
- Added edited word timing, alias matching, a missing-file report and proof placeholders.

## [3.2.0]

- Added portrait and landscape rendering, per-shot proof images and independent wide placement.
- Added six animated FeatureCard treatments, theme-based selection and ratio controls in the gallery.
- Added direct for raw footage or timed projects with optional local reference measurements, keyword titles and tagged cutaways.

## [3.1.0]

- Optional word-anchored impact and rail titles, resolved storyboard.json and overlap warnings.
- Per-clip eased background push-in independent of ASS captions, with cache invalidation.
- Motion titles share caption vocabulary correction, and title width is checked during validation before creating a render output.
- See [motion guide](references/motion.md) for an editable tech and gaming example.

## [3.0.0] - 2026-12-28

### Added
- **20 genuinely distinct premium design systems** (`liquid-glass`, `spatial-ui`, `kinetic-bold`, `neon-matrix`, `esports-elite`, `aaa-cinematic`, `hud-interface`, `swiss-modern`, `luxury-black`, `tech-blueprint`, `bento-grid`, `newsroom-pro`, `retro-pixel`, `holographic`, `minimal-white`, `dark-terminal`, `manga-impact`, `documentary-pro`, `dynamic-gradient`, `zhs-elite`) — **30 total themes** preserving all 10 existing designs.
- **10 cleanly separated modular engines**: `animation_engine.py`, `caption_engine.py`, `infographic_engine.py`, `transition_engine.py`, `sound_engine.py`, `branding_engine.py`, `auto_design.py`, `layout.py`, `color.py`, `themes.py`.
- **15 independent Bengali-Unicode-safe caption styles** (`karaoke`, `word-pop`, `highlight-pill`, `kinetic-stack`, `cinematic-subtitle`, `sliding-mask`, `floating-words`, `bounce-caption`, `outline-fill`, `dual-tone`, `typewriter`, `spotlight`, `marker-highlight`, `giant-keyword`, `gradient-sweep`).
- **28 reusable tech & gaming infographic components** (`infographic_engine.py`) with zero fabricated data.
- **Intelligent Auto Design Mode** (`auto_design.py` + `zhs_reel.py auto-design` CLI) returning 3 overridable design stacks across 20 content categories.
- **Adaptive layout** supporting all 10 footage types (`layout.py`).
- **Interactive local Design Gallery** (`gallery/index.html`) + rendered color & grayscale proof sheets (`flagships-preview.jpg`, `flagships-grayscale.jpg`, `designs-20-preview.jpg`, `designs-20-grayscale.jpg`).
- **Full Delivery Package workflow** in `SKILL.md`: every completed reel edit includes YouTube Shorts Title/Description/Tags, Instagram Reels Caption/Hashtags, and a video-specific premium `9:16` AI-generated thumbnail using local/Drive creator portrait references (kept strictly outside Git).

### Fixed
- Expanded `mask_wipe` clip bounds in `animation_engine.py` so `Swiss Modern` card text is never clipped.
- Set crisp `\bord0\shad0` ink rendering on light-panel `marker-highlight` captions (`Swiss Modern`, `Minimal White`).

## [2.1.0] - 2026-12-28

### Added
- **8 distinct caption layout systems** (`pill-highlight`, `split-badge`, `underline-clean`, `bold-box`, `editorial-rule`, `glass-stroke`, `neon-terminal`, `cinema-bar`) and **9 info-card architectures** (`numbered-underline`, `pill-badge`, `minimal-chip`, `sticker-bold`, `editorial-header`, `glass-frame`, `terminal-brackets`, `cinema-lower`, `midnight-rail`) in `graphics.py`.
- Unique visual layout tokens assigned to all 8 v2 themes while preserving legacy `mint.json` & `sunset.json`.
- **Smart video-aware placement optimizer** (`layout.py` + `zhs_reel.py layout` CLI) using edge/contrast density scoring and platform safe zones.
- Plug-and-play expansion guide (`references/design-systems.md`) and updated `assets/banners/themes-preview.jpg`.

## [2.0.0] - 2026-12-28

### Added
- Modular Python package `src/zhs_reel_studio/` (`env`, `paths`, `schema`, `fonts`, `themes`, `graphics`, `color`, `audio`, `analysis`, `memory`, `qc`, `renderer`).
- Unified CLI `scripts/zhs_reel.py` (`doctor`, `themes`, `validate`, `migrate`, `analyze`, `render`, `memory`).
- Formal JSON Schemas: `schemas/project.schema.json` and `schemas/theme.schema.json`.
- 10 independently editable themes (preserving `mint` as default and `sunset`).
- 15 configurable motion-graphics components rendered cleanly via ASS/libass.
- Real FreeType/Pillow Bengali font measurement and safe cluster wrapping (`fonts.py`).
- SDR/HDR/HLG/PQ color detection, adaptive tone mapping, exposure probe, and `--before-after` frame export.
- Sidechain audio ducking, 48kHz stereo resampling, and `volumedetect` clipping analysis.
- Incremental shot caching in `.cache/` with `--resume` support and automated `qc_report.json`.
- Lazy Faster-Whisper + Silero VAD analysis hooks, filler/repeat flags, hook scorer, and reviewable EDL export.
- Local-only personal creator memory (`~/.zhs-reel-studio/memory.json`).
- Live Visual Design Editor source (`editor/`: React + TypeScript + Vite).
- Automated regression test suite (`tests/test_studio.py`) including real FFmpeg end-to-end rendering.
- Technical references (`roadmap.md`, `components.md`, `color-audio.md`, `remotion-evaluation.md`, `troubleshooting.md`).

### Fixed
- **BUG-01**: `timeline.json` now rewrites relative media/theme paths relative to `out_dir` for true portability.
- **BUG-02**: Clamped short-clip audio fade durations safely.
- **BUG-03**: Added explicit schema validation for projects and themes.
- **BUG-04**: Replaced naive Bengali width heuristic with FreeType measurement.
- **BUG-05**: Added rotation-aware landscape/portrait framing (`focusX`/`focusY`, `contain_blur`).

## [1.0.0] - 2026-12-28
- Initial `bangla-reels` skill import with `scripts/reel.py`, `mint` and `sunset` themes, and bundled `Hind Siliguri` font.
