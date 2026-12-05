/* Click tracking for the public site. Uses sendBeacon so navigation is never delayed or blocked. */
(function () {
  "use strict";
  var ENDPOINT = "/track/click/";
  function send(a) {
    try {
      var card = a.closest("[data-project-id]");
      var pid = a.getAttribute("data-project-id") || (card && card.getAttribute("data-project-id")) || "";
      var type = a.getAttribute("data-link-type") || "external";
      var url = a.href || "";
      var fd = new FormData();
      fd.append("link_type", type);
      fd.append("label", (a.getAttribute("data-label") || a.textContent || "").trim().slice(0, 100));
      fd.append("url", url);
      fd.append("project_id", pid);
      fd.append("page", location.pathname);
      if (navigator.sendBeacon) navigator.sendBeacon(ENDPOINT, fd);
      else fetch(ENDPOINT, { method: "POST", body: fd, keepalive: true, credentials: "same-origin" }).catch(function () {});
    } catch (e) { /* never break the page */ }
  }
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest("a[href]");
    if (!a) return;
    var tracked = a.hasAttribute("data-link-type");
    var external = false;
    try { external = new URL(a.href, location.href).host !== location.host; } catch (e) {}
    if (tracked || external) send(a);
  }, true);
})();
