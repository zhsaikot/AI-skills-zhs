<p align="center">
  <img src="../../../assets/banners/bangla-reels.svg" alt="Bangla Reels Skill" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Category-Bengali%20Tech%20Reels-10B981?style=flat-square" alt="Bengali Tech Reels" />
  <img src="https://img.shields.io/badge/Format-16x9%20and%209x16-0EA5E9?style=flat-square" alt="Landscape and portrait" />
  <img src="https://img.shields.io/badge/Default%20Theme-Mint-53FFB7?style=flat-square&amp;labelColor=091019" alt="Mint Default Theme" />
  <img src="https://img.shields.io/badge/Version-4.1.0-8B5CF6?style=flat-square" alt="Version 4.1.0" />
</p>

# Bangla Reels Skill

Edit **Bengali tech and gaming videos** (`1920×1080` and `1080×1920`) from local footage using a non-destructive, editable, versioned workflow — complete with word-by-word Bangla captions, animated tech callout cards, natural HDR-to-SDR screen grading, voice cleanup, and reusable themes.

## Context motion 4.1

Open [the local motion gallery](gallery/scenes.html) to compare all twelve designs in portrait and landscape. Follow the [editing guide](references/context-scenes.md) to select scenes from the transcript and review the evidence needed for charts.

## Web development and tech library 3.5

[Create a shared logo library](references/library.md) for frameworks, languages, databases, tools and infrastructure. Run `python scripts/zhs_reel.py init-library "ZHS Video Assets"` and use its printed settings in new projects.

## Asset sourcing 3.4

[Logo downloads and game footage from local or synced Drive folders](references/sources.md). Missing supported logos are fetched automatically for Arena jobs. Use `arena.autoLogos=false` to stay offline.

## Arena 3.3

[Gaming, logo cues and Bengali captions](references/arena.md) · [Starter project](references/arena.json)

![Original gaming cue](gallery/gamepad.png)

## Studio 3.2

[Production guide](references/dual.md) · [Design gallery](gallery/index.html)

Start from raw footage with word timings or an edited timeline. Create an editable direction draft, preview each shot and export both formats from the same cut.

```sh
python scripts/zhs_reel.py direct project.json draft --auto-titles
python scripts/zhs_reel.py render draft/project.json proof --aspect both --preview
python scripts/zhs_reel.py render draft/project.json final --aspect both --before-after
```

## Workflow at a glance

```mermaid
flowchart LR
    A["1. Inspect Video &amp;<br/>Transcribe Bangla"] --> B["2. Strongest Hook &amp;<br/>Pause / Retake Cuts"]
    B --> C["3. Mint Theme, Word<br/>Captions &amp; Cards"]
    C --> D["4. HDR Grade, Audio<br/>&amp; 1080×1920 Export"]
```

## What it does

- **Preserves original footage**: works in a dedicated per-video job folder with editable `project.json` and versioned theme configs.
- **Bengali word-by-word captions**: renders crisp Bengali conjuncts (`shaping=complex` with bundled `Hind Siliguri`) and highlights each spoken word in the active theme accent.
- **Non-destructive cuts & pacing**: detects silence candidates, removes false starts and dead air, leads with the strongest hook, and applies selective `1.05–1.12×` punch-in framing.
- **Natural HDR-to-SDR screen grading**: uses `zscale` + `mobius` tone-mapping to eliminate monitor glare and overexposure while keeping colors natural.
- **Voice clarity & subtle SFX/music**: high-pass, light FFT denoising, gentle 3 kHz presence boost, EBU R128 loudness normalization (`-15 LUFS`), limiter, and optional music bed / pop / whoosh cues.
- **Versioned themes**: ships with **Mint** (`#53FFB7`, default) and **Sunset** (`#FFBB66`). Design revisions create sibling theme/project versions without overwriting previous designs.

## Requirements

- **Python 3.10+**
- **FFmpeg & FFprobe** built with `libass`, `zscale` (`libzimg`), and `libx264`
- **Pillow** for Arena logo validation and artwork (`python -m pip install Pillow`)
- Optional: local Bengali ASR (`faster-whisper` or `whisper`) when direct audio listening is unavailable

## Included files

- `SKILL.md` — full editing workflow, caption rules, HDR grading, audio cleanup, and revision rules.
- `references/editing.md` — project JSON schema, timeline math, themes, rendering, and non-destructive revision guide.
- `scripts/reel.py` — automated `1080×1920` renderer outputting `reel.mp4`, `captions.srt`, `titles.ass`, `review.jpg`, `theme.json`, and `timeline.json`.
- `project.json` — sample project configuration using the default `mint` theme (replace with your own footage and timing).
- `themes/mint.json` & `themes/sunset.json` — built-in reusable theme configurations.
- `assets/fonts/Hind.ttf` & `assets/fonts/OFL.txt` — bundled Hind Siliguri Bengali font and SIL Open Font License.

## Quick install

```bash
# GitHub CLI (v2.90.0+)
gh skill install zhsaikot/AI-skills-zhs bangla-reels --agent antigravity
# Other agents: gemini-cli | claude-code | cursor | github-copilot | codex
```

- **Global:** Copy `bangla-reels/` to `~/.gemini/config/skills/` (or run `install.bat` / `install.ps1` / `install.sh` from the repo root).
- **Project-local:** Copy `bangla-reels/` to `.agents/skills/`.
