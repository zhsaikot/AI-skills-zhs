# Optional FFmpeg Polish Recipes (YouTube)

Use these reference commands **only when `ffmpeg` / `ffprobe` is already available** in the project environment. Never overwrite original source files — always write to a separate output path, and test on a short 30–60s preview first.

---

## 1. Inspect Source Stream Specs First

```bash
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels -show_entries format=duration,bit_rate -of json input.mp4
```

Record resolution, fps, codec, audio sample rate, and duration so polished outputs match the project's existing export configuration.

---

## 2. YouTube Speech Loudness Normalization (Two-Pass `loudnorm`)

Target: **`-14 LUFS`** integrated loudness, **`-1.0 dBTP`** true peak, **`11 LU`** loudness range.

**Pass 1 — Measure:**
```bash
ffmpeg -i input.mp4 -af "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json" -f null -
```

**Pass 2 — Apply (paste measured values from Pass 1):**
```bash
ffmpeg -i input.mp4 -c:v copy \
  -af "loudnorm=I=-14:TP=-1.0:LRA=11:measured_I=<MI>:measured_TP=<MTP>:measured_LRA=<MLRA>:measured_thresh=<MTH>:offset=<OFF>:linear=true" \
  -ar 48000 -c:a aac -b:a 192k output_loudnorm.mp4
```

*(Using `-c:v copy` preserves original video quality and renders quickly.)*

---

## 3. Gentle Background Noise Reduction (Optional)

Only apply if audible steady hum/hiss exists. Keep settings conservative so speech never sounds metallic or watery:

```bash
ffmpeg -i input.mp4 -c:v copy \
  -af "highpass=f=80,afftdn=nf=-25" \
  -c:a aac -b:a 192k output_denoised.mp4
```

Always A/B listen before keeping the result.

---

## 4. Burn-In SRT Captions (Mobile-Safe Lower Area)

Uses a neutral bold sans-serif, crisp white text, dark outline/shadow, and raised `MarginV` so captions stay clear of YouTube player controls:

```bash
ffmpeg -i input.mp4 \
  -vf "subtitles=captions.srt:force_style='FontName=Arial,FontSize=20,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=55'" \
  -c:v libx264 -crf 18 -preset medium -c:a copy output_captioned.mp4
```

*(On Windows, escape colons/backslashes inside the subtitle path or run from the directory containing `captions.srt`.)*

---

## 5. Subtle Fade-Out at End of Main Segment

For a smooth audio/video handoff into a subscribe end card (replace `<FADE_START>` with `duration - 0.8`):

```bash
ffmpeg -i input.mp4 \
  -vf "fade=t=out:st=<FADE_START>:d=0.8" \
  -af "afade=t=out:st=<FADE_START>:d=0.8" \
  -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k output_faded.mp4
```

---

## 6. Append Branded 5–8s Subscribe Outro

Ensure both clips share identical resolution, frame rate, pixel format, audio sample rate, and channel layout before using `concat` demuxer:

```text
# concat_list.txt
file 'main_polished.mp4'
file 'outro_branded.mp4'
```

```bash
ffmpeg -f concat -safe 0 -i concat_list.txt -c copy final_youtube.mp4
```

If codecs/specs differ, normalize the outro clip first (never downscale the main video to match a lower-res outro).

---

## 7. Quick Preview Clip (Before Full Render)

Test filters on a representative 45-second slice before rendering a 20–30+ minute video:

```bash
ffmpeg -ss 00:02:00 -t 45 -i input.mp4 -c copy preview_slice.mp4
```
