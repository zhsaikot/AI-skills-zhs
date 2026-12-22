# YouTube Polish Intake Brief & Pre-Upload QC

Copy and fill in the relevant fields before polishing a video or updating a channel's editing preset. Leave unknown items blank rather than guessing.

## 1. Channel & Video Brief

| Field | Value |
|---|---|
| Channel Name & Handle | |
| Content Type | (e.g., tutorial, podcast, documentary, commentary, clipped highlight) |
| Target Duration | (preserve existing project target) |
| Source Aspect Ratio / Resolution / FPS | (e.g., `16:9`, `1920x1080`, `30fps`) |
| Brand Font & Accent Color | (for captions & end card; default neutral if undefined) |
| Logo / Avatar Asset Path | |
| End Card Tagline (optional) | (1 short line, or blank) |
| Existing Toolchain / Scripts | (e.g., FFmpeg, DaVinci, Premiere, Python script) |
| Existing Upload Pipeline | (manual / API script — **do not alter**) |
| Description Chapters Present? | Yes / No (flag timestamp shifts if dead air is trimmed) |

## 2. Requested Polish Scope

- [ ] Clean cuts / dead-air trimming (preserving meaning & natural cadence)
- [ ] Synced readable captions (mobile-safe lower area)
- [ ] Gentle audio cleanup & loudness normalization (`~ -14 LUFS`, `-1.0 dBTP`)
- [ ] Subtle visual clarity / occasional slow push-in (no flashy zooms)
- [ ] Single 5–8s branded subscribe outro (respecting YouTube End Screen safe zone)

## 3. Pre-Upload QC Scorecard

| # | Check | Status (`PASS` / `FAIL` / `MANUAL REVIEW`) | Notes |
|---|---|---|---|
| 1 | Runtime matches intended target duration | | |
| 2 | Opening & closing segments have full context | | |
| 3 | No clipped, duplicated, or out-of-sync speech | | |
| 4 | Captions accurate, readable, properly timed & safe-area positioned | | |
| 5 | Faces, text, diagrams & source subtitles unobstructed | | |
| 6 | Cuts/transitions feel natural & restrained | | |
| 7 | Loudness consistent, no clipping or overpowering music | | |
| 8 | Branded outro appears once & respects End Screen zone | | |
| 9 | Resolution, fps, codec & audio specs match existing pipeline | | |
| 10 | Chapter timestamps updated (if runtime shifted) | | |
| 11 | Original source files untouched & upload automation preserved | | |
