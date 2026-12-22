---
name: wordpress-theme-development
description: Comprehensive standards and workflows for developing production-grade, secure, accessible, and WordPress.org TRT-compliant WordPress themes (both Classic PHP and Block/FSE themes). Use when building, auditing, refactoring, or packaging a WordPress theme for production or WordPress.org submission.
license: MIT
metadata:
  version: "1.1.0"
  author: "MD. Ziaul Hasan"
  domain: "WordPress Theme Development / TRT Compliance"
---

# WordPress Theme Development Skill

This skill provides production standards, workflows, and compliance rules for developing secure, accessible, fast, and **WordPress.org Theme Review Team (TRT)** compliant WordPress themes (both Classic and Block/FSE).

> **Routing note vs. sibling skills:** Use this skill for **theme architecture, Classic PHP templates, WordPress.org TRT compliance, security/i18n audits, and `.zip` packaging**. For Elementor Pro / Hello Elementor builder sites, use `elementor-ai-developer`. For custom Gutenberg blocks, Interactivity API, Block Bindings, or deep Block Editor engineering, use `gutenberg-ai-developer`.

---

## Operating Workflow

1. **Inspect first:** Read `style.css`, `functions.php`, `theme.json` (if present), template hierarchy, build config, and target WordPress/PHP versions. Preserve uncommitted changes.
2. **Choose architecture:** Classic (PHP-driven) vs. Block / Full Site Editing (FSE). Do not convert a Classic theme to Block/FSE unless explicitly requested.
3. **Implement cleanly:** Follow template hierarchy, strict unique prefixing (`my_theme_` / `my-theme-`), WordPress Coding Standards, self-hosted assets, and semantic accessible HTML.
4. **Audit security, privacy & TRT compliance:** Verify escaping/sanitization, nonces & capability checks, Plugin Territory separation, zero external CDNs, licensing, and `i18n` readiness.
5. **Verify & package:** Run available checks (`php -l`, PHPCS/WPCS, Theme Check, JSON validation), build a clean single-root POSIX `.zip`, and clearly report passed vs. unrun checks.

---

## 1. Theme Architecture & File Hierarchy

### Classic Themes (PHP-Driven)
```text
my-theme/
├── style.css                  # Theme declaration header, version, and primary styles
├── index.php                  # Primary fallback template
├── functions.php              # Theme supports, asset enqueuing, widgets, hooks
├── header.php / footer.php    # Standard layout wraps
├── single.php / page.php      # Singular views
├── archive.php / search.php   # Archive & query views
├── 404.php                    # Not found handler
├── comments.php               # Accessible threaded comments
├── screenshot.png             # 1200x900px preview image
├── readme.txt                 # WordPress.org standard metadata & changelog
├── inc/                       # Modular logic (customizer, template-tags, helpers)
├── template-parts/            # Modular template chunks (content, content-none)
├── assets/                    # CSS, JS, SVG, and local fonts
└── languages/                 # Translation .pot catalog
```

### Modern Block Themes (Full Site Editing - FSE)
```text
my-block-theme/
├── style.css                  # Theme metadata header
├── theme.json                 # Global styles, typography, spacing, palettes (version matched to WP target)
├── functions.php              # Theme supports, pattern categories, block style registration
├── templates/                 # index.html, single.html, page.html, archive.html, 404.html
├── parts/                     # header.html, footer.html, sidebar.html
├── patterns/                  # PHP block patterns with standard pattern headers
├── styles/                    # Optional global style variations (*.json)
├── assets/                    # Local fonts, images, styles, JS
├── readme.txt                 # WordPress.org standard metadata & changelog
└── screenshot.png             # 1200x900px preview image
```

---

## 2. WordPress.org Theme Review Team (TRT) Requirements

### A. Security, Escaping & Authorization (Zero Vulnerability Tolerance)
Never output raw PHP variables. Always use the context-specific escaping function at output time:
- **Plain text inside tags:** `esc_html( $text )` or `esc_html__( 'Text', 'theme-slug' )`
- **HTML attribute values:** `esc_attr( $val )` or `esc_attr__( 'Label', 'theme-slug' )`
- **URLs (`href`, `src`):** `esc_url( $url )`
- **Formatted HTML content:** `wp_kses_post( $content )`
- **Input sanitization:** Use `sanitize_text_field()`, `sanitize_hex_color()`, `absint()`, and `wp_unslash()`.
- **State-changing requests:** Verify nonces (`wp_verify_nonce()`) **and** user capabilities (`current_user_can()`). Never treat a nonce as a substitute for a capability check.
- **Prefixing:** Prefix every custom function, class, constant, hook, option, theme mod, and enqueue handle uniquely (4+ characters matching the theme slug).

