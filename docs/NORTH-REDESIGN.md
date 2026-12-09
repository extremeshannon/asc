# ASC "North" redesign — dev site

Branch `claude/north-redesign`. Built from `Dropbox/Master Website/New EcoSystem/ASC_UI_Mockup_North`
(packages ASC-001…008, visually approved 2026-12-09). Not deployed.

## What changed

- `site/css/site.css` — full rewrite: North tokens (navy / orange / white), Barlow Condensed italic display +
  Inter body, hero, cards, step cards, packages, FAQ accordion, team grid, mountain CTA band, footer.
  Class prefix stays `ps-` so **ASC-CMS generated markup** (`ps-price-*`, `ps-team-list__*`, team profiles) still renders.
- `site/nav.html` — new header: inline logo + icon sprite, dropdown nav, mobile drawer, PAAQ weather chip, Book now.
- `site/footer.html` — real contact, hours, socials; MalfunctionDZ attribution and old-site waiver link removed.
- `site/js/site.js` — nav/drawer, current-section highlight, team filters, FAQ hash-open, weather chip.
  Weather = latest PAAQ METAR via the existing `/kiosk-awc/` proxy; shows "Weather unavailable" on failure or
  if the observation is older than 3 h. **No "DZ open" status** — there is no verified source yet.
- New pages: `/tandem` (ASC-002), `/faq` (live-site FAQ text), `/jumpers` (ASC-004), `/404`.
- Rebuilt: home (ASC-001), `/asp` (ASC-003), `/prices`, `/about` + team (ASC-006), `/contact`, `/booking`,
  `/services`, `/freefall`, `/tandem-exit`, `/canopy-ride`, `/learn-to-skydive` (AFF wording replaced with ASP),
  `/login` (debug text removed).
- `deploy/nginx/standalone.conf` — `error_page 404 /404.html`.

## Content rules followed

Only verified content is used: prices from the server's ASC-CMS `prices.html` (Dec 2026), FAQ answers from the
live WordPress site, copy from the existing dev pages. Mockup statistics (10,000+ jumps, 1,500+ graduates, 25+ years),
the testimonial, "DZ OPEN", "turbine aircraft", USPA-affiliation badge and placeholder package prices were **not** published.

## Open items for the owner

1. **ASC-CMS overwrite risk:** `prices.html` and `team/*.html` are CMS-generated. The next CMS save will regenerate them
   with the old page template (no hero). Update the CMS templates in platform-py to the new head/hero, or exclude them.
2. **Server-only photos** (`/site-assets/photos/**`: staff, prices, asp, Owners.jpg) aren't in git. Commit them to `public/photos/`.
3. Repo photos are 850 px wide — too small for full-width heroes. Supply hi-res originals.
4. Official logo file (the header uses an SVG wordmark built to match the mockup).
5. Prices to confirm: handycam + flyer shown as **+$275** (CMS had "+275"), "Twin Bonaza" fixed to **Bonanza**;
   live WordPress still shows older numbers ($5,748/$5,348/$4,648 ASP, $250 ASP jumps, $150 packing, $45/$55/$175/$50).
6. Altitude: 10,000 ft used everywhere (old dev home said 10,500).
7. Height/weight chart from the live FAQ not carried over (colour-coded table) — supply the rule.
8. Team bios are still the CMS placeholder; live roster differs from dev roster (Gabe Black, Edge, Franzi, Dave).
9. Contact form composes an email (mailto) — swap for a real endpoint when one exists.
10. Not built yet (need MalfunctionDZ / Dizio contracts): ASC-005 booking flow, manifest/load board, ASC-007 media,
    ASC-008 events, customer portal, store; aircraft & facilities page (5 alternatives awaiting selection).

## Rollback

`git revert` the commit, or redeploy `main` (`596e632`). Static files only; no data or backend changes.
