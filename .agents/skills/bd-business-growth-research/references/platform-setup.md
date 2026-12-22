# Cross-Platform Installation and Use

This package uses a plain Markdown `SKILL.md` with YAML frontmatter plus linked reference files. The core business workflow is portable, but platform installation, file support, automatic invocation, and available tools vary by account and can change.

## Claude

Claude currently supports custom Skills on Free, Pro, Max, Ultra, Team, and Enterprise plans, provided code execution/file creation is enabled. Current instructions:

1. Open Claude Settings → Capabilities.
2. Enable Code execution and file creation (the setting may appear as “Create and edit files” in the updated layout).
3. Open Customize → Skills.
4. Choose the option to create/upload a skill and upload the ZIP package.
5. Enable the skill and test it with one market-research task and one sales-analysis task.

Official guides:
- https://support.claude.com/en/articles/12512180-use-skills-in-claude
- https://support.claude.com/en/articles/12512198-how-to-create-custom-skills

The ZIP is arranged with the `bd-business-growth-research/` folder at its root, and the folder name matches the skill name. If Claude's upload screen rejects a package, check its current packaging guidance and ensure the ZIP contains the skill folder (not loose files only).

## Gemini

For personal Google Accounts, Google began transitioning Gems to Skills in November 2026. Skills can be used in Gemini chat and can be invoked by their skill name; availability for work/school accounts may follow a different rollout.

For a new skill:
1. Open Gemini on the web: https://gemini.google.com/ .
2. Open Customize → Skills.
3. Select Create → Create manually.
4. Copy the name, description, and instruction text from `SKILL.md` into the corresponding fields (the main file's body is the instruction text; preserve the reference-file links if the interface supports them).
5. Create the skill.
6. To attach supporting files, use the Skills page's download/replace workflow described by Google's current help article. Keep the skill folder lowercase with hyphens, matching the name, and place `SKILL.md` plus the reference files inside it.

Google's current help says imported skills from other platforms can be created by uploading `SKILL.md`; additional files can be added by downloading the skill ZIP, placing `SKILL.md` with the files in the matching folder, and replacing the skill. Current file limit and file-type support may change; check the live help page.

Official guide: https://support.google.com/gemini/answer/18560919

## ChatGPT

ChatGPT now has a native Skills experience, but access is currently limited to eligible Business, Enterprise, Healthcare, and Edu accounts, subject to workspace settings and product availability. Skills can be uploaded from the Plugins → Skills area when the account is eligible. Plugins can package skills and connected apps.

For an eligible account:
1. Open Plugins in the ChatGPT sidebar.
2. Open the Skills tab.
3. Choose Add → Upload from your computer.
4. Upload the ZIP package and install/enable it.
5. Test explicit invocation and a normal request that should trigger it.

Official guide: https://help.openai.com/en/articles/20001066-skills-in-chatgpt

### ChatGPT Free / account without Skills access

Use this compatibility method:
1. Extract the package.
2. Start a new ChatGPT conversation (or a Project, if available to your account).
3. Attach `SKILL.md` and the relevant files from `references/` (for a full setup, attach all Markdown files).
4. Paste the complete text from `CHATGPT-STARTER-PROMPT.md` as the first message.
5. Ask a concrete business question and remind ChatGPT to use the attached references.

This is a reusable conversation setup, not a native installed Skill. It may need to be repeated in another conversation. ChatGPT plan and feature availability can change, so check the current Skills help page before assuming a native upload is available.

## Coding Agents & GitHub CLI (`gh skill install`)

For AI coding agents supporting the open [Agent Skills Standard](https://agentskills.io/specification):

```bash
# Install via GitHub CLI (v2.90.0+)
gh skill install zhsaikot/AI-skills-zhs bd-business-growth-research --agent claude-code
# Other supported agents: antigravity | gemini-cli | cursor | github-copilot | codex
```

| Agent / Tool | Project-Local Path | Global User Path |
|---|---|---|
| Google Antigravity | `.agents/skills/` | `~/.gemini/config/skills/` |
| Gemini CLI | `.gemini/skills/` | Active Gemini CLI global skills path |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Cursor | `.cursor/skills/` | `~/.cursor/skills/` |
| OpenAI Codex CLI | `.agents/skills/` | `~/.agents/skills/` |
| GitHub Copilot | `.github/skills/` | `~/.copilot/skills/` |

## Portability notes

- Use the exact skill name `bd-business-growth-research` wherever a platform asks for a skill name.
- Keep `SKILL.md` and the reference files together. Relative links assume the package structure is preserved.
- If a platform only accepts one instruction field, paste the `SKILL.md` body and upload the reference files separately as knowledge/context.
- A skill is instructions and knowledge—not an automatic connection to Facebook, Google Analytics, Search Console, Meta Ads Manager, Shopify, a POS, or private business data.
- The AI can analyze accounts only when the user provides exports/screenshots or connects a supported tool with appropriate permission.
- Re-check the platform's own current documentation when installing; UI labels and feature eligibility can change.
