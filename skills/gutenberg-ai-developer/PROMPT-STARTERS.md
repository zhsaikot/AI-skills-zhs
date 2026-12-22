# Prompt Starters — `gutenberg-ai-developer`

Ready-to-paste prompts for **ChatGPT, Claude Web, Gemini Web**, and CLI coding agents.

> **Tip for Web AI users:** Attach `SKILL.md` (and relevant files from `references/` or `examples/`) in a new chat, then paste one of the prompts below.

---

### 1. Native Block-Theme Landing Page Architecture
```text
Use the gutenberg-ai-developer skill. Design and architect this landing page [describe sections & goal] using native Core blocks, block patterns, and theme.json tokens instead of custom React wrappers. Justify any custom block strictly where Core blocks fall short, and provide a mobile-first block hierarchy map.
```

### 2. Custom Dynamic Block (`block.json` + `render.php`)
```text
Use the gutenberg-ai-developer skill. Create a production-ready dynamic Gutenberg block using apiVersion 3, block.json, and a secure server-rendered render.php template for [describe block]. Include proper escaping, get_block_wrapper_attributes(), i18n strings, minimal scoped CSS, and a verification checklist.
```

### 3. `theme.json` Design System Audit
```text
Use the gutenberg-ai-developer skill. Audit my theme.json file for schema compatibility with WordPress [your WP version], fluid typography scale, color palette contrast, spacing presets, and layout widths. Suggest clean improvements without breaking existing saved content or user Site Editor customizations.
```

### 4. Interactive Front-End Feature (Interactivity API)
```text
Use the gutenberg-ai-developer skill. Add accessible front-end interactivity for [e.g., filterable grid / accordion / tabs] using the WordPress Interactivity API (verify target WordPress version support first). Keep front-end JS minimal, keyboard accessible, and free of editor-only dependencies.
```

### 5. Debug Invalid Block / Migration Without Breaking Posts
```text
Use the gutenberg-ai-developer skill. I am getting an "Attempt Block Recovery / Invalid block" warning on existing posts after updating my custom static block. Diagnose the saved markup mismatch and write a clean deprecation/migration entry that preserves all existing content safely.
```
