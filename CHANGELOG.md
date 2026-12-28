# Changelog

All notable changes to **AI-skills-zhs** will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- **`bangla-reels`** (`skills/bangla-reels/` & `.agents/skills/bangla-reels/`): Bengali tech reels and YouTube Shorts (`1080×1920`) editing skill with `scripts/reel.py`, `references/editing.md`, sample `project.json`, `themes/mint.json` (default) & `themes/sunset.json`, bundled `Hind Siliguri` font (`assets/fonts/Hind.ttf` + `OFL.txt`), `README.md`, `PROMPT-STARTERS.md`, and Mint-themed SVG banner (`assets/banners/bangla-reels.svg` & `docs/assets/banners/bangla-reels.svg`).
- Updated `README.md` (6 skills badge, overview table, visual gallery, example prompts, install list, directory tree), `skills-index.json`, `llms.txt`, `docs/llms.txt`, `docs/index.html`, and `docs/sitemap.xml`.

### Fixed
- **`scripts/validate-skills.py`**: Made `validate_sync()` binary-safe by falling back to raw-byte comparison when syncing non-UTF-8 assets such as `.ttf` fonts.

## [1.2.0] - 2026-12-22

Phase 2: Growth, SEO & Discoverability Upgrade.

### Added
- **GitHub Pages Showcase Site (`docs/`)**: Zero-build responsive landing page (`docs/index.html`) with dark/light theme toggle, category filter tabs (`All`, `WordPress`, `Business`, `Video`), 1-click Copy Install Command & Copy Starter Prompt buttons, full Open Graph / Twitter Card metadata, JSON-LD `SoftwareSourceCode` schema, `docs/robots.txt`, `docs/sitemap.xml`, and self-contained SVG banners (`docs/assets/banners/`).
- **AI-Native Discovery Files**: Added `llms.txt`, `docs/llms.txt`, and machine-readable `skills-index.json` with direct raw `SKILL.md` and `PROMPT-STARTERS.md` URLs.
- **Starter Prompts for Web AI Users**: Added `PROMPT-STARTERS.md` (5 copy-paste prompts each) to `elementor-ai-developer`, `gutenberg-ai-developer`, `wordpress-theme-development`, and `youtube-video-polish`, linked directly from `README.md`.
- **CI Validation & Badge**: Extended `scripts/validate-skills.py` to validate `skills-index.json`, `llms.txt`, `docs/sitemap.xml`, and JSON-LD in `docs/index.html`; added live `Validate Skills` CI badge to `README.md`.
- **Community Templates**: Added `.github/ISSUE_TEMPLATE/request-a-skill.yml` and `.github/PULL_REQUEST_TEMPLATE.md`.

## [1.1.0] - 2026-12-22

Skill quality audit, bug fixes, deeper reference guides, unified metadata, and automated CI validation.

### Fixed
- **`wordpress-theme-development`**: Replaced leftover theme-specific sanitizer names (`aeloria_sanitize_select`, `aeloria_sanitize_checkbox`) with generic `my_theme_*` placeholders.
- **`bd-business-growth-research`**: Fixed mismatched folder reference (`bangladesh-business-growth/` → `bd-business-growth-research/`) in `references/platform-setup.md` and added missing `references/source-register.md` to `README.md`.

### Added
- **Unified metadata & sibling routing**: Standardized `license: MIT` and `metadata` (`version`, `author`, `domain`) frontmatter across all 5 `SKILL.md` files, plus clear routing notes between `elementor-ai-developer`, `gutenberg-ai-developer`, and `wordpress-theme-development`.
- **`wordpress-theme-development`**: Added operating workflow, TRT Plugin Territory separation, Accessibility-Ready baseline, nonce/capability rules, `references/trt-compliance-checklist.md`, and `references/theme-starters.md` (`style.css`, `theme.json` v3, `readme.txt`, POSIX zip script).
- **`youtube-video-polish`**: Added `-14 LUFS` / `-1.0 dBTP` loudness target, YouTube End Screen safe-zone guidance, chapter timestamp preservation, `references/ffmpeg-polish-recipes.md`, and `examples/polish-brief-and-qc.md`.
- **`bd-business-growth-research`**: Added quick Bangladesh COD/RTO unit economics formula in `SKILL.md` and multi-agent `gh skill install` setup table in `references/platform-setup.md`.
- **`elementor-ai-developer`**: Added CSS Grid Containers, Elementor performance/Core Web Vitals tuning (LCP/CLS/INP), WooCommerce HPOS check in `SKILL.md` and `qa-acceptance-checklist.md`, and multi-agent install docs in `README.md`.
- **`gutenberg-ai-developer`**: Added `examples/dynamic-block-reference.md` (`block.json` + secure `render.php`), updated `manifest.json` (`1.1.0`, `example_count: 3`), and added `gh skill install` snippet to `README.md`.
- **Automated validation & CI**: Added `scripts/validate-skills.py` and `.github/workflows/validate-skills.yml` to verify `agentskills.io` frontmatter, relative references, SVG XML, README links, and `skills/` ↔ `.agents/skills/` sync on every push/PR.

## [1.0.0] - 2026-12-22

Initial public open-source release following the open [Agent Skills Standard](https://agentskills.io/specification).

### Added

#### Skills (`skills/` & `.agents/skills/`)
- **`bd-business-growth-research`** — Bangladesh-focused business development and growth strategist covering market & competitor research, customer validation, Meta/Facebook & Instagram Ads, GA4, SEO, pricing, unit economics, and operations. Includes 6 reference guides, prompt starters, and a ChatGPT fallback prompt.
- **`elementor-ai-developer`** — Production-oriented WordPress + Elementor Pro skill covering Hello Elementor, responsive CSS, WooCommerce, JetEngine, custom code standards, design tokens, project intake templates, and QA acceptance checklists.
- **`gutenberg-ai-developer`** (v1.0.0) — WordPress Gutenberg & Block Editor engineering skill for custom blocks, block themes / FSE, `theme.json`, patterns, templates, Interactivity API, dynamic data, security, accessibility, performance, and testing.
- **`wordpress-theme-development`** — Production-grade, WordPress.org TRT-compliant theme development standards for both Classic (PHP) and Block / Full Site Editing (FSE) themes.
- **`youtube-video-polish`** — Channel-agnostic YouTube video and long-form clip polish layer (generalized from the earlier single-channel version) for clean cuts, pacing, readable captions, audio loudness balance, subtle visual polish, and branded subscribe outros.

#### Visual Assets (`assets/banners/`)
- Custom lightweight vector SVG hero banner (`repo-hero.svg`) and per-skill banners for all 5 skills.
- High-contrast `1280x640` GitHub social preview image (`social-preview.png`).

#### Installers & Tooling
- Cross-platform zero-network local installers: `install.bat` (Windows 1-click), `install.ps1` (Windows PowerShell with `-Local` / `-Target`), and `install.sh` (macOS/Linux with `--local` / `--target`).
- Directory sync helper (`scripts/sync-skills.ps1`) to keep `.agents/skills/` in sync with `skills/`.
- Full documentation upgrades: MIT `LICENSE`, upgraded multi-tool `README.md` (with `gh skill install` commands, overview table, before/after prompt highlights, and Mermaid diagrams), `CONTRIBUTING.md`, and `CHANGELOG.md`.
