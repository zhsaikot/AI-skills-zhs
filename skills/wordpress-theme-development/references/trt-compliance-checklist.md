# WordPress.org TRT Pre-Submission Checklist

Use this checklist before finalizing a theme for production or submitting to the WordPress.org Theme Directory.

## 1. Core Requirements & Naming
- [ ] `style.css` contains valid headers (`Theme Name`, `Author`, `Description`, `Version`, `Requires at least`, `Tested up to`, `Requires PHP`, `License`, `License URI`, `Text Domain`).
- [ ] Text domain matches the theme directory slug exactly.
- [ ] All custom PHP functions, classes, constants, hooks, option names, and asset handles use a unique prefix matching the theme slug (avoid short 2-letter prefixes).
- [ ] `screenshot.png` exists in the root directory (`1200x900` px PNG, accurate representation of the theme, no trademark violations).
- [ ] `readme.txt` exists with valid WordPress.org metadata, changelog, and explicit licenses/sources for every bundled image, icon, font, and JS/CSS library.

## 2. Security & Code Quality
- [ ] Zero PHP errors, warnings, or deprecation notices with `WP_DEBUG` and `WP_DEBUG_LOG` enabled.
- [ ] All dynamic output is escaped late (`esc_html`, `esc_attr`, `esc_url`, `wp_kses_post`).
- [ ] All input / Customizer settings have strict `sanitize_callback` functions (`sanitize_text_field`, `sanitize_hex_color`, `absint`, explicit allowlist select sanitizer, boolean checkbox sanitizer).
- [ ] Any state-changing action verifies both a nonce (`wp_verify_nonce`) and capability (`current_user_can`).
- [ ] No `eval()`, `base64_decode()`, `extract()`, obfuscated code, or unescaped direct SQL queries.
- [ ] No `create_function()`, deprecated WordPress functions, or hardcoded `http://` asset URLs.

## 3. Plugin Territory (Must NOT Be in a Theme)
- [ ] No `register_post_type()` or `register_taxonomy()`.
- [ ] No `add_shortcode()` registration.
- [ ] No custom analytics/tracking code injection, SEO meta/schema generators, or contact-form processors.
- [ ] No hiding/disabling core WordPress admin notices or customizer sections.

## 4. Privacy, Assets & Licensing
- [ ] Theme is GPLv2 or later (or GPL-compatible); all bundled third-party assets (fonts, images, SVGs, scripts) are GPL-compatible and documented in `readme.txt`.
- [ ] Zero remote CDN requests (no remote Google Fonts, Font Awesome CDN, jsDelivr, unpkg, or remote placeholder images).
- [ ] All CSS and JS are properly enqueued via `wp_enqueue_style()` / `wp_enqueue_script()`.
- [ ] No unused minified/unminified bloat; bundled third-party code includes source files or clear upstream references.

## 5. Internationalization (i18n)
- [ ] All user-facing strings use WordPress translation functions (`__()`, `_e()`, `esc_html__()`, `esc_attr__()`, `_n()`).
- [ ] Strings are not concatenated out of broken sentence fragments; placeholders use `sprintf()`.
- [ ] Valid `.pot` file generated inside `languages/<theme-slug>.pot`.

## 6. Accessibility-Ready Essentials
- [ ] Skip-to-content link present immediately after `wp_body_open()`.
- [ ] Proper landmarks (`header`, `nav`, `main`, `aside`, `footer`) and logical heading hierarchy (`h1`–`h6`).
- [ ] Keyboard navigation works cleanly across menus, dropdowns, search, and modals.
- [ ] Visible `:focus-visible` indicator on all interactive elements; never set `outline: none` without an accessible replacement.
- [ ] Color contrast meets WCAG AA (4.5:1 normal text, 3:1 large text/UI controls).
- [ ] Meaningful `alt` text on informative images; empty `alt=""` on decorative images; accessible labels on all form fields.

## 7. Automated Verification Commands
Run whichever tools are available in the project environment and report each as **passed**, **failed**, or **not available**:

```bash
# PHP syntax lint across all theme PHP files
find . -name '*.php' -not -path './vendor/*' -not -path './node_modules/*' -exec php -l {} +

# WordPress Coding Standards (when PHPCS + WPCS are installed)
phpcs --standard=WordPress --extensions=php .

# JSON schema syntax check for block theme files
python -m json.tool theme.json > /dev/null
```

Also recommend running the **Theme Check** plugin and importing the **Theme Unit Test Data** XML on a staging WordPress site before submission.
