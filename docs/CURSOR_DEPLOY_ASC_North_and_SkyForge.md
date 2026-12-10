# Cursor task: deploy the new ASC website (North design) + SkyForge data publishing to dev.alaskaskydivecenter.com

You are working on the VPS (Ubuntu, user `ubuntu`). Deploy two branches that go together, verify everything, and
report back. **Target is the dev site only: https://dev.alaskaskydivecenter.com.** Do NOT touch the live WordPress site
(alaskaskydivecenter.com) or its DNS. Stop and ask the owner (Shannon) before anything marked STOP.

## What is being deployed

| Repo (GitHub) | VPS path | Branch | Head |
|---|---|---|---|
| `extremeshannon/skyforge` (formerly MalfuntionDZ / platform) — FastAPI app, container `platform_py` | `~/projects/platform` (confirm with `docker inspect platform_py` → compose working dir) | `claude/asc-front-end-data` | `630ced1` |
| `extremeshannon/asc` — static ASC site, container `asc_alaska_site`, nginx on 127.0.0.1:8006 | `/home/ubuntu/projects/ASC` (mounted into `platform_py` at `/asc_site`) | `claude/north-redesign` | `fc003ca` or later |

Architecture (read before starting): the ASC site is a **front end only**. SkyForge is the source of truth for prices,
staff, photos, DZ status and visitor listings, and **publishes data** into `ASC/site/_mdz/` and `ASC/site/team/`; ASC pages
pull it in with nginx SSI includes. Full notes: `ASC/docs/NORTH-REDESIGN.md` on the branch.

SkyForge changes: migrations **414** (DZ status: delayed / not_reported, expiry, `dz_status_history`) and **415**
(`platform_asc_visitor_listings`); new `asc_data_publish.py`, `asc_visitor_service.py`; admin at `/admin/asc/visitor`;
DZ status web form now admin/ops-admin only.

## Step 0 — Safety net (do not skip)

1. Record current state and save it in your report:
   ```bash
   cd ~/projects/platform && git rev-parse --abbrev-ref HEAD && git rev-parse HEAD && git status --short | head -50
   cd /home/ubuntu/projects/ASC && git rev-parse --abbrev-ref HEAD && git rev-parse HEAD && git status --short | head -50
   docker exec platform_py alembic current
   ```
2. Back up the database and the ASC folder:
   ```bash
   mkdir -p ~/backups/asc-north-$(date +%Y%m%dT%H%M)
   B=~/backups/asc-north-$(date +%Y%m%dT%H%M)
   docker exec platform_py_db pg_dump -U platform -d platform -Fc > $B/platform.dump
   tar czf $B/ASC-folder.tgz -C /home/ubuntu/projects ASC
   ls -la $B
   ```
   STOP if either backup is empty or fails.
3. If either repo has uncommitted changes **other than** files SkyForge writes into ASC (`site/prices.html`,
   `site/about.html`, `site/team/*`, `site/_mdz/*`, `public/photos/**`), STOP and report them — don't discard.

## Step 1 — SkyForge first

```bash
cd ~/projects/platform
git remote set-url origin https://github.com/extremeshannon/skyforge.git   # repo was renamed
git fetch origin claude/asc-front-end-data
git checkout claude/asc-front-end-data && git pull --ff-only
git log -1 --oneline        # expect 630ced1 or later
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build platform_py
docker exec platform_py alembic upgrade head
docker exec platform_py alembic current   # expect 415 (head)
```
- If the migration fails, STOP and report the error (do not edit migrations on the server).
- `platform_py_demo` also mounts `/asc_site`. Check whether it is running and which database it uses
  (`docker inspect platform_py_demo`). Leave it alone unless it shares the `platform` database, and if it does, report it.
  Two different SkyForge builds writing into `ASC/site/_mdz` would fight each other.
- Smoke test: `curl -s http://127.0.0.1:8000/api/dz/status | head -c 400` → JSON with `effective_status`.

## Step 2 — Publish data from SkyForge (old pages still work at this point)

Log in to SkyForge as an admin → **ASC Website** (`/admin/asc`) → **Publish to live site**. Then on the VPS:
```bash
ls /home/ubuntu/projects/ASC/site/_mdz /home/ubuntu/projects/ASC/site/_mdz/price /home/ubuntu/projects/ASC/site/_mdz/visitor
cat /home/ubuntu/projects/ASC/site/_mdz/price/tandem.html; echo
cat /home/ubuntu/projects/ASC/site/_mdz/dz-status.json; echo
```
Expect `prices.json`, `prices-sections.html`, `prices-section/{tandem,asp,fun-jumpers}.html`, `team-list.html`,
`dz-status.json`, `visitor/{lodging,activity,on_site,resource}.html`, and `price/tandem.html` = `$400` (or whatever
Config → Prices says). STOP if `_mdz` is missing — the `/asc_site` mount is wrong.

## Step 3 — ASC front end

