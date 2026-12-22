---
name: youtube-video-polish
description: Polishes YouTube videos and long-form clips for any channel without breaking the existing workflow. Use when refining cuts, pacing, captions, visual clarity, audio balance, and a branded subscribe ending while preserving the channel's identity, duration target, and upload pipeline.
license: MIT
metadata:
  version: "1.1.0"
  author: "MD. Ziaul Hasan"
  domain: "YouTube Video Post-Production"
---

# YouTube Video Polish Skill

## Mission

Improve the presentation quality of any YouTube video or clipping workflow without redesigning or replacing it.

A typical workflow looks like:
1. Source or record the main video content (or select compelling sections from longer source videos).
2. Edit and assemble the target format (e.g., 10–30 minute long-form videos, tutorials, podcasts, essays, commentary, or clipped highlights).
3. Prepare the existing upload package and publish to YouTube using the project's current process.

This skill is a **polish layer**, not a new production pipeline. Keep the current source discovery, clip-selection logic, target duration, naming conventions, export settings, metadata process, and upload automation unless the user explicitly asks to change them.

## Non-negotiable preservation rules

- First inspect the project, current scripts, prompts, configuration, editing templates, and one or more recent channel outputs if available.
- Treat the channel's existing output as the style reference. Do not invent a new visual identity.
- Do not replace, delete, rename, or rewrite working automation just to add visual polish.
- Make the smallest compatible changes. Prefer an optional post-processing stage or reusable editing preset.
- Keep the selected source content, speaker identity, original meaning, and narrative order intact.
- Preserve the project's target duration (whether long-form, mid-form, or custom) unless the user explicitly requests a change.
- Do not convert the output into a completely different format (e.g., turning a long-form video into a Short, compilation, or reaction video) unless asked.
- Do not add an unrequested intro, logo animation, narrator, commentary, jokes, or unrelated stock footage.
- Do not change the channel name, logo, brand colours, or fonts if these are already defined in project assets.
- If a proposed change could affect clip selection, duration, upload behaviour, or publishing, preserve the current behaviour and report the optional improvement instead of silently changing it.

## Phase 1 — Inspect before editing

1. Locate the current source-video discovery, recording, or selection workflow.
2. Locate the exact point where the video is assembled and exported.
3. Identify the current video editor/library/toolchain and its supported filters, transitions, caption format, and export options.
4. Inspect available channel branding assets (name, logo/avatar, colours, fonts, tagline), previous exports, thumbnails, and caption files.
5. If the target YouTube channel or reference videos can be accessed, review at least three recent uploads and note:
   - typical framing and aspect ratio;
   - visual look, colour tone, and pacing;
   - existing caption style and placement;
   - whether music or sound effects are already used;
   - how the video currently ends.
6. If the channel or sample videos cannot be accessed, do not pretend to have inspected them. Use the existing project output as the reference and choose restrained, neutral enhancements.
7. Write a short change plan before modifying the workflow. Identify exactly which stage will be enhanced and which stages will remain untouched.

## Phase 2 — Clip integrity and pacing

The core content remains the main attraction.

- Preserve the original context. Do not remove a sentence fragment, key explanation, question, answer, or reveal in a way that changes meaning.
- Use clean cuts at natural speech, scene, or topic boundaries.
- Remove only genuine dead air, accidental blank frames, duplicated material, or clearly irrelevant gaps when doing so does not damage the speaker's delivery.
- Avoid excessive jump cuts, rapid zooms, flashy transitions, or artificial motion unless that is already the channel's established style.
- Use a simple hard cut by default. Use a short dissolve only when it naturally connects two different scenes; do not add transitions to every cut.
- Keep the speaker's voice continuous and natural. Never create abrupt audio gaps or cut consonants at edit points.
- Do not change playback speed to force a target duration. Do not pitch-shift the speaker.
- Keep selected segments in their existing order unless the current workflow already reorders them or the user explicitly requests a new structure.
- Do not insert unrelated B-roll. If the existing workflow already uses relevant supporting visuals, retain that behaviour and ensure each visual matches the narration.

