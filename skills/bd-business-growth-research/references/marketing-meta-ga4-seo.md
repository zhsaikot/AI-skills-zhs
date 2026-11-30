# Marketing, Meta Ads, GA4, and SEO Playbook

## 1. Marketing strategy before campaign setup

Start with:
- Commercial goal: revenue, qualified leads, store visits, appointments, repeat purchases, awareness, or app installs.
- Customer segment and buying trigger.
- Offer: product/service, price, bundle, guarantee, delivery, financing, consultation, or trial.
- Proof: reviews, demonstrations, case studies, certifications, transparent policies, before/after evidence where truthful and allowed.
- Conversion path: shop, landing page, form, phone, WhatsApp, Messenger, booking, marketplace, or physical location.
- Follow-up owner and response SLA.
- Gross and contribution margin, stock/capacity, and sales-team ability to handle demand.

A campaign cannot fix a weak product, misleading offer, slow response, broken checkout, or unprofitable unit economics.

## 2. Meta / Facebook / Instagram research

Before recommending a campaign, inspect as available:
- Facebook Page and Instagram profile completeness.
- Business portfolio, ad account, pixel/dataset, domain, connected destination, and access/security hygiene.
- Ad history and current campaign structure.
- Customer/audience fit and geographic reach.
- Creative formats, hooks, angles, proof, CTA, offer, and destination.
- Lead response speed, message quality, call handling, order confirmation, and sales outcome.
- Tracking quality, event match, duplicate events, consent, and attribution settings.

### Meta Ad Library research

Use the official Meta Ad Library: https://www.facebook.com/ads/library/ . Search by advertiser, brand, category, and relevant keywords. Observe:
- Active creatives and format mix.
- Repeated hooks, offers, proof points, objections addressed, and CTAs.
- Destination type (website, messaging, or other visible path).
- Variations and apparent creative testing.
- How the same brand communicates across time, when historical visibility is available.

Do not claim to know exact spend, targeting, audience size, conversion rate, sales, ROAS, or profitability from a standard commercial Ad Library listing. Do not assume a long-running ad is profitable; it may be a test, awareness, or low-budget ad.

### Campaign planning framework

Map campaign to the business outcome and current Ads Manager options. Meta's campaign objective labels and interface may change, so check current official documentation.

For each campaign define:
- Objective and optimization event.
- Audience hypothesis and exclusions (only where appropriate and policy-compliant).
- Placements and geography.
- Budget, test duration, and stop/continue criteria.
- Creative hypothesis and versions.
- Landing destination and CTA.
- Tracking and post-click sales process.
- Lead quality or purchase-quality feedback loop.

Recommended test matrix:
- 2–4 distinct customer/problem angles.
- 2–3 creative executions per strong angle (for example UGC-style demonstration, product demo, testimonial, comparison, founder/expert explanation, offer-led graphic, short vertical video).
- One clear offer and destination per test where possible.
- Keep the budget small enough to limit downside; do not invent a universal “ideal daily budget.”
- Avoid changing audience, creative, offer, and destination all at once if the purpose is to learn which variable drove the result.

For local businesses, use radius/location targeting only when service radius, delivery, or store access supports it. For lead-generation, optimize for qualified appointments or sales outcomes when the data and volume support it—not just cheap form submissions.

### Meta measurement

Use Meta Ads Manager and Events Manager with the actual date range and attribution setting. Track:
- Spend, reach, impressions, frequency, CPM.
- Link CTR, outbound clicks, CPC, landing page views where available.
- Leads/messages, qualified leads, appointments, confirmed orders, completed sales.
- Cost per qualified lead, cost per acquisition, revenue, gross/contribution profit.
- Creative-level outcomes, frequency fatigue, placement, region, and audience segments.

Do not compare campaign results when the attribution windows, event definitions, date ranges, currencies, or tracking coverage differ without adjusting the interpretation.

### Pixel and Conversions API

