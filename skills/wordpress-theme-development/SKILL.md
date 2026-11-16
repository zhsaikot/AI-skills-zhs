---
name: wordpress-theme-development
description: Comprehensive standards and workflows for developing production-grade, secure, and WordPress.org TRT-compliant WordPress themes (both Classic and Block/FSE themes).
---

# WordPress Theme Development Skill

This skill provides comprehensive instructions, guidelines, and best practices for developing high-performance, accessible, and 100% compliant WordPress themes ready for production and WordPress.org Theme Directory submission.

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
├── style.css                  # Theme metadata
├── theme.json                 # Global styles, typography, spacing, palettes (v3)
├── functions.php              # Block patterns, custom block enqueues
├── templates/                 # index.html, single.html, page.html, 404.html
├── parts/                     # header.html, footer.html, sidebar.html
├── patterns/                  # PHP block patterns with block pattern headers
└── screenshot.png             # 1200x900px preview image
```

---

## 2. WordPress.org Theme Review Team (TRT) Requirements

### A. Security & Output Escaping (Zero Vulnerability Tolerance)
Never output raw PHP variables. Always use the context-specific escaping function:
- **Plain text inside tags:** `esc_html( $text )` or `esc_html__( 'Text', 'theme-slug' )`
- **HTML attribute values:** `esc_attr( $val )` or `esc_attr__( 'Label', 'theme-slug' )`
- **URLs (href, src):** `esc_url( $url )`
- **Formatted HTML content:** `wp_kses_post( $content )`
- **Form Inputs & Sanitization:** Use `sanitize_text_field()`, `sanitize_hex_color()`, `absint()`, `wp_unslash()`, and verify nonces with `wp_verify_nonce()`.

### B. Privacy & GDPR Compliance
- **Zero External CDNs:** Google Fonts, Font Awesome, CDNJS, Unpkg, and jsDelivr must **never** be loaded via remote HTTP calls.
- Self-host web fonts locally or use native system font stacks (`font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto...`).

### C. Standard Theme Supports (`functions.php`)
Always declare standard core features inside an `after_setup_theme` callback:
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

### D. Asset Enqueuing
Never hardcode `<link>` or `<script>` tags in `header.php` or `footer.php`. Use `wp_enqueue_style` and `wp_enqueue_script` inside `wp_enqueue_scripts`:
```php
add_action( 'wp_enqueue_scripts', 'my_theme_scripts' );
function my_theme_scripts() {
    wp_enqueue_style( 'my-theme-style', get_stylesheet_uri(), array(), THEME_VERSION );
    wp_enqueue_script( 'my-theme-nav', get_template_directory_uri() . '/assets/js/navigation.js', array(), THEME_VERSION, true );
    if ( is_singular() && comments_open() && get_option( 'thread_comments' ) ) {
        wp_enqueue_script( 'comment-reply' );
    }
}
```

---

## 3. Customizer & CSS Custom Properties

When building theme options:
1. Register settings, sections, and controls in `customize_register`.
2. Always assign strict `sanitize_callback` functions (`sanitize_hex_color`, `aeloria_sanitize_select`, `aeloria_sanitize_checkbox`, `absint`).
3. Inject user settings dynamically as CSS Custom Properties via `wp_add_inline_style( 'main-style-handle', $custom_css )`.
4. Support selective refresh and `postMessage` transport for instant live customization without page reloads.

---

## 4. Theme Packaging & Distribution Standards

When generating the distributable `.zip` archive:
- The archive must unpack into a single top-level directory named with the theme slug: `theme-slug/style.css`.
- Use POSIX forward slashes (`/`) in zip entry paths to avoid cross-platform extraction failures on Unix/Linux servers.
- Exclude development artifacts: `.git/`, `.github/`, `node_modules/`, `.vscode/`, `.DS_Store`, and temporary test files.
- Ensure `screenshot.png` is located in the theme root (1200x900px PNG format).
