# Rich HTML/SVG Infographic Library (ZHS Reel Studio v4)

ZHS Reel Studio v4 adds a deterministic **Playwright + headless Chromium** overlay engine (`src/zhs_reel_studio/motion_renderer.py`, `src/zhs_reel_studio/html_templates.py`) that composites lossless alpha-channel PNG sequences over video via FFmpeg `overlay`.

- **Zero license fees:** Uses local Chrome/Chromium + Playwright (no Remotion commercial license).
- **Offline Bengali shaping:** Loads bundled OFL **Hind Siliguri** (`400 / 600 / 700`) via local `@font-face` (`assets/fonts/`). Complex Bengali conjuncts (`ক্ষ`, `জ্ঞ`, `ক্ত`, `শ্র`, `ন্ত`) shape accurately via Chromium HarfBuzz.
- **Fast sparse-hold caching:** Enter/data-reveal animations render at full FPS; static hold plateaus reuse a single crisp PNG frame in an `ffconcat` manifest; exit animates at full FPS. Cached per content hash under `.cache/overlays/`.
- **Automatic fallback:** When Chromium/Playwright is missing, `overlayEngine: "auto"` falls back cleanly to the lightweight ASS/libass engine (`graphics.py` / `infographic_engine.py`).

## Data Integrity Rule

Never fabricate statistics, benchmarks, specs, prices, or ratings. Only visualize values explicitly provided by the user, transcript, or verified source. Always include `"source"` when displaying benchmark or market figures.

## High-Impact Components & Minimal JSON Specs

| Type | Best For | Key Fields |
|---|---|---|
| `BenchmarkChart` | FPS, speed, render tests | `title`, `unit`, `bars: [{label, value}]`, `source` |
| `LineChart` | Trends, battery drain, thermals | `title`, `labels: []`, `series: [{name, values: []}]`, `source` |
| `DonutGauge` | Scores, efficiency, battery % | `title`, `percent`, `label`, `metrics: [[k, v]]` |
| `SpecBento` | Hardware/phone specs grid | `title`, `specs: [{label, value, icon}]` |
| `ProductComparison` / `VsScreen` | Head-to-head review | `leftName`, `rightName`, `rows: [{label, left, right, winner}]` |
| `ProsCons` | Verdict summary | `title`, `pros: []`, `cons: []` |
| `FlowDiagram` | Workflow / AI pipeline | `title`, `nodes: [{title, subtitle, icon}]` |
| `TimelineViz` | Roadmap / video outline | `title`, `steps: [{time, title, detail}]` |
| `CodeBlock` | Tutorials & dev videos | `filename`, `code`, `highlightLines: [2, 4]` |
| `TerminalAnimation` | CLI commands | `tag`, `command`, `outputs: []` |
| `AiPromptViz` | AI tool demos | `model`, `prompt`, `response` |
| `LowerThird` | Speaker/topic intro | `tag`, `title`, `subtitle`, `handle` |
| `ChapterCard` | Section divider (16:9 / 9:16) | `number`, `tag`, `title`, `subtitle` |
| `ScreenCallout` / `AnimatedArrow` | Highlight UI area | `x`, `y`, `width`, `height`, `title`, `dimBackground` |
| `PriceReveal` / `StatHero` | Price / headline stat | `tag`, `value`, `oldValue`, `label`, `source` |
| `RatingCard` | Review verdict | `score`, `outOf`, `tag`, `title` |
| `EndScreen` | YouTube 16:9 End Screen | `channelName`, `tagline`, `handle`, `showGuides` |

### Supported `slot` Values
- **16:9 Landscape:** `center`, `top_left`, `top_right`, `bottom_left`, `side_right`
- **9:16 Vertical:** `top`, `center`, `bottom`

### Standalone Preview CLI
```bash
python3 scripts/zhs_reel.py render-graphic spec.json preview.png --theme mint --format landscape
python3 scripts/zhs_reel.py render-graphic spec.json preview.mp4 --theme mint --format vertical --fps 30
```
