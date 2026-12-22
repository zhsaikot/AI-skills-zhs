# Quality, security, accessibility, internationalization, and performance

Use this reference for implementation reviews and production hardening.

## PHP and WordPress security

### Input and output

- Validate and sanitize values at the boundary.
- Escape at output time using a context-specific function: `esc_html()`, `esc_attr()`, `esc_url()`, `wp_kses_post()`, etc.
- Do not assume a value is safe because it came from post meta or a block attribute.
- Do not use `sanitize_text_field()` as a universal sanitizer; choose a sanitizer matching the data type.

### Permissions and state changes

- Check capabilities for privileged actions.
- Use nonces for relevant browser-originated state changes, but do not confuse nonces with authorization.
- Define a REST `permission_callback` for each custom route.
- Do not use `current_user_can()` as a substitute for validating the requested object/ownership.

### Database and file operations

- Prefer WordPress APIs. Use `$wpdb->prepare()` for query values if SQL is unavoidable.
- Do not allow arbitrary user-controlled file paths or uploads without strict validation and capability controls.
- Avoid dynamic code execution and unsafe serialization.

## JavaScript and editor security

- Use `textContent`-equivalent/React text rendering for text; avoid unsafe HTML injection.
- If HTML is required, sanitize with an appropriate trusted sanitizer at the correct layer and define allowed markup.
- Never include API credentials or secrets in browser bundles.
- Handle REST/API failures without dumping private responses into the UI or logs.

## Accessibility checklist

- Native semantics and landmarks.
- Logical heading hierarchy.
- Keyboard access for every action.
- Visible focus state.
- Accessible labels/names and help text.
- Proper form error identification and announcement.
- Focus management for dialogs/popovers/menus.
- Contrast sufficient for text and controls.
- Reduced-motion preference respected.
- No color-only state cues.
- Responsive zoom/reflow without clipping.
- Test with keyboard and a screen reader when the environment permits.

Do not add ARIA where native HTML semantics already provide the right behavior. An accessible name is not a substitute for an accessible interaction model.

## Internationalization

PHP examples:

```php
__( 'Read more', 'my-text-domain' );
esc_html__( 'Read more', 'my-text-domain' );
_n( '%s item', '%s items', $count, 'my-text-domain' );
```

JavaScript examples:

```js
import { __, sprintf } from '@wordpress/i18n';

__( 'Read more', 'my-text-domain' );
sprintf( __( '%d results', 'my-text-domain' ), count );
```

Use the plugin/theme text domain, avoid concatenating sentence fragments, and use plural/context APIs where required. For distributable plugins, generate/update translation templates using the project's supported tooling.

## SEO and content semantics

- Use real headings, lists, buttons, links, and landmarks.
- Use descriptive link text and useful image alt text; decorative images should not have redundant alt text.
- Keep primary copy as rendered HTML.
- Do not create multiple H1 elements accidentally through a template + content combination.
- Preserve SEO plugin output and avoid duplicate metadata/canonical tags.
- Do not state ranking guarantees.

## Performance

- Load scripts/styles only where needed.
- Use WordPress asset dependency metadata and script modules appropriately.
- Avoid shipping editor dependencies to visitors.
- Optimize media and preserve responsive image support.
- Avoid huge inline CSS/JS and overly broad global selectors.
- Avoid N+1 queries and expensive per-block repeated queries.
- Use cache invalidation and never publicly cache private output.
- Prefer Core block supports and `theme.json` to duplicated CSS controls.
- Measure before adding complex optimization layers.

## Code review quick scan

Search changed code for: unescaped output, unsanitized inputs, REST routes without permission callbacks, raw SQL, global CSS leakage, missing labels, keyboard traps, console logging, hardcoded credentials, editor scripts enqueued on frontend, repeated remote calls, and unsupported/experimental APIs.
