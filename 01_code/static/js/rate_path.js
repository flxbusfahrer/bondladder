// Editable rate path on "Interest rate risk": the chart and the table of moves are one unit.
// Click into the chart to add a move, drag a point (date and size), double-click or Delete to remove it; arrow keys
// move a focused point (↑↓ 5 bp, ←→ one month). Every change is written into the form rows, which stay the source
// that is submitted ("Save and calculate"). y = change of short-term rates against today in bp: the plan's
// assumption (base) + the user's moves (+ fixed curve changes). The SVG is drawn at the width of its container
// (1 unit = 1 CSS pixel), so text and points keep their size on wide screens.
// Without JavaScript the server-drawn chart and the table work on their own.
(function () {
  "use strict";
  var form = document.querySelector("[data-rate-path]");
  var dataNode = document.getElementById("rate-path-data");
  if (!form || !dataNode) return;
  var D = JSON.parse(dataNode.textContent);
  var svg = form.querySelector("[data-svg]");
  var G = D.geom, NS = "http://www.w3.org/2000/svg";
  var DAY = 864e5;
  var LOCALE = document.documentElement.lang || "en";
  var monthFmt = new Intl.DateTimeFormat(LOCALE, { month: "short", year: "numeric", timeZone: "UTC" });
  var dayFmt = new Intl.DateTimeFormat(LOCALE, { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });

  function parse(iso) { var p = iso.split("-"); return Date.UTC(+p[0], +p[1] - 1, +p[2]); }
  function iso(t) { return new Date(t).toISOString().slice(0, 10); }
  function addMonths(t, n) { var d = new Date(t); return Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + n, Math.min(d.getUTCDate(), 28)); }
  function signed(bp) { bp = Math.round(bp); return (bp > 0 ? "+" : bp < 0 ? "−" : "±") + Math.abs(bp) + " bp"; }

  var T0 = parse(D.today), T1 = parse(D.end);
  var base = D.base.map(function (p) { return [parse(p[0]), p[1]]; });
  var fixed = D.fixed.map(function (f) { return [parse(f.date), f.bp]; });
  var rows = Array.prototype.slice.call(form.querySelectorAll("tr[data-row]"));
  var moves = [];  // [{t, bp, shape}] sorted by date
  var initial = "";
  var domain = null, dragging = null, suppressClick = false;

  // --- form <-> state -------------------------------------------------------------------------------
  function field(row, suffix) { return row.querySelector("[name$='_" + suffix + "']"); }
  function readForm() {
    var out = [];
    rows.forEach(function (row) {
      var d = field(row, "date").value, bp = parseFloat(field(row, "bp").value);
      if (d && !isNaN(bp) && bp !== 0) out.push({ t: parse(d), bp: bp, shape: field(row, "shape").value || "policy" });
    });
    moves = out.sort(function (a, b) { return a.t - b.t; });
  }
  function writeForm() {
    moves.sort(function (a, b) { return a.t - b.t; });
    rows.forEach(function (row, i) {
      var m = moves[i];
      field(row, "date").value = m ? iso(m.t) : "";
      field(row, "bp").value = m ? Math.round(m.bp) : "";
      if (m) field(row, "shape").value = m.shape;
      row.classList.toggle("rr-row-empty", !m);
    });
    updateCells();
    var dirty = signature() !== initial;
    form.querySelector("[data-dirty]").hidden = !dirty;
  }
  function signature() { return JSON.stringify(moves.map(function (m) { return [iso(m.t), Math.round(m.bp), m.shape]; })); }

  // --- levels ----------------------------------------------------------------------------------------
  function stepAt(points, t) { var v = points.length ? points[0][1] : 0; for (var i = 0; i < points.length; i++) { if (points[i][0] <= t) v = points[i][1]; else break; } return v; }
  function baseAt(t) { return stepAt(base, t); }
  function fixedAt(t) { var s = 0; fixed.forEach(function (f) { if (f[0] <= t) s += f[1]; }); return s; }
  function overlayBefore(k) { var s = 0; for (var i = 0; i < k; i++) s += moves[i].bp; return s; }
  function overlayAt(t) { var s = 0; moves.forEach(function (m) { if (m.t <= t) s += m.bp; }); return s; }
  function level(t) { return baseAt(t) + fixedAt(t) + overlayAt(t); }

  // --- scales ----------------------------------------------------------------------------------------
  var HEIGHT = 300, X0 = G.left, X1 = G.w - G.right, Y0 = G.top, Y1 = HEIGHT - G.bottom;
  function resize() {
    var w = Math.max(360, Math.round(svg.parentNode.clientWidth || G.w));
    X1 = w - G.right;
    svg.setAttribute("viewBox", "0 0 " + w + " " + HEIGHT);
    svg.setAttribute("width", w);
    svg.setAttribute("height", HEIGHT);
  }
  function computeDomain() {
    var vals = [0];
    base.forEach(function (p) { vals.push(level(p[0])); vals.push(p[1]); });
    var lo = Math.min.apply(null, vals) - 20, hi = Math.max.apply(null, vals) + 20;
    lo = 25 * Math.floor(lo / 25); hi = 25 * Math.ceil(hi / 25);
    if (hi - lo < 100) { var mid = (hi + lo) / 2; lo = 25 * Math.floor((mid - 50) / 25); hi = lo + 100; }
    return [lo, hi];
  }
  function x(t) { return X0 + (t - T0) / (T1 - T0) * (X1 - X0); }
  function y(bp) { return Y0 + (domain[1] - bp) / (domain[1] - domain[0]) * (Y1 - Y0); }
  function tOf(px) { return T0 + (px - X0) / (X1 - X0) * (T1 - T0); }
  function bpOf(py) { return domain[1] - (py - Y0) / (Y1 - Y0) * (domain[1] - domain[0]); }
  function snapDate(t) {  // to the 1st of the nearest month
    var d = new Date(t + 15 * DAY);
    return Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), 1);
  }
  function clampDate(t, k) {
    var lo = Math.max(T0 + DAY, k > 0 ? moves[k - 1].t + DAY : 0), hi = Math.min(T1, k < moves.length - 1 ? moves[k + 1].t - DAY : T1);
    return Math.max(lo, Math.min(hi, t));
  }
  function svgPoint(evt) { var pt = svg.createSVGPoint(); pt.x = evt.clientX; pt.y = evt.clientY; return pt.matrixTransform(svg.getScreenCTM().inverse()); }

  // --- drawing ---------------------------------------------------------------------------------------
  function el(name, attrs, parent, text) {
    var n = document.createElementNS(NS, name);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    (parent || svg).appendChild(n);
    return n;
  }
  function stepPoints(fn) {
    var times = base.map(function (p) { return p[0]; });
    moves.concat(fixed.map(function (f) { return { t: f[0] }; })).forEach(function (m) { if (m.t > T0 && m.t <= T1) times.push(m.t); });
    times.sort(function (a, b) { return a - b; });
    var pts = [], prev = null;
    times.forEach(function (t) {
      var v = fn(t);
      if (prev !== null) pts.push(x(t).toFixed(1) + "," + y(prev).toFixed(1));
      pts.push(x(t).toFixed(1) + "," + y(v).toFixed(1));
      prev = v;
    });
    return pts.join(" ");
  }
  function render() {
    if (!dragging) domain = computeDomain();  // frozen while dragging (a moving scale would feed back into the drag)
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    el("rect", { x: X0, y: Y0, width: X1 - X0, height: Y1 - Y0, class: "plot-bg" });
    var step = domain[1] - domain[0] > 200 ? 50 : 25;
    for (var v = Math.ceil(domain[0] / step) * step; v <= domain[1] + 0.1; v += step) {
      el("line", { x1: X0, x2: X1, y1: y(v), y2: y(v), class: "grid" + (v === 0 ? " zero" : "") });
      el("text", { x: X0 - 8, y: y(v), dy: 4, "text-anchor": "end", class: "axis" }, null, v === 0 ? "0" : (v > 0 ? "+" : "−") + Math.abs(v) + " bp");
    }
    var yearStep = X1 - X0 < 520 ? 24 : 12;
    for (var m = 0; m * yearStep <= 48; m++) {
      var t = addMonths(T0, yearStep * m);
      el("text", { x: x(t), y: Y1 + 22, "text-anchor": m === 0 ? "start" : m * yearStep === 48 ? "end" : "middle", class: "axis" }, null, monthFmt.format(t));
    }
    el("polyline", { points: stepPoints(function (t) { return baseAt(t) + fixedAt(t); }), class: "ln-base" });
    el("polyline", { points: stepPoints(level), class: "ln-scen" });
    var lastLabelX = -1e9;
    moves.forEach(function (mv, k) {
      var cx = x(mv.t), cy = y(level(mv.t));
      // Crowded moves (e.g. one per ECB meeting): label only every point with enough room, the rest via tooltip/focus.
      var next = moves[k + 1], roomy = cx - lastLabelX > 84 && (!next || x(next.t) - cx > 84 || k === moves.length - 1);
      var g = el("g", { class: "hd" + (dragging && dragging.k === k ? " active" : ""), tabindex: 0, role: "button",
        "aria-label": dayFmt.format(mv.t) + ": " + signed(mv.bp) });
      el("circle", { cx: cx, cy: cy, r: 16, class: "hd-hit" }, g);
      el("circle", { cx: cx, cy: cy, r: 7, class: "handle" }, g);
      el("title", {}, g, dayFmt.format(mv.t) + ": " + signed(mv.bp));
      if (roomy || (dragging && dragging.k === k)) {  // size of the move and the date it is set to
        var above = cy - Y0 > 34, ly = above ? cy - 22 : cy + 20;
        el("text", { x: cx + 12, y: ly, class: "hd-label" }, g, signed(mv.bp));
        el("text", { x: cx + 12, y: ly + 14, class: "hd-date" }, g, dayFmt.format(mv.t));
        lastLabelX = cx;
      }
      g.dataset.k = k;
      g.addEventListener("pointerdown", startDrag);
      g.addEventListener("keydown", keyMove);
    });
    if (focusK != null) { var h = svg.querySelectorAll(".hd")[focusK]; if (h) h.focus(); focusK = null; }
  }
  var focusK = null;

  // --- editing (keeps the levels after the edited move unchanged) ------------------------------------
  function setLevel(k, plotted) {
    var mv = moves[k];
    var target = Math.round((plotted - baseAt(mv.t) - fixedAt(mv.t)) / 5) * 5;  // overlay level after move k
    var oldBp = mv.bp;
    mv.bp = target - overlayBefore(k);
    if (k + 1 < moves.length) moves[k + 1].bp -= mv.bp - oldBp;
  }
  function addMove(t, plotted) {
    if (moves.length >= D.maxMoves) { flash(); return; }
    t = snapDate(t);
    if (t <= T0 || t > T1 || moves.some(function (m) { return m.t === t; })) return;
    var k = 0; while (k < moves.length && moves[k].t < t) k++;
    var before = overlayBefore(k);
    var target = Math.round((plotted - baseAt(t) - fixedAt(t)) / 5) * 5;
    var bp = target - before;
    if (bp === 0) bp = 25;
    moves.splice(k, 0, { t: t, bp: bp, shape: "policy" });
    if (k + 1 < moves.length) moves[k + 1].bp -= bp;
    changed(k);
  }
  function removeMove(k) {
    var mv = moves[k];
    if (k + 1 < moves.length) moves[k + 1].bp += mv.bp;
    moves.splice(k, 1);
    changed(null);
  }
  function changed(k) {
    moves = moves.filter(function (m) { return Math.round(m.bp) !== 0 || m === (dragging && dragging.mv); });
    if (k != null) focusK = Math.min(k, moves.length - 1);
    writeForm();
    render();
  }
  function flash() {
    var hint = form.querySelector(".rr-hint");
    if (hint) { hint.classList.remove("flash"); void hint.offsetWidth; hint.classList.add("flash"); }
  }

  function startDrag(e) {
    if (e.button) return;
    e.preventDefault(); e.stopPropagation();
    var k = +e.currentTarget.dataset.k;
    dragging = { k: k, mv: moves[k], moved: false, x: e.clientX, y: e.clientY };
    e.currentTarget.focus();
    svg.classList.add("dragging");
    window.addEventListener("pointermove", onDrag);
    window.addEventListener("pointerup", endDrag);
    window.addEventListener("pointercancel", endDrag);
  }
  function onDrag(e) {
    if (!dragging) return;
    if (!dragging.moved && Math.abs(e.clientX - dragging.x) + Math.abs(e.clientY - dragging.y) < 4) return;
    var p = svgPoint(e), k = moves.indexOf(dragging.mv);
    dragging.moved = true;
    dragging.mv.t = clampDate(snapDate(tOf(p.x)), k);
    setLevel(k, bpOf(Math.max(Y0, Math.min(Y1, p.y))));
    dragging.k = k;
    writeForm(); render();
  }
  function endDrag() {
    window.removeEventListener("pointermove", onDrag);
    window.removeEventListener("pointerup", endDrag);
    window.removeEventListener("pointercancel", endDrag);
    if (!dragging) return;
    var k = moves.indexOf(dragging.mv), moved = dragging.moved;
    dragging = null;
    svg.classList.remove("dragging");
    if (moved) { suppressClick = true; changed(k); }  // a plain click keeps the elements (double-click removes)
  }
  svg.addEventListener("dblclick", function (e) {
    var hd = e.target.closest && e.target.closest(".hd");
    if (hd) { e.preventDefault(); removeMove(+hd.dataset.k); }
  });
  svg.addEventListener("click", function (e) {
    if (suppressClick) { suppressClick = false; return; }
    if (e.target.closest && e.target.closest(".hd")) return;
    var p = svgPoint(e);
    if (p.x < X0 || p.x > X1 || p.y < Y0 || p.y > Y1) return;
    addMove(tOf(p.x), bpOf(p.y));
  });
  function keyMove(e) {
    var k = +e.currentTarget.dataset.k, mv = moves[k];
    if (e.key === "ArrowUp" || e.key === "ArrowDown") { setLevel(k, level(mv.t) + (e.key === "ArrowUp" ? 5 : -5)); }
    else if (e.key === "ArrowLeft" || e.key === "ArrowRight") { mv.t = clampDate(addMonths(mv.t, e.key === "ArrowRight" ? 1 : -1), k); }
    else if (e.key === "Delete" || e.key === "Backspace") { e.preventDefault(); removeMove(k); return; }
    else return;
    e.preventDefault();
    changed(k);
  }

  // --- table: totals, remove buttons, typing ----------------------------------------------------
  function updateCells() {
    rows.forEach(function (row, i) {
      var cell = row.querySelector("[data-total-cell]"), mv = moves[i];
      if (!cell) return;
      if (!mv) { cell.textContent = ""; return; }
      cell.textContent = signed(overlayAt(mv.t) + fixedAt(mv.t));
    });
  }
  rows.forEach(function (row, i) {
    var btn = row.querySelector("[data-remove]");
    if (btn) btn.addEventListener("click", function () { readForm(); if (moves[i]) removeMove(i); });
    row.addEventListener("change", function () { readForm(); writeForm(); render(); });
  });
  var addBtn = form.querySelector("[data-add]");
  if (addBtn) addBtn.addEventListener("click", function () {
    readForm();
    var last = moves.length ? moves[moves.length - 1].t : T0;
    var t = addMonths(last, 6);
    if (t > T1) t = T1;
    var lv = level(t);
    addMove(t, lv + 25);
  });

  form.querySelectorAll("[data-js-only]").forEach(function (n) { n.hidden = false; });
  form.classList.add("js-path");
  readForm();
  initial = signature();
  writeForm();
  resize();
  render();
  var pending = null;
  window.addEventListener("resize", function () {
    clearTimeout(pending);
    pending = setTimeout(function () { resize(); render(); }, 120);
  });
})();
