# Elementor AI Developer Skill for Google Antigravity

A production-oriented Antigravity Agent Skill for planning, designing, building, customizing, auditing, and troubleshooting WordPress + Elementor Pro websites.

## Install (workspace scope — recommended for one project)

Copy the `elementor-ai-developer` folder into your site's workspace:

`.agents/skills/elementor-ai-developer/`

The resulting path must be:

`.agents/skills/elementor-ai-developer/SKILL.md`

## Install globally (all Antigravity workspaces)

Copy the folder to:

`~/.gemini/config/skills/elementor-ai-developer/`

On Windows, the home directory is usually `C:\Users\<YourUser>\`, so the destination is typically:

`%USERPROFILE%\.gemini\config\skills\elementor-ai-developer\`

## Activate

- Open/reload the Antigravity workspace after installing.
- In the agent prompt, invoke `/elementor-ai-developer`.
- Or ask naturally: "Use the Elementor AI Developer skill to audit and rebuild my homepage..."
- If it does not appear, confirm the exact folder path and that `SKILL.md` is directly inside the skill folder, then restart/reload Antigravity.

## Important capability note

The skill provides instructions and repeatable procedures; it does not grant WordPress credentials, browser control, terminal access, hosting access, or permission to publish. Actual website operations require the relevant Antigravity tools and an authenticated, authorized session. The skill explicitly requires the agent to disclose unavailable access and avoid claiming unverified changes.

## Included files

- `SKILL.md` — main skill manifest and end-to-end operating rules
- `references/` — safe access, Elementor patterns, design/responsive rules, code standards, QA, and workflow
- `examples/` — project intake template and reusable prompts
- `templates/design-tokens.css` — starter token sheet to customize per brand

## Suggested first prompt

"Use `/elementor-ai-developer`. Inspect my WordPress/Elementor environment and the current website. Do not change anything yet. Give me an audit of the theme, Elementor setup, existing templates, plugins relevant to the requested work, desktop/mobile issues, and a proposed implementation plan. Clearly identify what access you have and what you cannot inspect."
