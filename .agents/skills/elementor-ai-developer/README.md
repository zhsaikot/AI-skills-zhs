<p align="center">
  <img src="../../../assets/banners/elementor-ai-developer.svg" alt="Elementor AI Developer" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Category-WordPress%20%2B%20Elementor-EC4899?style=flat-square" alt="WordPress and Elementor" />
  <img src="https://img.shields.io/badge/Stack-WooCommerce%20%7C%20JetEngine-A855F7?style=flat-square" alt="Stack" />
  <img src="https://img.shields.io/badge/Focus-Responsive%20UI%20%26%20QA-6366F1?style=flat-square" alt="Focus" />
</p>

# Elementor AI Developer Skill for Google Antigravity

A production-oriented Antigravity Agent Skill for planning, designing, building, customizing, auditing, and troubleshooting WordPress + Elementor Pro websites.

## Workflow at a glance

```mermaid
flowchart LR
    A["1. Environment<br/>&amp; Site Audit"] --> B["2. Design Tokens<br/>&amp; Layout Plan"]
    B --> C["3. Elementor Pro<br/>&amp; Custom Code"]
    C --> D["4. Responsive &amp;<br/>Performance QA"]
```

## Install (multi-agent via GitHub CLI)

```bash
# GitHub CLI (v2.90.0+)
gh skill install zhsaikot/AI-skills-zhs elementor-ai-developer --agent claude-code
# Other agents: antigravity | gemini-cli | cursor | github-copilot | codex
```

| Agent / Tool | Project-Local Path | Global User Path |
|---|---|---|
| Google Antigravity | `.agents/skills/` | `~/.gemini/config/skills/` |
| Gemini CLI | `.gemini/skills/` | Active Gemini CLI global skills path |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Cursor | `.cursor/skills/` | `~/.cursor/skills/` |
| OpenAI Codex CLI | `.agents/skills/` | `~/.agents/skills/` |
| GitHub Copilot | `.github/skills/` | `~/.copilot/skills/` |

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
