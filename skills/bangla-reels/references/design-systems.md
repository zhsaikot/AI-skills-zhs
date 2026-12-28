# Modular Design Systems & Smart Placement Guide

Each theme in `themes/*.json` can now pick its own **visual architecture** independently of colors, so themes look structurally different — not just recolored copies.

## Caption Layout Systems (`captionStyle`)

| Style | Visual Structure | Used By |
|---|---|---|
| `pill-highlight` | Rounded dark pill + glowing active word | `mint`, `sunset` |
| `split-badge` | Bordered pill + left vertical accent bar | `zhs-signature`, `midnight` |
| `underline-clean` | Boxless floating typography + animated underline | `apple-minimal` |
| `bold-box` | Thick colored sticker border + pop active word | `creator-pop` |
| `editorial-rule` | Sharp magazine strip + left bar + bottom rule | `editorial` |
| `glass-stroke` | Translucent frosted glass pill + thin bright stroke | `glass-pro` |
| `neon-terminal` | Sharp neon frame + monospace `//` prefix | `cyber-purple` |
| `cinema-bar` | Wide filmic lower-third bar + top accent hairline | `cinematic` |

## Info Card Architectures (`cardStyle`)

- `numbered-underline` — classic `01` accent number + animated underline (`mint`, `sunset`)
- `pill-badge` — eyebrow rounded pill + left stripe (`zhs-signature`)
- `minimal-chip` — compact floating pill chip + dot (`apple-minimal`)
- `sticker-bold` — accent top tab + thick bright border (`creator-pop`)
- `editorial-header` — sharp corners + double horizontal rules (`editorial`)
- `glass-frame` — frosted rounded glass outline + `◆` tag (`glass-pro`)
- `terminal-brackets` — neon border + `[ 01 ]` mono tag + corner ticks (`cyber-purple`)
- `cinema-lower` — wide minimalist strip + top hairline (`cinematic`)
- `midnight-rail` — thin left glow rail + status dot (`midnight`)

## Smart Video-Aware Placement (`layout.py`)

```bash
python3 scripts/zhs_reel.py layout input.mp4 --safe-zone reels
python3 scripts/zhs_reel.py layout input.mp4 --subject screen_top
```

When no `--subject` preset is given, `suggest_optimal_placement()` samples a frame from the video and scores horizontal bands by edge/contrast density to place cards and captions away from busy screen text and overlaps.

## Adding New Designs Day by Day

1. Copy any theme JSON in `themes/` to a new file (e.g., `themes/bengal-neon.json`).
2. Mix any `captionStyle` + `cardStyle` + colors + typography + coordinates.
3. Re-render `themes-preview.jpg` to compare side-by-side without modifying any existing theme.
