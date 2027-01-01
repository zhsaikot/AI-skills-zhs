# Arena production guide

Use Python, FFmpeg with libass and the movie filter, and Pillow (python -m pip install Pillow). Keep assets and footage in the job directory. Copy [arena.json](arena.json) there, replace the illustrative captions and cuts with actual word timings, and point source at the local video. Never treat example FPS as benchmark evidence.

Follow [the source checklist](sources.md) for automatic logo downloads, the connected Drive folder and online fallback.

## Before requesting anything

1. Review the actual edited words. Check spellings of apps, games and products, including names unknown to the built-in dictionary. Ask about ambiguous terms. Add each relevant product under arena.brands. Use the exact English display name, an aliases list of Bengali or alternate pronunciations, an optional short English label, and a file name. Register a product cutout the same way. Use transparent PNG or WebP, ideally square 512 px or larger. Use a dedicated folder. File stems with underscores or hyphens register space-separated names automatically.
2. Look for artwork the creator already provided or authorized. Avoid asking for logos already available. Keep all user files local. For demonstrations ask for the specific screen recording or gameplay only if it is missing. For a benchmark ask for the measured result and capture when absent. Use the existing tagged broll workflow in dual.md for clips.
3. Run the check below. Report missing files together in Bengali with timestamps, intended use and preferred dimensions. State which artwork is generated internally. A cue must match an edited caption word. The checker cannot discover every unknown brand by itself.
4. Proof both ratios. A question mark marks a missing image during preview. Supply it and resume, or remove that brand cue by revising the edit with the creator. Final render requires all matched files. Verify timing against speech, safe areas, Bengali shaping, menus, faces and scoreboards before delivery.

```sh
python scripts/zhs_reel.py assets job/project.json
python scripts/zhs_reel.py render job/project.json job/proof --aspect both --preview
python scripts/zhs_reel.py render job/project.json job/final --aspect both
```

## Editing controls

- Add `"arena": {}` to a timed project to activate. The direct command enables it for gaming, benchmark or matching content. Remove the field to restore classic captions on render. Set arena.autoLogos to false to disable downloads. Use a separate directory for assets next to the project. Direct keeps paths relative to the original job.
- Check assets.md and assets.json in each output. The assets command prints the same inventory without rendering. An existing manual graphic takes precedence. Check manual motion beats separately. A midpoint proof can miss brief cues.
- The controller uses game and gameplay words. Numeric statistics require digits and a supported unit such as FPS, Hz, ms, GB or %. The dial is decorative. It shows the spoken number without inferring progress or quality.
- hold and cooldown are seconds. Set wideSide to left or right. Adjust captionY and wideCaptionY in output pixels. Arena uses bold outlined text, a two-line rhythm and a moving lime highlight. Product art is composed locally. Use short Latin product names on badges and Bengali for the spoken captions. Preserve the original audio and use a separate test job for fictional text.
