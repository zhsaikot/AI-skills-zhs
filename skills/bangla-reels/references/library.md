# Shared library for tech and web videos

Create the library once inside the chosen workspace or a synced Drive folder. This command preserves existing files and prints the project settings.

```sh
python scripts/zhs_reel.py init-library "ZHS Video Assets"
```

Use the printed arena.assets value in the job before running assets or direct. Point to Logos itself. Example for a sibling library

```json
{"arena":{"assets":"../ZHS Video Assets/Logos"}}
```

- Logos/Web Development contains Frontend, Backend, Languages, Databases, Tools and Cloud and DevOps. Examples include React, Next.js, Laravel, Python, PostgreSQL, GitHub and Docker.
- Logos/Tech contains AI, Apps and Hardware. Logos/Gaming holds game and platform logos.
- Screen Recordings, Screenshots and B-Roll have separate Web Development, Tech and Gaming folders. Keep game-specific recordings in Gameplay/<game>. For cloud-only Drive use the connected host transfer workflow in sources.md.
- Set explicit arena.brands entries for unusual names. Otherwise loose files at the root take priority over categorized files. Use PNG or WebP with a product name such as Next.js.webp. Only the listed directories are indexed. Keep the Web Development directory to enable sorted downloads. Existing flat projects retain their previous layout.
- Install optional resvg-py for developer SVG conversion. The downloader accepts SVG only from mapped Devicon entries and caches normalized PNG with a source record. Raster catalog lookup remains available if it is absent, incompatible, or conversion fails. Check licensing and attribution for the exact asset. Use arena.autoLogos=false for local-only work.
- Review mixed-language captions for ambiguous words such as React, Java and Cursor. Preserve exact code identifiers. Avoid hiding syntax errors, terminal commands, request payloads and live previews. Use actual screen captures and keep secrets out of frame.
