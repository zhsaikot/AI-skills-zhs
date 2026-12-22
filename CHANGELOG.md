# Changelog

All notable changes to **AI-skills-zhs** will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
