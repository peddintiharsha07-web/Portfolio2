(function () {
  "use strict";
<<<<<<< HEAD
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var ROOT = document.body.dataset.root || "/admin/";
  var STATS_URL = document.body.dataset.statsUrl || "";
  var CHART_SRC = "https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js";

  /* ================= global pieces (set up once; they survive page changes) ================= */
=======
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* theme + mobile sidebar + toasts */
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
  var themeBtn = $("#themeBtn");
  if (themeBtn) themeBtn.addEventListener("click", function () {
    var d = document.documentElement, t = d.dataset.theme === "dark" ? "light" : "dark";
    d.dataset.theme = t; try { localStorage.setItem("dash-theme", t); } catch (e) {}
    rebuildCharts();
  });
  var sb = $("#sidebar"), sc = $("#scrim"), bg = $("#burger");
  function side(open) { if (!sb) return; sb.classList.toggle("open", open); sc.classList.toggle("on", open); }
  if (bg) bg.addEventListener("click", function () { side(!sb.classList.contains("open")); });
  if (sc) sc.addEventListener("click", function () { side(false); });
<<<<<<< HEAD

  /* ================= instant navigation =================
     Sidebar / in-page links swap only the content area instead of reloading the whole page (no new CSS, fonts,
     icons or scripts), pages are pre-fetched when the pointer hovers a link, and a thin bar shows progress.
     Anything unusual (login page, errors, forms that POST) falls back to a normal page load. */
  var cache = {}, inflight = {}, TTL = 20000, navId = 0, bar = null, barTimer = null;

  function progress(on) {
    if (!bar) { bar = document.createElement("div"); bar.id = "nprog"; document.body.appendChild(bar); }
    clearTimeout(barTimer);
    if (on) { bar.style.transition = "none"; bar.style.width = "0"; bar.style.opacity = "1"; void bar.offsetWidth; bar.style.transition = ""; bar.style.width = "75%"; }
    else { bar.style.width = "100%"; barTimer = setTimeout(function () { bar.style.opacity = "0"; }, 180); }
  }
  function inApp(u) { return u.origin === location.origin && u.pathname.indexOf(ROOT) === 0; }
  function eligible(a) {
    if (!a || a.tagName !== "A" || !a.getAttribute("href") || a.target || a.hasAttribute("download") || a.dataset.full !== undefined) return false;
    if (a.getAttribute("href").charAt(0) === "#") return false;
    var u = new URL(a.href, location.href);
    return inApp(u) && !/\/logout\/$/.test(u.pathname);
  }
  function load(url) {
    var c = cache[url];
    if (c && Date.now() - c.t < TTL) return Promise.resolve(c);
    if (inflight[url]) return inflight[url];
    var p = fetch(url, { credentials: "same-origin", headers: { "X-Requested-With": "pjax", "Accept": "text/html" } }).then(function (r) {
      if (!r.ok || (r.headers.get("Content-Type") || "").indexOf("text/html") < 0) throw new Error("not a page");
      return r.text().then(function (t) { var e = { t: Date.now(), html: t, url: r.url }; cache[url] = e; return e; });
    }).then(function (e) { delete inflight[url]; return e; }, function (err) { delete inflight[url]; throw err; });
    inflight[url] = p;
    return p;
  }
  function swap(entry, push) {
    var doc = new DOMParser().parseFromString(entry.html, "text/html");
    var main = $("main.content", doc), head = $(".topbar h1", doc);
    if (!main || !head || !$("#sidebar", doc) || !inApp(new URL(entry.url))) return false;   // e.g. the login page
    teardownPage();
    $("main.content").innerHTML = main.innerHTML;
    $(".topbar h1").textContent = head.textContent;
    document.title = doc.title;
    var fresh = $$(".side-nav a", doc);
    $$(".side-nav a").forEach(function (a, i) {
      var n = fresh[i]; if (!n) return;
      a.className = n.className;
      var pill = $(".pill", a), np = $(".pill", n);
      if (np && pill) pill.textContent = np.textContent;
      else if (np) a.insertAdjacentHTML("beforeend", np.outerHTML);
      else if (pill) pill.remove();
    });
    var bell = $(".top-actions a"), nbell = $(".top-actions a", doc);
    if (bell && nbell) bell.innerHTML = nbell.innerHTML;
    if (push) history.pushState({ pjax: 1 }, "", entry.url);
    window.scrollTo(0, 0);
    side(false);
    initPage();
    return true;
  }
  function go(url, push) {
    var me = ++navId;
    progress(true);
    load(url).then(function (entry) {
      if (me !== navId) return;                       // a newer click won
      delete cache[url];
      if (!swap(entry, push)) { location.href = url; return; }
      progress(false);
    }).catch(function () { if (me === navId) location.href = url; });
  }

  document.addEventListener("click", function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest ? e.target.closest("a") : null;
    if (!eligible(a)) return;
    e.preventDefault();
    go(a.href, true);
  });
  document.addEventListener("submit", function (e) {             // search / filter forms (GET) stay on the same page
    var f = e.target;
    if (e.defaultPrevented || String(f.method || "get").toLowerCase() !== "get" || !f.closest(".content")) return;
    var u = new URL(f.getAttribute("action") || location.href, location.href);
    if (!inApp(u)) return;
    u.search = new URLSearchParams(new FormData(f)).toString();
    e.preventDefault();
    go(u.href, true);
  });
  window.addEventListener("popstate", function () { go(location.href, false); });
  function hint(e) {                                              // warm the page up while the pointer is still travelling
    var a = e.target.closest ? e.target.closest("a") : null;
    if (!eligible(a)) return;
    var path = new URL(a.href, location.href).pathname;
    if (/\/messages\/\d+\/$/.test(path) || /\/(delete|toggle)\/$/.test(path)) return;   // opening a message marks it as read
    load(a.href).catch(function () {});
  }
  document.addEventListener("mouseover", hint, { passive: true });
  document.addEventListener("touchstart", hint, { passive: true });

  /* ================= per-page behaviour (runs on first load and after every swap) ================= */
  var D = null, charts = {}, pollTimer = null, pageToken = 0, chartLoader = null;

  function ensureChart() {                                        // Chart.js is only downloaded on pages that draw charts
    if (window.Chart) return Promise.resolve();
    if (!chartLoader) chartLoader = new Promise(function (resolve, reject) {
      var s = document.createElement("script"); s.src = CHART_SRC; s.onload = resolve;
      s.onerror = function () { chartLoader = null; reject(new Error("chart.js")); };
      document.head.appendChild(s);
    });
    return chartLoader;
  }
  function css(v) { return getComputedStyle(document.documentElement).getPropertyValue(v).trim(); }
  var PAL = ["#6366f1", "#8b5cf6", "#06b6d4", "#10b981", "#f59e0b", "#ef4444", "#ec4899", "#64748b"];
  function make(id, cfg) {
    var el = document.getElementById(id); if (!el || !window.Chart) return;
    cfg.options = Object.assign({ responsive: true, maintainAspectRatio: false, animation: { duration: 400 } }, cfg.options || {});
=======
  $$(".toast button").forEach(function (b) { b.addEventListener("click", function () { b.parentElement.remove(); }); });

  /* inline formsets: add / remove rows */
  $$(".fs").forEach(function (box) {
    var prefix = box.dataset.prefix, total = $("#id_" + prefix + "-TOTAL_FORMS"), items = $(".fs-items", box), tpl = $(".fs-tpl", box);
    $(".fs-add", box).addEventListener("click", function () {
      var n = parseInt(total.value, 10), html = tpl.innerHTML.replace(/__prefix__/g, n);
      var wrap = document.createElement("div"); wrap.innerHTML = html; items.appendChild(wrap.firstElementChild);
      total.value = n + 1;
      var first = items.lastElementChild.querySelector("input:not([type=hidden]),textarea,select"); if (first) first.focus();
    });
  });

  /* charts (Chart.js is only loaded on pages that have canvases) */
  var dataEl = $("#chart-data"), D = dataEl ? JSON.parse(dataEl.textContent) : null, charts = {};
  var PAL = ["#6366f1", "#8b5cf6", "#06b6d4", "#10b981", "#f59e0b", "#ef4444", "#ec4899", "#64748b"];
  function css(v) { return getComputedStyle(document.documentElement).getPropertyValue(v).trim(); }
  function make(id, cfg) {
    var el = document.getElementById(id); if (!el || !window.Chart) return;
    cfg.options = Object.assign({ responsive: true, maintainAspectRatio: false, animation: { duration: 500 } }, cfg.options || {});
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
    charts[id] = new Chart(el, cfg);
  }
  function axes() { var g = css("--line"), t = css("--muted"); return { x: { grid: { display: false }, ticks: { color: t, maxTicksLimit: 8 } }, y: { beginAtZero: true, grid: { color: g }, ticks: { color: t, precision: 0 } } }; }
  function pie(id, rows) { make(id, { type: "doughnut", data: { labels: rows.map(function (r) { return r.label; }), datasets: [{ data: rows.map(function (r) { return r.count; }), backgroundColor: PAL, borderColor: css("--panel"), borderWidth: 2 }] }, options: { cutout: "62%", plugins: { legend: { position: "bottom", labels: { color: css("--muted"), boxWidth: 10 } } } } }); }
  function build() {
    if (!D || !window.Chart) return;
    var ink = css("--muted");
    if (D.series && D.series.views) make("chVisits", { type: "line", data: { labels: D.series.labels, datasets: [
      { label: "Visitors", data: D.series.visitors, borderColor: PAL[0], backgroundColor: "rgba(99,102,241,.14)", fill: true, tension: .35, pointRadius: 2 },
      { label: "Page views", data: D.series.views, borderColor: PAL[2], tension: .35, pointRadius: 2 }] },
      options: { scales: axes(), interaction: { mode: "index", intersect: false }, plugins: { legend: { labels: { color: ink, boxWidth: 10 } } } } });
    if (D.series && D.series.values) make("chClicksDaily", { type: "line", data: { labels: D.series.labels, datasets: [{ label: "Clicks", data: D.series.values, borderColor: PAL[1], backgroundColor: "rgba(139,92,246,.14)", fill: true, tension: .35, pointRadius: 2 }] }, options: { scales: axes(), plugins: { legend: { display: false } } } });
    if (D.monthly) make("chMonthly", { type: "bar", data: { labels: D.monthly.labels, datasets: [{ label: "Visitors", data: D.monthly.values, backgroundColor: PAL[0], borderRadius: 6 }] }, options: { scales: axes(), plugins: { legend: { display: false } } } });
    if (D.sources) pie("chSources", D.sources);
    if (D.devices) pie("chDevices", D.devices);
    if (D.browsers) pie("chBrowsers", D.browsers);
    if (D.os) pie("chOS", D.os);
    if (D.by_type) pie("chClickTypes", D.by_type);
    if (D.by_project) make("chClickProjects", { type: "bar", data: { labels: D.by_project.map(function (r) { return r.label; }), datasets: [{ label: "Clicks", data: D.by_project.map(function (r) { return r.count; }), backgroundColor: PAL[1], borderRadius: 6 }] }, options: { indexAxis: "y", scales: axes(), plugins: { legend: { display: false } } } });
  }
<<<<<<< HEAD
  function destroyCharts() { Object.keys(charts).forEach(function (k) { try { charts[k].destroy(); } catch (e) {} }); charts = {}; }
  function rebuildCharts() { destroyCharts(); build(); }

  function initFormsets(root) {                                   // inline formsets: add rows
    $$(".fs", root).forEach(function (box) {
      var prefix = box.dataset.prefix, total = $("#id_" + prefix + "-TOTAL_FORMS"), items = $(".fs-items", box), tpl = $(".fs-tpl", box), add = $(".fs-add", box);
      if (!total || !items || !tpl || !add) return;
      add.addEventListener("click", function () {
        var n = parseInt(total.value, 10), wrap = document.createElement("div");
        wrap.innerHTML = tpl.innerHTML.replace(/__prefix__/g, n);
        items.appendChild(wrap.firstElementChild);
        total.value = n + 1;
        var first = items.lastElementChild.querySelector("input:not([type=hidden]),textarea,select"); if (first) first.focus();
      });
    });
  }

  /* Shrink big images in the browser before upload. Vercel rejects any request body over 4.5 MB, and one form can
     carry several images, so photos/screenshots are resized (max 2000 px) and saved as WebP first. If anything
     goes wrong the original file is sent unchanged. */
  var SHRINK_OVER = 900 * 1024, MAX_SIDE = 2000, BUDGET = Math.floor(4.2 * 1024 * 1024);
  function shrink(file) {
    return new Promise(function (resolve) {
      if (!/^image\/(png|jpeg|webp)$/.test(file.type) || file.size <= SHRINK_OVER) return resolve(file);
      var url = URL.createObjectURL(file), img = new Image();
      img.onload = function () {
        URL.revokeObjectURL(url);
        try {
          var k = Math.min(1, MAX_SIDE / Math.max(img.naturalWidth, img.naturalHeight));
          var c = document.createElement("canvas");
          c.width = Math.max(1, Math.round(img.naturalWidth * k)); c.height = Math.max(1, Math.round(img.naturalHeight * k));
          c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
          c.toBlob(function (blob) {
            if (!blob || blob.type !== "image/webp" || blob.size >= file.size) return resolve(file);
            resolve(new File([blob], file.name.replace(/\.[^.]+$/, "") + ".webp", { type: "image/webp", lastModified: Date.now() }));
          }, "image/webp", 0.85);
        } catch (e) { resolve(file); }
      };
      img.onerror = function () { URL.revokeObjectURL(url); resolve(file); };
      img.src = url;
    });
  }
  function pickedFiles(form) { return $$("input[type=file]", form).filter(function (i) { return !i.disabled && i.files && i.files.length; }); }
  function totalSize(inputs) { return inputs.reduce(function (n, i) { return n + i.files[0].size; }, 0); }
  function initUploads(root) {
    $$("form[enctype='multipart/form-data']", root).forEach(function (form) {
      var passing = false;
      form.addEventListener("submit", function (ev) {
        if (passing || !window.DataTransfer || !window.File) return;
        var inputs = pickedFiles(form);
        if (!inputs.length) return;
        ev.preventDefault();
        var btn = $("button[type=submit]", form), label = btn ? btn.innerHTML : "";
        if (btn) { btn.disabled = true; btn.textContent = "Optimising images..."; }
        Promise.all(inputs.map(function (inp) {
          return shrink(inp.files[0]).then(function (f) {
            if (f !== inp.files[0]) { var dt = new DataTransfer(); dt.items.add(f); inp.files = dt.files; }
          }).catch(function () {});
        })).then(function () {
          if (totalSize(inputs) > BUDGET) {
            if (btn) { btn.disabled = false; btn.innerHTML = label; }
            alert("The selected files add up to " + (totalSize(inputs) / 1048576).toFixed(1) + " MB. Hosting allows about 4 MB per save, so upload fewer or smaller files at a time.");
            return;
          }
          passing = true; form.submit();
        });
      });
    });
  }

  function startPolling() {                                       // near real-time numbers on the dashboard home (30 s, paused in background tabs)
    if (!STATS_URL || !$("[data-stat]") || !$("#chVisits") || !D || !D.series || $(".range-bar")) return;
    pollTimer = setInterval(function () {
      if (document.hidden) return;
      fetch(STATS_URL, { credentials: "same-origin", headers: { "Accept": "application/json" } })
=======
  function rebuildCharts() { Object.keys(charts).forEach(function (k) { charts[k].destroy(); }); charts = {}; build(); }
  window.addEventListener("load", build);

  /* near real-time numbers on the dashboard home (every 30 s, paused in background tabs) */
  if ($("[data-stat]") && $("#chVisits") && D && D.series && !$(".range-bar")) {
    setInterval(function () {
      if (document.hidden) return;
      fetch("/dashboard/api/stats/", { credentials: "same-origin", headers: { "Accept": "application/json" } })
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
        .then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
          if (!j) return;
          Object.keys(j.stats).forEach(function (k) { $$('[data-stat="' + k + '"]').forEach(function (el) { el.textContent = j.stats[k]; }); });
          var c = charts.chVisits; if (c) { c.data.labels = j.series.labels; c.data.datasets[0].data = j.series.visitors; c.data.datasets[1].data = j.series.views; c.update(); }
        }).catch(function () {});
    }, 30000);
  }
<<<<<<< HEAD

  function teardownPage() {
    if (pollTimer) { clearInterval(pollTimer); pollTimer = null; }
    destroyCharts(); D = null; pageToken++;
  }
  function initPage() {
    var token = ++pageToken, content = $("main.content");
    $$(".toast button", content).forEach(function (b) { b.addEventListener("click", function () { b.parentElement.remove(); }); });
    initFormsets(content);
    initUploads(content);
    var dataEl = $("#chart-data", content);
    try { D = dataEl ? JSON.parse(dataEl.textContent) : null; } catch (e) { D = null; }
    if (D) ensureChart().then(function () { if (token === pageToken) { build(); startPolling(); } }).catch(function () {});
    else startPolling();
  }

  initPage();
=======
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
})();
