// Guided tour: dims the page, highlights one element at a time and explains it. Steps come translated from the
// server (core/tour.py) as JSON in #tour-data. Elements are found by their data-tour="..." attribute; a step whose
// element is missing or hidden is skipped. Finishing or skipping reports the tour as seen (accounts/tour/seen/).
(function () {
  "use strict";
  var node = document.getElementById("tour-data");
  if (!node) return;
  var data;
  try { data = JSON.parse(node.textContent); } catch (e) { return; }
  var L = data.labels, seen = data.seen.slice();
  var state = null;   // {key, steps, i, layer, spot, pop, opener, queue}

  function el(tag, cls, parent) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (parent) parent.appendChild(e);
    return e;
  }

  function targetOf(step) {
    if (!step.target) return null;
    var e = document.querySelector('[data-tour="' + step.target + '"]');
    if (!e) return null;
    var r = e.getBoundingClientRect();
    return r.width > 0 && r.height > 0 ? e : null;
  }

  function usableSteps(key) {
    return (data.tours[key] || []).filter(function (s) { return !s.target || targetOf(s); });
  }

  function markSeen(key) {
    if (seen.indexOf(key) !== -1) return;
    seen.push(key);
    var body = new URLSearchParams({ key: key });
    fetch(data.url, { method: "POST", body: body, credentials: "same-origin", headers: { "X-CSRFToken": data.csrf } })
      .catch(function () {});   // not critical: the tour may show once more
  }

  function close(finished) {
    if (!state) return;
    var s = state;
    state = null;
    window.removeEventListener("resize", place);
    window.removeEventListener("scroll", place, true);
    document.removeEventListener("keydown", onKey, true);
    s.layer.remove();
    markSeen(s.key);
    if (!finished) s.queue.forEach(markSeen);   // "Skip tour" skips the whole welcome-then-page sequence
    if (s.opener && s.opener.focus) s.opener.focus();
    if (finished && s.queue.length) start(s.queue[0], s.queue.slice(1));
  }

  function show(i) {
    var s = state, step = s.steps[i];
    s.i = i;
    var t = targetOf(step);
    s.layer.classList.toggle("centered", !t);
    s.spot.hidden = !t;
    if (t) t.scrollIntoView({ block: "center", behavior: "auto" });
    s.title.textContent = step.title;
    s.text.textContent = step.text;
    s.count.textContent = L.step.replace("{n}", i + 1).replace("{total}", s.steps.length);
    s.back.hidden = i === 0;
    s.next.textContent = i === s.steps.length - 1 ? L.done : L.next;
    place();
    s.next.focus({ preventScroll: true });
  }

  function place() {
    if (!state) return;
    var s = state, t = targetOf(s.steps[s.i]);
    if (!t) { s.spot.hidden = true; s.pop.style.top = s.pop.style.left = ""; return; }
    var r = t.getBoundingClientRect(), pad = 6, vw = window.innerWidth, vh = window.innerHeight;
    s.spot.hidden = false;
    s.spot.style.top = (r.top - pad) + "px";
    s.spot.style.left = (r.left - pad) + "px";
    s.spot.style.width = (r.width + 2 * pad) + "px";
    s.spot.style.height = (r.height + 2 * pad) + "px";
    if (vw < 720) { s.pop.style.top = s.pop.style.left = ""; return; }   // docked at the bottom by CSS
    var ph = s.pop.offsetHeight, pw = s.pop.offsetWidth, gap = 14;
    var top = r.bottom + pad + gap;
    if (top + ph > vh - 8) top = r.top - pad - gap - ph;          // not enough room below: above
    if (top < 8) top = Math.max(8, Math.min(vh - ph - 8, r.top + 12));  // tall target: overlap its top edge
    var left = Math.max(8, Math.min(vw - pw - 8, r.left));
    s.pop.style.top = top + "px";
    s.pop.style.left = left + "px";
  }

  function onKey(e) {
    if (!state) return;
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); close(false); }
    else if (e.key === "ArrowRight") { e.preventDefault(); go(1); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); go(-1); }
    else if (e.key === "Tab") {   // keep focus inside the popover
      var f = Array.prototype.filter.call(state.pop.querySelectorAll("button"), function (b) { return !b.hidden; });
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      else if (f.indexOf(document.activeElement) === -1) { e.preventDefault(); first.focus(); }
    }
  }

  function go(d) {
    var n = state.i + d;
    if (n < 0) return;
    if (n >= state.steps.length) { close(true); return; }
    show(n);
  }

  function start(key, queue, opener) {
    if (state) return;
    var steps = usableSteps(key);
    if (!steps.length) { if (queue && queue.length) start(queue[0], queue.slice(1), opener); return; }
    var layer = el("div", "tour-layer"), spot = el("div", "tour-spot", layer);
    var pop = el("div", "tour-pop", layer);
    pop.setAttribute("role", "dialog");
    pop.setAttribute("aria-modal", "true");
    pop.setAttribute("aria-labelledby", "tour-title");
    var title = el("h3", "tour-title", pop); title.id = "tour-title";
    var text = el("p", "tour-text", pop);
    var foot = el("div", "tour-foot", pop);
    var count = el("span", "tour-count", foot);
    var skip = el("button", "tour-skip", foot), back = el("button", "tour-back", foot), next = el("button", "tour-next", foot);
    [skip, back, next].forEach(function (b) { b.type = "button"; });
    skip.textContent = L.skip; back.textContent = L.back;
    skip.addEventListener("click", function () { close(false); });
    back.addEventListener("click", function () { go(-1); });
    next.addEventListener("click", function () { go(1); });
    document.body.appendChild(layer);
    state = { key: key, steps: steps, i: 0, layer: layer, spot: spot, pop: pop, title: title, text: text, count: count,
              back: back, next: next, opener: opener || document.activeElement, queue: queue || [] };
    window.addEventListener("resize", place);
    window.addEventListener("scroll", place, true);
    document.addEventListener("keydown", onKey, true);
    show(0);
  }

  // The "?" button and the account-menu entry.
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-tour-start]");
    if (!b) return;
    var menu = b.closest("details");
    if (menu) menu.removeAttribute("open");
    start(b.getAttribute("data-tour-start"), [], b);
  });

  // First visit: welcome tour, then the page's tour. Wait until the page is complete (the ladder chart is drawn
  // by JS) and until the "not advice" dialog on the ladder page has been confirmed.
  function autostart() {
    if (!data.autostart.length) return;
    var go = function () { start(data.autostart[0], data.autostart.slice(1), null); };
    var dialog = document.getElementById("disclaimer");
    if (dialog && dialog.open) dialog.addEventListener("close", function () { setTimeout(go, 150); }, { once: true });
    else go();
  }
  if (document.readyState === "complete") autostart();
  else window.addEventListener("load", autostart);
})();
