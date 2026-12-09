# ASC "North" redesign — dev site

Branch `claude/north-redesign`. Built from `Dropbox/Master Website/New EcoSystem/ASC_UI_Mockup_North`
(packages ASC-001…008, visually approved 2026-12-09). Not deployed.

## Architecture: ASC is a front end, MalfunctionDZ is the source of truth

Same split as Hoodoo AK / Hoodoo Forge. This repo owns design and page layout only. Staff, prices,
photos and DZ status are entered in MalfunctionDZ and published into this site's folder on the VPS
(`/home/ubuntu/projects/ASC` is mounted into `platform_py` at `/asc_site`):

| Data | Edited in MalfunctionDZ | Published to | Used by |
|---|---|---|---|
| Prices | Config → Prices (`platform_dropzone_prices`) + prices layout (`platform_asc_content`) | `site/_mdz/price/<key>.html`, `prices.json`, `prices-sections.html`, `prices-section/<anchor>.html` | `/prices`, `/tandem`, `/asp`, `/jumpers` via SSI `<!--# include virtual="/_mdz/..." -->` |
| Staff | ASC admin → staff (`platform_public_staff`) | `site/_mdz/team-list.html`, `site/team/<slug>.html` | `/about#team`, `/team/<slug>` |
| Photos | ASC admin media | `public/photos/**` → `/site-assets/photos/**` | all pages |
| DZ status | `/dz/status_update` (iOS / staff) | `site/_mdz/dz-status.json` | header chip + notice bar (shown only if set today, Alaska time) |

`site/_mdz/` and `site/team/` are git-ignored here — never edit them by hand. No page in this repo hardcodes a price.
MalfunctionDZ side: `platform-py/app/services/asc_data_publish.py` (branch `claude/asc-front-end-data`).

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

1. Photos under `/site-assets/photos/**` are MalfunctionDZ uploads — correctly not in git.
2. Repo marketing photos are 850 px wide — supply hi-res originals for heroes.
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

## Deploy order (VPS)

1. Deploy MalfunctionDZ branch `claude/asc-front-end-data` (no migration). Click **Publish** in the ASC admin — this
   writes `site/_mdz/*` (the old pages keep working; legacy `prices.html` still regenerates while it carries the CMS marker).
2. In `/home/ubuntu/projects/ASC`: `git checkout -- site/prices.html site/about.html site/team` (discard MalfunctionDZ's
   writes to files that are now front-end owned), then `git fetch && git checkout claude/north-redesign`.
3. Click **Publish** in MalfunctionDZ again (regenerates `site/team/*`, which git just removed), reload nginx
   (`error_page` line added).
4. Check `/prices`, `/about#team`, a `/team/<slug>` page and the header DZ status.

## Rollback

ASC: check out `main` (`596e632`) and click Publish in MalfunctionDZ (legacy pages regenerate). MalfunctionDZ: redeploy its previous commit; the extra `_mdz/` files are harmless. No database changes.
