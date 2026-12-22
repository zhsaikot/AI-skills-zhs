## Summary
<!-- Briefly describe what skill you added or improved and why. -->

## Type of Change
- [ ] New skill (`skills/<name>/SKILL.md`)
- [ ] Improvement / bug fix to an existing skill
- [ ] Visual asset / banner / docs / showcase site (`docs/`)
- [ ] Tooling / validator / CI workflow

## Pre-Submission Checklist
- [ ] `SKILL.md` frontmatter follows the [Agent Skills Standard](https://agentskills.io/specification) (`name` matches folder, lowercase kebab-case, `description` <= 1024 chars).
- [ ] Mirrored `skills/` → `.agents/skills/` using `.\scripts\sync-skills.ps1` (or equivalent manual copy).
- [ ] Updated `skills-index.json`, `llms.txt`, and `docs/llms.txt` if adding or renaming a skill.
- [ ] Added or updated `PROMPT-STARTERS.md` when introducing a new skill.
- [ ] Ran `python scripts/validate-skills.py` locally with zero errors.
- [ ] Confirmed **no secrets, API keys, tokens, or personal credentials** are included.

## Tested Agents
<!-- Check the agents you tested this change with (if applicable). -->
- [ ] Google Antigravity
- [ ] Gemini CLI
- [ ] Claude Code
- [ ] Cursor
- [ ] GitHub Copilot
- [ ] OpenAI Codex CLI
