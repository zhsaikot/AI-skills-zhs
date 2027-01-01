# Dual-format production

Run from the skill directory. Keep all jobs, media and drafts outside the public repository. Use fresh directories for each revision.

## Start from footage or an existing timeline

Choose one input. Supply an authorized local reference if you have one.

```sh
python scripts/zhs_reel.py direct raw.mp4 draft --transcript words.json --reference example.mp4 --auto-titles
python scripts/zhs_reel.py direct edit.json draft2 --category pc-gaming --auto-titles
```

- Raw mode accepts the word-timed JSON from the analysis step, e.g. `{"segments":[{"words":[{"start":0.15,"end":0.66,"word":"GPU"}]}]}`. Omit --transcript to use optional faster-whisper (CPU, Bengali, small model, initial model download may be needed). Use a hand-timed project for silent gameplay.
- Raw mode keeps the continuous take at 30 fps, groups captions into short phrases and splits shots near phrase starts. Review transcription, retakes and dead air. If cutting time, retime captions and graphics to the edited timeline before planning. For a 60 fps job set fps in the project and verify shot boundaries.
- Project mode preserves the cuts and selects a fresh design. For a layout-only revision skip direct and edit a copy of the project. Existing theme, look and caption style are replaced by direct in the draft.
- Read direction.json for recommendations, matches and measurements. A reference contributes approximate brightness, saturated hue and large visual changes sampled at 4 fps over up to 90 seconds. Camera movement can count as a change. No font identification, sound extraction or exact edit reconstruction. Save style.json for future jobs by setting theme to its path and copying look and captionStyle to the project.
- --auto-titles uses literal acronyms, compact values like 120FPS and project keywords such as `"keywords":["গেমিং","ব্যাটারি"]`. Review names and units. Manual motion beats suppress automatic titles.

## Match local visuals to speech

Add this field to a timed project before running direct. Paths are relative to the project.

```json
"broll": [{"source":"clips/gpu.mp4","in":0.5,"tags":["GPU","গ্রাফিক্স"]}]
```

Each tag matches when all its tokens occur in words starting within the shot. The planner prefers more matching tags, uses a sufficiently long asset once, and writes a zero-based brollIndex. The cutaway covers that shot and keeps the original voice. Split long shots before matching. Set allowBroll to false on a protected shot or set visual manually. Remove brollIndex to undo a match. No media is sourced online. Never imply unrelated gameplay is a measured benchmark.

## Art direction

Select look in project.json or on individual FeatureCard graphics. Use studio for theme-selected layouts across all 30 themes. Older projects default to classic. Open gallery/index.html for animated sketches. Judge final typography on rendered frames.

| Look | Use | Composition |
| --- | --- | --- |
| folio | product review, software tutorial | restrained numbered title and divider |
| signal | esports, action highlights | angular index, contrasting motion marks |
| orbit | AI features, creator tools | compact waveform and layered panel |
| broadcast | launch news, patch notes | section badge and accent rule |
| cinema | story, game reveal | open title with a fine accent line |
| metric | FPS, specs, timing | large value with stepped bars |

Keep one focal point. Use a single main family and reserve a second for a meaningful change. Confirm units and comparisons from the footage. Protect faces, inventory, minimaps, screen labels and crosshairs. Use contain_blur for a full interface across opposing aspect ratios. Choose cover only after checking crop.

Example project fields for a left-side game menu and a title on the right in widescreen

```json
{
  "aspectRatio": "16:9",
  "look": "studio",
  "wideLayout": {"captionX":960,"captionY":880,"captionSize":66,"cardWidth":700},
  "graphics": [
    {"type":"FeatureCard","start":0.2,"end":1.8,"tag":"DISPLAY","title":"120 Hz",
     "look":"metric","wide":{"x":1050,"y":110,"width":700}}
  ]
}
```

## Review and deliver

```sh
python scripts/zhs_reel.py render draft/project.json proof --aspect both --preview
python scripts/zhs_reel.py render draft/project.json final --aspect both --before-after
```

Inspect proof/9x16 and proof/16x9. Each has shots.json and one half-size JPEG per shot at its midpoint. Brief titles may fall outside these samples. Review the hook, transitions, caption sync, music and any clipping in motion too. Correct the draft before delivery. Check both final QC reports and inspect each reel.mp4. For one output pass --aspect 16:9 or --aspect 9:16. Without the flag the project aspectRatio applies, falling back to portrait. Use the CLI for delivery.