### B. Plugin Territory Separation (Strict TRT Rule)
Themes control **presentation only**. Do **not** lock user content or site functionality inside a theme:
- No custom post types (`register_post_type()`), custom taxonomies (`register_taxonomy()`), or shortcodes (`add_shortcode()`).
- No custom SEO meta tags, analytics scripts, contact-form engines, or page-builder logic.
- No removing or hijacking core WordPress admin features or nag banners.

### C. Privacy & GDPR Compliance
- **Zero External CDNs:** Google Fonts, Font Awesome, CDNJS, Unpkg, and jsDelivr must **never** be loaded via remote HTTP calls.
- Self-host web fonts locally (e.g., inside `my-theme/assets/fonts/` using `theme.json` `fontFace` or local `@font-face`) or use native system font stacks.

### D. Accessibility-Ready Baseline
- Provide a **skip to content** link (`<a class="skip-link screen-reader-text" href="#primary">`) right after `wp_body_open()`.
- Use semantic HTML5 landmarks (`header`, `nav`, `main`, `aside`, `footer`) and logical heading hierarchy.
- Ensure keyboard-only navigation works for menus, dropdowns, modals, and forms, with visible `:focus-visible` outlines.
- Provide `alt` attributes for meaningful images and screen-reader labels for icon-only buttons/inputs.

### E. Standard Theme Supports (`functions.php`)
Declare standard core features inside an `after_setup_theme` callback:
```php
add_action( 'after_setup_theme', 'my_theme_setup' );
function my_theme_setup() {
    load_theme_textdomain( 'theme-slug', get_template_directory() . '/languages' );
    add_theme_support( 'automatic-feed-links' );
    add_theme_support( 'title-tag' );
    add_theme_support( 'post-thumbnails' );
    add_theme_support( 'responsive-embeds' );
    add_theme_support( 'align-wide' );
    add_theme_support( 'editor-styles' );
    add_theme_support( 'html5', array( 'search-form', 'comment-form', 'comment-list', 'gallery', 'caption', 'style', 'script' ) );
    add_theme_support( 'custom-logo', array( 'height' => 100, 'width' => 300, 'flex-height' => true, 'flex-width' => true ) );
}
```

### F. Asset Enqueuing
Never hardcode `<link>` or `<script>` tags in `header.php` or `footer.php`. Use `wp_enqueue_style` and `wp_enqueue_script` inside `wp_enqueue_scripts`:
```php
add_action( 'wp_enqueue_scripts', 'my_theme_scripts' );
function my_theme_scripts() {
    wp_enqueue_style( 'my-theme-style', get_stylesheet_uri(), array(), MY_THEME_VERSION );
    wp_enqueue_script( 'my-theme-nav', get_template_directory_uri() . '/assets/js/navigation.js', array(), MY_THEME_VERSION, true );
    if ( is_singular() && comments_open() && get_option( 'thread_comments' ) ) {
        wp_enqueue_script( 'comment-reply' );
    }
}
```

---

## 3. Customizer & CSS Custom Properties

When building Classic theme options:
1. Register settings, sections, and controls in `customize_register`.
2. Always assign strict `sanitize_callback` functions (`sanitize_hex_color`, `my_theme_sanitize_select`, `my_theme_sanitize_checkbox`, `absint`).
3. Inject user settings dynamically as CSS Custom Properties via `wp_add_inline_style( 'my-theme-style', $custom_css )`.
4. Support selective refresh and `postMessage` transport for instant live customization without page reloads.

---

## 4. Theme Packaging & Distribution Standards

When generating the distributable `.zip` archive:
- Unpack into a single top-level directory matching the theme slug: `theme-slug/style.css`.
- Use POSIX forward slashes (`/`) in zip entry paths to avoid cross-platform extraction failures on Unix/Linux servers.
- Exclude development artifacts: `.git/`, `.github/`, `node_modules/`, `.vscode/`, `.DS_Store`, `tests/`, and temporary files.
- Ensure `screenshot.png` (1200×900px PNG) and `readme.txt` (with GPL license declarations for bundled assets) live in the theme root.

---

## 5. Reference Guides

Load only when relevant to the task:
- `references/trt-compliance-checklist.md` — full WordPress.org TRT pre-submission checklist, security/a11y/licensing checks, and Theme Check / WPCS verification commands.
- `references/theme-starters.md` — valid `style.css` header, `theme.json` v3 starter, `readme.txt` template, and cross-platform POSIX zip packaging snippet.
