/* Projects showcase: filtering, search, sorting, image fallback and screenshot lightbox. Self-contained. */
(function () {
  "use strict";

  /* --- broken image fallback (cards + gallery) --- */
  function fallback(img) {
    if (!img || img.dataset.failed) return;
    img.dataset.failed = "1";
    var ph = document.createElement("div");
    ph.className = "img-ph pc-ph";
    ph.innerHTML = '<i class="bi bi-image"></i>';
    if (img.parentNode) img.parentNode.replaceChild(ph, img);
  }
  document.addEventListener("error", function (e) {
    if (e.target && e.target.tagName === "IMG" && e.target.closest(".pcard, .pf-shot, .cover")) fallback(e.target);
  }, true);
  document.querySelectorAll(".pcard img, .pf-shot img").forEach(function (img) {
    if (img.complete && img.naturalWidth === 0 && img.getAttribute("src")) fallback(img);
  });

  /* --- filters --- */
  var grid = document.getElementById("pfGrid");
  if (grid) {
    var cards = Array.prototype.slice.call(grid.querySelectorAll(".pcard"));
    var search = document.getElementById("pfSearch"), tech = document.getElementById("pfTech"),
        sort = document.getElementById("pfSort"), feat = document.getElementById("pfFeatured"),
        chips = document.querySelectorAll(".pf-chip"), count = document.getElementById("pfCount"),
        empty = document.getElementById("pfEmpty"), reset = document.getElementById("pfReset");
    var state = { q: "", cat: "", tech: "", featured: false, sort: "default" };

    function apply() {
      var shown = 0;
      cards.forEach(function (c) {
        var d = c.dataset;
        var ok = (!state.q || d.search.indexOf(state.q) > -1) &&
                 (!state.cat || d.cat === state.cat) &&
                 (!state.tech || ("|" + d.tech + "|").indexOf("|" + state.tech + "|") > -1) &&
                 (!state.featured || d.featured === "1");
        c.hidden = !ok;
        if (ok) shown++;
      });
      var num = function (c, k) { return parseInt(c.dataset[k], 10) || 0; };
      var sorted = cards.slice().sort(function (a, b) {
        if (state.sort === "newest") return num(b, "year") - num(a, "year") || num(b, "order") - num(a, "order");
        if (state.sort === "oldest") return num(a, "year") - num(b, "year") || num(a, "order") - num(b, "order");
        return num(a, "order") - num(b, "order");
      });
      sorted.forEach(function (c) { grid.appendChild(c); });
      empty.hidden = shown !== 0;
      grid.hidden = shown === 0;
      count.textContent = shown === cards.length ? "Showing all " + shown + " project" + (shown === 1 ? "" : "s")
                                                  : "Showing " + shown + " of " + cards.length + " projects";
    }

    var timer;
    search.addEventListener("input", function () {
      clearTimeout(timer);
      timer = setTimeout(function () { state.q = search.value.trim().toLowerCase(); apply(); }, 120);
    });
    tech.addEventListener("change", function () { state.tech = tech.value; apply(); });
    sort.addEventListener("change", function () { state.sort = sort.value; apply(); });
    chips.forEach(function (ch) {
      ch.addEventListener("click", function () {
        state.cat = ch.dataset.cat;
        chips.forEach(function (x) { var on = x === ch; x.classList.toggle("on", on); x.setAttribute("aria-pressed", on); });
        apply();
      });
    });
    if (feat) feat.addEventListener("click", function () {
      state.featured = !state.featured;
      feat.classList.toggle("on", state.featured); feat.setAttribute("aria-pressed", state.featured);
      feat.querySelector("i").className = "bi " + (state.featured ? "bi-star-fill" : "bi-star");
      apply();
    });
    reset.addEventListener("click", function () {
      state = { q: "", cat: "", tech: "", featured: false, sort: "default" };
      search.value = ""; tech.value = ""; sort.value = "default";
      chips.forEach(function (x, i) { x.classList.toggle("on", i === 0); x.setAttribute("aria-pressed", i === 0); });
      if (feat) { feat.classList.remove("on"); feat.setAttribute("aria-pressed", "false"); feat.querySelector("i").className = "bi bi-star"; }
      apply();
    });
    apply();

    /* staggered entrance (skipped for reduced motion) */
    var calm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    if ("IntersectionObserver" in window && !calm) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
      }, { threshold: 0.08 });
      cards.forEach(function (c, i) { c.style.setProperty("--d", (i % 3) * 70 + "ms"); c.classList.add("anim"); io.observe(c); });
    }
  }

  /* --- screenshot lightbox --- */
  var shots = document.querySelectorAll(".pf-shot");
  if (shots.length) {
    var box = document.createElement("div");
    box.className = "pf-lightbox"; box.hidden = true; box.setAttribute("role", "dialog"); box.setAttribute("aria-modal", "true");
    box.innerHTML = '<button type="button" class="pf-lb-close" aria-label="Close"><i class="bi bi-x-lg"></i></button>' +
      '<button type="button" class="pf-lb-nav prev" aria-label="Previous"><i class="bi bi-chevron-left"></i></button>' +
      '<figure><img alt=""><figcaption></figcaption></figure>' +
      '<button type="button" class="pf-lb-nav next" aria-label="Next"><i class="bi bi-chevron-right"></i></button>';
    document.body.appendChild(box);
    var im = box.querySelector("img"), cap = box.querySelector("figcaption"), idx = 0, opener = null;
    var show = function (i) {
      idx = (i + shots.length) % shots.length;
      im.src = shots[idx].href; im.alt = shots[idx].dataset.caption || "Project screenshot";
      cap.textContent = shots[idx].dataset.caption || "";
    };
    var close = function () { box.hidden = true; document.body.style.overflow = ""; if (opener) opener.focus(); };
    shots.forEach(function (a, i) {
      a.addEventListener("click", function (e) {
        e.preventDefault(); opener = a; show(i); box.hidden = false; document.body.style.overflow = "hidden";
        box.querySelector(".pf-lb-close").focus();
      });
    });
    box.addEventListener("click", function (e) {
      if (e.target === box || e.target.closest(".pf-lb-close")) close();
      else if (e.target.closest(".prev")) show(idx - 1);
      else if (e.target.closest(".next")) show(idx + 1);
    });
    document.addEventListener("keydown", function (e) {
      if (box.hidden) return;
      if (e.key === "Escape") close(); else if (e.key === "ArrowLeft") show(idx - 1); else if (e.key === "ArrowRight") show(idx + 1);
    });
    if (shots.length === 1) box.querySelectorAll(".pf-lb-nav").forEach(function (b) { b.hidden = true; });
  }
})();
