# Example: choosing a native Gutenberg architecture

**Request:** Build a marketing page with a hero, feature grid, testimonial, pricing cards, FAQ, and CTA. Site owner must edit content after launch.

## Recommended composition

| Section | Gutenberg implementation | Reason |
|---|---|---|
| Hero | Core Group + Heading + Paragraph + Buttons + Image, saved as a pattern | No custom behavior; fully editable |
| Feature grid | Core Columns/Grid-capable blocks + Group pattern | Reusable composition |
| Testimonial | Core Quote/Group pattern or a custom block only if it has a repeatable data model | Keep simple content native |
| Pricing cards | Group/Columns pattern for static tiers; custom dynamic block only if pricing is managed as structured data | Avoid needless complexity |
| FAQ | Details block if available in target Core, otherwise a supported accessible disclosure approach | Native editor experience and interaction |
| CTA | Core Group + Button pattern | Reusable section |
| Site header/footer | Block template parts in a block theme, or existing theme header/footer in a classic theme | Site-wide structure |
| Global style | `theme.json` presets and styles | Central design tokens |

## Key decisions

- Use a block theme only if the project calls for full Site Editor control; do not convert an existing classic theme merely for a landing page.
- Use patterns for the visual sections so the client can edit text, links, and media.
- Create a custom block only if the feature needs specialized editing controls, a proper data model, or runtime behavior not met by Core blocks.
- Keep the heading hierarchy, responsive layout, and accessible interactions consistent.

This is an architecture example, not a universal template. Validate block availability and theme architecture against the target WordPress install.