## Phase 3 — Professional captions

Captions should improve readability without overwhelming the original video.

### Caption content
- Generate captions from the actual audio or a verified transcript.
- Preserve the speaker's exact meaning and wording. Do not paraphrase, summarise, or rewrite spoken lines.
- Correct obvious transcription errors only when the audio clearly confirms the correction.
- Preserve proper nouns, technical/scientific terms, numbers, units, names, and specialist vocabulary carefully.
- Never invent missing words. If speech is unclear, use the project's existing uncertainty convention or omit the uncertain fragment rather than guessing.
- Synchronise captions closely with speech. Avoid captions appearing early or lingering after the line has ended.

### Caption appearance
- Use a clean, modern, highly readable sans-serif font already available in the project. If no project font is defined, use a neutral bold sans-serif.
- Use white or near-white text with a subtle dark outline or soft shadow for contrast.
- Highlight only a small number of important keywords using one restrained accent colour drawn from existing channel branding. If no brand colour is defined, use a subtle neutral accent (e.g., warm yellow or cyan) consistently; do not introduce a rainbow palette.
- Prefer short phrase-based caption blocks, usually one or two lines. Break at natural phrase boundaries.
- Keep line lengths comfortable on mobile. Avoid covering faces, important objects, subtitles already embedded in the source, or critical on-screen information.
- Place captions consistently in the lower safe area, high enough to avoid YouTube player controls and interface overlays. Adjust if the source already contains subtitles.
- Use modest fade/pop animation only if supported by the existing editing stack. Keep animation subtle and consistent.
- Do not use loud word-by-word bouncing captions, oversized emoji, random stickers, or meme effects unless the channel's existing videos clearly use them.
- Never place captions over the final subscribe card in a way that makes either unreadable.

## Phase 4 — Visual polish

Apply enhancements only where they improve clarity and stay faithful to the channel's style.

- Preserve the source aspect ratio and resolution. Do not crop or stretch the video unexpectedly.
- Keep the source's natural colour and contrast. Avoid heavy cinematic grading, oversaturation, artificial HDR, or aggressive sharpening.
- If the footage is static for a long stretch, use a very subtle digital push-in or reframing only when it does not reduce quality or crop important details.
- Avoid repeated zoom pulses. Motion should be occasional, slow, and nearly invisible.
- Use smooth transitions sparingly; clean cuts are preferred for educational, documentary, interview, podcast, and explanatory content.
- Do not add stock footage, images, maps, charts, or generated visuals unless the existing workflow already supports them and they are directly relevant to the spoken content.
- Do not add a watermark or new logo unless the project already includes approved channel branding assets.

## Phase 5 — Audio polish

- Keep original speech as the dominant audio at all times.
- Reduce distracting background noise only when the tool can do so without creating metallic, watery, or robotic voice artefacts.
- Maintain consistent perceived speech loudness across the full video. As a neutral YouTube target (when the project has no preset), aim for approximately **-14 LUFS integrated loudness** with **-1.0 dBTP true peak** to avoid aggressive platform attenuation or clipping.
- If background music is already part of the workflow, keep it subtle beneath speech and use licensed or otherwise authorised music only.
- Do not add music merely for the sake of adding music. Silence or original ambience is acceptable.
- Duck music automatically under speech if the existing toolchain supports reliable sidechain/volume automation.
- Use sound effects sparingly, only for meaningful transitions or section changes. Avoid random whooshes, impacts, or cinematic booms.
- Check for clipping, sudden loudness jumps, missing audio, and abrupt endings before export.

## Phase 6 — Branded subscribe ending