For websites, confirm whether the Meta Pixel is installed correctly, events fire once, key events match the funnel, and event data is permitted and appropriately protected. Consider Conversions API or a supported partner integration where suitable. Deduplicate browser/server events with the correct event identifiers. For offline sales, use an appropriate CRM/offline-conversion workflow where consent, platform terms, and local requirements allow.

Never send sensitive personal data or unnecessary customer information. Follow Meta Business Tools Terms, advertising standards, and privacy obligations. Do not treat CAPI as a substitute for consent, good data governance, or correct event design.

## 3. GA4 and measurement design

### Start with business questions

Examples:
- Which channels generate qualified customers, not merely traffic?
- Which product/category has the highest contribution profit?
- Where do users abandon the purchase journey?
- Which campaigns bring customers who return?
- Do store promotions, QR codes, calls, or WhatsApp enquiries convert into sales?

### Build a measurement plan

For each event define:
- Event name.
- Business meaning.
- Trigger and trigger conditions.
- Parameters and data source.
- Whether it is a key event.
- QA method and owner.
- Privacy/consent requirement.

Suggested ecommerce events where they match the actual user journey:
- `view_item_list`, `select_item`, `view_item`
- `add_to_cart`, `remove_from_cart`, `view_cart`
- `begin_checkout`, `add_shipping_info`, `add_payment_info`
- `purchase` and (where relevant) refund/returns tracking through an appropriate data process

Suggested lead/service events:
- `generate_lead` or a clearly named lead event.
- `form_start`, `form_submit` when useful and not duplicative.
- `click_to_call`, `click_whatsapp`, `booking_complete`, `appointment_attended` where tracking is technically and legally appropriate.

Do not mark every click as a key event. Define a genuine business outcome as a key event. Do not send duplicate purchase events; use a unique transaction/order identifier and test the complete checkout process.

### GA4 QA checklist

- Correct GA4 property, web stream, timezone, currency, and domain/cross-domain setup.
- Consent mode and cookie/privacy configuration appropriate to the business and applicable laws.
- Internal/developer traffic filters and unwanted referrals configured thoughtfully.
- UTM naming conventions documented and consistent.
- Events tested in DebugView/Realtime and checked after normal processing.
- Purchase value, currency (BDT where relevant), tax, shipping, discount, items, and transaction ID validated.
- Cross-domain checkout/payment gateway behavior verified.
- Duplicate page views, tags, key events, and purchases ruled out.
- Referral/paid/organic/direct attribution interpreted cautiously.
- Google Ads and Search Console links configured where relevant and permitted.

GA4's event reports may take time to populate; use Realtime/DebugView for immediate checks and standard reports for processed data. Never claim complete attribution when browser restrictions, consent, ad blockers, cross-device behavior, or offline sales create gaps.

### Useful acquisition and conversion metrics

- Users/sessions by channel/source/medium/campaign.
- Engagement rate and engaged sessions (interpret with intent).
- Landing-page session-to-lead/purchase conversion rate.
- Ecommerce funnel progression and abandonment.
- Revenue, purchase count, average order value, item performance.
- Key-event rate and key events by source/medium/campaign.
- New vs returning users/customers where identity and reporting support it.

GA4 is not automatically a source of truth for all financial sales. Reconcile it to ecommerce, POS, order-management, CRM, or accounting records.

## 4. UTM convention

Use a consistent pattern, for example:

`utm_source=facebook`
`utm_medium=paid_social`
`utm_campaign=bd_dhaka_eid_launch_2027`
`utm_content=video_problem_solution_v1`
`utm_term=` only when relevant, usually keyword-related campaigns.

Use lowercase, underscores or hyphens consistently, no personally identifiable data, and a shared naming sheet. Don't put customer phone numbers, names, emails, or sensitive attributes into URLs.

## 5. Offline attribution

For shops, clinics, restaurants, education providers, service providers, and B2B sales, connect marketing to actual outcomes using:
- Unique coupon/promo code.
- QR code or tracked landing page per campaign/location.
- “How did you hear about us?” recorded at POS/CRM (allow “not sure”).
- Call tracking where lawful and disclosed as required.
- Lead source and final sale source fields in CRM.
- Campaign ID in appointment/order records.
- Daily sales and returns reconciliation.

