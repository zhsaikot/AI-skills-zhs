# Website QA Acceptance Checklist

## Visual
- [ ] Desktop layout matches approved design.
- [ ] Tablet layout is intentional.
- [ ] Mobile layout is intentional.
- [ ] No horizontal overflow at tested widths.
- [ ] Typography, spacing, colors, and image crops are consistent.
- [ ] Header/footer display correctly.
- [ ] No overlapping, clipped, or hidden content.

## Functional
- [ ] Navigation links work.
- [ ] CTA buttons work and point to correct destinations.
- [ ] Phone/email links work.
- [ ] Forms validate and show correct success/error states.
- [ ] Form delivery path is confirmed safely.
- [ ] Dynamic listings, filters, and pagination work.
- [ ] WooCommerce flows tested in test mode when applicable.
- [ ] Consent and integrations behave as intended.

## Accessibility
- [ ] Heading hierarchy is logical.
- [ ] Images have appropriate alt text (decorative images have empty alt).
- [ ] Form controls have labels.
- [ ] Keyboard navigation works.
- [ ] Focus indicator is visible.
- [ ] Contrast is adequate.
- [ ] Reduced-motion preference is respected.

## Technical
- [ ] No new critical console errors.
- [ ] No unexplained failed network requests introduced.
- [ ] Changes persist after reload.
- [ ] No unintended global CSS/template regressions.
- [ ] Images are appropriately sized and optimized.
- [ ] Core Web Vitals basics checked (LCP hero not lazy-loaded, explicit media dimensions for CLS, minimal heavy JS/popups for INP).
- [ ] Elementor CSS regenerated / relevant cache cleared after changes.
- [ ] WooCommerce custom hooks/queries confirmed compatible with HPOS (when applicable).
- [ ] SEO metadata and URL structure are preserved/reviewed.
- [ ] Cache behavior checked after changes.

## Handoff
- [ ] Changed pages/templates listed.
- [ ] Code/settings changes described.
- [ ] Tests and viewport widths listed.
- [ ] Incomplete checks and known risks stated.
- [ ] Rollback path recorded for material changes.
