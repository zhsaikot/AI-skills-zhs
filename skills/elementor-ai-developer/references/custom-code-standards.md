# Custom Code Standards

## CSS

- Prefix classes to avoid collisions (for example `zia-hero`, `client-card__title`).
- Scope rules to a component or page wrapper.
- Avoid styling generic tags globally unless the scope is deliberate.
- Prefer class selectors over brittle Elementor-generated IDs.
- Use CSS custom properties for repeated tokens.
- Keep desktop rules stable when adding tablet/mobile overrides.
- Avoid `!important`; if unavoidable, explain why and keep scope narrow.
- Include focus, hover, active, disabled, and reduced-motion states where applicable.

Example:

```css
/* Scoped to the specific Elementor section */
.zia-hero {
  --hero-gap: clamp(1.5rem, 4vw, 4rem);
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(280px, .9fr);
  gap: var(--hero-gap);
  align-items: center;
}

@media (max-width: 767px) {
  .zia-hero {
    grid-template-columns: 1fr;
  }
}
```

## JavaScript

- Prefer vanilla JavaScript.
- Wrap code in a function/module scope.
- Avoid global variables and duplicate listeners.
- Use event delegation for repeated/dynamic elements.
- Handle Elementor frontend re-rendering if the widget is dynamically initialized.
- Check element existence before use.
- Avoid arbitrary timeouts as an initialization strategy.
- Clean up observers/listeners when appropriate.
- Do not log private form values or user data.

## PHP / WordPress

- Use WordPress hooks rather than editing core files.
- Prefix functions, classes, hooks, and option names.
- Sanitize input, validate permissions, verify nonces, and escape output.
- Use `$wpdb->prepare()` for SQL where applicable.
- Check capability before privileged actions.
- Avoid direct database writes to Elementor internal structures.
- Keep custom functionality in a child theme or purpose-built plugin.
- Follow WordPress Coding Standards.

## Delivery format

When providing code:
1. State exact file/location or Elementor UI location.
2. Explain whether code replaces or supplements existing code.
3. Provide complete code, not an unexplained fragment.
4. State prerequisites and dependencies.
5. Explain how to test and roll back.
6. Avoid claiming code has been deployed unless verified.
