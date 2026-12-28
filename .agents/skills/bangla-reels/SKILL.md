---
name: bangla-reels
description: Edit Bengali tech reels and YouTube Shorts from local footage, create Bangla word captions, clean narration, grade HDR screens, or revise a saved reel design. Use for Bangla or Banglish requests such as reel edit koro, আগের স্টাইলে বানাও, or caption design বদলাও.
license: MIT
metadata:
  version: "1.0.0"
  author: "MD. Ziaul Hasan"
  domain: "Bengali Tech Reels & Shorts Post-Production"
---

# Bangla Reels

Respond in concise conversational Bengali unless requested otherwise. Work in a writable project folder. Locate this skill from the loaded SKILL.md. Resolve scripts and bundled themes relative to it. Use Python 3.10+ and FFmpeg with libass, zscale and libx264. On this Windows computer try python3 first. The script also detects OmniGet's ffmpeg.exe and ffprobe.exe.

## New reel

1. Identify the selected source. Preserve it. Inspect rotation, transfer, streams and runtime using ffprobe. Watch the footage and listen to the full narration using available media tools. For a local audio copy use `ffmpeg -n -i input.mp4 -vn -ac 1 -ar 16000 speech.wav`. If direct listening is unavailable use an available local Bengali ASR with word timestamps, e.g. `whisper speech.wav --language bn --task transcribe --word_timestamps True --output_format json` when installed and configured. Avoid sending media to new external services without permission. If neither listening nor transcription is available, request a timed transcript and continue visual prep. Never fabricate words.
2. Find pauses with `ffmpeg -i input.mp4 -vn -af silencedetect=n=-36dB:d=0.16 -f null -`. Treat these as candidates. Remove false starts, duplicate takes, dead air and distracting background speech. Keep consonants and natural breathing room. Lead with proof of the result under the strongest genuine statement. Tighten without changing meaning. Aim for 20–45 seconds when appropriate. Use 1.05–1.12 punch-ins selectively and normal framing between. Keep screen text and faces visible. For off-center or landscape subjects adapt crop coordinates in a project-local copy of the script or prepare a reframed source first.
3. Copy project.json into the job folder. Replace ALL sample content. Read references/editing.md for timing, themes, rendering and revisions. Manually proofread spoken Bengali, preserve colloquial wording and natural English tech terms. Cross-check model names against screen and user corrections. For the Mile & Monsoon example the name is GPT-6.3 Astra. Never carry it into unrelated projects.
4. Use brief contextual callouts for features, comparisons, steps and numbers. Keep cards away from faces, device UI and captions. Use clean short original or licensed cues and an instrumental bed if available. Inspect sound assets, trim leading silence, keep music under narration. If missing, render voice-only and disclose omissions. Add original music through an available authorized generator when requested. No mandatory third-party APIs.
5. Render a short representative preview first when testing a design. Then finish the full export unless preview only was requested. Inspect review.jpg and full-size frames, listen through joins and ending, verify spelling, timing, face clearance, color, audio and duration. Correct issues and rerender in a new directory. Deliver links to the MP4, Bengali SRT and editable project. Mention uncertain words, missing assets or checks honestly. Never publish automatically.

## Design requests

For design-only changes read references/editing.md. Reuse the existing project timeline, retaining cuts, sound and wording unless the user changes them. For a thumbnail request use an actual frame and any supplied portrait as references, preserve likeness, use one compact Bengali hook and matching accent, and keep thumbnail separate from the video.
