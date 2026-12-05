(function () {
  var root = document.documentElement;
  var $ = function (s) { return document.querySelector(s); };
  var save = function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} };
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* light / dark (visitors) */
  var modeBtn = $("#modeToggle");
  if (modeBtn) {
    var paintMode = function () { modeBtn.innerHTML = '<i class="bi bi-' + (root.dataset.mode === "dark" ? "sun-fill" : "moon-stars-fill") + '"></i>'; };
    modeBtn.addEventListener("click", function () {
      root.dataset.mode = root.dataset.mode === "dark" ? "light" : "dark";
      save("mode", root.dataset.mode); paintMode();
    });
    paintMode();
  }

  /* site colour palette (rendered for admins only; saved on the server for everyone) */
  var palette = $("#palette"), pbtn = $("#paletteBtn");
  if (palette && pbtn) {
    var swatches = document.querySelectorAll(".swatch");
    var paintSwatch = function () { swatches.forEach(function (s) { s.classList.toggle("on", s.dataset.color === root.dataset.color); }); };
    pbtn.addEventListener("click", function (e) { e.stopPropagation(); palette.classList.toggle("open"); });
    document.addEventListener("click", function (e) { if (!palette.contains(e.target)) palette.classList.remove("open"); });
    swatches.forEach(function (s) {
      s.addEventListener("click", function () {
        root.dataset.color = s.dataset.color; paintSwatch();
        var body = new URLSearchParams({ color: s.dataset.color });
        fetch($("meta[name=color-url]").content, {
          method: "POST", body: body,
          headers: { "X-CSRFToken": $("meta[name=csrf-token]").content }
        });
      });
    });
    paintSwatch();
  }

  /* mobile menu */
  var menu = $("#menu");
  var burger = $("#burger");
  if (menu && burger) {
    var closeMenu = function () {
      menu.classList.remove("open");
      burger.setAttribute("aria-expanded", "false");
      burger.setAttribute("aria-label", "Open navigation menu");
      var icon = burger.querySelector("i");
      if (icon) icon.className = "bi bi-list";
    };
    burger.addEventListener("click", function () {
      var isOpen = menu.classList.toggle("open");
      burger.setAttribute("aria-expanded", String(isOpen));
      burger.setAttribute("aria-label", isOpen ? "Close navigation menu" : "Open navigation menu");
      var icon = burger.querySelector("i");
      if (icon) icon.className = isOpen ? "bi bi-x-lg" : "bi bi-list";
    });
    menu.addEventListener("click", function (e) {
      if (e.target.closest("a")) closeMenu();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") closeMenu();
    });
    document.addEventListener("click", function (e) {
      if (menu.classList.contains("open") && !menu.contains(e.target) && !burger.contains(e.target)) closeMenu();
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth > 960) closeMenu();
    });
  }

  /* typing animation: types each word, pauses, deletes, moves on */
  var typed = $("#typed");
  if (typed && !reduce) {
    var words = typed.dataset.words.split("|").filter(Boolean);
    if (words.length) {
      var wi = 0, ci = 0, del = false;
      typed.textContent = "";
      (function tick() {
        var w = words[wi], delay = del ? 45 : 90;
        ci += del ? -1 : 1;
        typed.textContent = w.slice(0, ci);
        if (!del && ci === w.length) { if (words.length === 1) return; del = true; delay = 1500; }
        else if (del && ci === 0) { del = false; wi = (wi + 1) % words.length; delay = 350; }
        setTimeout(tick, delay);
      })();
    }
  }

  /* carousels (projects + certificates) with arrows and dots */
  function carousel(sel, prev, next, dotsSel) {
    var el = $(sel); if (!el || !el.firstElementChild) return;
    var dots = dotsSel && $(dotsSel);
    var step = function () { return el.firstElementChild.offsetWidth + (parseFloat(getComputedStyle(el).columnGap) || 16); };
    var pages = function () { return Math.max(1, Math.round((el.scrollWidth - el.clientWidth) / step()) + 1); };
    var draw = function () {
      if (!dots) return;
      var n = pages(), cur = Math.round(el.scrollLeft / step());
      dots.innerHTML = ""; 
      for (var k = 0; k < n; k++) { var d = document.createElement("i"); if (k === cur) d.className = "on"; dots.appendChild(d); }
    };
    $(next).addEventListener("click", function () { el.scrollBy({ left: step(), behavior: "smooth" }); });
    $(prev).addEventListener("click", function () { el.scrollBy({ left: -step(), behavior: "smooth" }); });
    el.addEventListener("scroll", draw, { passive: true }); window.addEventListener("resize", draw); draw();
  }
  carousel("#slider", "#prev", "#next");
  carousel("#certSlider", "#cPrev", "#cNext", "#certDots");

  /* run scroll animations after the loading screen (if any) has gone */
  function afterLoader(fn) {
    if (!document.getElementById("loader")) return fn();
    var ran = false, go = function () { if (!ran) { ran = true; fn(); } };
    window.addEventListener("loader:done", go, { once: true });
    setTimeout(go, 7000);
  }

  afterLoader(function () {
    /* 1) whole sections fade in + active nav link */
    var links = document.querySelectorAll(".menu a[href*='#']:not(.btn)");
    var revealEls = document.querySelectorAll(".reveal");
    if ("IntersectionObserver" in window && !reduce) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (!en.isIntersecting) return;
          en.target.classList.add("in");
          links.forEach(function (a) { a.classList.toggle("active", a.getAttribute("href").split("#")[1] === en.target.id); });
        });
      }, { threshold: 0.05, rootMargin: "0px 0px -8% 0px" });
      revealEls.forEach(function (el) { io.observe(el); });
    } else { revealEls.forEach(function (el) { el.classList.add("in"); }); }

    /* 2) headings, cards, tiles, flow steps... animate one by one as they scroll into view */
    if (!("IntersectionObserver" in window) || reduce) return;
    var SR = ".title,.big,.lead,.tile,.cert-list li,.info li,.card,.doc,.flow-node,.flow-arrow,.gallery figure,.pd-tech li,.pd-list li,.meta>div,.blob,.contact-img,.stats>*";
    var skip = ".pf-grid,.pcard,.nav,.menu,.footer,.project-navigation";
    var items = Array.prototype.filter.call(document.querySelectorAll(SR), function (el) {
      return !el.closest(skip) && !(el.parentElement && el.parentElement.closest(SR));
    });
    var so = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target; so.unobserve(el); el.classList.add("in");
        var wait = 900 + (parseFloat(el.style.transitionDelay) || 0) * 1000;
        setTimeout(function () { el.classList.remove("sr", "in", "zoom"); el.style.transitionDelay = ""; }, wait); /* hand control back so hover effects keep working */
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -6% 0px" });
    items.forEach(function (el) {
      var par = el.parentNode; par.__sr = (par.__sr || 0) + 1;
      el.style.transitionDelay = (Math.min(par.__sr - 1, 6) * 0.08) + "s";
      el.classList.add("sr");
      if (el.matches(".blob,.contact-img,.flow-node,.tile,.card")) el.classList.add("zoom");
      so.observe(el);
    });
  });
})();

