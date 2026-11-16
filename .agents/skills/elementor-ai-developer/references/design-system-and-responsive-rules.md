# Design System and Responsive Rules

## Design tokens

Define tokens before building a multi-page site:
- Primary, secondary, accent, background, surface, text, muted, border, success, warning, danger.
- Heading/body font family and weights.
- Type scale and line-height.
- Content max-width and reading width.
- Spacing scale.
- Radius and shadow scale.
- Button sizes and states.
- Breakpoint behavior.

Use the brand guide if provided. Otherwise propose one coherent visual direction and state assumptions.

## Visual hierarchy

- One clear primary purpose per section.
- Use concise headings and readable body copy.
- Keep CTA labels action-oriented.
- Avoid competing accent colors.
- Keep line lengths comfortable.
- Use whitespace to group related information.
- Use consistent alignment and grid rhythm.
- Use authentic business imagery; don't fabricate trust badges, customer logos, reviews, or credentials.

## Responsive behavior

Test at 1440, 1280, 768, 390, and 320 CSS pixels (or project-specific equivalents).

At each width check:
- No unintended horizontal scroll.
- Header/menu remains usable.
- Hero text and CTA remain visible and readable.
- Grid columns collapse logically.
- Cards have consistent spacing.
- Images use intentional crop/object-position.
- Buttons and inputs are touch-friendly.
- Forms fit without clipping.
- Sticky/fixed elements do not cover content.
- Typography does not become too small or oversized.

Do not assume Elementor's default breakpoints match every project. Inspect Site Settings and use project-defined breakpoints consistently.

## Motion and visual effects

- Motion should communicate hierarchy or state, not distract.
- Respect `prefers-reduced-motion`.
- Avoid parallax and scroll effects when they hurt performance or usability.
- Ensure hover-only information is also available on touch and keyboard.
- Avoid large blur/backdrop-filter effects on mobile unless tested.
