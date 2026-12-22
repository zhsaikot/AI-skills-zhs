# Prompt Starters — `elementor-ai-developer`

Ready-to-paste prompts for **ChatGPT, Claude Web, Gemini Web**, and CLI coding agents.

> **Tip for Web AI users:** Attach `SKILL.md` (and any relevant file from `references/`) in a new chat, then paste one of the prompts below.

---

### 1. Environment & Homepage Audit (Safe Read-Only First Pass)
```text
Use the elementor-ai-developer skill. Inspect my WordPress/Elementor site without changing anything yet. Audit the active theme, Elementor/Pro setup, Theme Builder templates, plugins relevant to this site, desktop/mobile layout issues, and Core Web Vitals risks. Give me a prioritized action plan and clearly list what you can and cannot inspect.
```

### 2. Rebuild a Section with Native Containers & Design Tokens
```text
Use the elementor-ai-developer skill. Rebuild my homepage hero and pricing section using Elementor Flexbox/Grid Containers, Global Colors/Fonts, and minimal scoped CSS using design tokens. Preserve mobile responsiveness at 1440px, 1280px, 768px, 390px, and 320px. Do not publish to production — prepare a staging implementation plan and QA checklist first.
```

### 3. WooCommerce Product & Checkout QA
```text
Use the elementor-ai-developer skill. Audit my WooCommerce product template, cart, and checkout flow (including HPOS compatibility for any custom hooks). Check mobile usability, button spacing, form validation, and payment flow safety. Report issues grouped by severity (Critical, High, Medium) with minimal safe fixes.
```

### 4. JetEngine Dynamic Listing & Loop Grid Setup
```text
Use the elementor-ai-developer skill. Design a clean JetEngine custom post type and taxonomy structure plus an Elementor Loop Grid template with filters for [describe your listing type, e.g., properties / services / directory]. Specify exact field names, query settings, responsive card layout, and fallback empty states.
```

### 5. Core Web Vitals & Elementor Speed Audit
```text
Use the elementor-ai-developer skill. Diagnose why this Elementor page feels slow or scores poorly on LCP, CLS, or INP. Recommend safe staging tests for CSS Print Method, Inline Font Icons, Improved Asset Loading, hero image lazy-loading, and third-party widget bloat — without breaking styling or caching.
```
