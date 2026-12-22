<p align="center">
  <img src="../../../assets/banners/wordpress-theme-development.svg" alt="WordPress Theme Development" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Category-WordPress%20Themes-6366F1?style=flat-square" alt="WordPress Themes" />
  <img src="https://img.shields.io/badge/Standard-WP.org%20TRT%20Compliant-4338CA?style=flat-square" alt="TRT Compliant" />
  <img src="https://img.shields.io/badge/Version-1.1.0-312E81?style=flat-square" alt="Version 1.1.0" />
</p>

# WordPress Theme Development Skill

Comprehensive standards and workflows for building production-grade, secure, accessible, and **WordPress.org Theme Review Team (TRT)** compliant WordPress themes — covering both **Classic (PHP)** and **Block / Full Site Editing (FSE)** architectures.

## Workflow at a glance

```mermaid
flowchart LR
    A["1. Inspect &amp; Pick<br/>Classic or FSE"] --> B["2. Templates, Hooks<br/>&amp; theme.json"]
    B --> C["3. Security, Escaping<br/>&amp; Plugin Territory"]
    C --> D["4. A11y, TRT Audit<br/>&amp; POSIX .zip"]
```

## What it covers

- **Classic Themes:** `style.css` headers, template hierarchy, `functions.php`, proper asset enqueuing, Customizer CSS variables, and hooks.
- **Block / FSE Themes:** `theme.json`, HTML templates, template parts, patterns, style variations, and global styles.
- **Compliance & Quality:** Unique prefixing, escaping/sanitization, nonces & capabilities, Plugin Territory separation, zero external CDNs, `i18n`, accessibility-ready baseline, and clean POSIX `.zip` packaging.

## Included files

- `SKILL.md` — core workflow, Classic & FSE architecture, TRT rules, Customizer standards, and packaging guidelines.
- `references/trt-compliance-checklist.md` — complete pre-submission TRT checklist and automated lint/WPCS commands.
- `references/theme-starters.md` — valid `style.css` header, `theme.json` v3 starter, `readme.txt` template, and cross-platform POSIX zip script.

## Quick install

```bash
# GitHub CLI (v2.90.0+)
gh skill install zhsaikot/AI-skills-zhs wordpress-theme-development --agent claude-code
# Other agents: antigravity | gemini-cli | cursor | github-copilot | codex
```

- **Global:** Copy `wordpress-theme-development/` to `~/.gemini/config/skills/` (or run `install.bat` / `install.ps1` / `install.sh` from the repo root).
- **Project-local:** Copy `wordpress-theme-development/` to `.agents/skills/`.
