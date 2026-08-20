(function () {
  var box = document.getElementById("ps-services-lightbox");
  if (!box) return;
  var img = box.querySelector(".ps-lightbox__img");
  var cap = box.querySelector(".ps-lightbox__caption");
  var lastFocus = null;

  function open(src, caption, alt) {
    if (!src || !img) return;
    lastFocus = document.activeElement;
    img.src = src;
    img.alt = alt || caption || "";
    if (cap) cap.textContent = caption || "";
    box.hidden = false;
    box.setAttribute("aria-hidden", "false");
    document.body.classList.add("ps-lightbox-open");
    box.querySelector(".ps-lightbox__close").focus();
  }

  function close() {
    box.hidden = true;
    box.setAttribute("aria-hidden", "true");
    document.body.classList.remove("ps-lightbox-open");
    if (img) img.src = "";
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  document.querySelectorAll(".ps-services-card__zoom, .ps-prices-photo__zoom").forEach(function (btn) {
    btn.addEventListener("click", function () {
      open(btn.dataset.fullSrc, btn.dataset.caption, btn.querySelector("img")?.alt);
    });
  });

  box.querySelector(".ps-lightbox__close").addEventListener("click", close);
  box.querySelector(".ps-lightbox__backdrop").addEventListener("click", close);
  document.addEventListener("keydown", function (e) {
    if (!box.hidden && e.key === "Escape") close();
  });
})();
