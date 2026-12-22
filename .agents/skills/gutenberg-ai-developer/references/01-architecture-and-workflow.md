# Architecture and project workflow

Use this reference for new sites, large features, repo discovery, and architecture decisions.

## Discovery checklist

1. Read repository instructions and the README.
2. Inspect `git status`; preserve all local changes.
3. Identify whether this is a plugin, classic theme, block theme, child theme, or mixed project.
4. Inspect PHP/Node versions, WordPress target, Gutenberg plugin usage, package manager, lockfile, build commands, test tools, and coding standards.
5. Locate existing blocks, patterns, templates, `theme.json`, custom post types, REST routes, and design tokens.
6. Determine whether the user wants design only, build, design + build, or audit/debug.
7. Record assumptions that materially affect compatibility or architecture.

Never print `.env`, `wp-config.php` secrets, auth tokens, database credentials, private API keys, or unredacted environment dumps.

## Plugin vs theme

**Plugin** is normally the right home for reusable functionality: custom blocks, post types, taxonomies, REST endpoints, dynamic rendering, integrations, and business logic. Functionality should not disappear when a theme is changed.

**Theme** is normally the right home for presentation: typography, color palette, layout, block styles, templates, template parts, and theme-specific patterns.

**Child theme** is usually appropriate when extending a parent theme without forking it. Respect parent theme updates and override only supported surfaces.

**Existing project architecture wins** unless there is a compelling reason to change it. Avoid duplicating build pipelines or registering the same block twice.

## Build-vs-compose decision

Before writing a custom block, ask:

- Can a Core block or combination of Core blocks deliver the behavior?
- Can a block pattern solve the repeatable layout?
- Is the needed change only styling, which belongs in `theme.json` or a block style?
- Does the requirement need a new data model, editor UI, validation, dynamic rendering, or frontend behavior?

A custom block is justified when it provides meaningful reusable editing behavior or a functional unit that is not practical to compose with Core blocks.

## Project workflow

### Phase A — brief and acceptance criteria

Translate the request into observable outcomes. Define page types, responsive states, editable fields, dynamic data sources, user roles, and acceptance criteria. Mark any feature that requires external services, credentials, or production access.

### Phase B — architecture and design

Produce a compact section/block map, data flow, global token plan, and rendering choice. Decide which assets load in editor and frontend. Make the smallest architecture that can support future changes.

### Phase C — implementation

Follow repository conventions. Use official scaffolding for new block plugins, and prefer existing packages/build tools. Keep code readable and componentized without overengineering.

### Phase D — verification

Run the actual available build, lint, PHP, unit, integration, and browser checks. Open the site/editor if a WordPress runtime and browser are available. Check both editor and saved frontend.

### Phase E — handoff

Summarize architecture, files changed, verification evidence, assumptions, manual admin steps, and outstanding runtime checks.

## Example acceptance criteria

- Site owner can edit page copy and media without code changes.
- Reusable sections can be inserted through patterns.
- Global colors and typography can be adjusted centrally.
- The layout works on narrow mobile, tablet, and desktop widths.
- No invalid block warnings appear after save/reload.
- No new console/PHP errors appear in the tested flows.
- Interactive UI supports keyboard and assistive technology.
- Existing saved content and theme customizations remain intact.
