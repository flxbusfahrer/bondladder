// Yield-curve editor on the investment-universe page: drag an entered point up or down (or type a value
// in the table); the fitted Nelson-Siegel curve, the "Fitted" and "Difference" rows and the fit error update
// live. "Save curve" submits the table as before. The math mirrors planner/curves.py (bootstrap of par
// yields, overnight anchor with extra weight, weighted least squares with a fixed decay), so the preview
// matches what the server will compute. Without JavaScript the server-drawn chart and the table still work.
(function () {
  "use strict";

  // --- math (same as planner/curves.py) ------------------------------------------------------------
  function toCc(annualPct) { return Math.log(1 + annualPct / 100); }
  function toAnnual(cc) { return (Math.exp(cc) - 1) * 100; }
  function overnightToCc(simplePct) { return 365 * Math.log(1 + simplePct / 100 / 360); }

  function bootstrapPar(points, freq) {
    var pts = points.slice().sort(function (a, b) { return a[0] - b[0]; });
    if (!pts.length) return [];
    var step = 1 / freq, nMax = Math.round(pts[pts.length - 1][0] * freq);
    function parAt(t) {
      if (t <= pts[0][0]) return pts[0][1];
      if (t >= pts[pts.length - 1][0]) return pts[pts.length - 1][1];
      for (var i = 1; i < pts.length; i++) {
        if (pts[i][0] >= t) {
          var a = pts[i - 1], b = pts[i];
          return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]);
        }
      }
      return pts[pts.length - 1][1];
    }
    var dfs = [], sum = 0, zeros = {};
    for (var k = 1; k <= nMax; k++) {
      var t = k * step, c = parAt(t) / 100 / freq;
      var df = (1 - c * sum) / (1 + c);
      dfs.push(df); sum += df;
      zeros[t.toFixed(6)] = -Math.log(df) / t;
    }
    return pts.filter(function (p) { return zeros[p[0].toFixed(6)] !== undefined; })
      .map(function (p) { return [p[0], zeros[p[0].toFixed(6)]]; });
  }

  function loadings(m, tau) {
    var x = m / tau, l1 = x < 1e-9 ? 1 : (1 - Math.exp(-x)) / x;
    return [1, l1, l1 - Math.exp(-x)];
  }

  function solve3(a, b) {
    var m = a.map(function (row, i) { return row.concat([b[i]]); });
    for (var col = 0; col < 3; col++) {
      var piv = col;
      for (var r = col + 1; r < 3; r++) if (Math.abs(m[r][col]) > Math.abs(m[piv][col])) piv = r;
      var tmp = m[col]; m[col] = m[piv]; m[piv] = tmp;
      for (r = 0; r < 3; r++) {
        if (r === col) continue;
        var f = m[r][col] / m[col][col];
        for (var j = 0; j < 4; j++) m[r][j] -= f * m[col][j];
      }
    }
    return [m[0][3] / m[0][0], m[1][3] / m[1][1], m[2][3] / m[2][2]];
  }

  function fitCurve(points, quoteType, freq, shortRate, cfg) {
    var zeros = quoteType === "par" ? bootstrapPar(points, freq)
      : points.map(function (p) { return [p[0], toCc(p[1])]; });
    var obs = zeros.map(function (z) { return [z[0], z[1], 1]; });
    if (shortRate !== null && shortRate !== undefined) obs.unshift([cfg.shortTenor, overnightToCc(shortRate), cfg.shortWeight]);
    var beta;
    if (obs.length < 3) {
      var sw = 0, sz = 0;
      obs.forEach(function (o) { sw += o[2]; sz += o[1] * o[2]; });
      beta = [sw ? sz / sw : 0, 0, 0];
    } else {
      var ata = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], atb = [0, 0, 0];
      obs.forEach(function (o) {
        var l = loadings(o[0], cfg.tau);
        for (var i = 0; i < 3; i++) {
          atb[i] += o[2] * l[i] * o[1];
          for (var j = 0; j < 3; j++) ata[i][j] += o[2] * l[i] * l[j];
        }
      });
      beta = solve3(ata, atb);
    }
    function zero(m) {
      var l = loadings(Math.max(m, 0), cfg.tau);
      return beta[0] * l[0] + beta[1] * l[1] + beta[2] * l[2];
    }
    function parYield(n) {
      var k = Math.round(n * freq);
      if (k < 1) return toAnnual(zero(n));
      var sum = 0, last = 0;
      for (var i = 1; i <= k; i++) { last = Math.exp(-zero(i / freq) * (i / freq)); sum += last; }
      return (1 - last) / sum * freq * 100;
    }
    var rmse = obs.length ? 1e4 * Math.sqrt(obs.reduce(function (s, o) {
      return s + Math.pow(zero(o[0]) - o[1], 2);
    }, 0) / obs.length) : 0;
    return { beta: beta, zero: zero, parYield: parYield, rmseBp: rmse };
  }

  if (typeof window !== "undefined") window.ZinsCurveMath = { fitCurve: fitCurve, bootstrapPar: bootstrapPar };

  // --- the interactive chart -------------------------------------------------------------------------
  var dataEl = typeof document !== "undefined" && document.getElementById("curve-data");
  var fig = dataEl && document.querySelector("[data-curve-chart]");
  if (!dataEl || !fig) return;
  var D = JSON.parse(dataEl.textContent);
  var form = document.querySelector(".curve-form");
  var cfg = { tau: D.tau, shortTenor: D.shortTenor, shortWeight: D.shortWeight };
  var rows = D.rows.map(function (r) {
    return { key: r.key, tenor: r.tenor, label: r.label, value: r.value, initial: r.value, official: r.official,
      input: form && form.querySelector('[name="c-' + r.key + '"]') };
  });
  var SVGNS = "http://www.w3.org/2000/svg";
  var H = 320, PL = 52, PR = 18, PT = 16, PB = 34;
  var state = { lo: 0, hi: 1, W: 900, fit: null, official: null, dragging: null };

  function el(name, attrs, parent) {
    var n = document.createElementNS(SVGNS, name);
    Object.keys(attrs || {}).forEach(function (k) { n.setAttribute(k, attrs[k]); });
    if (parent) parent.appendChild(n);
    return n;
  }
  function shortRow() { return rows.filter(function (r) { return r.key === "short"; })[0]; }
  function currentFit() {
    var pts = rows.filter(function (r) { return r.key !== "short"; }).map(function (r) { return [r.tenor, r.value]; });
    var s = shortRow();
    return fitCurve(pts, D.quoteType, D.freq, s ? s.value : null, cfg);
  }
  function spotAt(f, x) { return toAnnual(f.zero(Math.max(x, cfg.shortTenor))); }
  // True as soon as any value differs from the official data (saved or only previewed): show the official curve.
  function adjusted() {
    return rows.some(function (r) {
      return r.official !== null && r.official !== undefined && Math.abs(r.value - r.official) > 0.0005;
    });
  }
  // €STR swap curve, moved by the user's deviation from the official curve at the same maturity (as
  // planner/universe.py floating_shifted): a parallel shift of the curve moves it by the same amount.
  function floatingPoints() {
    return (D.floating || []).map(function (p) {
      var m = Math.max(p[0], cfg.shortTenor);
      var dev = state.official ? state.fit.zero(m) - state.official.zero(m) : 0;
      return [p[0], toAnnual(toCc(p[1]) + dev)];
    });
  }
  function xs() { var out = []; for (var i = 0; i <= 100; i++) out.push(i / 10); return out; }
  function px(x) { return PL + x / 10 * (state.W - PL - PR); }
  function py(y) { return PT + (state.hi - y) / (state.hi - state.lo) * (H - PT - PB); }
  function valueAt(yPx) { return state.hi - (yPx - PT) / (H - PT - PB) * (state.hi - state.lo); }

  function computeRange() {
    var vals = rows.map(function (r) { return r.value; });
    xs().forEach(function (x) {
      vals.push(spotAt(state.fit, x));
      if (state.official && adjusted()) vals.push(spotAt(state.official, x));
    });
    floatingPoints().forEach(function (p) { vals.push(p[1]); });
    var lo = Math.floor((Math.min.apply(null, vals) - 0.05) * 4) / 4;
    var hi = Math.ceil((Math.max.apply(null, vals) + 0.05) * 4) / 4;
    if (hi - lo < 0.5) hi = lo + 0.5;
    state.lo = lo; state.hi = hi;
  }
  function line(f) {
    return xs().map(function (x) { return px(x).toFixed(1) + "," + py(spotAt(f, x)).toFixed(1); }).join(" ");
  }
  function fmt(v) { return v.toFixed(2); }  // input values (always with a decimal point)
  var LOCALE = document.documentElement.lang || "en";
  function num(v, digits) {  // displayed numbers in the page language (2,45 in German)
    return v.toLocaleString(LOCALE, { minimumFractionDigits: digits, maximumFractionDigits: digits });
  }

  var svg, spotLine, officialLine, floatLine, dots = {};
  if (D.official) state.official = fitCurve(D.official.points, D.quoteType, D.freq, D.official.short, cfg);
  var officialLegend = document.querySelector("[data-official-legend]");
  function render() {
    state.fit = currentFit();
    computeRange();
    state.W = Math.max(fig.clientWidth || 900, 480);
    if (svg) svg.remove();
    var old = fig.querySelector(".curve-static");
    if (old) old.remove();
    svg = el("svg", { viewBox: "0 0 " + state.W + " " + H, width: state.W, height: H, role: "group",
      "aria-label": "Yield curve: drag a point to change its value" });
    fig.insertBefore(svg, fig.firstChild);
    var step = state.hi - state.lo <= 1.5 ? 0.25 : 0.5;
    for (var v = state.lo; v <= state.hi + 1e-9; v += step) {
      el("line", { class: "grid", x1: PL, x2: state.W - PR, y1: py(v), y2: py(v) }, svg);
      el("text", { class: "axis", x: PL - 6, y: py(v), dy: 4, "text-anchor": "end" }, svg).textContent = num(v, 2) + " %";
    }
    for (var t = 0; t <= 10; t += 1) {
      el("text", { class: "axis", x: px(t), y: H - PB + 18, "text-anchor": "middle" }, svg).textContent = t + " y";
    }
    el("line", { class: "baseline", x1: PL, x2: state.W - PR, y1: H - PB, y2: H - PB }, svg);
    // Official curve and €STR swap curve (reference only): updated in refresh() while values change.
    officialLine = state.official ? el("polyline", { class: "s-official", fill: "none", points: line(state.official) }, svg) : null;
    floatLine = D.floating ? el("polyline", { class: "s-floating", fill: "none" }, svg) : null;
    spotLine = el("polyline", { class: "s-spot", fill: "none", points: line(state.fit) }, svg);
    rows.forEach(function (r) { dots[r.key] = drawDot(r); });
    refresh();
  }

  function drawDot(r) {
    var g = el("g", {}, svg);
    var hit = el("circle", { class: "hit", r: 14 }, g);  // a bigger target than the visible point
    var dot = el("circle", { class: "s-dot drag", r: 5, tabindex: 0, role: "slider", "aria-valuemin": -2,
      "aria-valuemax": 15, "aria-label": r.label + " (%)" }, g);
    var tip = el("text", { class: "drag-label", "text-anchor": "middle" }, g);
    function start(e) {
      e.preventDefault();
      state.dragging = r;
      dot.classList.add("dragging");
      (e.target.setPointerCapture ? e.target : hit).setPointerCapture(e.pointerId);
    }
    function move(e) {
      if (state.dragging !== r) return;
      var rect = svg.getBoundingClientRect();
      var y = (e.clientY - rect.top) * (H / rect.height);
      y = Math.max(PT, Math.min(H - PB, y));
      setValue(r, Math.round(valueAt(y) * 100) / 100);
    }
    function end() {
      if (state.dragging !== r) return;
      state.dragging = null;
      dot.classList.remove("dragging");
      render();  // rescale if the point left the old range
    }
    [hit, dot].forEach(function (n) {
      n.addEventListener("pointerdown", start);
      n.addEventListener("pointermove", move);
      n.addEventListener("pointerup", end);
      n.addEventListener("pointercancel", end);
    });
    dot.addEventListener("keydown", function (e) {
      var d = e.key === "ArrowUp" ? 1 : e.key === "ArrowDown" ? -1 : 0;
      if (!d) return;
      e.preventDefault();
      setValue(r, Math.round((r.value + d * (e.shiftKey ? 0.1 : 0.01)) * 100) / 100);
      if (r.value > state.hi || r.value < state.lo) render();
    });
    return { g: g, hit: hit, dot: dot, tip: tip };
  }

  function setValue(r, v) {
    r.value = Math.max(-2, Math.min(15, v));
    if (r.input) r.input.value = fmt(r.value);
    state.fit = currentFit();
    refresh();
  }

  function refresh() {
    spotLine.setAttribute("points", line(state.fit));
    var showOfficial = adjusted();
    if (officialLine) officialLine.style.display = showOfficial ? "" : "none";
    if (officialLegend) officialLegend.hidden = !(showOfficial && officialLine);
    if (floatLine) floatLine.setAttribute("points", floatingPoints().map(function (p) {
      return px(p[0]).toFixed(1) + "," + py(p[1]).toFixed(1);
    }).join(" "));
    rows.forEach(function (r) {
      var d = dots[r.key], x = px(r.tenor), y = py(r.value);
      [d.hit, d.dot].forEach(function (n) { n.setAttribute("cx", x); n.setAttribute("cy", y); });
      d.dot.setAttribute("aria-valuenow", fmt(r.value));
      var changed = Math.abs(r.value - r.initial) > 0.0005;
      d.dot.classList.toggle("changed", changed);
      if (r.input) r.input.classList.toggle("changed", changed);
      d.tip.setAttribute("x", Math.min(Math.max(x, PL + 24), state.W - PR - 24));
      d.tip.setAttribute("y", y - 12);
      d.tip.textContent = state.dragging === r ? num(r.value, 2) + " %" : "";
      var fitted = r.key === "short" ? 360 * (Math.exp(state.fit.zero(cfg.shortTenor) / 365) - 1) * 100
        : D.quoteType === "par" ? state.fit.parYield(r.tenor) : toAnnual(state.fit.zero(r.tenor));
      var cell = document.querySelector('[data-fitted="' + r.key + '"]');
      if (cell) cell.textContent = num(fitted, 2);
      var diff = Math.round((fitted - r.value) * 100);
      var dcell = document.querySelector('[data-diff="' + r.key + '"]');
      if (dcell) {
        dcell.textContent = String(diff === 0 ? 0 : diff);
        dcell.classList.toggle("warn-text", Math.abs(diff) > 10);
      }
    });
    var rm = document.querySelector("[data-rmse]");
    if (rm) rm.textContent = num(state.fit.rmseBp, 1);
  }

  // Typing in the table moves the point too.
  rows.forEach(function (r) {
    if (!r.input) return;
    r.input.addEventListener("input", function () {
      var v = r.input.valueAsNumber;
      if (isNaN(v)) return;
      r.value = Math.max(-2, Math.min(15, v));
      state.fit = currentFit();
      if (r.value > state.hi || r.value < state.lo) render(); else refresh();
    });
  });
  // "Apply" next to "Shift all by (bp)": moves every value by the shift so chart and table show the result
  // before saving. The field is then cleared, so "Save and recalculate" doesn't shift a second time.
  var shiftInput = form && form.querySelector('[name="c-shift_bp"]');
  var shiftButton = form && form.querySelector("[data-shift-apply]");
  var shiftNote = form && form.querySelector("[data-shift-note]");
  var shiftTotal = 0;
  function applyShift() {
    var bp = shiftInput.valueAsNumber;
    if (isNaN(bp) || bp === 0) { shiftInput.focus(); return; }
    if (!shiftInput.checkValidity()) { shiftInput.reportValidity(); return; }
    rows.forEach(function (r) {
      r.value = Math.max(-2, Math.min(15, Math.round((r.value + bp / 100) * 100) / 100));
      if (r.input) r.input.value = fmt(r.value);
    });
    shiftTotal += bp;
    shiftInput.value = "";
    if (shiftNote) {
      shiftNote.textContent = (D.text && D.text.shifted || "Shifted by %s bp in total, not saved yet.")
        .replace("%s", (shiftTotal > 0 ? "+" : shiftTotal < 0 ? "−" : "") + Math.abs(shiftTotal));
    }
    if (details && !details.open) details.open = true;
    render();
  }
  if (shiftInput && shiftButton) {
    shiftButton.addEventListener("click", applyShift);
    // Enter in the shift field previews the shift instead of saving the whole form.
    shiftInput.addEventListener("keydown", function (e) {
      if (e.key === "Enter") { e.preventDefault(); applyShift(); }
    });
  }
  document.querySelectorAll("[data-js-only]").forEach(function (n) { n.hidden = false; });

  // The curve section may be folded: draw when it opens, and on resize / theme change.
  var details = fig.closest("details");
  function show() { if (!details || details.open) render(); }
  if (details) details.addEventListener("toggle", show);
  var timer;
  window.addEventListener("resize", function () { clearTimeout(timer); timer = setTimeout(show, 150); });
  show();
})();
