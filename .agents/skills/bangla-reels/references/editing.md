# Project format and revisions

Use a new folder per video. Keep project.json and its versions together in that folder. Files use UTF-8. Media paths may be absolute or relative to the project file. Use forward slashes on Windows. The bundled project is a timing example for the original Pixel recording only. It deliberately excludes personal media.

- source is one narrated video file. For multiple sources, first prepare a synced master.
- clips is a playback-ordered array. in and out are original seconds, visual is an optional alternate picture start on the same video, zoom defaults to 1. Duration is round((out-in)*fps)/fps. Use full video frame lengths. Visual footage must last for the clip. Preserve lip sync on talking heads.
- captions and cards are measured on the FINAL timeline. Map each source word to the sum of preceding rounded durations plus its source timestamp minus the clip's in. Review at normal speed. Caption format is [start,end,"first",secondStart,"second",thirdStart,"third"]. Use one to four words, never break Bengali clusters. One non-overlapping card row is [start,end,"TAG","short title"]. Split long lines. Use [] for no cards.
- Set hdr to "auto" for tagged HLG or PQ, false for SDR. Check screen and sky highlights against source. mint uses the previously preferred Pixel HLG grade. Test higher hdrNpl for bright HDR screens. Avoid applying HDR conversion twice. Use fps 30 or native 60. The output is vertical 1080x1920 H.264 with AAC.
- music, pop and whoosh take local filenames or null. Music loops. Cue files should be tight one-shots with onset near zero. Defaults are gain adjustments in dB, not loudness targets. Measure final peaks and listen. For Ziaul's previous sound palette check Downloads/short28 for music-39s-0b7fb39552ce.wav (bed), music-3s-934cb5eb4c60.wav (pop) and music-2s-62cbd5e285b0.wav (swish). Use only when available and appropriate. These private files are outside the package.

## Render from PowerShell

Set $skill to the folder containing this SKILL.md. Example for the personal install, from the job directory

~~~powershell
$skill = "$HOME/.gemini/config/skills/bangla-reels"
python3 "$skill/scripts/reel.py" ./project.json ./export-v01
~~~

The output directory must be new. For preview copy the project beside the original, shorten clips and trim caption and card times to fit. Use a separate output name. The renderer creates reel.mp4, captions.srt, titles.ass, review.jpg and snapshots of the timeline and theme. Edit the original project or a sibling version. Relative paths in timeline.json still refer to the original job folder. Edit the JSON to regenerate ASS. The SRT is phrase-level and the baked captions highlight each word.

## Change design without changing editorial decisions

Use theme "mint" or "sunset" by name. To customize, copy themes/mint.json beside the job as brand-v02.json and set theme in a sibling project-v02.json to "brand-v02.json". Keep other fields unchanged. Reuse the new theme for later jobs by referencing its full path. If explicitly requested as a personal default, save a named theme in the loaded skill's themes folder and update its project.json theme. Keep previous versions.

Colors are #RRGGBB. opacity ranges from 0 to 1. Coordinates are pixels. captionX/Y center the panel. cardX/Y position its top left. Smaller Y moves upward. Check that the panel and moving text stay within the viewport. font must be an installed family or present in assets/fonts. Keep the Bengali font license. slideMs controls the entrance. Switch cards or highlight to false to hide them. Adjust musicDb and sfxDb separately. For structural changes like a new icon style or two-line captions, copy scripts/reel.py with assets and themes into a versioned skill fork and edit script(), then test a sample. Avoid changing the shared renderer for one reel.