Avoid claiming precise attribution when customers see several channels before visiting or buying. Use “assisted” and “self-reported” categories where appropriate.

## 6. SEO and local search

### Technical SEO

- Crawl/indexability, robots.txt, XML sitemap, canonical tags, redirects, duplicate URLs.
- Mobile usability, page speed/Core Web Vitals, HTTPS, broken links, rendering, and crawl paths.
- Titles, meta descriptions, headings, image alt text, descriptive URLs, internal links.
- Structured data only where valid and supported by visible page content.
- Search Console indexing, queries, clicks, impressions, CTR, and page coverage.

### On-page and content strategy

- Map one primary intent/topic to each important page.
- Separate informational, commercial investigation, transactional, and local intent.
- Build useful product/service pages with original descriptions, specifications, pricing clarity, FAQs, proof, delivery/service areas, warranty/return terms, and genuine expertise.
- Publish content that answers real customer questions; do not mass-produce thin or copied pages.
- Refresh outdated information and cite authoritative sources for sensitive claims.
- Plan internal links and content clusters around actual offerings and expertise.

### Local SEO for Bangladesh

- Maintain an eligible, accurate Google Business Profile (name, category, address/service area, hours, phone, website, photos, services/products).
- Keep business details consistent across the website and trusted local listings.
- Ask genuine customers for reviews without buying, fabricating, or coercing them. Respond professionally.
- Create useful location/service pages only where the business genuinely serves customers; avoid doorway pages for every neighborhood.
- Track calls, direction requests, website actions, appointment bookings, and store visits where available.

### Keyword research

Cluster by:
- Product/service + location.
- Problem + solution.
- Price/budget + category.
- Comparison/best/alternative.
- Near-me and local service terms.
- Brand/model/SKU where relevant.
- Bangla, English, and transliterated variants as appropriate.

Record intent, estimated volume source/date, competition indicator, SERP features, commercial relevance, and page to target. Search volume is an estimate, not a forecast of customers.

## 7. Content and creative system

Create a content matrix:
- Education: explain the problem and buying criteria.
- Demonstration: show how the product/service works.
- Proof: genuine reviews, case studies, process, credentials, or results.
- Objection handling: price, quality, delivery, warranty, returns, safety, compatibility.
- Offer: bundle, seasonal promotion, consultation, free assessment, or value add.
- Trust: real team/location/process, transparent policies, FAQs.

For Bangla-speaking audiences, use natural local language and avoid awkward literal translation. Do not use false claims, fabricated testimonials, fake before/after results, manipulated scarcity, or unsupported health/financial guarantees.

## 8. Funnel diagnosis

Use this diagnostic logic:
- Low impressions/reach → distribution, budget, audience, auction, creative eligibility.
- Impressions but weak click response → hook, relevance, creative, offer, audience-message fit.
- Clicks but weak landing-page engagement → load speed, message match, usability, trust, destination error.
- Engagement but few leads/orders → offer, price, product details, CTA, forms, checkout, stock, delivery/payment friction.
- Leads but few sales → lead intent, response time, follow-up, qualification, pricing, sales skills, trust.
- Orders but low profit → discounts, COGS, delivery subsidy, fees, returns, failed COD, waste, and ad acquisition cost.
- First purchase but poor retention → product quality, onboarding, service, replenishment, loyalty, or customer fit.

## 9. Reporting cadence

- Daily: spend pacing, stock/capacity, urgent tracking errors, lead response backlog.
- Weekly: campaign/creative performance, lead quality, sales by channel, conversion bottlenecks.
- Monthly: cohort/retention, contribution margin, CAC, channel mix, SEO progress, product mix, returns, cash flow, and strategic tests.

Every report should state date range, timezone, source system, metric definition, attribution settings, and known data gaps.
