(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* theme + mobile sidebar + toasts */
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
  function rebuildCharts() { Object.keys(charts).forEach(function (k) { charts[k].destroy(); }); charts = {}; build(); }
  window.addEventListener("load", build);

  /* near real-time numbers on the dashboard home (every 30 s, paused in background tabs) */
  if ($("[data-stat]") && $("#chVisits") && D && D.series && !$(".range-bar")) {
    setInterval(function () {
      if (document.hidden) return;
      fetch("/dashboard/api/stats/", { credentials: "same-origin", headers: { "Accept": "application/json" } })
        .then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
          if (!j) return;
          Object.keys(j.stats).forEach(function (k) { $$('[data-stat="' + k + '"]').forEach(function (el) { el.textContent = j.stats[k]; }); });
          var c = charts.chVisits; if (c) { c.data.labels = j.series.labels; c.data.datasets[0].data = j.series.visitors; c.data.datasets[1].data = j.series.views; c.update(); }
        }).catch(function () {});
    }, 30000);
  }
})();
