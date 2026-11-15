// Site-wide UI: the light/dark theme control and the account menu (templates/base.html).
// The theme is applied before the first paint by the inline script in <head>; this file only changes it.
(function () {
  "use strict";
  var root = document.documentElement;
  var media = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;

  function stored() {
    try { return localStorage.getItem("theme"); } catch (e) { return null; }
  }
  // Light is the default; "system" (an explicit choice) follows the OS.
  function choice() {
    var t = stored();
    return t === "dark" || t === "system" ? t : "light";
  }
  function modeFor(c) {
    return c === "system" ? (media && media.matches ? "dark" : "light") : c;
  }
  function apply(c) {
    try { localStorage.setItem("theme", c); } catch (e) { /* private mode: the choice lasts for this page only */ }
    var mode = modeFor(c), changed = root.getAttribute("data-theme") !== mode;
    root.setAttribute("data-theme", mode);
    root.style.colorScheme = mode;
    document.querySelectorAll("[data-theme-choice]").forEach(function (b) {
      var on = b.getAttribute("data-theme-choice") === c;
      b.setAttribute("aria-checked", String(on));
      b.tabIndex = on ? 0 : -1;
    });
    if (changed) document.dispatchEvent(new CustomEvent("themechange", { detail: { mode: mode } }));
  }

  // Theme control: a radio group (click, or arrow keys to move between options).
  document.querySelectorAll("[data-theme-control]").forEach(function (box) {
    box.hidden = false;  // needs JS, so it's hidden in the markup
    var buttons = Array.prototype.slice.call(box.querySelectorAll("[data-theme-choice]"));
    buttons.forEach(function (b, i) {
      b.addEventListener("click", function () { apply(b.getAttribute("data-theme-choice")); });
      b.addEventListener("keydown", function (e) {
        var step = e.key === "ArrowRight" || e.key === "ArrowDown" ? 1 : e.key === "ArrowLeft" || e.key === "ArrowUp" ? -1 : 0;
        if (!step) return;
        e.preventDefault();
        var next = buttons[(i + step + buttons.length) % buttons.length];
        next.focus();
        apply(next.getAttribute("data-theme-choice"));
      });
    });
  });
  apply(choice());
  // While "System" is chosen, follow the OS live.
  if (media) {
    var follow = function () { if (choice() === "system") apply("system"); };
    if (media.addEventListener) media.addEventListener("change", follow); else if (media.addListener) media.addListener(follow);
  }

  // Account menu: close with Esc (focus back on the button) or a click outside.
  document.querySelectorAll("details.account-menu").forEach(function (menu) {
    var summary = menu.querySelector("summary");
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menu.open) {
        menu.open = false;
        summary.focus();
      }
    });
    document.addEventListener("click", function (e) {
      if (menu.open && !menu.contains(e.target)) menu.open = false;
    });
  });

  // A link to a folded section (…#rates, …#curve) opens it, on load and when the anchor changes.
  function openTarget() {
    var target = location.hash && document.getElementById(location.hash.slice(1));
    if (target && target.tagName === "DETAILS") target.open = true;
  }
  openTarget();
  window.addEventListener("hashchange", openTarget);

  // Pop-up notices (templates/base.html): the × closes them.
  document.querySelectorAll("[data-toast-close]").forEach(function (b) {
    b.addEventListener("click", function () { b.closest(".toast").remove(); });
  });

  // Forms that need a confirmation (e.g. "Reset this account's progress").
  document.querySelectorAll("form[data-confirm]").forEach(function (f) {
    f.addEventListener("submit", function (e) {
      if (!window.confirm(f.getAttribute("data-confirm"))) e.preventDefault();
    });
  });
})();
