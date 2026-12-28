---
name: bangla-reels
description: Edit Bengali tech reels and YouTube Shorts with ZHS Reel Studio v2 (1080x1920 vertical, Bangla word captions, 15 animated motion-graphics components, 10 themes, HDR-to-SDR grading, audio ducking, QC report, and React live visual editor). Use for Bangla or Banglish requests such as reel edit koro, আগের স্টাইলে বানাও, or caption design বদলাও.
license: MIT
metadata:
  version: "2.0.0"
  author: "MD. Ziaul Hasan"
  domain: "ZHS Reel Studio — Bengali Tech Reels & Shorts"
---

# ZHS Reel Studio (Bangla Reels v2)

Respond in concise conversational Bengali unless requested otherwise. Always preserve original footage and work in a dedicated per-video job folder. Use **Mint** as the default theme unless changed by creator memory or user request.

## Quick Commands (`scripts/zhs_reel.py`)

```bash
python3 scripts/zhs_reel.py doctor
python3 scripts/zhs_reel.py themes
python3 scripts/zhs_reel.py analyze input.mp4 --out edl.json [--transcribe]
python3 scripts/zhs_reel.py validate project.json
python3 scripts/zhs_reel.py migrate project-v1.json project-v2.json
python3 scripts/zhs_reel.py render project.json export-v01 [--resume] [--gpu] [--before-after]
python3 scripts/zhs_reel.py memory
```

Legacy v1 fallback remains preserved at `scripts/reel.py` for full backward compatibility.

## Core Workflow

1. **Diagnostics & Analysis**: Run `doctor` if environment status is unknown. Inspect source streams, detect silences, transcribe Bengali word timestamps lazily via Faster-Whisper + Silero VAD, flag fillers/bad takes, and generate a reviewable `edl.json`. Never fabricate words or alter meaning.
2. **Editorial Cut**: Lead with the strongest genuine hook. Tighten dead air and retakes with frame-accurate cuts (`round((out-in)*fps)/fps`) and selective `1.05–1.12` punch-ins while preserving lip sync and screen details.
3. **Design & Graphics**: Apply one of the 10 modular themes (`mint` default) from `themes/`. Render accurate Bengali word-by-word captions (`assets/fonts/Hind.ttf`, real FreeType measurement, platform safe zones) and select restrained components from the 15 motion-graphics templates based on spoken content.
4. **Color, Audio & QC**: Detect SDR/HDR/HLG/PQ automatically, apply adaptive `zscale` + `mobius` tone-mapping to protect monitor highlights, clean voice audio with `highpass` + `afftdn` + `loudnorm`, duck optional music bed, export `reel.mp4`, `captions.srt`, `captions.json`, `titles.ass`, portable `timeline.json`, `review.jpg`, and `qc_report.json`.
5. **Revisions & Memory**: Never overwrite previous theme/project versions; create sibling version files (`v02`, etc.). Store approved personal preferences only in local `~/.zhs-reel-studio/memory.json` (never commit personal media or credentials).

## References

- `references/editing.md` — v1/v2 project format and revision rules
- `references/roadmap.md` — technical audit, fixed bugs, and phased roadmap
- `references/components.md` — all 15 motion-graphics components
- `references/color-audio.md` — color science, HDR tone mapping, and audio targets
- `references/remotion-evaluation.md` — Remotion vs FFmpeg licensing/dependency decision
- `references/troubleshooting.md` — Windows-first setup, venv, GPU fallback, and diagnostics
