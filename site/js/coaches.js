/* Coaching page: show the real staff whose SkyForge role says "coach".
   The team list is published by SkyForge to /_mdz/team-list.html and included on the page (hidden). */
(function () {
  "use strict";
  var src = document.getElementById("dp-team-src");
  var out = document.getElementById("dp-coaches");
  if (!src || !out) return;
  var n = 0;
  src.querySelectorAll(".ps-team-list > li").forEach(function (li) {
    var role = (li.querySelector(".ps-team-list__role") || {}).textContent || "";
    if (!/coach/i.test(role)) return;
    out.appendChild(li);
    n++;
  });
  out.setAttribute("data-state", n ? "ok" : "empty");
  if (!n) document.getElementById("dp-coaches-empty").hidden = false;
  src.remove();
})();