Add a short, clean subscribe ending to the end of the finished video (if requested or compatible with the channel's style).

- Use the target channel's actual name and approved logo/avatar from project assets (or ask the user if none is provided).
- If no logo asset exists, use a clean text-based end card featuring the channel's name.
- Show a clear **Subscribe** call-to-action with a tasteful YouTube-style subscribe button treatment.
- Keep the ending approximately 5–8 seconds. Do not add a long intro or interrupt the main content with repeated subscribe prompts.
- Use a subtle fade or gentle scale animation; avoid flashy explosions, loud sound effects, or distracting movement.
- Keep the background consistent with the video and channel identity (neutral dark, light, or matching brand gradient).
- Keep the end card uncluttered: channel name, subscribe call-to-action, and optionally one short brand tagline provided by the project or user.
- Do not fabricate a clickable YouTube subscribe button inside the rendered video. It is a visual call-to-action only. If the existing upload process supports YouTube end screens, preserve or configure those separately without breaking current upload automation.
- **YouTube End Screen safe zone:** Reserve clean visual space (typically in the final 5–20 seconds) so baked-in text, captions, or subscribe graphics do not collide with YouTube's interactive End Screen video/subscribe cards.
- Ensure the end card is included exactly once and is not accidentally inserted between source segments.

## Phase 7 — Export and workflow compatibility

- Reuse the project's existing resolution, frame rate, codec, container, audio format, and export naming convention.
- Do not silently lower quality, change aspect ratio, or change export settings.
- Preserve platform-appropriate framing (16:9 for standard long-form YouTube videos, or the project's configured format).
- **Chapter markers & timestamps:** If dead-air cuts or an added outro change the total runtime noticeably, flag any YouTube description chapter timestamps that need re-syncing rather than leaving them misaligned.
- Keep all intermediate files in the project's existing working directories and follow its cleanup rules.
- Do not overwrite source videos or original project files.
- If the editing stack supports a separate final-render stage, add polish there rather than modifying the source-selection stage.
- Keep the existing YouTube upload mechanism, credentials, OAuth flow, privacy settings, scheduling, title/description/tags, and thumbnail handling untouched.
- Never expose, print, log, or commit API keys, OAuth tokens, cookies, passwords, or other credentials.

## Phase 8 — Quality-control pass

Before marking the video ready or allowing the existing upload automation to proceed, verify:

1. Runtime matches the workflow's intended target duration.
2. The beginning and ending of every selected segment are complete and contextually correct.
3. No speech is clipped, duplicated, distorted, or out of sync.
4. Captions are accurate, readable, correctly timed, and inside the safe area.
5. Important faces, diagrams, text, and objects are not hidden by captions or effects.
6. Cuts and transitions are clean and not distracting.
7. Audio has no clipping, sudden level changes, or distracting music.
8. Subscribe end card (if used) appears once at the end and is readable.
9. Export dimensions, frame rate, and audio stream match the existing project settings.
10. The original upload workflow still functions as before.

If any check fails, fix the issue and re-check the affected section. If the project cannot validate a condition automatically, state that it needs a visual/audio review instead of claiming it passed.

## Implementation safety

- Inspect existing code before editing.
- Do not assume a specific editor or library. Use the tools already installed in the project.
- Do not install a new dependency or switch editing frameworks unless necessary and explicitly approved.
- Make changes in a reversible way. Keep backups or use version control before touching working files.
- Test on one representative clip or a short preview before processing the full video.
- Compare the preview with a recent upload from the same channel. The result should feel like the same channel, only cleaner and more polished.
- Do not publish a test render publicly. Use the project's existing review or draft mechanism if one exists.

## Completion report

After applying this skill, report briefly:
- which files or stages were changed;
- what visual/audio/caption improvements were applied;
- confirmation that source selection, target duration, and upload automation were preserved;
- export location and validation results;
- any item that still needs human review.

Do not claim that a video was uploaded unless the existing upload tool confirms success.

## Reference files

Load only when relevant to the task:
- `references/ffmpeg-polish-recipes.md` — optional, non-destructive FFmpeg reference commands (`loudnorm`, gentle denoising, mobile-safe captions, subtle fade, outro concat). Use only if FFmpeg is already available in the project.
- `examples/polish-brief-and-qc.md` — reusable channel polish brief and pre-upload QC scorecard.
