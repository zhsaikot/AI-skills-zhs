# Contributing to AI-skills-zhs

Thank you for your interest in contributing! This repository follows the open [Agent Skills Standard](https://agentskills.io/specification) so every skill works seamlessly across Google Antigravity, Gemini CLI, Claude Code, Cursor, GitHub Copilot, and OpenAI Codex CLI.

## How to Submit a New Skill

1. **Fork & branch**
   ```bash
   git checkout -b feat/add-my-skill
   ```

2. **Create the skill folder under `skills/`**
   ```text
   skills/my-skill-name/
   ├── SKILL.md          # Required: YAML frontmatter + clear instructions
   ├── README.md         # Recommended: overview, workflow diagram & examples
   ├── references/       # Optional: deep technical docs loaded on demand
   ├── examples/         # Optional: templates or sample prompts
   └── assets/           # Optional: reusable static templates
   ```

3. **Follow the Agent Skills `SKILL.md` frontmatter rules**
   - `name` *(required)*: lowercase alphanumeric + single hyphens (`a-z`, `0-9`, `-`), max 64 chars, **must match the folder name exactly**.
   - `description` *(required)*: clear non-empty summary of what the skill does and **when an agent should trigger it** (max 1024 chars).
   - Keep `SKILL.md` lean and actionable; move bulky reference material into `references/`.

   ```yaml
   ---
   name: my-skill-name
   description: Does X and Y cleanly. Use when working on Z tasks.
   ---
   ```

4. **Sync `.agents/skills/`**
   This repo mirrors `skills/` into `.agents/skills/` so opening the repository directly auto-loads all skills in Antigravity and compatible tools. Run the sync helper after any edit:
   ```powershell
   .\scripts\sync-skills.ps1
   ```
   *(On macOS/Linux, copy `skills/<name>/` into `.agents/skills/<name>/` and update `../../assets/banners/` in its `README.md` to `../../../assets/banners/`.)*

5. **Add visuals & update documentation**
   - Optional: add a matching SVG banner in `assets/banners/my-skill-name.svg` (keep it lightweight and valid XML).
   - Add your skill to the **Quick Overview Table**, **Skills Gallery**, and **Example Prompts** in the root `README.md`.
   - Record the addition under `[Unreleased]` in `CHANGELOG.md`.

6. **Validate & open a Pull Request**
   - Run `python scripts/validate-skills.py` (also enforced automatically by GitHub Actions CI).
   - Ensure no secrets, API keys, tokens, or personal credentials exist in any file.
   - Verify `gh skill publish --dry-run` passes if you have GitHub CLI v2.90+.
   - Open a PR describing what the skill does, which agents you tested it with, and any sample prompts.

## Reporting Issues or Suggesting Ideas

Open a GitHub Issue with:
- The skill name (or idea for a new skill).
- Which AI agent you are using (Antigravity, Claude Code, Cursor, Copilot, Codex, Gemini CLI).
- The prompt you tried and what could be improved.
