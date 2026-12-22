<p align="center">
  <img src="../../../assets/banners/youtube-video-polish.svg" alt="YouTube Video Polish Skill" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Category-YouTube%20Video%20Polish-EF4444?style=flat-square" alt="YouTube Video Polish" />
  <img src="https://img.shields.io/badge/Channels-Any%20YouTube%20Channel-F59E0B?style=flat-square" alt="Any YouTube Channel" />
  <img src="https://img.shields.io/badge/Version-1.1.0-8B5CF6?style=flat-square" alt="Version 1.1.0" />
</p>

# YouTube Video Polish Skill

A reusable, channel-agnostic **polish layer** skill for refining YouTube videos and long-form clips for **any channel** — improving presentation quality **without** replacing or breaking your existing editing and upload workflow.

## Workflow at a glance

```mermaid
flowchart LR
    A["1. Inspect Existing<br/>Workflow &amp; Brand"] --> B["2. Clean Cuts<br/>&amp; Subtle Pacing"]
    B --> C["3. Captions &amp; Audio<br/>(-14 LUFS)"]
    C --> D["4. Branded Outro<br/>&amp; Pre-Upload QC"]
```

## What it does

- Works for **any YouTube channel or niche** (education, podcasts, tech, documentary, commentary, long-form clips, etc.).
- Preserves your channel's existing brand identity, source selection, narrative order, speaker identity, naming conventions, and target duration.
- Improves presentation quality through cleaner cuts, accurate & readable captions, balanced speech loudness (`-14 LUFS` / `-1.0 dBTP` target), subtle visual polish, chapter-timestamp checks, and an optional 5–8s branded subscribe outro respecting YouTube's End Screen safe zone.
- Keeps existing export settings and YouTube upload automation completely untouched.

## Included files

- `SKILL.md` — full preservation rules, inspection checklist, caption/visual/audio polish standards, branded outro guidance, and QA checklist.
- `references/ffmpeg-polish-recipes.md` — optional, non-destructive FFmpeg commands (`loudnorm`, denoising, mobile-safe captions, fade, outro concat).
- `examples/polish-brief-and-qc.md` — reusable channel polish brief and pre-upload QC scorecard.

## Quick install

```bash
# GitHub CLI (v2.90.0+)
gh skill install zhsaikot/AI-skills-zhs youtube-video-polish --agent claude-code
# Other agents: antigravity | gemini-cli | cursor | github-copilot | codex
```

- **Global:** Copy `youtube-video-polish/` to `~/.gemini/config/skills/` (or run `install.bat` / `install.ps1` / `install.sh` from the repo root).
- **Project-local:** Copy `youtube-video-polish/` to `.agents/skills/`.
