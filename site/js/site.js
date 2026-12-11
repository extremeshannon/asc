/* Alaska Skydive Center — shared site behaviour (North design). No dependencies. */
(function () {
  "use strict";
  var top = document.getElementById("ps-top");
  if (!top) return;
  var nav = document.getElementById("ps-nav");
  var menuBtn = document.getElementById("ps-menu-btn");
  var desktop = window.matchMedia("(min-width: 1100px)");

  /* Current section highlight: <body data-asc-nav="tandem|asp|jumpers|prices|about|contact"> */
  var current = document.body.getAttribute("data-asc-nav");
  var alias = { services: "tandem", booking: "", learn: "asp", team: "about", faq: "about" };
  if (!current && /^\/visitors(\/|$)/.test(location.pathname)) current = "visitors";
  if (current && alias.hasOwnProperty(current)) current = alias[current];
  if (current) {
    var item = nav.querySelector('[data-nav="' + current + '"]');
    if (item) item.classList.add("is-current");
  }
  var here = location.pathname.replace(/\.html$/, "").replace(/\/$/, "") || "/";
  document.querySelectorAll(".ps-nav__menu a, a.ps-nav__link, .ps-subnav a, .ps-quicklinks a, .dp-tabs a, .dp-more a").forEach(function (a) {
    if (a.getAttribute("href") === here) a.setAttribute("aria-current", "page");
  });

  /* Dropdowns (click/keyboard; hover handled in CSS on desktop) */
  var items = nav.querySelectorAll(".ps-nav__item");
  function closeAll(except) {
    items.forEach(function (it) {
      if (it === except) return;
      it.classList.remove("is-open");
      var b = it.querySelector("button.ps-nav__link");
      if (b) b.setAttribute("aria-expanded", "false");
    });
  }
  items.forEach(function (it) {
    var b = it.querySelector("button.ps-nav__link");
    if (!b) return;
    b.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = !it.classList.contains("is-open");
      closeAll(it);
      it.classList.toggle("is-open", open);
      b.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });
  document.addEventListener("click", function (e) { if (!nav.contains(e.target)) closeAll(); });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var openItem = nav.querySelector(".ps-nav__item.is-open button");
    closeAll();
    if (top.classList.contains("is-menu-open")) { setMenu(false); menuBtn.focus(); }
    else if (openItem) openItem.focus();
  });

  /* Mobile drawer */
  function setMenu(open) {
    top.classList.toggle("is-menu-open", open);
    document.body.classList.toggle("ps-menu-open", open);
    menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    menuBtn.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    menuBtn.querySelector("use").setAttribute("href", open ? "#i-x" : "#i-menu");
    if (open && current) {
      var cur = nav.querySelector(".ps-nav__item.is-current");
      if (cur && cur.querySelector("button")) { cur.classList.add("is-open"); cur.querySelector("button").setAttribute("aria-expanded", "true"); }
    }
  }
  menuBtn.addEventListener("click", function () { setMenu(!top.classList.contains("is-menu-open")); });
  nav.addEventListener("click", function (e) { if (e.target.closest("a") && !desktop.matches) setMenu(false); });
  (desktop.addEventListener ? desktop.addEventListener.bind(desktop, "change") : desktop.addListener.bind(desktop))(function () { setMenu(false); closeAll(); });

  /* Header weather: latest PAAQ METAR through the site's /kiosk-awc proxy.
     Shows "Weather unavailable" on any failure — never a guessed value.
     No DZ open/closed status is shown: there is no verified source for it yet. */
  var wx = document.getElementById("ps-wx");
  var wxTemp = document.getElementById("ps-wx-temp");
  function wxUnavailable() { if (!wx) return; wx.setAttribute("data-state", "unavailable"); wxTemp.textContent = "Palmer weather"; wx.title = "Current observation unavailable — open jump-day weather"; }
  /* Try up to three times (the aviationweather.gov feed is sometimes slow or briefly down),
     then fall back to a plain "Palmer weather" link — never a guessed value. */
  function wxShow(data) {
    var m = Array.isArray(data) ? data[0] : null;
    if (!m || typeof m.temp !== "number") throw new Error("no obs");
    var obs = m.obsTime ? new Date(m.obsTime * 1000) : (m.reportTime ? new Date(m.reportTime) : null);
    if (obs && Date.now() - obs.getTime() > 3 * 3600 * 1000) throw new Error("stale");
    var f = Math.round(m.temp * 9 / 5 + 32);
    wxTemp.textContent = f + "\u00b0F";
    wx.setAttribute("data-state", "ok");
    var t = obs ? obs.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", timeZone: "America/Anchorage" }) : "";
    wx.title = "PAAQ METAR " + (t ? "at " + t + " AKST" : "") + (m.rawOb ? " \u2014 " + m.rawOb : "");
  }
  function wxTry(attempt) {
    var ctrl = window.AbortController ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, 10000);
    fetch("/kiosk-awc/metar?ids=PAAQ&format=json" + (attempt ? "&r=" + attempt : ""), { cache: "no-store", signal: ctrl ? ctrl.signal : undefined })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (data) { clearTimeout(timer); wxShow(data); })
      .catch(function () {
        clearTimeout(timer);
        if (attempt < 2) setTimeout(function () { wxTry(attempt + 1); }, 2500 * (attempt + 1));
        else wxUnavailable();
      });
  }
  if (wx && window.fetch) wxTry(0);

  /* DZ status: set by staff in MalfunctionDZ (open / delayed / closed / announcement, with an
     expiry) and published to /_mdz/dz-status.json. Shown only while unexpired; a missing,
     expired or unreadable status shows nothing — it is never presented as "open".
     Weather never sets this. */
  var DZ_LABELS = { open: "DZ open", delayed: "DZ delayed", closed: "DZ closed", announcement: "DZ update" };
  function applyDzStatus(s) {
    if (!s || !s.status || !DZ_LABELS[s.status] || !s.updated_at) return null;
    var now = Date.now();
    if (s.expires_at) { var exp = new Date(s.expires_at); if (isNaN(exp) || exp.getTime() <= now) return null; }
    else {
      var day = function (d) { return d.toLocaleDateString("en-CA", { timeZone: "America/Anchorage" }); };
      if (day(new Date(s.updated_at)) !== day(new Date())) return null; /* legacy file without expiry */
    }
    return s;
  }
  window.ASC = window.ASC || {};
  window.ASC.dzStatus = fetch("/_mdz/dz-status.json", { cache: "no-store" })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(applyDzStatus)
    .catch(function () { return null; });
  var dz = document.getElementById("ps-dz");
  if (dz) {
    window.ASC.dzStatus.then(function (s) {
      if (!s) return;
      var label = DZ_LABELS[s.status];
      var when = new Date(s.updated_at);
      dz.setAttribute("data-status", s.status);
      document.getElementById("ps-dz-text").textContent = label;
      dz.title = "Set by ASC staff at " + when.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", timeZone: "America/Anchorage" }) + (s.announcement ? " — " + s.announcement : "");
      dz.hidden = false;
      if (s.announcement) {
        document.getElementById("ps-notice-label").textContent = label + ":";
        document.getElementById("ps-notice-text").textContent = s.announcement;
        document.getElementById("ps-notice").hidden = false;
      }
    });
  }

  /* Team filters (about page) */
  var filters = document.querySelectorAll("[data-team-filter]");
  if (filters.length) {
    var cards = document.querySelectorAll(".ps-team-list > li");
    filters.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var f = btn.getAttribute("data-team-filter");
        filters.forEach(function (b) { b.setAttribute("aria-pressed", b === btn ? "true" : "false"); });
        cards.forEach(function (li) {
          var role = (li.textContent || "").toLowerCase();
          var show = f === "all" ||
            (f === "instructors" && /tan-i|aff-i|instructor|coach|ti\b/.test(role)) ||
            (f === "pilots" && /pilot/.test(role)) ||
            (f === "media" && /videographer/.test(role)) ||
            (f === "operations" && /dzo|manifest|packer|rigger|helper/.test(role));
          li.hidden = !show;
        });
      });
    });
  }

  /* Open the FAQ item named in the URL hash */
  function openHash() {
    if (!location.hash) return;
    var el = document.getElementById(location.hash.slice(1));
    if (el && el.tagName === "DETAILS") el.open = true;
  }
  openHash();
  window.addEventListener("hashchange", openHash);
})();

/* Prices page photos come from SkyForge uploads; while those files are missing on the
   server, show mockup art instead of a broken image. */
(function () {
  var FALLBACK = ["/site-assets/art/hero-tandem-solo.jpg", "/site-assets/art/hero-asp.jpg", "/site-assets/art/card-home-jumpers.jpg", "/site-assets/art/fleet-n1372v.jpg"];
  document.querySelectorAll(".ps-prices-photo__zoom img").forEach(function (img, i) {
    function fb() {
      if (img.getAttribute("data-fb")) return;
      img.setAttribute("data-fb", "1");
      img.src = FALLBACK[i % FALLBACK.length];
      var b = img.closest("button");
      if (b) b.setAttribute("data-full-src", img.src);
    }
    img.addEventListener("error", fb);
    if (img.complete && img.naturalWidth === 0) fb();
  });
})();