```bash
cd /home/ubuntu/projects/ASC
# Files SkyForge wrote that are now owned by the front end / ignored by git:
git checkout -- site/prices.html site/about.html
git checkout -- site/team 2>/dev/null || true
git fetch origin claude/north-redesign
git checkout claude/north-redesign && git pull --ff-only
git log -1 --oneline
ls site/_mdz >/dev/null && echo "_mdz kept (git-ignored)"
```
Then re-run **Publish** in SkyForge (this regenerates `site/team/*.html`, which the branch untracked).

Recreate the nginx container (the config changed: 404 page, 5-minute weather cache, `/kiosk-nws/` proxy):
```bash
docker compose up -d --force-recreate
docker exec asc_alaska_site nginx -t          # MUST say "syntax is ok" / "test is successful"
```
If `nginx -t` fails: `git checkout <previous ASC commit from Step 0> -- deploy/nginx/standalone.conf`, recreate, and
report the exact error. This config was never run through `nginx -t` before (no nginx in the build environment).

Host nginx: `dev.alaskaskydivecenter.com` must `proxy_pass` to `127.0.0.1:8006` (see `infra/nginx/dev.alaskaskydivecenter.com.conf`
in the SkyForge repo). No host changes should be needed — just confirm.

## Step 4 — Verify (report pass/fail for each, with evidence)

Run against `https://dev.alaskaskydivecenter.com`:
```bash
for p in / /tandem /prices /faq /asp /jumpers /about /contact /booking /services /freefall /tandem-exit /canopy-ride \
         /learn-to-skydive /login /visitors /visitors/first-time /visitors/getting-here /visitors/on-site /visitors/weather \
         /visitors/safety /visitors/lodging /visitors/activities /visitors/faq /visitors/resources /nope; do
  printf "%-28s %s\n" $p $(curl -s -o /dev/null -w '%{http_code}' https://dev.alaskaskydivecenter.com$p); done
curl -s https://dev.alaskaskydivecenter.com/prices | grep -c 'an error occurred'        # expect 0 (no SSI errors)
curl -s https://dev.alaskaskydivecenter.com/tandem | grep -o 'ps-pkg__price"><span>[^<]*</span><b>[^<]*'   # real prices
curl -sI "https://dev.alaskaskydivecenter.com/kiosk-awc/metar?ids=PAAQ&format=json" | grep -i 'x-cache\|HTTP/'
curl -s  "https://dev.alaskaskydivecenter.com/kiosk-nws/points/61.5944,-149.0889" | head -c 200
```
Expect 200 everywhere except `/nope` = 404 (custom page). Second METAR request should show `X-Cache: HIT`.

In a browser (desktop + phone width), confirm:
1. Header: North design, menus open, Book Now → Dizio, weather chip shows a °F temperature.
2. `/prices`, `/tandem`, `/asp`, `/jumpers` show the same amounts as SkyForge Config → Prices.
3. `/about#team` shows the team grid; a `/team/<slug>` page loads with its photo.
4. `/visitors/weather`: real PAAQ observation with time + source, NWS forecast, "Not reported" status (unless set).
5. SkyForge → Manifest → **DZ Status**: set **Delayed**, expiry 2 h, announcement "Deploy test" → within seconds the dev
   site header shows "DZ DELAYED" + the notice bar, and `/visitors/weather` shows it. Then set **Not reported** →
   both disappear. Confirm the change appears under "Recent changes".
6. Log in to SkyForge as a non-admin (e.g. a student) → DZ Status page shows the status but **no** update form; a POST
   is refused.
7. SkyForge → ASC Website → **Visitor information**: create a *draft* lodging entry → Publish → it must **not** appear on
   `/visitors/lodging`. Delete it. (Do not publish test listings.)
8. iOS app (if available): DZ status still loads.

## Step 5 — Report

Post a short report: commits deployed (both repos), migration revision, backup path, each check above pass/fail, any
errors with exact text, and anything you changed beyond these steps.

## Rollback (if anything is badly wrong)

```bash
cd /home/ubuntu/projects/ASC && git checkout <ASC commit from Step 0> && docker compose up -d --force-recreate
docker exec platform_py alembic downgrade 413     # maps delayed→closed, not_reported→announcement; drops new tables
cd ~/projects/platform && git checkout <SkyForge commit from Step 0> && \
  docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build platform_py
```
Then **Publish** in SkyForge so the old pages regenerate. Worst case: restore `platform.dump` with `pg_restore` and the
ASC tarball — STOP and ask before restoring the database.

## Rules

- Dev only. **STOP** before anything touching `alaskaskydivecenter.com` (live WordPress), DNS, TLS certificates, or the
  host nginx for any other hostname — moving the new site to the live domain is a separate, owner-approved step.
- Don't edit code on the server; if something needs a fix, report it with the exact error.
- Don't merge either branch to `main` and don't force-push.
- Don't publish test listings or leave a test DZ status set.
- Don't change Config → Prices, staff, or waivers.
