<p align="center">
  <img src="../../../assets/banners/wordpress-theme-development.svg" alt="WordPress Theme Development" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Category-WordPress%20Themes-6366F1?style=flat-square" alt="WordPress Themes" />
  <img src="https://img.shields.io/badge/Standard-WP.org%20TRT%20Compliant-4338CA?style=flat-square" alt="TRT Compliant" />
  <img src="https://img.shields.io/badge/Modes-Classic%20%7C%20Block%20FSE-312E81?style=flat-square" alt="Classic and FSE" />
</p>

# WordPress Theme Development Skill

Comprehensive standards and workflows for building production-grade, secure, accessible, and **WordPress.org Theme Review Team (TRT)** compliant WordPress themes — covering both **Classic (PHP)** and **Block / Full Site Editing (FSE)** architectures.

## Workflow at a glance

```mermaid
flowchart LR
    A["1. Architecture<br/>Classic or FSE"] --> B["2. Templates, Hooks<br/>&amp; theme.json"]
    B --> C["3. Security, Escaping<br/>&amp; i18n"]
    C --> D["4. A11y, Speed &amp;<br/>TRT QA Check"]
```

## What it covers

- **Classic Themes:** `style.css` headers, template hierarchy, `functions.php`, proper asset enqueuing, widget areas, and hooks.
- **Block / FSE Themes:** `theme.json`, HTML templates, template parts, patterns, and global styles.
- **Compliance & Quality:** Prefixing, escaping/sanitization, nonces, translation readiness (`i18n`), accessibility, performance, and WordPress.org submission readiness.

## Included files

- `SKILL.md` — full WordPress theme architecture, coding standards, security rules, and compliance checklist.

## Quick install

- **Global:** Copy `wordpress-theme-development/` to `~/.gemini/config/skills/` (or run `install.bat` / `install.ps1` / `install.sh` from the repo root).
- **Project-local:** Copy `wordpress-theme-development/` to `.agents/skills/`.
