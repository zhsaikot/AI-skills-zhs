# Official documentation map

Use these primary sources to verify details. Prefer the page specific to the target API and target WordPress version over generic tutorials.

## Block Editor fundamentals

- Block Editor Handbook: https://developer.wordpress.org/block-editor/
- Block API / `block.json`: https://developer.wordpress.org/block-editor/getting-started/fundamentals/block-json/
- Block API versions: https://developer.wordpress.org/block-editor/reference-guides/block-api/block-api-versions/
- Block supports: https://developer.wordpress.org/block-editor/reference-guides/block-api/block-supports/
- `@wordpress/create-block`: https://developer.wordpress.org/block-editor/reference-guides/packages/packages-create-block/
- `@wordpress/scripts`: https://developer.wordpress.org/block-editor/reference-guides/packages/packages-scripts/
- Official Gutenberg source: https://github.com/WordPress/gutenberg

## Authoring and composition

- Block patterns: https://developer.wordpress.org/block-editor/reference-guides/block-api/block-patterns/
- Block variations: https://developer.wordpress.org/block-editor/reference-guides/block-api/block-variations/
- Block transforms: https://developer.wordpress.org/block-editor/reference-guides/block-api/block-transforms/
- InnerBlocks: https://developer.wordpress.org/block-editor/how-to-guides/block-tutorial/nested-blocks-inner-blocks/
- Data package: https://developer.wordpress.org/block-editor/reference-guides/packages/packages-data/

## Themes / FSE

- Theme Handbook: https://developer.wordpress.org/themes/
- Theme.json introduction: https://developer.wordpress.org/themes/global-settings-and-styles/introduction-to-theme-json/
- Theme.json reference: https://developer.wordpress.org/block-editor/reference-guides/theme-json-reference/
- Version-specific schema: `https://schemas.wp.org/wp/<version>/theme.json`
- Global settings and styles: https://developer.wordpress.org/block-editor/how-to-guides/themes/global-settings-and-styles/

## Dynamic data and interactions

- Interactivity API: https://developer.wordpress.org/block-editor/reference-guides/interactivity-api/
- Interactivity package: https://developer.wordpress.org/block-editor/reference-guides/packages/packages-interactivity/
- Block Bindings API: https://developer.wordpress.org/block-editor/reference-guides/block-api/block-bindings/
- REST API handbook: https://developer.wordpress.org/rest-api/
- Plugin handbook: https://developer.wordpress.org/plugins/

## Quality

- WordPress Coding Standards: https://developer.wordpress.org/coding-standards/wordpress-coding-standards/
- Accessibility in Gutenberg: https://developer.wordpress.org/block-editor/contributors/accessibility/
- Accessibility testing: https://developer.wordpress.org/block-editor/contributors/accessibility-testing/
- Plugin security: https://developer.wordpress.org/plugins/security/
- Internationalization: https://developer.wordpress.org/plugins/internationalization/

## Skill format and agent installation

- Agent Skills specification: https://agentskills.io/specification
- Antigravity skills: https://antigravity.google/docs/skills/
- Gemini CLI skills tutorial: https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/tutorials/skills-getting-started.md
- Claude Agent Skills: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- OpenAI / Codex skills: https://developers.openai.com/api/docs/guides/tools-skills

## Version verification protocol

1. Query the project's actual WordPress and PHP versions.
2. Check whether Gutenberg plugin is installed; Core and plugin APIs can differ.
3. Open the official page for the relevant API and inspect minimum requirements / availability.
4. For theme.json, use a release-specific schema.
5. Check current package docs and installed dependency versions.
6. If docs and installed code disagree, explain the conflict and prefer the target site's actual supported contract unless the user approves an upgrade.
7. Record the compatibility assumption in the final handoff.
