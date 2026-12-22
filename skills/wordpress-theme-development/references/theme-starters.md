# WordPress Theme Starters & Packaging Snippets

Adapt all placeholder slugs, versions, and names (`my-theme`, `My Theme`, `my_theme`) to the target project.

## 1. Valid `style.css` Header

```css
/*
Theme Name: My Theme
Theme URI: https://example.com/my-theme
Author: Your Name
Author URI: https://example.com
Description: Lightweight, accessible, WordPress.org TRT-compliant theme.
Version: 1.0.0
Requires at least: 6.4
Tested up to: 6.8
Requires PHP: 7.4
License: GNU General Public License v2 or later
License URI: https://www.gnu.org/licenses/gpl-2.0.html
Text Domain: my-theme
Tags: custom-logo, custom-menu, featured-images, threaded-comments, translation-ready, accessibility-ready
*/
```

*(For Block/FSE themes, include `full-site-editing` and `block-patterns` tags as applicable.)*

## 2. Minimal `theme.json` v3 Starter (Verify WP Target Support)

```json
{
  "$schema": "https://schemas.wp.org/wp/6.6/theme.json",
  "version": 3,
  "settings": {
    "appearanceTools": true,
    "useRootPaddingAwareAlignments": true,
    "layout": {
      "contentSize": "720px",
      "wideSize": "1200px"
    },
    "color": {
      "palette": [
        { "slug": "base", "color": "#FFFFFF", "name": "Base" },
        { "slug": "contrast", "color": "#111827", "name": "Contrast" },
        { "slug": "primary", "color": "#2563EB", "name": "Primary" },
        { "slug": "muted", "color": "#64748B", "name": "Muted" }
      ]
    },
    "typography": {
      "fluid": true,
      "fontFamilies": [
        {
          "fontFamily": "-apple-system, BlinkMacSystemFont, \"Segoe UI\", Roboto, sans-serif",
          "name": "System Sans",
          "slug": "system-sans"
        }
      ],
      "fontSizes": [
        { "slug": "sm", "size": "0.875rem", "name": "Small" },
        { "slug": "md", "size": "1rem", "name": "Medium" },
        { "slug": "lg", "size": "1.25rem", "name": "Large" },
        { "slug": "xl", "size": "clamp(1.75rem, 3vw, 2.5rem)", "name": "XL" }
      ]
    }
  },
  "styles": {
    "color": {
      "background": "var(--wp--preset--color--base)",
      "text": "var(--wp--preset--color--contrast)"
    },
    "typography": {
      "fontFamily": "var(--wp--preset--font-family--system-sans)",
      "fontSize": "var(--wp--preset--font-size--md)",
      "lineHeight": "1.6"
    }
  }
}
```

> Confirm the `$schema` version matches the project's declared `Requires at least` WordPress version before finalizing (e.g., `theme.json` v3 requires WordPress 6.6+; use v2 if supporting older installs).

## 3. Minimal `readme.txt` Template

```text
=== My Theme ===
Contributors: yourwporgusername
Requires at least: 6.4
Tested up to: 6.8
Requires PHP: 7.4
Stable tag: 1.0.0
License: GPLv2 or later
License URI: https://www.gnu.org/licenses/gpl-2.0.html

Short one-sentence description of the theme.

== Description ==

Describe who the theme is for, its layout approach, and supported features.

== Resources ==

* Bundled Font Name - License (e.g., SIL OFL 1.1), Source URL
* Screenshot Image(s) - License (e.g., CC0), Source URL

== Changelog ==

= 1.0.0 =
* Initial release.
```

## 4. Clean Cross-Platform POSIX `.zip` Packaging (Python)

Guarantees single top-level `theme-slug/` folder and forward-slash (`/`) entry paths on Windows, macOS, and Linux:

```python
import os, zipfile

theme_dir = "my-theme"
slug = "my-theme"
out_zip = f"{slug}.zip"
exclude_dirs = {".git", ".github", "node_modules", ".vscode", "tests"}
exclude_files = {".DS_Store", "Thumbs.db"}

with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk(theme_dir):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        for f in files:
            if f in exclude_files:
                continue
            full = os.path.join(root, f)
            rel = os.path.relpath(full, theme_dir).replace("\\", "/")
            zf.write(full, f"{slug}/{rel}")
print(f"Created {out_zip}")
```
