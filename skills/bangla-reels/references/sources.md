# Source artwork and footage before asking the creator

Use this workflow for every Bengali tech or gaming job. Keep the original recording, downloads, logo cache and reports outside the skill repository. Use dedicated job folders. Never send audio, transcript, frames or personal file paths to search providers.

## Logos and product images

1. Proofread the edited captions. Register unfamiliar product names and Bengali pronunciations in arena.brands. Use the creator's local artwork first, including their designated Drive assets. Prefer square PNG/WebP with alpha.
2. Run `python scripts/zhs_reel.py assets job/project.json`. The assets command, direct and Arena renders automatically try missing matched logos. Antigravity has a first-party URL. Web tools can use [Devicon](https://github.com/devicons/devicon) with optional resvg-py. Other supported names use mapped [Dashboard Icons](https://github.com/homarr-labs/dashboard-icons) entries. Confirm identity visually in the proof, including dark marks on dark backgrounds. Check permitted usage and attribution. Each download records its URL and digest next to the image. Cached files take precedence. Corrupt or empty local images are reported as missing without overwriting the creator’s file; replace them manually before final export. Corrected vocabulary also drives automatic logo and footage matching.
3. **Before asking about remaining names**, use the host's browser/search or asset connector for the official product, publisher press kit or brand page. Search only public approved names. Verify exact product, version and usage terms. If a reliable PNG/WebP is available for this use, save it locally under the requested filename, record the source and credit, and rerun assets. An exact verified catalog identifier may be supplied as arena.brands[NAME].catalog. Never substitute a similarly named product or a generic site icon. Product photos and cutouts use download=false to avoid substituting a logo.
4. Ask only about unresolved items, once, in Bengali. Include time ranges, intended visual, suggested filename and acceptable format. Offer a text-only treatment if a logo cannot be confirmed. Set arena.autoLogos to false for a local-only job and respect offline requests across all tools. The assets --offline flag affects that check only. Keep preview placeholders out of final output.

## Game footage and screen recordings

Use the creator's own screen recording by default for tutorials, gameplay and measurements. A mention alone does not require a cutaway. Keep a good demonstration visible. Set allowBroll to false on protected shots. Never invent benchmark evidence.

- Check the supplied main video, existing tagged broll and dedicated local recordings first. For missing shots, use the creator's established Drive folder or the specific folder link supplied for this job. Reuse the connected Drive provider in the editing host. List only the relevant game folder. Find files by game, version, platform and scene. Inspect a preview before selecting. Copy the relevant clips into a private local job folder if the provider is cloud-only. Keep originals intact. The CLI reads filesystem paths, including Drive for desktop folders. It cannot log in to a cloud account or read a sharing URL as a local path.
- If those checks leave gaps, search for the exact game and scene in official press kits, publisher media libraries, or licensed stock. YouTube may be used for reference and to locate creator-provided source links. Use only media with applicable reuse permission and an authorized download, without bypassing platform controls. Do not extract protected music. Record publisher, original URL, rights, required credit and local filename in job/sources.md. Keep third-party footage illustrative and labeled when appropriate. For other visuals such as hardware, screenshots and diagrams follow the same sourcing order.
- Ask only for essential gaps after these checks, with exact time ranges, desired action and minimum duration. A missing optional B-roll shot can stay on the original screen recording.

### Folder matching

Add the following field to a timed project. Replace example paths with **game-specific directories** ordered by priority. Each file must be usable from the beginning. Put only reviewed selects in each directory. For a precise offset use a manual broll entry with in and tags. Register alternate names in arena.brands separately for logos.

```json
"gameFootage": [
  {
    "game": "Valorant",
    "aliases": ["ভ্যালোরেন্ট"],
    "folders": ["recordings/Valorant", "G:/My Drive/Gameplay/Valorant", "licensed/Valorant"]
  }
]
```

Run `python scripts/zhs_reel.py direct job/project.json job/draft --category pc-gaming`. For raw video first generate the draft, review captions, add gameFootage and run direct into a fresh folder. The planner scans immediate files in order, skips the primary recording, and assigns unused sufficiently long clips to shots mentioning the game. It uses filenames and folder membership for discovery, not visual recognition. Review direction.json → gameFootage for unavailable folders, matched shots and unmatched time ranges. Check actual content, orientation, HUD and context in both proofs. Source narration remains on the timeline.
