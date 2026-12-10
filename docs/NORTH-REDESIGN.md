# ASC "North" redesign — dev site

> SkyForge is the new name for MalfunctionDZ (repo `extremeshannon/skyforge`). Code, cookies, container names (`platform_py`) and `malfunctiondz.com` URLs still use the old name until the rename lands.

Branch `claude/north-redesign`. Built from `Dropbox/Master Website/New EcoSystem/ASC_UI_Mockup_North`
(packages ASC-001…008, visually approved 2026-12-09). Not deployed.

## Architecture: ASC is a front end, SkyForge is the source of truth

Same split as Hoodoo AK / Hoodoo Forge. This repo owns design and page layout only. Staff, prices,
photos and DZ status are entered in SkyForge and published into this site's folder on the VPS
(`/home/ubuntu/projects/ASC` is mounted into `platform_py` at `/asc_site`):

| Data | Edited in SkyForge | Published to | Used by |
|---|---|---|---|
| Prices | Config → Prices (`platform_dropzone_prices`) + prices layout (`platform_asc_content`) | `site/_mdz/price/<key>.html`, `prices.json`, `prices-sections.html`, `prices-section/<anchor>.html` | `/prices`, `/tandem`, `/asp`, `/jumpers` via SSI `<!--# include virtual="/_mdz/..." -->` |
| Staff | ASC admin → staff (`platform_public_staff`) | `site/_mdz/team-list.html`, `site/team/<slug>.html` | `/about#team`, `/team/<slug>` |
| Photos | ASC admin media | `public/photos/**` → `/site-assets/photos/**` | all pages |
| DZ status | `/dz/status_update` (iOS / staff) | `site/_mdz/dz-status.json` | header chip + notice bar (shown only if set today, Alaska time) |

`site/_mdz/` and `site/team/` are git-ignored here — never edit them by hand. No page in this repo hardcodes a price.
| Visitor listings (ASC-010) | ASC Website → Visitor information (`platform_asc_visitor_listings`, draft/published) | `site/_mdz/visitor/<kind>.html` | `/visitors/lodging`, `/activities`, `/on-site`, `/resources` |

SkyForge side: `platform-py/app/services/asc_data_publish.py`, `asc_visitor_service.py`, `dz_status_service.py`
(branch `claude/asc-front-end-data`, migrations **414** and **415**).

## ASC-010 Visitor information (built 2026-12-09)

Routes: `/visitors` (hub), `/visitors/first-time`, `/getting-here`, `/on-site`, `/weather`, `/safety`, `/lodging`,
`/activities`, `/faq`, `/resources`. Mobile/tablet are responsive states (checked at 320/390/768/1024/1440, no overflow).

- **Verified content only:** address, hours, phone and email, age/weight limits, what to wear, wait times, the deposit and
  weather policy, and the briefing and jump steps, all from the live FAQ and the existing pages. The mockup's "1450 S Colony Way"
  address, lodging names, activity operators, amenities and PDF sizes were not used.
- **Lodging / activities / on-site / resources** come only from SkyForge listings marked *published*. Until then each
  page shows a "being finalized — call us" empty state. Third-party listings need a website link to publish and are
  labelled "Independent business".
- **Weather** (`/visitors/weather`): PAAQ METAR and TAF from NOAA Aviation Weather Center, plus the NWS forecast. Both are proxied
  and cached 5 min by nginx (`/kiosk-awc/`, `/kiosk-nws/`). Each value shows its source, station and observation
  time. Observations older than 90 min are marked STALE, and anything unavailable says so. "No TAF is currently issued"
  is shown rather than fabricating one. Sunrise and sunset are calculated with the NOAA formula.
- **Jumping status** is separate from weather and set only by staff in SkyForge (Manifest → DZ Status):
  open / delayed / closed / announcement / not reported. Each status has an expiry (end of day / 2 / 4 / 8 h) and a
  change history, and only admin or ops-admin can change it (web and API). Once it expires it reads "not reported" and the website shows nothing.
- Header: "Visitors" menu; labels shortened to Tandem / Training / Jumpers / Visitors / Pricing / About / Contact.

## ASC-009 Customer portal

Discovery only: see `docs/ASC-009-PORTAL-DISCOVERY.md` — six owner decisions needed before code.

## What changed

- `site/css/site.css` — full rewrite: North tokens (navy / orange / white), Barlow Condensed italic display +
  Inter body, hero, cards, step cards, packages, FAQ accordion, team grid, mountain CTA band, footer.
  Class prefix stays `ps-` so **ASC-CMS generated markup** (`ps-price-*`, `ps-team-list__*`, team profiles) still renders.
- `site/nav.html` — new header: inline logo + icon sprite, dropdown nav, mobile drawer, PAAQ weather chip, Book now.
- `site/footer.html` — real contact, hours, socials; SkyForge attribution and old-site waiver link removed.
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

1. Photos under `/site-assets/photos/**` are SkyForge uploads — correctly not in git.
2. Repo marketing photos are 850 px wide — supply hi-res originals for heroes.
3. Repo photos are 850 px wide — too small for full-width heroes. Supply hi-res originals.
4. Official logo file (the header uses an SVG wordmark built to match the mockup).
5. Prices to confirm: handycam + flyer shown as **+$275** (CMS had "+275"), "Twin Bonaza" fixed to **Bonanza**;
   live WordPress still shows older numbers ($5,748/$5,348/$4,648 ASP, $250 ASP jumps, $150 packing, $45/$55/$175/$50).
6. Altitude: 10,000 ft used everywhere (old dev home said 10,500).
7. Height/weight chart from the live FAQ not carried over (colour-coded table) — supply the rule.
8. Team bios are still the CMS placeholder; live roster differs from dev roster (Gabe Black, Edge, Franzi, Dave).
9. Contact form composes an email (mailto) — swap for a real endpoint when one exists.
10. Not built yet (need SkyForge / Dizio contracts): ASC-005 booking flow, manifest/load board, ASC-007 media,
    ASC-008 events, customer portal, store; aircraft & facilities page (5 alternatives awaiting selection).

## Deploy order (VPS)

1. Deploy SkyForge branch `claude/asc-front-end-data`, then `docker exec platform_py alembic upgrade head`
   (migrations 414 DZ status, 415 visitor listings). Click **Publish** in the ASC admin — this
   writes `site/_mdz/*` (the old pages keep working; legacy `prices.html` still regenerates while it carries the CMS marker).
2. In `/home/ubuntu/projects/ASC`: `git checkout -- site/prices.html site/about.html site/team` (discard SkyForge's
   writes to files that are now front-end owned), then `git fetch && git checkout claude/north-redesign`.
3. Click **Publish** in SkyForge again (regenerates `site/team/*`, which git just removed).
   Recreate the ASC nginx container (`docker compose up -d --force-recreate`). The config adds `error_page`, the
   weather caches and the `/kiosk-nws/` proxy. Run `docker exec asc_alaska_site nginx -t` first: it was not possible to
   run nginx in the build environment, so the config has only been checked by reading it.
4. Check `/prices`, `/about#team`, a `/team/<slug>` page, `/visitors/weather` (live METAR + forecast) and the header
   DZ status. In SkyForge check Manifest → DZ Status (Delayed option, expiry, Recent changes) and that a non-admin
   account can no longer change it.

## Rollback

ASC: check out `main` (`596e632`) and click Publish in SkyForge (legacy pages regenerate). SkyForge: `alembic downgrade 413` (maps delayed→closed, not_reported→announcement, drops history and listings), then redeploy its previous commit; the extra `_mdz/` files are harmless.
