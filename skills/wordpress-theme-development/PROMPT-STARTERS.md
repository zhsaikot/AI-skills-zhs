# Prompt Starters — `wordpress-theme-development`

Ready-to-paste prompts for **ChatGPT, Claude Web, Gemini Web**, and CLI coding agents.

> **Tip for Web AI users:** Attach `SKILL.md` (and `references/trt-compliance-checklist.md` or `references/theme-starters.md`) in a new chat, then paste one of the prompts below.

---

### 1. Classic PHP Theme Scaffold (TRT-Compliant)
```text
Use the wordpress-theme-development skill. Scaffold a clean, production-grade Classic WordPress theme named [Theme Name] (slug: [theme-slug]) with proper style.css headers, functions.php theme supports, asset enqueuing, template hierarchy, skip-link accessibility, and zero external CDN requests.
```

### 2. Block / FSE Starter Theme Structure
```text
Use the wordpress-theme-development skill. Create a minimal WordPress.org TRT-compliant Block/FSE theme structure for [Theme Name] including style.css, theme.json (matched to WordPress [version]), templates/index.html, parts/header.html, parts/footer.html, and readme.txt with proper GPL resource declarations.
```

### 3. Security, Escaping & Plugin Territory Audit
```text
Use the wordpress-theme-development skill. Audit my WordPress theme files for TRT compliance: missing output escaping (esc_html, esc_attr, esc_url, wp_kses_post), input sanitization, nonce + capability checks, remote CDN calls, short prefix collisions, and any Plugin Territory features (CPTs, taxonomies, shortcodes, SEO meta) that should move to a plugin.
```

### 4. Accessible Customizer Options with CSS Variables
```text
Use the wordpress-theme-development skill. Add Customizer controls for primary color, accent color, and container width using strict sanitize_callback functions, selective refresh/postMessage transport, and wp_add_inline_style() outputting scoped CSS custom properties.
```

### 5. WordPress.org Pre-Submission & POSIX `.zip` Packaging
```text
Use the wordpress-theme-development skill. Walk through the pre-submission TRT checklist for my theme and generate a clean distributable .zip script (single top-level theme-slug/ folder, POSIX forward slashes, excluding .git/node_modules/tests, verifying screenshot.png is 1200x900).
```
