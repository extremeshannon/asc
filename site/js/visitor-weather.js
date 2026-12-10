/* /visitors/weather — ASC-010-07.
   Sources (cached 5 min by nginx): NOAA Aviation Weather Center METAR/TAF for PAAQ (/kiosk-awc/),
   National Weather Service forecast (/kiosk-nws/). Staff status comes from MalfunctionDZ
   (/_mdz/dz-status.json via site.js). Weather NEVER sets or implies jumping status.
   Missing or stale data is labelled as such — no value is ever invented. */
(function () {
  "use strict";
  var STATION = "PAAQ";
  var LAT = 61.5944, LON = -149.0889; // Palmer Municipal Airport
  var TZ = "America/Anchorage";
  var STALE_MIN = 90;
  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) { var d = document.createElement("div"); d.textContent = String(s == null ? "" : s); return d.innerHTML; };
  var fmtTime = function (d) { return d.toLocaleString("en-US", { timeZone: TZ, weekday: "short", hour: "numeric", minute: "2-digit" }) + " AKST"; };

  function getJSON(url) {
    var ctrl = window.AbortController ? new AbortController() : null;
    var t = setTimeout(function () { if (ctrl) ctrl.abort(); }, 12000);
    return fetch(url, { cache: "no-store", signal: ctrl ? ctrl.signal : undefined })
      .then(function (r) { clearTimeout(t); if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); });
  }

  /* ---------------- METAR ---------------- */
  var COVER = { FEW: "Few", SCT: "Scattered", BKN: "Broken", OVC: "Overcast", CLR: "Clear", SKC: "Clear", NSC: "No significant clouds", NCD: "No clouds detected", VV: "Vertical visibility" };
  function windText(m) {
    if (m.wspd === 0) return "Calm";
    if (m.wspd == null) return "Unavailable";
    var dir = m.wdir === "VRB" ? "Variable" : (typeof m.wdir === "number" ? m.wdir + "°" : "—");
    return dir + " at " + m.wspd + " kt" + (m.wgst ? ", gusting " + m.wgst + " kt" : "");
  }
  function cloudsText(m) {
    if (!Array.isArray(m.clouds) || !m.clouds.length) return m.cover ? (COVER[m.cover] || m.cover) : "Unavailable";
    return m.clouds.map(function (c) { return (COVER[c.cover] || c.cover) + (c.base != null ? " " + Number(c.base).toLocaleString() + " ft" : ""); }).join(", ");
  }
  function renderMetar(list) {
    var m = Array.isArray(list) ? list[0] : null;
    if (!m || !m.rawOb) throw new Error("no METAR");
    var obs = m.obsTime ? new Date(m.obsTime * 1000) : (m.reportTime ? new Date(m.reportTime) : null);
    var ageMin = obs ? (Date.now() - obs.getTime()) / 60000 : Infinity;
    var stale = ageMin > STALE_MIN;
    $("wx-temp").textContent = typeof m.temp === "number" ? Math.round(m.temp * 9 / 5 + 32) + "°F" : "—";
    $("wx-cond").textContent = typeof m.temp === "number" ? m.temp.toFixed(0) + "°C" + (m.wxString ? " · " + m.wxString : "") : "Temperature unavailable";
    var altim = typeof m.altim === "number" ? (m.altim > 100 ? (m.altim * 0.02953).toFixed(2) : m.altim.toFixed(2)) + " inHg" : "Unavailable";
    var vis = m.visib == null ? "Unavailable" : (String(m.visib).indexOf("+") > -1 ? m.visib.replace("+", "+ ") + "statute mi" : m.visib + " statute mi");
    var dew = typeof m.dewp === "number" ? Math.round(m.dewp * 9 / 5 + 32) + "°F" : "Unavailable";
    $("wx-facts").innerHTML = [
      ["Wind", windText(m)], ["Visibility", vis], ["Clouds", cloudsText(m)],
      ["Altimeter", altim], ["Dew point", dew], ["Flight category", m.fltCat || "Unavailable"]
    ].map(function (r) { return "<li><span>" + r[0] + "</span><b>" + esc(r[1]) + "</b></li>"; }).join("");
    var meta = $("wx-obs-meta");
    meta.textContent = (obs ? "Observed " + fmtTime(obs) : "Observation time unavailable") + " · Station " + STATION + " · Source: NOAA Aviation Weather Center" + (stale ? " · STALE — this observation is more than " + STALE_MIN + " minutes old." : "");
    meta.setAttribute("data-stale", stale ? "true" : "false");
    $("wx-metar").textContent = m.rawOb;
  }
  function metarUnavailable() {
    $("wx-temp").textContent = "—";
    $("wx-cond").textContent = "Current observation unavailable";
    $("wx-facts").innerHTML = "";
    $("wx-obs-meta").textContent = "We couldn't load the latest " + STATION + " observation. Try again shortly, or call (907) 715-4300.";
    $("wx-metar").textContent = "Unavailable";
  }
  getJSON("/kiosk-awc/metar?ids=" + STATION + "&format=json&hours=2").then(renderMetar).catch(metarUnavailable);

  /* ---------------- TAF (only if one is actually issued for PAAQ) ---------------- */
  getJSON("/kiosk-awc/taf?ids=" + STATION + "&format=json")
    .then(function (list) {
      var t = Array.isArray(list) ? list[0] : null;
      $("wx-taf").textContent = t && t.rawTAF ? t.rawTAF : "No TAF is currently issued for " + STATION + ".";
    })
    .catch(function () { $("wx-taf").textContent = "TAF unavailable right now."; });

  /* ---------------- NWS forecast ---------------- */
  var local = function (u) { return String(u).replace(/^https:\/\/api\.weather\.gov\//, "/kiosk-nws/"); };
  getJSON("/kiosk-nws/points/" + LAT.toFixed(4) + "," + LON.toFixed(4))
    .then(function (p) {
      var url = p && p.properties && p.properties.forecast;
      if (!url) throw new Error("no forecast url");
      return getJSON(local(url));
    })
    .then(function (fc) {
      var periods = (fc && fc.properties && fc.properties.periods) || [];
      if (!periods.length) throw new Error("no periods");
      $("wx-forecast").innerHTML = periods.slice(0, 6).map(function (p) {
        return "<li><b>" + esc(p.name) + "</b><span class=\"t\">" + esc(p.temperature) + "°" + esc(p.temperatureUnit) + "</span><small>" + esc(p.shortForecast) + "</small></li>";
      }).join("");
      var upd = fc.properties.updateTime || fc.properties.generatedAt;
      $("wx-fc-meta").textContent = "National Weather Service forecast" + (upd ? " · updated " + fmtTime(new Date(upd)) : "");
    })
    .catch(function () {
      $("wx-forecast").innerHTML = "<li>Forecast unavailable right now.</li>";
      $("wx-fc-meta").innerHTML = "See the <a href=\"https://forecast.weather.gov/MapClick.php?lat=" + LAT + "&lon=" + LON + "\" target=\"_blank\" rel=\"noopener\">National Weather Service forecast for Palmer</a>.";
    });

  /* ---------------- Staff status (MalfunctionDZ) ---------------- */
  var LABELS = { open: "Open", delayed: "Delayed", closed: "Closed", announcement: "Update" };
  (window.ASC && window.ASC.dzStatus ? window.ASC.dzStatus : Promise.resolve(null)).then(function (s) {
    var card = $("wx-status");
    if (!s) {
      card.setAttribute("data-status", "none");
      $("wx-status-text").textContent = "Not reported";
      return;
    }
    card.setAttribute("data-status", s.status);
    $("wx-status-text").textContent = "Status: " + LABELS[s.status];
    var meta = "Set by ASC staff " + fmtTime(new Date(s.updated_at));
    if (s.expires_at) meta += " · valid until " + fmtTime(new Date(s.expires_at));
    $("wx-status-meta").textContent = meta + (s.announcement ? " — " + s.announcement : "");
  });

  /* ---------------- Sunrise / sunset (NOAA solar position algorithm) ---------------- */
  function sunTimes(date) {
    var rad = Math.PI / 180;
    var y = date.getUTCFullYear(), mo = date.getUTCMonth() + 1, d = date.getUTCDate();
    var a = Math.floor((14 - mo) / 12), yy = y + 4800 - a, mm = mo + 12 * a - 3;
    var jdn = d + Math.floor((153 * mm + 2) / 5) + 365 * yy + Math.floor(yy / 4) - Math.floor(yy / 100) + Math.floor(yy / 400) - 32045;
    var n = jdn - 2451545.0 + 0.0008;
    var jStar = n - LON / 360;
    var M = (357.5291 + 0.98560028 * jStar) % 360;
    var C = 1.9148 * Math.sin(M * rad) + 0.02 * Math.sin(2 * M * rad) + 0.0003 * Math.sin(3 * M * rad);
    var lambda = (M + C + 180 + 102.9372) % 360;
    var jTransit = 2451545.0 + jStar + 0.0053 * Math.sin(M * rad) - 0.0069 * Math.sin(2 * lambda * rad);
    var dec = Math.asin(Math.sin(lambda * rad) * Math.sin(23.4397 * rad));
    var cosH = (Math.sin(-0.833 * rad) - Math.sin(LAT * rad) * Math.sin(dec)) / (Math.cos(LAT * rad) * Math.cos(dec));
    if (cosH > 1) return { polar: "night" };
    if (cosH < -1) return { polar: "day" };
    var H = Math.acos(cosH) / rad;
    var toDate = function (j) { return new Date((j - 2440587.5) * 86400000); };
    return { rise: toDate(jTransit - H / 360), set: toDate(jTransit + H / 360) };
  }
  (function () {
    var parts = new Intl.DateTimeFormat("en-CA", { timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date()).split("-");
    var s = sunTimes(new Date(Date.UTC(+parts[0], +parts[1] - 1, +parts[2], 12)));
    var t = function (d) { return d.toLocaleTimeString("en-US", { timeZone: TZ, hour: "numeric", minute: "2-digit" }); };
    var rows = s.polar ? [["Today", s.polar === "night" ? "The sun does not rise" : "The sun does not set"]]
      : [["Sunrise", t(s.rise)], ["Sunset", t(s.set)], ["Daylight", Math.floor((s.set - s.rise) / 3600000) + " h " + Math.round(((s.set - s.rise) % 3600000) / 60000) + " min"]];
    $("wx-sun").innerHTML = rows.map(function (r) { return "<li><span>" + r[0] + "</span><b>" + esc(r[1]) + "</b></li>"; }).join("");
  })();
})();