/* ---- Contact form: validation + AJAX submit (works without JS too) ---- */
(function () {
  var form = document.getElementById("contactForm");
  if (!form) return;
  var status = document.getElementById("cfStatus"), btn = document.getElementById("cfSend");
  var EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  function setErr(name, msg) {
    var el = form.querySelector('.cf-err[data-for="' + name + '"]');
    if (el) { el.textContent = msg || ""; el.parentElement.classList.toggle("bad", !!msg); }
  }
  function validate() {
    var ok = true, v = function (n) { return form.elements[n].value.trim(); };
    setErr("name", ""); setErr("email", ""); setErr("message", "");
    if (!v("name")) { setErr("name", "Please enter your name."); ok = false; }
    if (!v("email")) { setErr("email", "Please enter your email."); ok = false; }
    else if (!EMAIL.test(v("email"))) { setErr("email", "Enter a valid email address."); ok = false; }
    if (v("message").length < 5) { setErr("message", "Please write a message (at least 5 characters)."); ok = false; }
    return ok;
  }
  form.addEventListener("submit", function (e) {
    if (!validate()) { e.preventDefault(); return; }
    if (!window.fetch) return; /* plain POST fallback */
    e.preventDefault();
    btn.disabled = true; status.className = "cf-status"; status.textContent = "Sending...";
    fetch(form.action, { method: "POST", body: new FormData(form), headers: { "X-Requested-With": "XMLHttpRequest", "Accept": "application/json" }, credentials: "same-origin" })
      .then(function (r) { return r.json().catch(function () { return { ok: false, message: "Something went wrong. Please try again." }; }); })
      .then(function (d) {
        if (d.ok) { form.reset(); status.className = "cf-status ok"; }
        else { status.className = "cf-status err"; Object.keys(d.errors || {}).forEach(function (k) { setErr(k, d.errors[k]); }); }
        status.textContent = d.message;
      })
      .catch(function () { status.className = "cf-status err"; status.textContent = "Network error. Please try again."; })
      .then(function () { btn.disabled = false; });
  });
})();
