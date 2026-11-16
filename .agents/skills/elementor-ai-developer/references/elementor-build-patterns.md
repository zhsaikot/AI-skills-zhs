# Elementor Build Patterns

## New site baseline

1. Inspect WordPress, theme, Elementor, and Elementor Pro versions.
2. Confirm Hello Elementor is appropriate; do not replace an existing theme without approval.
3. Set Site Settings: content width, global colors, fonts, buttons, form fields, and breakpoints.
4. Build header/footer with Theme Builder and verify display conditions.
5. Create reusable section patterns before building all pages.
6. Build pages with Flexbox Containers and native widgets.
7. Add scoped custom code only for missing behavior.
8. Preview and test public frontend after each major template/page.

## Container conventions

- Use a parent container for layout and child containers for logical groups.
- Choose row/column direction intentionally.
- Define width, max-width, gap, alignment, and wrap behavior explicitly.
- Avoid fixed heights for content sections unless the design requires them.
- Use min-height for hero sections only when it supports the design.
- Prefer `clamp()` for fluid type/spacing when using custom CSS and browser support is suitable.
- Avoid deeply nested containers; keep DOM structure understandable.

## Theme Builder

Before editing a global template:
- Inspect existing templates and conditions.
- Check for overlapping header/footer/single/archive templates.
- Confirm whether the target template is global or limited to a specific post type/page.
- Verify logged-in/logged-out states if relevant.
- Check mobile navigation and sticky behavior.
- Confirm no duplicate header/footer is rendered.

## Dynamic content

For JetEngine, ACF, or native custom fields:
- Inspect the actual post type, field key, field type, taxonomy, and sample records.
- Confirm empty-state behavior.
- Escape dynamic output where custom code is involved.
- Test at least one populated and one empty record.
- Do not guess field names or write unverified meta keys.

## Forms

Confirm:
- Field labels and required state.
- Validation and error messaging.
- Success message/redirect.
- Email recipient and sender configuration.
- SMTP/deliverability assumptions.
- Consent/privacy language.
- Spam protection.
- Mobile usability.

Never send test messages to real customers unless authorized.

## WooCommerce

Use a staging/test environment for checkout. Verify product data, variations, stock, cart, checkout, taxes, shipping, payment gateway test mode, account pages, order emails, and responsive behavior. Never make a live purchase without explicit permission.

## Elementor import/export

Use official Elementor export/import UI or a documented supported mechanism. Inspect imported templates before applying. Do not construct undocumented internal Elementor JSON or directly write Elementor post meta as a shortcut.
