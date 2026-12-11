/* Manifest & DZ status page (ASC-004-05). Everything here is read-only and same-origin:
   - DZ status: /_mdz/dz-status.json, published by SkyForge (via window.ASC.dzStatus from site.js)
   - Weather:   latest PAAQ METAR through the site's /kiosk-awc proxy
   - Loads:     /_mdz/loads.json, only if SkyForge publishes it; otherwise the empty state stays.
   Nothing is guessed: missing, stale or unreadable data shows an "unavailable" message. */
(function () {
  "use strict";
  var AK = "America/Anchorage";
  function t(d) { return d.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", timeZone: AK }); }
  function day(d) { return d.toLocaleDateString("en-CA", { timeZone: AK }); }
  function el(id) { return document.getElementById(id); }
  function text(id, s) { var e = el(id); if (e) { e.textContent = s; e.classList.remove("ps-skel"); } }

  /* DZ status + announcement */
  var LABELS = { open: "Jumping today", delayed: "Delayed", closed: "Not jumping", announcement: "DZ update" };
  (window.ASC && window.ASC.dzStatus ? window.ASC.dzStatus : Promise.resolve(null)).then(function (s) {
    if (!s) return;
    var card = el("mf-status");
    card.setAttribute("data-status", s.status);
    text("mf-status-text", LABELS[s.status] || s.label || "DZ update");
    text("mf-status-meta", "Set by ASC staff at " + t(new Date(s.updated_at)) + (s.expires_at ? " · until " + t(new Date(s.expires_at)) : "") + ".");
    if (s.announcement) {
      var box = el("mf-ann");
      box.innerHTML = "";
      var p = document.createElement("div");
      p.className = "ps-callout";
      var b = document.createElement("p");
      var strong = document.createElement("b");
      strong.textContent = (LABELS[s.status] || "DZ update") + " · " + t(new Date(s.updated_at)) + ": ";
      b.appendChild(strong);
      b.appendChild(document.createTextNode(s.announcement));
      p.appendChild(b);
      box.appendChild(p);
    }
  });

  /* Weather (PAAQ METAR) */
  function wxFail() { text("mf-temp", "Unavailable"); text("mf-wind", "Unavailable"); text("mf-wx", "Current observation unavailable — see the weather board."); }
  fetch("/kiosk-awc/metar?ids=PAAQ&format=json", { cache: "no-store" })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (data) {
      var m = Array.isArray(data) ? data[0] : null;
      if (!m || typeof m.temp !== "number") return wxFail();
      var obs = m.obsTime ? new Date(m.obsTime * 1000) : null;
      if (!obs || Date.now() - obs.getTime() > 3 * 3600 * 1000) return wxFail();
      var f = Math.round(m.temp * 9 / 5 + 32);
      text("mf-temp", f + "°F (" + Math.round(m.temp) + "°C)");
      var vis = m.visib != null ? "Visibility " + m.visib + (String(m.visib).indexOf("+") < 0 ? " mi" : " mi") : "";
      var sky = "";
      if (Array.isArray(m.clouds) && m.clouds.length) {
        var c = m.clouds[0];
        sky = c.cover === "CLR" || c.cover === "SKC" ? "Clear" : c.cover + (c.base ? " " + c.base.toLocaleString() + " ft" : "");
      }
      text("mf-wx", [vis, sky].filter(Boolean).join(" · ") || "PAAQ observation");
      var wdir = m.wdir === "VRB" ? "Variable" : (typeof m.wdir === "number" ? m.wdir + "°" : "");
      var wind = m.wspd === 0 ? "Calm" : wdir + " " + m.wspd + " kt" + (m.wgst ? " gust " + m.wgst : "");
      text("mf-wind", wind.trim());
      text("mf-obs", "PAAQ observation at " + t(obs) + " (NOAA)");
    })
    .catch(wxFail);

  /* Loads — shown only when SkyForge has published a board for today */
  fetch("/_mdz/loads.json", { cache: "no-store" })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) {
      if (!d || !Array.isArray(d.loads) || !d.updated_at) return;
      var up = new Date(d.updated_at);
      if (day(up) !== day(new Date()) || Date.now() - up.getTime() > 2 * 3600 * 1000) return;
      if (!d.loads.length) return;
      var STATUS = { manifesting: "Manifesting", boarding: "Boarding", open: "Open" };
      var tbl = document.createElement("table");
      tbl.className = "dp-loads";
      tbl.innerHTML = "<thead><tr><th>Load</th><th>Aircraft</th><th>Call time</th><th>Status</th><th>Slots open</th></tr></thead><tbody></tbody>";
      var tb = tbl.querySelector("tbody");
      d.loads.forEach(function (l) {
        var tr = document.createElement("tr");
        [l.number, l.aircraft || "", l.call_time ? t(new Date(l.call_time)) : "", null, l.slots_open != null ? l.slots_open : ""].forEach(function (v, i) {
          var td = document.createElement("td");
          if (i === 3) {
            var s = document.createElement("span");
            s.className = "dp-pill dp-pill--" + (STATUS[l.status] ? l.status : "open");
            s.textContent = STATUS[l.status] || String(l.status || "");
            td.appendChild(s);
          } else td.textContent = v;
          tr.appendChild(td);
        });
        tb.appendChild(tr);
      });
      var box = el("mf-loads");
      el("mf-loads-empty").hidden = true;
      box.appendChild(tbl);
      var note = document.createElement("p");
      note.className = "dp-note";
      note.textContent = "Published by manifest at " + t(up) + ". Refreshes every 60 seconds.";
      box.appendChild(note);
      box.setAttribute("data-state", "ok");
    })
    .catch(function () { /* no board published: keep the empty state */ });
})();
