# Word-anchored motion

Use with scripts/zhs_reel.py. Existing timelines work without these options.

1. Check the creator's style references for pacing, type weight and contrast. Keep one font and accent from the theme. Choose a few visible results, actions or key terms to emphasize.
2. Lock the narration edit. For cutaways, set a clip's visual to another start time in the same source. Keep in/out for the spoken audio. Verify the entire visual exists and shows the claim. Avoid alternate footage on visible lip sync.
3. Anchor a short headline to a spoken word. Use impact for a single reveal and rail for an explanatory label. Keep the top clear of faces, other graphics, gameplay HUD and software controls. Omit the beat if it competes with the content.
4. Preview and revise only the affected beat or camera move. Check the first and last frames of each join and the actual timing at normal speed. Use a new output directory to compare revisions.

Example project for a narrated source at least three seconds long. Replace the sample timings, words and titles with the actual content.

~~~json
{
  "schemaVersion": 2, "source": "input.mp4", "theme": "mint", "fps": 30,
  "clips": [
    {"in": 0, "out": 1.5, "pushIn": 0.09},
    {"in": 1.5, "out": 3, "pushIn": 0.05}
  ],
  "captions": [
    [0, 1.5, "নতুন", 0.4, "ফিচার"],
    [1.5, 3, "গেমিং", 1.85, "মোড"]
  ],
  "motionBeats": [
    {"caption": 1, "word": 2, "title": "নতুন ফিচার", "duration": 1},
    {"caption": 2, "word": 2, "title": "Gaming Mode", "style": "rail"}
  ]
}
~~~

Both indices start at 1. Moving a word timestamp moves its beat. Recheck indices after splitting or reordering caption rows. Title defaults to the indexed word after the same vocabulary/spelling corrections as captions. An explicit title is kept as supplied. Durations are 0.25–5 seconds (default 0.85), clipped at the edit end. Order beats chronologically without overlaps. Timing follows the supplied word timestamps at ASS and video frame precision. The foreground title eases in independently of the footage. No extra ASR or external service is invoked. Validation measures title fit using the selected font and safe zone before rendering; shorten titles that cannot fit at the minimum size.

pushIn is an additional 0–0.15 fractional zoom across a clip, slowing to a stop. It compounds with static zoom and uses focusX/focusY. Oversampling costs CPU. Leave it off for detailed UI and edge-sensitive footage. No word or camera settings change source audio.

~~~sh
python scripts/zhs_reel.py validate project.json
python scripts/zhs_reel.py render project.json export-v01
~~~

Review export-v01/storyboard.json for resolved times and spoken words. Edit the source project, not the generated report. Check qc_report.json for possible graphic collisions. Time overlap warnings are conservative, not automatic subject detection.
