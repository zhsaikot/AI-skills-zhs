<p align="center">
  <img src="../../../assets/banners/gutenberg-ai-developer.svg" alt="Gutenberg AI Developer" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Category-Block%20Editor%20%26%20FSE-0EA5E9?style=flat-square" alt="Block Editor and FSE" />
  <img src="https://img.shields.io/badge/Version-1.1.0-0284C7?style=flat-square" alt="Version 1.1.0" />
  <img src="https://img.shields.io/badge/Focus-Custom%20Blocks%20%7C%20theme.json-4F46E5?style=flat-square" alt="Focus" />
</p>

# Gutenberg AI Developer

A reusable, production-focused Agent Skill for WordPress Gutenberg and the Block Editor. It teaches an AI coding agent to **design and implement** Gutenberg-native websites, block themes, custom blocks, patterns, templates, editor experiences, dynamic data, and interactive features—then verify the result.

## Workflow at a glance

```mermaid
flowchart LR
    A["1. Inspect Repo<br/>&amp; WP Version"] --> B["2. Core Blocks &amp;<br/>theme.json First"]
    B --> C["3. Custom Blocks<br/>&amp; Interactivity"]
    C --> D["4. Security, A11y<br/>&amp; Build Tests"]
```

## What's included

- `SKILL.md` — the main skill manifest and operating instructions.
- `references/` — focused technical playbooks loaded only when a task needs them.
- `assets/implementation-brief.md` — optional brief for larger website/block projects.
- `examples/` — illustrative code patterns, not a substitute for version checks.

## Quick install

```bash
# GitHub CLI (v2.90.0+)
gh skill install zhsaikot/AI-skills-zhs gutenberg-ai-developer --agent claude-code
# Other agents: antigravity | gemini-cli | cursor | github-copilot | codex
```

Extract the ZIP and copy the entire `gutenberg-ai-developer` folder into the location used by your agent. Do not copy only `SKILL.md`; keep the `references`, `assets`, and `examples` folders beside it.

### Agent locations (current documented defaults)

| Agent / environment | Project-local folder | User-level folder |
|---|---|---|
| Antigravity | `.agents/skills/gutenberg-ai-developer/` | `~/.gemini/config/skills/gutenberg-ai-developer/` or `~/.agents/skills/gutenberg-ai-developer/` |
| OpenAI Codex | `.agents/skills/gutenberg-ai-developer/` | `~/.agents/skills/gutenberg-ai-developer/` |
| Gemini CLI | `.gemini/skills/gutenberg-ai-developer/` | Check the active Gemini CLI version's supported global skill directory |
| Claude Code | `.claude/skills/gutenberg-ai-developer/` | `~/.claude/skills/gutenberg-ai-developer/` |

Agent support and discovery paths can change. Check the linked official setup docs if an agent does not discover the skill. For Claude.ai, upload the ZIP from its Skills/customization interface when custom skill uploads are available. ChatGPT/Codex and other clients may expose skills differently; use the client's current skill/customization workflow rather than assuming a local folder is automatically available in every hosted chat product.

### Example: install into the current project

**macOS / Linux** (run from your project root after extracting the ZIP):

```bash
mkdir -p .agents/skills
cp -R /path/to/gutenberg-ai-developer .agents/skills/
```

**Windows PowerShell**:

```powershell
New-Item -ItemType Directory -Force ".agents\skills" | Out-Null
Copy-Item -Recurse "C:\path\to\gutenberg-ai-developer" ".agents\skills\"
```

For Gemini CLI, Claude Code, or another client, replace `.agents/skills` with that client's path from the table.

## Invoke it

Once installed, ask your agent for Gutenberg work in natural language, for example:

- “Use Gutenberg AI Developer to design and build this landing page as a native block-theme page.”
- “Create a reusable dynamic Gutenberg block for this content type and add tests.”
- “Audit this block theme for responsive layout, accessibility, and theme.json compatibility.”
- “Debug the invalid block warning without breaking existing saved content.”

On agents that support slash-command invocation, use `/gutenberg-ai-developer`.

## Design principles

The skill prefers Core blocks and patterns over unnecessary custom blocks; uses `theme.json` for global design tokens; chooses static or dynamic rendering deliberately; and requires actual build/test evidence before claiming completion. It does not assume every current Gutenberg API exists on every WordPress install.

## Version

`1.1.0` — updated 2026-12-22. See `CHANGELOG.md` for changes.

## Official references

- [WordPress Block Editor Handbook](https://developer.wordpress.org/block-editor/)
- [WordPress Theme Handbook](https://developer.wordpress.org/themes/)
- [WordPress/Gutenberg repository](https://github.com/WordPress/gutenberg)
- [Agent Skills format](https://agentskills.io/specification)
