# ZHS Reel Studio — Technical Audit & Prioritized Roadmap

## Confirmed Bugs Fixed in v2.0.0

| ID | Area | Issue in v1 (`scripts/reel.py`) | Fix in v2 (`src/zhs_reel_studio/`) |
|---|---|---|---|
| **BUG-01** | Portability | `out/timeline.json` copied raw relative paths pointing to the original job folder | `paths.rewrite_project_paths()` rewrites all media/theme paths relative to `out_dir` in POSIX format |
| **BUG-02** | Audio fades | Fixed `afade=t=out:st=d-.018` could misalign on very short clips | `audio.py` clamps fade durations relative to clip duration |
| **BUG-03** | Validation | Missing keys threw raw `KeyError` / loose caption bounds | `schema.py` validates v1 & v2 projects and themes with actionable errors + formal JSON Schemas |
| **BUG-04** | Typography | Naive char-count width heuristic clipped/padded Bengali conjuncts | `fonts.py` uses Pillow/FreeType actual rendered width measurement with safe cluster wrapping |
| **BUG-05** | Framing | Fixed `(ih-oh)*0.39` crop broke landscape/off-center subjects | `color.py` adds rotation detection, `focusX`/`focusY`, and `contain_blur` framing |
| **BUG-06** | Diagnostics | No FFmpeg filter/encoder probe or GPU fallback | `env.py` adds `doctor()` command and hardware encoder fallback (`libx264` safe default) |
| **BUG-07** | Audio mix | Music/SFX not resampled before `amix`; no ducking or clipping probe | `audio.py` resamples to 48kHz stereo, adds sidechain ducking + `volumedetect` clipping check |
| **BUG-08** | Reliability | Always re-encoded all shots; failed if output dir existed | `renderer.py` adds content-hashed shot cache in `.cache/` and `--resume` |
| **BUG-09** | QA | Basic duration assert only | `qc.py` outputs structured `qc_report.json` |

## Prioritized Phases

- **Phase 1 (Complete):** Audit, modular `src/zhs_reel_studio/` package, portability fixes, JSON schemas, `doctor`, 10 themes, regression tests.
- **Phase 2 (Complete):** Real FreeType Bengali caption engine, keyword highlight, vocabulary dictionary, safe zones, SRT/ASS/JSON exports.
- **Phase 3 (Complete):** All 15 configurable motion-graphics components + content-based selector.
- **Phase 4 (Complete):** SDR/HDR/HLG/PQ color science, exposure probe, before/after comparison, audio ducking & QC.
- **Phase 5 (Complete):** Smart analysis (silence detect, lazy Faster-Whisper + Silero VAD, filler/repeat/hook scoring, EDL) + local creator memory outside repo.
- **Phase 6 (Complete):** React + TypeScript + Vite live visual design editor (`editor/`).
