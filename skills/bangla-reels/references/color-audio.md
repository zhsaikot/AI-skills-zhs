# Color Science & Audio Engineering

## Color Pipeline (`src/zhs_reel_studio/color.py`)
- Automatically inspects `color_transfer` (`arib-std-b67` → HLG, `smpte2084` → PQ, else SDR).
- HDR sources run `zscale=t=linear:npl=<hdrNpl>` → `tonemap=mobius:param=0.14:desat=0.85:peak=<hdrPeak>` → `bt709` limited range.
- Avoids monitor blowouts and crushed shadows; `analyze_exposure()` flags high-luma clipping risk (`YHIGH > 235`).
- Run `zhs_reel.py render project.json out --before-after` to export `before_after.jpg`.

## Audio Pipeline (`src/zhs_reel_studio/audio.py`)
- Voice chain: `highpass=f=80` → `afftdn` (adaptive denoise) → gentle `3kHz` presence boost → `loudnorm` (`-15 LUFS`, `-2.0 dBTP` default) → `48kHz stereo`.
- Music bed loops seamlessly, fades out over final `0.5s`, and ducks under narration via `sidechaincompress`.
- SFX cues (`pop`, `whoosh`) are trimmed, faded, delayed to card starts, and gain-staged via `sfxDb`.
- Final mix runs through `alimiter` and `volumedetect` clipping analysis recorded in `qc_report.json`.
