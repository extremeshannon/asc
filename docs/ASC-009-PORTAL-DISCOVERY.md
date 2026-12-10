# ASC-009 Customer Portal — discovery (no code yet)

> SkyForge is the new name for MalfunctionDZ (repo `extremeshannon/skyforge`). Code, cookies, container names (`platform_py`) and `malfunctiondz.com` URLs still use the old name until the rename lands.

Package: `ASC_UI_Mockup_North/04_Approved_Package_ZIPs/ASC-009_Final_Approved.zip` (13 screens, approved 2026-12-09).
The package requires discovery before code: *"Map each approved mockup to existing routes and APIs … Do not invent API
endpoints or business rules."* This document is that map, from the SkyForge repo (`extremeshannon/skyforge`, formerly MalfuntionDZ) at `630ced1`.

## Where the portal lives

**Inside SkyForge, served at `/portal` on the ASC domain.** SkyForge already owns identity (session cookie
`malfunctiondz_session`, MFA, password reset), customer records, waivers, jump log, LMS and Stripe. Building the
portal in the static ASC site would mean shipping credentials/records to a second system — the package's Security.md
rules that out. The ASC host nginx proxies `/portal` (and `/login`, `/logout`) to `platform_py`; portal pages reuse the
ASC North stylesheet so the site looks continuous.

## Screen-by-screen

| # | Screen | What SkyForge has today | Gap | Build effort |
|---|---|---|---|---|
| 01 | Dashboard | Pieces below | Portal shell + summary queries | S (after the others) |
| 02 | My bookings | `platform_bookings` (`user_id` **or** `guest_email`), `booking_service`, public booking + Stripe checkout | ASC books through **Dizio** today, not SkyForge booking. Customer-facing list/reschedule/cancel routes don't exist. | M — **blocked on decision 2** |
| 03 | Waivers & documents | `platform_waivers`, `platform_waiver_signatures` (user_id / booking_id / guest_email, signed_at), Smartwaiver webhook; staff manifest API `/api/…/account/{user_id}/waivers` and `/history` already query one jumper's waivers and history — reuse those service queries, customer-scoped | Read-only "my signed waivers" route; document uploads don't exist (needs private storage + scanning) | S (read-only) · M (uploads) |
| 04 | Logbook | `platform_jump_log_entries` (`source` manual / manifest / import), `platform_student_logbook_entries`, signed-logbook records, CSV/PDF services | Customer route; label **verified** (manifest/signed) vs **self-reported** (manual) as the package requires | S |
| 05 | Training (ASP) | LMS: enrollments, progress, sign-offs, jump sign-offs, A-License progression card + PDF | Customer view exists for LMS students (`/lms/my-courses`); portal page links/summarizes it. Must show **instructor-approved** milestones only | S |
| 06 | Profile & account | `platform_users`, `/forgot-password` + `/reset-password`, MFA setup | No customer profile page. Customer-scoped profile edit; re-auth for email/password changes | S |
| 07 | Membership | **Nothing** — no membership tables or offerings | Mockup tiers ($99 / $199) are invented. Page stays **disabled** until ASC defines real offerings | — **decision 4** |
| 08 | Payments & invoices | `platform_payments` (Stripe intent/checkout, booking_id, created_by_user_id), refunds, Stripe webhook; loft invoices (`platform_loft_invoices`) | Customer-scoped receipts list; no customer "invoice" concept beyond payments + loft invoices. Card storage stays with Stripe (hosted fields) | M |
| 09 | Events | `calendar_events` (title, date, time, location, `is_public`) | No registration, capacity, eligibility or event pricing. Package says reuse ASC-008 (events package) — that registration model doesn't exist yet | L — **with ASC-008** |
| 10 | Messages | Push notifications + history, notification preferences | No customer inbox/threads. MVP = announcements + notification preferences; two-way messaging is new | M (MVP) |
| 11/12 | Mobile / tablet | — | Responsive states of the above | incl. |
| 13 | Support | Contact info, FAQ | Verified contact only — no live chat, no invented emergency number (package rule) | XS |

## Not in SkyForge at all

- **Customer self-signup.** Accounts are created by staff/manifest today. A booking holds a `guest_email`, so the
  cleanest path is *claim your account*: a booking or waiver email gets an invite link, which links existing records by
  verified email. **Decision 1.**
- Membership, event registration, customer messaging threads, customer document uploads.

## Fake mockup data to drop

Customer IDs "ASC-10487/10047", Wingsuit Training, B-License program %, membership tiers/prices, "Jump Conditions: Good"
badge (weather never implies status — same rule as ASC-010), aircraft "C-206" rows, invoice numbers and amounts,
"Arctic Winter Boogie" $295, emergency contact "Julie Jardine", the Shannon/Hoodoo email shown on the profile mock.

## Decisions needed from the owner

1. **Accounts:** self-signup, or *claim by booking/waiver email* (recommended), or staff-created only?
2. **Bookings:** keep Dizio (portal shows only what SkyForge knows — possibly nothing), import Dizio bookings,
   or move ASC public booking onto SkyForge's own booking + Stripe flow? This decides whether screens 01/02/08 have data.
3. **Logbook scope:** show all `platform_jump_log_entries` for the user, labelled verified vs self-reported?
4. **Membership:** does ASC sell memberships? If not, hide screen 07.
5. **Events:** build ASC-008 registration first, then screen 09 reuses it?
6. **Messages:** announcements + notification preferences only (MVP), or two-way messaging?

## Proposed build order (after decisions)

1. Portal shell, auth hand-off, profile (06), support (13), training summary (05), logbook (04), waivers read-only (03).
   All read from existing tables; no payments or writes beyond profile.
2. Bookings (02) + payments/receipts (08) — depends on decision 2.
3. Dashboard (01) summarizing 1–2.
4. Messages MVP (10), events (09, with ASC-008), membership (07) only if decided.

Each step: customer-scoped authorization on every query, cross-account tests (AT-02), staging data only, no live
charges or messages, owner approval before production.
