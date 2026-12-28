# Remotion vs FFmpeg Evaluation

## Summary Recommendation
Keep **FFmpeg + libass** as the primary, reliable, zero-license-friction renderer in **ZHS Reel Studio v2**, and evaluate **Remotion** strictly as an **optional add-on** for complex React-driven motion graphics if needed in a future phase.

## Comparison

| Factor | FFmpeg + libass (Current Default) | Remotion (Optional Future Add-on) |
|---|---|---|
| License | LGPL/GPL CLI binaries (free for commercial creator use) | **Source-available (Remotion License)**: free for individuals/companies ≤3 people; **paid license required** for larger teams |
| Install footprint | Single FFmpeg binary + Python 3.10+ | Requires Node.js, Chromium headless download (~300–400 MB), React bundle |
| Bengali Shaping | Native HarfBuzz/FriBidi via `libass` (`shaping=complex`) | Chromium HarfBuzz (excellent, heavier RAM/startup) |
| Render Speed | Very fast, low memory, incremental shot cache | Slower on CPU-only remote VMs |
| HDR / Color Science | First-class `zscale` + `mobius` tone-mapping | Requires FFmpeg pre/post pass anyway |

## Decision
Do **not** force Remotion into core dependencies. Keep the live React editor (`editor/`) previewing designs cleanly while exporting validated `theme.json` / `project.json` rendered deterministically by FFmpeg.
