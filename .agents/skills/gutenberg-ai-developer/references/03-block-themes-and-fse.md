# Block themes and Full Site Editing

Use this reference for block themes, Site Editor work, global styles, templates, and patterns.

## Block theme anatomy

A typical block theme may include:

```text
theme-name/
├── style.css
├── theme.json
├── functions.php
├── templates/
│   ├── index.html
│   ├── front-page.html
│   ├── home.html
│   ├── single.html
│   ├── page.html
│   ├── archive.html
│   ├── search.html
│   └── 404.html
├── parts/
│   ├── header.html
│   └── footer.html
├── patterns/
│   ├── hero.php
│   └── content-grid.php
└── styles/
    └── dark.json
```

Only add files required by the design and WordPress theme requirements. Follow the current Theme Handbook for registration and headers.

## theme.json workflow

1. Detect the minimum supported WordPress release.
2. Use that release's schema and the current Theme Handbook.
3. Define `version`, `settings`, and `styles` with intentional, reusable values.
4. Set layout widths, content/wide sizes, color palette, typography, spacing, gradients, and block-specific options only when useful.
5. Use `settings.blocks` / block-level style configuration when a setting should be limited to specific blocks.
6. Ensure the editor exposes only controls the client should use; excessive free-form options can break consistency.
7. Validate JSON and test global styles in both the Site Editor and frontend.

Avoid using a newer `theme.json` feature just because it appears in the newest docs. Match the target Core version. Do not replace user Global Styles stored in the database with theme defaults unless requested.

## Templates and template parts

- Templates are HTML files made from serialized block markup and are registered by location.
- Template parts are reusable structural pieces such as header/footer.
- Use the correct semantic wrapper tags and accessible navigation structure.
- Use Core blocks for site title, site logo, navigation, query loop, post title/content/date/author, pagination, and other standard functionality before building replacements.
- Keep template parts focused and avoid duplicating the same header/footer markup.
- Confirm how template hierarchy and user-customized Site Editor templates interact with theme files.

## Patterns

Patterns are a practical way to deliver design systems to editors. Register through the `/patterns` auto-registration convention when available or `register_block_pattern()` from PHP. Confirm naming, category, description, viewport preview, and pattern content are valid for the target release.

Use patterns for repeatable hero, feature, pricing, testimonials, CTA, FAQ, editorial, and footer sections. Keep their content editable. Prefer unsynced patterns for starter layouts; use synced patterns only when edits must propagate to every instance. Consider pattern overrides only when supported by the target release and task.

Do not put custom PHP execution into a pattern file beyond the standard registration/metadata mechanism supported by WordPress.

## Style variations and block styles

Use style variations when a theme should offer distinct global palettes/typographic directions. Use block styles when one block needs selectable visual treatments. Give every style a clear label and make sure the generated class is scoped and supported on frontend and editor.

## FSE test matrix

- Site Editor opens without fatal/console errors.
- Header and footer render on relevant templates.
- Front page, posts page, page, single, archive, search, and 404 templates are coherent where included.
- Query Loop has useful empty/loading/pagination behavior.
- Navigation is usable by keyboard and on small screens.
- Global Styles changes are reflected consistently.
- Patterns insert correctly and remain editable.
- Templates do not unexpectedly overwrite database-stored user changes.
