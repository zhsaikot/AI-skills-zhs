# Bangladesh Business Growth Strategist

A portable, Bangladesh-focused AI skill for business development, market research, product validation, Meta marketing, GA4, SEO, sales analysis, and business growth.

## Package contents

- `SKILL.md` — core skill instructions and workflows.
- `references/bangladesh-market-research.md` — local research sources, competitor research, market sizing, and Bangladesh-specific considerations.
- `references/marketing-meta-ga4-seo.md` — Meta Ads, creative testing, GA4, tracking, attribution, SEO, and local SEO.
- `references/product-sales-operations.md` — product hunting, sourcing, pricing, unit economics, sales KPIs, and operations.
- `references/templates-and-scorecards.md` — reusable research briefs, scorecards, report formats, and action plans.
- `references/platform-setup.md` — current setup guidance for Claude, Gemini, and ChatGPT, plus a fallback for accounts without native Skills.
- `CHATGPT-STARTER-PROMPT.md` — copy/paste fallback prompt for ChatGPT accounts that cannot install native skills.
- `PROMPT-STARTERS.md` — ready-to-use Bangla/Banglish prompts for common business tasks.

## Quick start

1. Extract the ZIP file.
2. Read `references/platform-setup.md` for the platform you use.
3. Install the skill where native skill support is available. Otherwise, start a new chat, attach the Markdown files, and paste `CHATGPT-STARTER-PROMPT.md`.
4. Give the AI a real business task, such as: “Research demand and competitors for a mid-priced home-organizer brand targeting Dhaka and Chattogram. Estimate unit economics and propose a 30-day validation plan.”

## Design approach

The skill is written in plain Markdown with YAML frontmatter and relative links. It does not depend on a specific model, paid API, external database, browser extension, or code runtime. Browsing and data-analysis tools improve research quality but are not assumed to exist. The AI must disclose when a tool or source is unavailable.

## Important

This skill is a research and decision-support framework, not legal, tax, investment, medical, or regulatory advice. Verify live requirements with the relevant Bangladesh authority and a qualified professional before acting.
