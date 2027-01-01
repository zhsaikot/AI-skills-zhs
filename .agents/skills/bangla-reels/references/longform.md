# Long-Form YouTube Mode (16:9 / 1080p & 4K)

ZHS Reel Studio v4 natively edits **16:9 Long-Form YouTube videos** (`1920×1080` or `3840×2160`, `24 / 25 / 30 / 50 / 60 fps`) using the same project format, color science, audio normalization, and QC gates as vertical Shorts/Reels.

## Key Defaults vs Vertical Shorts

| Setting | Vertical (9:16) | Long-Form YouTube (16:9) |
|---|---|---|
| Resolution | `1080×1920` | `1920×1080` (or `[3840, 2160]` 4K) |
| Safe Zone | `reels` / `shorts` / `shorts_strict` | `youtube_long` / `youtube_endscreen` |
| Audio Target | `-15.0 LUFS` / `-2.0 dBTP` | `-14.0 LUFS` / `-1.0 dBTP` |
| Subtitles | Punchy 2–4 word kinetic styles | Restrained 1–2 line bottom bar (`Sub16x9`) |
| Framing default | `cover` | `screen` (preserves UI edges) |
| Chapters | Optional | `chapters.txt` + auto `ChapterCard` bumpers |
| Output file | `reel.mp4` | `video.mp4` |

## Minimal Long-Form `project.json`

```json
{
  "schemaVersion": 4,
  "format": "landscape",
  "resolution": [1920, 1080],
  "theme": "mint",
  "fps": 30,
  "overlayEngine": "auto",
  "safeZone": "youtube_long",
  "clips": [
    { "source": "raw/intro.mp4", "in": 2.4, "out": 48.0, "framing": "cover" },
    { "source": "raw/screen.mp4", "in": 0.0, "out": 120.5, "framing": "screen" }
  ],
  "chapters": [
    { "time": 0.0, "title": "ইন্ট্রো" },
    { "time": 45.6, "title": "স্ক্রিন ডেমো" },
    { "time": 110.0, "title": "মতামত ও সারসংক্ষেপ" }
  ],
  "pip": { "source": "raw/facecam.mp4", "corner": "bottom_right", "width": 360 },
  "graphics": [
    { "type": "LowerThird", "start": 1.0, "end": 4.8, "tag": "HOST", "title": "Ziaul Hasan", "handle": "@zhsaikot" }
  ],
  "outro": {
    "enabled": true,
    "duration": 6.0,
    "channelName": "ZHS Tech",
    "tagline": "নতুন ভিডিও দেখতে সাবস্ক্রাইব করুন",
    "handle": "@zhsaikot"
  }
}
```

## YouTube Studio End Screen Safe Zones (`1920×1080`)

The `EndScreen` overlay keeps empty clean frames strictly reserved for YouTube Studio's clickable overlays — **never** bake fake clickable buttons inside these zones:
- **Video Slot 1:** `(x=96, y=290, w=540, h=304)`
- **Video Slot 2:** `(x=96, y=634, w=540, h=304)`
- **Subscribe Circle:** `(x=1460, y=430, w=270, h=270)`

Pass `"showGuides": true` during layout review only; disable for final export.

## Fast Preview & Resume Commands

```bash
# Fast 720p draft of first 30 seconds before full render
python3 scripts/zhs_reel.py render project.json export-draft --draft --preview-sec 30

# Full 1080p/4K render reusing cached chunks & overlays
python3 scripts/zhs_reel.py render project.json export-v01 --resume --before-after

# Export & validate YouTube chapters.txt standalone
python3 scripts/zhs_reel.py chapters project.json --out chapters.txt
```

## Full Long-Form Delivery Package
- `video.mp4` (`1920×1080` or `3840×2160`, CFR, `av_drift_sec <= 0.05s`)
- `captions.srt`, `chapters.txt`, `metadata_template.json`, `review.jpg`, `qc_report.json`, portable `timeline.json`
- 3 SEO Title options, Description with verified chapter timestamps, Tags
- `1280×720` (`16:9`) custom thumbnail generated for the specific video topic
