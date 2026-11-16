# Practical Project Workflow

## Stage A — Intake
Create a concise project brief containing:
- Site/environment
- Business and audience
- Goal and primary conversion
- Pages and features
- Brand assets/content
- Reference links
- Technical constraints
- Access level
- Acceptance criteria

Use `examples/project-intake-template.md`.

## Stage B — Audit and plan
Deliver:
- Existing-site audit (if applicable)
- Sitemap
- Page-by-page section outline
- Reusable component list
- Design direction and tokens
- Functional requirements
- Risks/dependencies
- Questions that block safe implementation

## Stage C — Design approval
For substantial redesigns, present:
- Homepage visual direction
- Header/footer direction
- Typography and color system
- One representative inner-page pattern
- Mobile behavior

Ask for approval before building many pages if the design direction is materially uncertain. If the user explicitly delegated design decisions, proceed with reasonable assumptions.

## Stage D — Build
Recommended order:
1. Global settings and tokens
2. Header/footer
3. Reusable buttons/cards/forms
4. Homepage
5. Inner pages
6. Dynamic templates
7. Integrations
8. Responsive refinements

## Stage E — QA
Use `references/qa-acceptance-checklist.md`. Fix high-severity defects first:
- Critical: broken navigation, form/checkout failure, data exposure, unusable mobile layout.
- High: major visual breakage, missing primary CTA, dynamic content failure.
- Medium: spacing inconsistencies, non-critical visual defects.
- Low: minor polish.

## Stage F — Handoff
Provide:
- Summary
- Pages/templates changed
- Custom code locations
- Plugins/dependencies added (if any)
- QA performed
- Outstanding items
- Rollback notes
