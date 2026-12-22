# Testing, debugging, compatibility, and release

Use this reference before declaring a Gutenberg feature complete or preparing a plugin/theme release.

## 1. Inspect actual commands

Read `package.json`, Composer scripts, CI config, PHPUnit/PHPCS config, and existing tests. Run only the scripts that exist. Do not invent a test command and report it as successful.

Typical checks may include:

```bash
npm run build
npm run lint-js
npm run lint-style
npm test
php -l path/to/changed-file.php
vendor/bin/phpcs --standard=WordPress path/to/changed-file.php
```

Command availability and script names depend on the repo. `@wordpress/scripts` commonly provides build/lint commands, but check the installed version and `package.json`.

Validate JSON:

```bash
node -e "JSON.parse(require('fs').readFileSync('path/to/block.json','utf8')); console.log('valid JSON')"
```

For theme.json, also validate against the correct release schema when tooling is available.

## 2. Editor validation

For each changed block/template:

- Confirm the block appears in the inserter with the correct name/category/icon/description.
- Insert it into a new post/page.
- Test every editable attribute/control.
- Save, reload, and confirm there is no invalid block warning.
- Confirm transforms, duplicate, copy/paste, and nested block behavior when applicable.
- Test old saved content when serialization/deprecations changed.
- Check editor iframe behavior for API versions and supported editor contexts.
- Ensure editor controls remain usable at common panel/viewport sizes.

## 3. Frontend validation

- Check the published/rendered output, not only the editor canvas.
- Test desktop, tablet, and narrow mobile widths.
- Test links, forms, interactions, empty/loading/error states, and logged-in/logged-out states where relevant.
- Inspect browser console and network requests when a browser is available.
- Inspect PHP/server logs when a local/staging environment is available.
- Confirm no private information is exposed to unauthenticated visitors.

## 4. Block theme validation

- Activate/preview the theme in a compatible local or staging WordPress site.
- Open Site Editor and verify templates, parts, global styles, patterns, and navigation.
- Check all relevant template hierarchy cases: front page, posts index, singular page/post, archive, search, and 404.
- Ensure the theme still respects templates/global styles customized in the database.
- Verify style variations and pattern previews where used.

## 5. Compatibility matrix

At minimum, state and verify:

- Minimum WordPress version.
- Latest tested WordPress version available in the environment.
- PHP minimum and tested version(s).
- Gutenberg plugin requirement, if any.
- Node/package toolchain for development only.
- Browser/device coverage available.

Do not claim broad compatibility based on a single local build. For plugins/themes distributed publicly, maintain explicit `Requires at least` / `Requires PHP` metadata and test against those minimums.

## 6. Common failure paths

### Invalid block

Compare current `save()` output, saved HTML, attributes, supports, deprecations, and migrations. Never tell the user to discard the block before diagnosing it.

### Block not in inserter

Check PHP registration, plugin activation, block.json path, namespace/slug, build output, generated asset manifest, editor script errors, and target capability/context.

### Editor works but frontend is unstyled

Check `style` registration, generated CSS file path, enqueue dependencies, build output, theme.json support, and CSS selectors.

### Frontend works but editor preview is broken

Check `editorScript`, `editorStyle`, iframe assumptions, imported components, editor-only CSS, and the use of public Block Editor APIs.

### REST request fails

Inspect route registration timing, namespace/path, auth/nonce, `permission_callback`, CORS, capabilities, request shape, validation, and server response. Do not solve permission failures by making a private route public.

### Interactive feature fails on multiple blocks

Check namespace/store naming, local context, initialization, per-instance state, directive names, script module registration, and race conditions.

## 7. Release checklist

- [ ] Production build succeeds.
- [ ] Lint/static checks pass or exceptions are documented.
- [ ] PHP syntax and configured coding standards pass.
- [ ] Tests are run and outcomes recorded.
- [ ] New and existing content can be saved/reloaded.
- [ ] Frontend and editor behavior verified.
- [ ] Keyboard/accessibility checks completed.
- [ ] Version requirements and readme/changelog metadata updated.
- [ ] No debug logs, secrets, local paths, or dev dependencies accidentally shipped.
- [ ] Generated assets built from source and package contents inspected.
- [ ] Manual activation/migration/admin steps documented.
- [ ] No commit/push/deploy occurs without explicit authorization.
