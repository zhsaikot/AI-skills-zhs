# Changelog — ZHS Reel Studio (`bangla-reels`)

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
