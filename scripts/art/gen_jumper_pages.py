"""Generate the ASC experienced-jumper pages (ASC-004) from one template.

Writes static HTML (nginx SSI) into <repo>/site/. Run: python -I gen.py <repo>
Only verified content is used; see the notes Shannon gets for anything unconfirmed.
"""
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
V = "20261213"
PHONE = '<a href="tel:+19077154300">(907) 715-4300</a>'
BOOK = "https://skyforgeak.com/dz/alaska-skydive-center/booking"


def ico(name, cls=""):
    c = f"ps-ico {cls}".strip()
    return f'<svg class="{c}"><use href="#i-{name}"/></svg>'


def btn(href, label, icon=None, kind="primary", arrow=True, ext=False):
    e = ' target="_blank" rel="noopener"' if ext else ""
    i = ico(icon) if icon else ""
    a = ico("arrow") if arrow else ""
    return f'<a class="ps-btn ps-btn--{kind} ps-btn--lg" href="{href}"{e}>{i}{label}{a}</a>'


def page(slug, title, desc, nav, hero, body, cta, scripts=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — Alaska Skydive Center</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#061d35">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,500;0,600;0,700;0,800;1,600;1,700;1,800;1,900&family=Inter:wght@400;500;600;700&family=Permanent+Marker&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/site.css?v={V}">
</head>
<body class="ps-body" data-asc-nav="{nav}">
<!--# config errmsg="" -->
<!--# include virtual="/nav.html" -->
<main id="main">
{hero}
{body}
{"" if slug == "jumpers" else MORE}
{cta}
</main>
<!--# include virtual="/footer.html" -->
{scripts}</body>
</html>
"""


def hero(img, alt, eyebrow, line1, line2, lead, ctas, pos="50% 40%", flip=False, w=1672, h=740, left=None):
    eb = "".join(f"<span>{e}</span>" for e in eyebrow)
    cls = "ps-hero ps-hero--art" + (" ps-hero--flip" if flip else "")
    l1 = f"{line1}<br>" if line1 else ""
    lv = f"; --hero-left: {left}" if left else ""
    return f"""<section class="{cls}" aria-labelledby="hero-title" style="--hero-pos: {pos}{lv}">
  <div class="ps-hero__bg" aria-hidden="true"></div>
  <div class="ps-hero__media"><img src="{img}" alt="{alt}" width="{w}" height="{h}" fetchpriority="high"></div>
  <div class="ps-wrap ps-hero__inner">
    <div class="ps-hero__copy">
      <p class="ps-eyebrow">{eb}</p>
      <h1 class="ps-display ps-display--md" id="hero-title">{l1}<span class="ps-accent">{line2}</span></h1>
      <span class="ps-hero__swoosh" aria-hidden="true"></span>
      <p class="ps-lead">{lead}</p>
      <div class="ps-hero__cta">{"".join(ctas)}</div>
    </div>
  </div>
</section>"""


def cta(title, text, button):
    return f"""<div class="ps-mountains">
  <section class="ps-cta ps-cta--art" aria-labelledby="cta-h">
    <div class="ps-wrap ps-cta__inner">
      <div><h2 id="cta-h"><span class="ps-dash" aria-hidden="true"></span>{title}<span class="ps-dash" aria-hidden="true"></span></h2><p>{text}</p></div>
      <div class="ps-cta__actions">{button}</div>
    </div>
  </section>
</div>"""


def card(href, img, title, text, pos="50% 50%"):
    return f"""<a class="ps-card ps-card--tall" href="{href}">
          <img class="ps-card__img" src="{img}" alt="" loading="lazy" style="object-position:{pos}">
          <div class="ps-card__body"><h3 class="ps-card__title">{title}</h3><p class="ps-card__text">{text}</p></div>
          <span class="ps-card__go" aria-hidden="true">{ico("arrow")}</span>
        </a>"""


def feat(href, img, icon, title, text, label, pos="50% 50%"):
    return f"""<div class="th-panel th-feat">
        <img class="th-feat__img" src="{img}" alt="" loading="lazy" style="object-position:{pos}">
        <div class="th-feat__body"><h2>{ico(icon)}{title}</h2><p>{text}</p>{btn(href, label, None)}</div>
      </div>"""


def head(h2, kicker):
    return f"""<div class="dp-head"><h2 class="ps-h2">{h2}<span class="ps-underline"></span></h2><p class="ps-kicker">{kicker}</p></div>"""


MORE = '<!--# include virtual="/partials/more-jumpers.html" -->'
QUICK = ''  # one navigation: header menu only (2026-12-11)
ART = "/site-assets/art/"


def layout(main, aside=None):
    cls = "dp-layout dp-layout--3" if aside else "dp-layout"
    a = f"\n    {aside}" if aside else ""
    return f"""<section class="ps-section ps-sky">
  <div class="ps-wrap {cls}">
    {QUICK}
    {main}{a}
  </div>
</section>"""


def price(key):
    return f'<!--# include virtual="/_mdz/price/{key}.html" -->'


pages = {}

# ---------------------------------------------------------------- hub (004-01)
pages["jumpers.html"] = page(
    "jumpers", "Experienced Jumpers",
    "Licensed skydivers at Alaska Skydive Center, Palmer AK: jump tickets, our Cessna 206 fleet, coaching, DZ status and jump-day weather.",
    "jumpers",
    hero(ART + "hero-jumpers.jpg", "Skydiver in freefall giving a thumbs up over an Alaska river valley",
         ["Visiting jumpers", "Licensed skydivers", "Local DZ"], "Experienced", "Jumpers",
         "Alaska&rsquo;s home for licensed skydivers. Jump from our Cessna 206s over the Matanuska Valley and the Chugach, keep progressing your skills and be part of a strong skydiving community in the heart of Alaska.",
         [btn("/jumpers/tickets", "Jump tickets", "ticket"), btn("/jumpers/manifest", "DZ status &amp; manifest", "cal", "ghost", False)],
         pos="40% 40%"),
    f"""<section class="ps-section ps-sky th-hub">
  <div class="ps-wrap">
    <div class="th-panels">
      {feat("/jumpers/tickets", ART + "fleet-n4794f.jpg", "ticket", "Jump tickets &amp; pricing", "Lift tickets from " + price("lift_cessna") + ", coaching and rental gear for licensed jumpers.", "View pricing", "50% 55%")}
      <div class="th-panel th-status" id="th-status">
        <div class="th-panel__head">{ico("plane")}<h2>DZ status</h2><span class="th-live" id="th-live" hidden>Live</span></div>
        <div class="th-status__body">
          <p class="th-status__line"><span class="th-dot" id="th-dot"></span><b id="th-dz">Checking&hellip;</b></p>
          <p class="th-status__note" id="th-note">Jump days are Saturday &amp; Sunday, 8:00 AM &ndash; 7:00 PM, weather permitting.</p>
          <p class="th-status__wx" id="th-wx">{ico("sun")}<span>Palmer (PAAQ) weather</span></p>
        </div>
        <div class="th-panel__foot">{btn("/jumpers/manifest", "DZ status &amp; manifest", None)}</div>
      </div>
      {feat("/jumpers/requirements", ART + "hero-asp.jpg", "doc", "Requirements", "License, currency, gear and dropzone requirements for visiting and local jumpers.", "View requirements", "30% 40%")}
      {feat("/jumpers/visiting", ART + "hero-visiting.jpg", "pin", "Visiting jumpers", "Traveling to Alaska? Getting here, where to stay and what to bring.", "Plan your visit", "40% 40%")}
    </div>
    <nav class="th-iconbar" aria-label="More for jumpers">
      <a href="/jumpers/aircraft">{ico("plane")}<span>Aircraft &amp; facilities</span></a>
      <a href="/jumpers/coaching">{ico("cap")}<span>Coaching &amp; skills</span></a>
      <a href="/jumpers/rules">{ico("list")}<span>DZ rules &amp; procedures</span></a>
      <a href="/jumpers/manifest">{ico("cal")}<span>Manifest</span></a>
      <a href="/jumpers/faq">{ico("q")}<span>FAQs</span></a>
    </nav>
  </div>
</section>""",
    cta("Jump Alaska", "Big scenery. Great jumps. Our dropzone.",
        btn("/jumpers/tickets", "Book jumps", "ticket")),
    scripts="""<script>
(function () {
  var t = document.getElementById("th-dz"), dot = document.getElementById("th-dot"), live = document.getElementById("th-live"), note = document.getElementById("th-note");
  fetch("/_mdz/dz-status.json", { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
    var fresh = d && d.status && (!d.expires_at || new Date(d.expires_at) > new Date());
    if (!fresh) { t.textContent = "Not posted yet today"; return; }
    t.textContent = d.label || d.status; dot.setAttribute("data-status", d.status); live.hidden = false;
    if (d.announcement) note.textContent = d.announcement;
  }).catch(function () { t.textContent = "Not posted yet today"; });
  var wx = document.querySelector("#th-wx span"), src = document.getElementById("ps-wx-temp");
  function copy() { if (src && /\d/.test(src.textContent)) wx.textContent = "Palmer " + src.textContent; }
  setTimeout(copy, 1500); setTimeout(copy, 5000); setTimeout(copy, 12000);
})();
</script>
""",
)

# ---------------------------------------------------------------- visiting (004-02)
pages["jumpers/visiting.html"] = page(
    "visiting", "Visiting Jumpers",
    "Visiting licensed skydivers: where we are, when we jump, what to bring and how to get on a load at Alaska Skydive Center in Palmer.",
    "jumpers",
    hero(ART + "hero-visiting.jpg", "Two skydivers with their rigs looking out at the mountains beside a jump plane",
         ["Experienced jumpers", "Visiting jumpers"], "Visiting", "Jumpers",
         "Traveling to Alaska? We welcome visiting licensed skydivers. Here&rsquo;s where we are, when we jump and what to bring for a smooth visit.",
         [btn("/jumpers/tickets", "Jump tickets", "ticket"), btn("/jumpers/requirements", "What to bring", "plane", "ghost", False)],
         pos="45% 40%", left="38%"),
    layout(f"""<div class="ps-grid" style="gap:16px">
      <div class="ps-panel">
        {head("Plan your visit", "Everything visiting jumpers need")}
        <div class="ps-grid ps-grid--4">
          {card("#dz-info", ART + "card-dz-info.jpg", "Dropzone info", "Palmer Municipal Airport, a short drive from Anchorage.")}
          {card("/jumpers/requirements", ART + "card-currency.jpg", "License &amp; requirements", "Your license, logbook and gear paperwork.")}
          {card("/jumpers/manifest", ART + "card-manifest.jpg", "Manifest &amp; DZ status", "Today&rsquo;s DZ status, weather and how to manifest.")}
          {card("/visitors", ART + "card-local.jpg", "Local info", "Getting here, lodging, weather and things to do.")}
        </div>
      </div>
      <div class="ps-grid ps-grid--2" id="dz-info">
        <div class="ps-panel">
          <h2 class="ps-h2" style="font-size:1.7rem">Dropzone info<span class="ps-underline"></span></h2>
          <ul class="ps-info-list">
            <li>{ico("pin")}<div><b>820 E Aircraft Rd STE 100</b><span>Palmer Municipal Airport (PAAQ), Palmer, AK 99645 &middot; <a href="https://www.google.com/maps/search/?api=1&amp;query=820+E+Aircraft+Rd+STE+100+Palmer+AK+99645" target="_blank" rel="noopener">Open in Maps</a></span></div></li>
            <li>{ico("clock")}<div><b>Saturday &amp; Sunday, 8:00 AM &ndash; 7:00 PM</b><span>Call or email for seasonal updates and weekday availability.</span></div></li>
            <li>{ico("phone")}<div><b>{PHONE}</b><span><a href="mailto:jump@alaskaskydivecenter.com">jump@alaskaskydivecenter.com</a></span></div></li>
          </ul>
        </div>
        <div class="ps-panel">
          <h2 class="ps-h2" style="font-size:1.7rem">Before you come<span class="ps-underline"></span></h2>
          <ul class="ps-checks">
            <li>Call or email ahead so we know you&rsquo;re coming.</li>
            <li>Bring your license, logbook and your reserve&rsquo;s packing data card.</li>
            <li>No rig? We have rental gear: PD Navigators, Sabres and Spectres from 260 down to 135 (rental {price("equipment_rental")}).</li>
            <li>Check the <a href="/kiosk/weather.html">jump-day weather board</a> and the <a href="/jumpers/manifest">DZ status</a> before you drive out.</li>
          </ul>
        </div>
      </div>
    </div>"""),
    cta("We welcome visiting jumpers", "Jump Alaska with Alaska Skydive Center &mdash; big views and a great DZ community.",
        btn("/jumpers/tickets", "Jump tickets", "ticket")),
)

# ---------------------------------------------------------------- tickets (004-03)
def tix(img, title, text, key):
    return f"""<article class="dp-tix__card"><h3>{title}</h3><img src="{img}" alt="" loading="lazy"><p>{text}</p><b class="dp-tix__price">{price(key)}</b></article>"""


pages["jumpers/tickets.html"] = page(
    "tickets", "Jump Tickets &amp; Pricing",
    "Lift tickets, coach jumps, rental gear and packing class for licensed skydivers at Alaska Skydive Center, Palmer AK.",
    "jumpers",
    hero(ART + "hero-tickets.jpg", "Skydiver climbing out of the jump plane door over an Alaska river valley",
         ["Experienced jumpers", "Jump tickets &amp; pricing"], "Jump tickets &amp;", "Pricing",
         "Simple pricing for licensed skydivers. Buy lift tickets at manifest on the day, add a coach jump, or rent a rig if you&rsquo;re traveling light.",
         [btn("tel:+19077154300", "Call manifest", "phone"), btn("/jumpers/manifest", "DZ status &amp; manifest", "cal", "ghost", False)],
         pos="40% 40%"),
    layout(f"""<div class="ps-panel">
      {head("Jump ticket options", "From our current price list")}
      <div class="dp-tix">
        {tix(ART + "tix-single.jpg", "Lift ticket", "One jump on a Cessna 206 load.", "lift_cessna")}
        {tix(ART + "tix-group.jpg", "Coach jump", "Jump with one of our coaches.", "coach")}
        {tix(ART + "tix-canopy.jpg", "Rental gear", "Rig rental for the jump.", "equipment_rental")}
        {tix(ART + "tix-valley.jpg", "Packing class", "Learn to pack your own main.", "packing_class")}
      </div>
      <p class="dp-note">Prices are published from our price list and can change &mdash; see all <a href="/prices#fun-jumpers">fun-jumper prices</a>.</p>
    </div>""",
           f"""<div class="ps-grid" style="gap:16px;align-content:start"><div class="ps-panel dp-pricelist">
      <h2 class="ps-h2" style="font-size:1.7rem">All lift tickets &amp; services<span class="ps-underline"></span></h2>
      <!--# include virtual="/_mdz/prices-section/fun-jumpers.html" -->
    </div><div class="ps-panel">
      <h2 class="ps-h2" style="font-size:1.7rem">Key info<span class="ps-underline"></span></h2>
      <ul class="ps-checks">
        <li>For licensed skydivers</li>
        <li>Bring your license and logbook</li>
        <li>Reserve in date, with its packing data card</li>
        <li>Rental rigs from 260 to 135 (PD canopies)</li>
        <li>Weather and staff decide when we jump</li>
        <li>Questions? Call manifest at {PHONE}</li>
      </ul>
    </div></div>"""),
    cta("Ready to jump?", "Check today&rsquo;s DZ status, grab a lift ticket and get on the next load.",
        btn("/jumpers/manifest", "DZ status &amp; manifest", "cal")),
)

# ---------------------------------------------------------------- aircraft (004-04, alt C layout)
def plane(img, tail, alt):
    return f"""<article class="ps-panel dp-plane">
          <img src="{img}" alt="{alt}" loading="lazy">
          <div class="dp-plane__body">
            <h3 class="dp-plane__tail">{tail}</h3>
            <p class="dp-plane__type">Cessna 206 jump plane</p>
            <ul class="dp-specs"><li><b>5</b><span>Per load</span></li><li><b>6</b><span>Max jumpers</span></li><li><b>1</b><span>Pilot</span></li></ul>
          </div>
        </article>"""


pages["jumpers/aircraft.html"] = page(
    "aircraft", "Aircraft &amp; Facilities",
    "Our jump planes are two Cessna 206s, N4794F and N1372V, flying from Palmer Municipal Airport. Rental gear, packing class and jump-day weather.",
    "jumpers",
    hero("/site-assets/art/fleet-n1372v.jpg", "Cessna 206 N1372V on the ramp in evening light",
         ["Experienced jumpers", "Aircraft &amp; facilities"], "Aircraft &amp; dropzone", "Facilities",
         "Two Cessna 206 jump planes, gear to rent and a dropzone at Palmer Municipal Airport with the Chugach right next door.",
         [btn("#fleet", "Our aircraft", "plane"), btn("/jumpers/manifest", "DZ status &amp; manifest", "cal", "ghost", False)],
         pos="72% 60%", w=1600, h=1000),
    layout(f"""<div class="ps-grid" style="gap:16px">
      <div class="ps-panel" id="fleet">
        {head("Our aircraft", "Two Cessna 206s")}
        <div class="dp-fleet">
          {plane("/site-assets/art/fleet-n4794f.jpg", "N4794F", "Cessna 206 N4794F outside a hangar")}
          {plane("/site-assets/art/fleet-n1372v.jpg", "N1372V", "Cessna 206 N1372V on the ramp")}
        </div>
      </div>
      <div class="ps-panel">
        {head("Our dropzone", "Aircraft &nbsp;|&nbsp; Facilities &nbsp;|&nbsp; Support")}
        <div class="ps-grid ps-grid--4">
          {card("/jumpers/visiting#dz-info", ART + "card-dz-info.jpg", "Palmer airport", "We jump at Palmer Municipal Airport (PAAQ).")}
          {card("/jumpers/tickets", ART + "fac-gear.jpg", "Rental gear", "PD Navigators, Sabres and Spectres, 260 to 135.")}
          {card("/jumpers/tickets", ART + "fac-packing.jpg", "Packing class", "Learn to pack your own main (" + price("packing_class") + ").")}
          {card("/kiosk/weather.html", ART + "fac-windsock.jpg", "Jump-day weather", "Live PAAQ observations and winds aloft.")}
        </div>
      </div>
    </div>"""),
    cta("Plan your next jump", "Check today&rsquo;s DZ status, buy jump tickets and get ready to jump Alaska.",
        btn("/jumpers/manifest", "DZ status &amp; manifest", "cal")),
)

# ---------------------------------------------------------------- manifest (004-05)
pages["jumpers/manifest.html"] = page(
    "manifest", "Manifest &amp; DZ Status",
    "Today's DZ status set by Alaska Skydive Center staff, live Palmer (PAAQ) weather, our aircraft and how to get on a load.",
    "jumpers",
    hero(ART + "hero-manifest.jpg", "Skydivers leaving a jump plane at sunset over the Alaska range",
         ["Experienced jumpers", "Manifest"], "Manifest &amp;", "DZ status",
         "Today&rsquo;s DZ status from our staff, live Palmer weather and how to get on a load.",
         [btn("tel:+19077154300", "Call manifest", "phone"), btn("/kiosk/weather.html", "Weather board", "cloud", "ghost", False)],
         pos="40% 50%", w=1318, h=392),
    f"""<section class="ps-section ps-sky">
  <div class="ps-wrap ps-grid" style="gap:16px">
      <div class="dp-status">
        <div class="ps-panel dp-tile">
          <h2>DZ status</h2>
          <div class="ps-status-card" id="mf-status" data-status="none"><span class="ps-dz__dot" aria-hidden="true"></span><span id="mf-status-text">Not reported yet today</span></div>
          <p id="mf-status-meta">Set by ASC staff. If nothing is posted, call manifest at {PHONE}.</p>
        </div>
        <div class="ps-panel dp-tile">
          <h2>Weather</h2>
          <div class="dp-tile__big">{ico("sun", "ps-ico--o")}<span id="mf-temp" class="ps-skel">Loading&hellip;</span></div>
          <p id="mf-wx">PAAQ observation</p>
        </div>
        <div class="ps-panel dp-tile">
          <h2>Winds</h2>
          <div class="dp-tile__big">{ico("sock", "ps-ico--o")}<span id="mf-wind" class="ps-skel">Loading&hellip;</span></div>
          <p id="mf-obs">Surface wind at Palmer</p>
        </div>
        <div class="ps-panel dp-tile dp-tile--plane">
          <h2>Aircraft</h2>
          <div class="dp-glow-img"><img src="/site-assets/art/fleet-n4794f.jpg" alt="Cessna 206 N4794F" loading="lazy"></div>
          <p><b>N4794F &amp; N1372V</b> &middot; Cessna 206s, 5 jumpers per load. <a href="/jumpers/aircraft">More &rarr;</a></p>
        </div>
      </div>
      <div class="dp-split">
        <div class="ps-grid" style="gap:16px">
          <div class="ps-panel">
            {head("Upcoming loads", "Published by manifest")}
            <div id="mf-loads" data-state="loading">
              <div class="ps-empty" id="mf-loads-empty">{ico("cal")}<p>The live load board isn&rsquo;t published online yet. Manifest on site, or call {PHONE} to get on a load.</p></div>
            </div>
          </div>
          <div class="ps-panel">
            {head("Operational announcements", "From ASC staff")}
            <div id="mf-ann"><div class="ps-empty">{ico("mega")}<p>No announcements posted today.</p></div></div>
          </div>
        </div>
        <div class="ps-grid" style="gap:16px;align-content:start">
          <div class="ps-panel ps-panel--orange">
            <h2 class="ps-h2" style="font-size:1.6rem">Get on a load<span class="ps-underline"></span></h2>
            <ul class="ps-checks"><li>Check in at manifest with your license and logbook.</li><li>Buy your lift ticket (from {price("lift_cessna")}).</li><li>Listen for your load call.</li></ul>
            <div class="ps-actions" style="margin-top:14px"><a class="ps-btn ps-btn--primary ps-btn--block" href="tel:+19077154300">{ico("phone")}Call manifest</a><a class="ps-btn ps-btn--ghost ps-btn--block" href="/jumpers/tickets">{ico("ticket")}Jump tickets</a></div>
          </div>
          <div class="ps-panel">
            <h2 class="ps-h2" style="font-size:1.6rem">Jump-day weather<span class="ps-underline"></span></h2>
            <p>Live PAAQ observations, the forecast and winds aloft on the same board we run at the DZ.</p>
            <a class="ps-btn ps-btn--ghost ps-btn--block" href="/kiosk/weather.html">{ico("cloud")}Open weather board</a>
          </div>
        </div>
      </div>
  </div>
</section>""",
    cta("Get on the next load", "Check the DZ status, grab a lift ticket and keep jumping in Alaska.",
        btn("/jumpers/tickets", "Jump tickets", "ticket")),
    scripts=f'<script src="/js/manifest.js?v={V}" defer></script>\n',
)

# ---------------------------------------------------------------- requirements (004-06)
TABS = [("/jumpers", "Overview"), ("/jumpers/visiting", "Visiting jumpers"), ("/jumpers/tickets", "Jump tickets &amp; pricing"),
        ("/jumpers/aircraft", "Aircraft &amp; facilities"), ("/jumpers/manifest", "Manifest &amp; DZ status"),
        ("/jumpers/requirements", "License &amp; requirements"), ("/jumpers/coaching", "Coaching &amp; skills"),
        ("/jumpers/rules", "Rules &amp; procedures"), ("/jumpers/faq", "FAQs")]
TABBAR = ''


def info(icon, title, img, items):
    li = "".join(f"<li>{i}</li>" for i in items)
    return f"""<article class="ps-panel dp-info">
        <div class="dp-info__head">{ico(icon)}<h2>{title}</h2></div>
        <div class="dp-info__body"><img src="{img}" alt="" loading="lazy"><ul class="ps-checks">{li}</ul></div>
      </article>"""


pages["jumpers/requirements.html"] = page(
    "requirements", "License, Currency &amp; Requirements",
    "What licensed skydivers need to jump at Alaska Skydive Center: license, logbook, reserve paperwork, currency and gear.",
    "jumpers",
    hero(ART + "hero-requirements.jpg", "Skydiver in freefall at sunset over Alaska mountains",
         ["Experienced jumpers"], "License, currency", "&amp; requirements",
         "What you need to jump at Alaska Skydive Center.",
         [btn("/jumpers/manifest", "DZ status &amp; manifest", "cal"), btn("/jumpers/tickets", "Jump tickets", "ticket", "ghost", False)],
         pos="50% 50%", w=1552, h=392),
    f"""<section class="ps-section ps-sky">
  <div class="ps-wrap ps-grid" style="gap:16px">
    {TABBAR}
    <div class="ps-grid ps-grid--3">
      {info("id", "License", ART + "req-currency.jpg", ["A skydiving license (USPA A&ndash;D or your country&rsquo;s equivalent)", "Bring it with you to manifest", "Not licensed yet? See our <a href='/asp'>Alaska Skydiver Program</a>"])}
      {info("cal", "Currency", ART + "tix-single.jpg", ["Bring your logbook so we can see your recent jumps", "Out of date? Call ahead &mdash; a coach jump is the usual way back in", "Coach jumps: " + price("coach")])}
      {info("doc", "Documents", ART + "req-docs.jpg", ["License and logbook", "Reserve packing data card", "ASC waiver, completed at check-in"])}
      {info("chute", "Gear", ART + "req-gear.jpg", ["Your reserve must be packed within the last 180 days (FAA Part 105)", "No rig? Rent ours: PD canopies from 260 to 135", "Rental: " + price("equipment_rental")])}
      {info("group", "Check-in", ART + "card-dz-info.jpg", ["Check in at manifest when you arrive", "Show your license, logbook and reserve card", "Get our DZ briefing before your first load"])}
      {info("check", "At a glance", ART + "req-glance.jpg", ["Valid skydiving license", "Logbook", "In-date reserve", "Signed waiver", "DZ briefing"])}
    </div>
  </div>
</section>""",
    cta("Ready to jump?", "Confirm your requirements, get checked in and jump Alaska.",
        btn("/jumpers/manifest", "DZ status &amp; manifest", "cal") + btn("/jumpers/tickets", "Jump tickets", "ticket")),
)

# ---------------------------------------------------------------- coaching (004-07)
pages["jumpers/coaching.html"] = page(
    "coaching", "Coaching &amp; Skills Development",
    "Coach jumps with Alaska Skydive Center staff for licensed skydivers who want to refine their skills and progress.",
    "jumpers",
    hero(ART + "hero-coaching.jpg", "Skydivers flying together in freefall over a braided Alaska river",
         ["Experienced jumpers"], "Coaching &amp;", "Skills development",
         "Refine your skills. Build new ones. Progress with a coach in an amazing Alaska setting.",
         [btn("tel:+19077154300", "Book a coach jump", "phone"), btn("#coaches", "Our coaches", "group", "ghost", False)],
         pos="50% 40%", w=974, h=488),
    layout(f"""<div class="ps-grid" style="gap:16px">
      <div class="ps-grid ps-grid--2">
        <div class="ps-panel">
          <h2 class="ps-h2" style="font-size:1.7rem">Coach jumps<span class="ps-underline"></span></h2>
          <div class="ps-grid" style="grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);align-items:center">
            <ul class="ps-checks"><li>Jump with a coach from our staff</li><li>Work on the skills you choose</li><li>Debrief on the ground after the jump</li><li>A coach jump is {price("coach")}</li></ul>
            <div class="dp-glow-img" style="aspect-ratio:4/3"><img src="{ART}coach-overview.jpg" alt="" loading="lazy"></div>
          </div>
        </div>
        <div class="ps-panel">
          <h2 class="ps-h2" style="font-size:1.7rem">Things to work on<span class="ps-underline"></span></h2>
          <div class="dp-cat">
            <div>{ico("flyer")}<p><b>Body flight</b><span>Fall rate, movement and control.</span></p></div>
            <div>{ico("group")}<p><b>Group skills</b><span>Approaches, docks and breakoff.</span></p></div>
            <div>{ico("chute")}<p><b>Canopy skills</b><span>Patterns and landing accuracy.</span></p></div>
            <div>{ico("bars")}<p><b>Getting current</b><span>A coach jump after time off.</span></p></div>
          </div>
        </div>
      </div>
      <div class="ps-panel">
        {head("Skills progression", "A clear path forward")}
        <div class="dp-chevrons"><span>Refine fundamentals</span><span>Build consistency</span><span>Expand skills</span><span>Set new goals</span></div>
      </div>
      <div class="ps-panel" id="coaches">
        {head("Meet our coaches", "From our team")}
        <ul class="dp-coaches" id="dp-coaches" data-state="loading"></ul>
        <div class="ps-empty" id="dp-coaches-empty" hidden>{ico("group")}<p>See our whole team on the <a href="/about#team">About page</a>.</p></div>
        <div hidden id="dp-team-src"><!--# include virtual="/_mdz/team-list.html" --></div>
      </div>
    </div>"""),
    cta("Develop your skills in Alaska", "Call manifest to book a coach jump.", btn("tel:+19077154300", "Book a coach jump", "phone")),
    scripts=f'<script src="/js/coaches.js?v={V}" defer></script>\n',
)

# ---------------------------------------------------------------- rules (004-08)
def rule(id_, img, title, text):
    return card(f"#{id_}", img, title, text)


pages["jumpers/rules.html"] = page(
    "rules", "Dropzone Rules &amp; Procedures",
    "Dropzone rules and procedures for licensed skydivers at Alaska Skydive Center, Palmer AK.",
    "jumpers",
    hero(ART + "hero-rules.jpg", "Skydiver walking toward the hangars, with a windsock and mountains",
         ["Experienced jumpers", "Dropzone rules &amp; procedures"], "Dropzone rules &amp;", "Procedures",
         "Policies, procedures and safety standards for licensed skydivers at Alaska Skydive Center. Review them before your next jump.",
         [btn("#general", "Review the rules", "book"), btn("/jumpers/requirements", "Requirements", "list", "ghost", False)],
         pos="40% 40%", left="40%"),
    layout(f"""<div class="ps-grid" style="gap:16px">
      <div class="ps-panel">
        {head("Dropzone rules &amp; procedures", "Safety &bull; Operations &bull; Site procedures")}
        <div class="ps-grid ps-grid--4">
          {rule("general", ART + "rule-general.jpg", "General rules", "Key dropzone rules for all jumpers and visitors.")}
          {rule("operations", ART + "rule-ops.jpg", "Jump operations", "Manifest, load calls and boarding.")}
          {rule("safety", ART + "rule-airspace.jpg", "Weather &amp; safety", "Who decides when we jump, and why.")}
          {rule("equipment", ART + "rule-equipment.jpg", "Equipment", "What your gear needs before you board.")}
        </div>
      </div>
      <div class="ps-grid ps-grid--2">
        <div class="ps-panel" id="general"><h2 class="ps-h2" style="font-size:1.6rem">General rules<span class="ps-underline"></span></h2>
          <ul class="ps-checks"><li>Check in at manifest and get the DZ briefing before your first load.</li><li>Follow staff directions on the ground and in the aircraft.</li><li>Skydiving follows FAA Part 105 and the USPA Basic Safety Requirements.</li></ul></div>
        <div class="ps-panel" id="operations"><h2 class="ps-h2" style="font-size:1.6rem">Jump operations<span class="ps-underline"></span></h2>
          <ul class="ps-checks"><li>Manifest with a lift ticket before you&rsquo;re put on a load.</li><li>Our Cessna 206s carry 5 jumpers per load.</li><li>Be geared up and ready when your load is called.</li></ul></div>
        <div class="ps-panel" id="safety"><h2 class="ps-h2" style="font-size:1.6rem">Weather &amp; safety<span class="ps-underline"></span></h2>
          <ul class="ps-checks"><li>Staff decide whether we jump &mdash; see today&rsquo;s <a href="/jumpers/manifest">DZ status</a>.</li><li>Live PAAQ weather is on our <a href="/kiosk/weather.html">jump-day weather board</a>.</li><li>Winds often pick up in the afternoon; mornings and evenings are usually calmer.</li></ul></div>
        <div class="ps-panel" id="equipment"><h2 class="ps-h2" style="font-size:1.6rem">Equipment<span class="ps-underline"></span></h2>
          <ul class="ps-checks"><li>Your reserve must be packed within the last 180 days (FAA Part 105).</li><li>Bring your reserve packing data card.</li><li>Rental rigs are available: PD canopies from 260 to 135.</li></ul></div>
      </div>
    </div>"""),
    cta("Know the rules. Jump safely.", "Review ASC dropzone procedures before your next load.", btn("#general", "Review the rules", "book")),
)

# ---------------------------------------------------------------- FAQ (004-09)
def faq(id_, icon, title, sub, qa):
    body = "".join(f"<p><b>{q}</b><br>{a}</p>" for q, a in qa)
    return f"""<details id="{id_}"><summary>{ico(icon)}<span>{title}<small>{sub}</small></span></summary><div class="ps-faq__a">{body}</div></details>"""


pages["jumpers/faq.html"] = page(
    "faq", "Experienced Jumper FAQs",
    "Quick answers for licensed jumpers at Alaska Skydive Center: visiting, manifesting, tickets, weather, gear and licensing.",
    "jumpers",
    hero(ART + "hero-faq.jpg", "Skydiver in freefall over snowy peaks and a lake",
         ["Experienced jumpers"], "Experienced jumper", "FAQs",
         "Quick answers for licensed jumpers at Alaska Skydive Center.",
         [btn("/contact", "Contact the DZ", "mail"), btn("/jumpers/manifest", "DZ status", "cal", "ghost", False)],
         pos="50% 50%", flip=True, w=1096, h=440),
    f"""<section class="ps-section ps-sky">
  <div class="ps-wrap dp-layout dp-layout--faq">
    <div class="ps-grid" style="gap:16px;align-content:start">
      <div class="ps-panel" style="padding:0;overflow:hidden">
        <img src="{ART}faq-denali.jpg" alt="" loading="lazy" style="width:100%;aspect-ratio:16/9;object-fit:cover">
        <div style="padding:14px 18px 18px"><h2 class="ps-h2" style="font-size:1.6rem">Have a question?</h2><p>Can&rsquo;t find what you need? Contact the DZ and we&rsquo;ll get you an answer.</p><a class="ps-btn ps-btn--primary ps-btn--block" href="/contact">{ico("mail")}Contact the DZ</a></div>
      </div>
    </div>
    <div class="ps-panel">
      {head("Frequently asked questions", "Click a topic to see the answers")}
      <div class="ps-faq">
        {faq("visiting", "plane", "Visiting jumpers", "Where we are and when we jump.", [
            ("Where are you?", "Palmer Municipal Airport, 820 E Aircraft Rd STE 100, Palmer, AK 99645 &mdash; a short drive from Anchorage."),
            ("When do you jump?", "Saturday &amp; Sunday, 8:00 AM &ndash; 7:00 PM. Call or email for seasonal updates and weekday availability."),
            ("Should I call ahead?", f"Yes &mdash; call {PHONE} or email <a href='mailto:jump@alaskaskydivecenter.com'>jump@alaskaskydivecenter.com</a> before you visit.")])}
        {faq("manifesting", "list", "Manifesting", "How to get on a load.", [
            ("How do I get on a load?", "Check in at manifest with your license and logbook, buy a lift ticket and we&rsquo;ll put you on a load."),
            ("How many jumpers per load?", "Our Cessna 206s carry 5 jumpers per load.")])}
        {faq("tickets", "ticket", "Jump tickets", "Lift tickets, coaching and rental prices.", [
            ("How much is a lift ticket?", "A Cessna 206 lift ticket is " + price("lift_cessna") + ". See all <a href='/prices#fun-jumpers'>fun-jumper prices</a>."),
            ("Do you offer coach jumps?", "Yes &mdash; a coach jump is " + price("coach") + ". See <a href='/jumpers/coaching'>coaching</a>.")])}
        {faq("weather", "cloud", "Weather", "Go / no-go and where to check conditions.", [
            ("Who decides if we&rsquo;re jumping?", "Our staff, on the day. When they post a status it shows on our <a href='/jumpers/manifest'>DZ status</a> page and in the site header."),
            ("Where can I see the weather?", "Our <a href='/kiosk/weather.html'>jump-day weather board</a> shows live PAAQ observations, the forecast and winds aloft."),
            ("When are conditions best?", "Usually earlier in the day or later in the evening &mdash; the wind can pick up in the afternoon.")])}
        {faq("gear", "chute", "Gear", "Rentals and packing.", [
            ("Can I rent a rig?", "Yes. Our rental gear is also our student gear: Performance Designs Navigators, Sabres and Spectres from 260 down to 135. Rental is " + price("equipment_rental") + "."),
            ("Do you teach packing?", "Yes &mdash; a packing class is " + price("packing_class") + ".")])}
        {faq("licensing", "id", "Licensing &amp; currency", "License, logbook and paperwork.", [
            ("What do I need to bring?", "Your skydiving license, logbook and your reserve packing data card. See <a href='/jumpers/requirements'>requirements</a>."),
            ("What is USPA?", "The United States Parachute Association, the governing body of skydiving in the United States.")])}
        {faq("safety", "shield", "Safety", "Briefings and procedures.", [
            ("Is there a DZ briefing?", "Yes &mdash; get our DZ briefing at check-in before your first load. See <a href='/jumpers/rules'>rules &amp; procedures</a>.")])}
        {faq("operations", "gear", "Operations", "Aircraft, hours and day-to-day.", [
            ("What do you fly?", "Two Cessna 206s, N4794F and N1372V. See <a href='/jumpers/aircraft'>aircraft &amp; facilities</a>.")])}
      </div>
    </div>
  </div>
</section>""",
    cta("Ready to jump at ASC?", "Check today&rsquo;s DZ status, grab tickets and get in the air.", btn("/jumpers/manifest", "DZ status &amp; manifest", "cal")),
)

for rel, html in pages.items():
    p = REPO / "site" / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html, encoding="utf-8", newline="\n")
    print("wrote", rel)
