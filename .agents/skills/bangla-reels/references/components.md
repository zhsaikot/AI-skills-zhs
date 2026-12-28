# Motion Graphics Components (15)

All components live in `src/zhs_reel_studio/graphics.py`, are rendered cleanly via ASS/libass (`1080×1920`), and inherit tokens from the active theme JSON.

1. `HookTitle` — High-impact opening title with accent bar (`tag`, `title`).
2. `FeatureCard` — Numbered callout with animated progress underline (`tag`, `title`, optional `number`).
3. `StatCounter` — Big metric display with animated secondary bar (`value`, `label`).
4. `ComparisonCard` — Side-by-side A vs B cards (`leftLabel`, `leftValue`, `rightLabel`, `rightValue`).
5. `StepIndicator` — Segmented step bar (`step`, `total`, `title`).
6. `TechLogoReveal` — Monogram badge + tool/model reveal (`badge`, `tag`, `title`).
7. `PriceTag` — Highlighted price / free callout (`price`, `note`).
8. `CodeBlock` — Dark monospace terminal/code card (`tag`, `code`).
9. `ScreenHighlight` — Outlined focus box over UI/code (`x`, `y`, `width`, `height`, `title`).
10. `AnimatedArrow` — Sliding accent pointer (`x`, `y`, `title`).
11. `ProgressBar` — Subtle top reel progress indicator.
12. `BeforeAfter` — Dual before/after visual card.
13. `WarningCard` — Amber/red alert callout (`severity`: `"warn"` | `"error"`).
14. `SocialCTA` — Compact subscribe/follow banner (`title`, `handle`).
15. `EndCard` — Clean closing card (`tag`, `title`, `subtitle`).

Example v2 `graphics` entry:

```json
{
  "type": "StatCounter",
  "start": 4.0,
  "end": 7.5,
  "value": "3.2×",
  "label": "Faster Export"
}
```
