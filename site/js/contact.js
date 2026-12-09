/* Contact form: no backend yet, so it composes an email in the visitor's mail app.
   Replace with a real POST endpoint (MalfunctionDZ / ASC-CMS) when one exists. */
(function () {
  "use strict";
  var form = document.getElementById("ps-contact-form");
  if (!form) return;
  var err = document.getElementById("ps-form-error");
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var bad = Array.prototype.filter.call(form.querySelectorAll("[required]"), function (el) { return !el.checkValidity(); });
    form.querySelectorAll("[aria-invalid]").forEach(function (el) { el.removeAttribute("aria-invalid"); });
    if (bad.length) {
      bad.forEach(function (el) { el.setAttribute("aria-invalid", "true"); });
      err.textContent = "Please fill in the required fields" + (form.email.validity.typeMismatch ? " and check your email address." : ".");
      err.hidden = false;
      bad[0].focus();
      return;
    }
    err.hidden = true;
    var f = form.elements;
    var subject = "Website inquiry: " + f.subject.value;
    var body = f.message.value + "\n\n— " + f.first.value + " " + f.last.value + "\n" + f.email.value + (f.phone.value ? "\n" + f.phone.value : "");
    window.location.href = "mailto:jump@alaskaskydivecenter.com?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
  });
})();
