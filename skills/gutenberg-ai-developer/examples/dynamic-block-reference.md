# Minimal Dynamic Block Reference (`render.php`)

Illustrative example of a **server-rendered dynamic Gutenberg block** using `block.json` (`apiVersion: 3`) and a separate `render.php` template. Always verify `apiVersion`, supports, and PHP/WordPress minimum versions against the target project before copying.

## 1. `src/notice-banner/block.json`

```json
{
  "$schema": "https://schemas.wp.org/trunk/block.json",
  "apiVersion": 3,
  "name": "my-plugin/notice-banner",
  "version": "1.0.0",
  "title": "Notice Banner",
  "category": "widgets",
  "icon": "megaphone",
  "description": "Displays a dynamic, server-rendered notice banner.",
  "textdomain": "my-plugin",
  "attributes": {
    "heading": {
      "type": "string",
      "default": ""
    },
    "showDate": {
      "type": "boolean",
      "default": false
    }
  },
  "supports": {
    "html": false,
    "color": { "background": true, "text": true },
    "spacing": { "padding": true, "margin": true }
  },
  "editorScript": "file:./index.js",
  "style": "file:./style-index.css",
  "render": "file:./render.php"
}
```

## 2. `src/notice-banner/render.php`

```php
<?php
/**
 * Server-side render callback for my-plugin/notice-banner.
 *
 * @var array    $attributes Block attributes.
 * @var string   $content    Inner block content (unused here).
 * @var WP_Block $block      Block instance.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$heading   = isset( $attributes['heading'] ) ? (string) $attributes['heading'] : '';
$show_date = ! empty( $attributes['showDate'] );

if ( '' === trim( $heading ) ) {
	return;
}

$wrapper_attributes = get_block_wrapper_attributes(
	array(
		'class' => 'my-plugin-notice-banner',
		'role'  => 'status',
	)
);
?>
<div <?php echo $wrapper_attributes; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- escaped by get_block_wrapper_attributes(). ?>>
	<p class="my-plugin-notice-banner__heading">
		<?php echo esc_html( $heading ); ?>
	</p>
	<?php if ( $show_date ) : ?>
		<span class="my-plugin-notice-banner__date">
			<?php
			printf(
				/* translators: %s: formatted current site date */
				esc_html__( 'Updated %s', 'my-plugin' ),
				esc_html( wp_date( get_option( 'date_format' ) ) )
			);
			?>
		</span>
	<?php endif; ?>
</div>
```

## 3. When to Prefer Dynamic vs. Static
- Use **dynamic (`render.php`)** when output depends on live queries, site date, user permissions, post meta, external APIs, or markup likely to evolve without triggering block-validation errors on saved posts.
- Use **static (`save.js`)** only for purely authored, deterministic content where front-end HTML must live directly inside `post_content` (and add `deprecated` entries whenever changing saved markup).
- For **client-side interactivity** (tabs, filters, toggles), pair `render.php` with the WordPress **Interactivity API** (`viewScriptModule` + `data-wp-interactive`) after confirming WordPress 6.5+ support.
