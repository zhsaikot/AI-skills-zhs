# Twelve motion designs for web and tech videos

Open [the interactive gallery](../gallery/scenes.html) locally. Pick a scene, toggle 16:9 or 9:16 and drag the time slider. All numbers and names in that page are illustrative. Scenes are native Canvas motion graphics. Perspective, glow and shading simulate physical depth. They do not reconstruct 3D hardware, track a moving speaker or execute code.

## Editing workflow

Use Python with Playwright installed and a Chrome or Chromium binary. Run `python -m pip install playwright` in the editing environment if needed. Set CHROME_BIN to the executable if detection fails. Use the existing FFmpeg, fonts and audio setup. Require the HTML engine for design review. The ASS fallback displays simple titles.

1. Proofread the edited transcript and review actual screens. Match statements with their evidence. Use the logo library for product names. Gather code excerpts, UI screenshots and verified measurements from the supplied material. Leave unsupported claims out.
2. Run direct on raw video with word timings or on an edited project. It picks scenes by caption wording, known logos and supplied data. Manual cards, graphics and motion beats take precedence. A repeated automatic scene has a six-second cooldown. The resulting draft contains editable graphics with fixed times and autoScenes disabled to avoid duplicate routing.
3. Review direction.json → scenes.selected and scenes.needs. Fill gaps before final delivery. A precise code sample, benchmark series, bundle composition or network trace may be necessary. For raw drafts needing data, add sceneInputs to the draft and set autoScenes true for a new pass. Remove generated entries you intend to replace. Use autoScenes=false before direct to skip selection. Old render-only jobs keep their existing timelines unless autoScenes=true.
4. Check both proof directories, including scenes.json and shots.json. Each shot preview samples its midpoint. Scrub the final video too. Keep commands, menus, faces, errors and cursor actions clear. Check overlay_engine and QC for each output.

```sh
python scripts/zhs_reel.py direct job/project.json draft
python scripts/zhs_reel.py render draft/project.json proofs --aspect both --engine html --preview
python scripts/zhs_reel.py render draft/project.json final --aspect both --engine html
```

## Inputs by design

| ID | Type | Trigger and evidence |
|---|---|---|
| 01 | FloatingBrowser | Website or responsive demo. Add image and mobile screenshots for the real site. Without them it draws an illustrative landscape. |
| 02 | CinematicCode | Code or function. Supply a short code string, optional verified output. |
| 03 | SwissGrid | CSS Grid. Shows a moving tile and cursor. |
| 04 | ClayAPI | API or endpoint. A stylized envelope travels between a laptop and a server. |
| 05 | HoloLogo | Matched local logo, image and title. Set side to left or right for landscape. |
| 06 | ExplodedCPU | CPU or processor. Illustrative layer separation only. Supply three optional labels. |
| 07 | LayeredType | Spoken emphasis. Short title and optional transparent presenter cutout between words. |
| 08 | InkFlow | Architecture or client/server. Supply three optional labels in flow order. |
| 09 | EditorialTrend | Growth or build time. Supply 2–100 equally spaced values, unit and title. |
| 10 | GlassCompare | Comparison. Supply two values, two labels and a common unit. Explicit before/after pairs such as “আগে ৮০০ ms এখন ৪০০ ms” can also be read from captions. |
| 11 | BundleRing | Bundle composition. Supply 2–5 nonnegative values in one unit and labels. Slices show shares of the sum. |
| 12 | NetworkTrace | Loading phases. Provide 2–5 durations in values, matching labels and starts offsets in the same unit. |

## Editable fields

sceneInputs uses one-based caption numbers. Set an entry to false to skip that caption. Supply type to choose a design explicitly. Direct graphics entries use the same type names with absolute start and end seconds. Image paths are local and relative to the job, using PNG, JPEG or WebP. Use short snippets and concise labels.

Example only, replace figures with verified values

```json
{
  "autoScenes": true,
  "sceneInputs": {
    "1": {"image":"site.png","mobile":"phone.png","title":"Site preview"},
    "3": {"code":"const sum = (a, b) => a + b","duration":2},
    "5": false,
    "7": {"type":"GlassCompare","values":[800,400],"labels":["Before","After"],"unit":" ms"},
    "9": {"type":"NetworkTrace","values":[30,80],"starts":[0,30],"labels":["DNS","TLS"],"unit":"ms"}
  }
}
```
