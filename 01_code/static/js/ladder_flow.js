// Per-goal ladder flow chart (plain SVG, no libraries, works offline).
// Sources (left) → rungs as bars on a time axis (middle) → the goal (right). Link width ∝ amount.
// Bars are buttons: click or Enter/Space shows the terms and the best alternatives below the chart.
// All text is set with textContent (never innerHTML), so product names can't inject markup.
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  // Categorical slots 1–5 of the validated reference palette, in fixed order. Read from the CSS tokens
  // (--series-*), so light and dark mode each get their own steps; refreshed on every render.
  var TOKENS = {
    call_money: "--series-1", fixed_deposit: "--series-2", bund: "--series-3", tm_etf: "--series-4",
    mm_etf: "--series-5", current: "--series-neutral"
  };
  var FALLBACK = {
    call_money: "#3987e5", fixed_deposit: "#d95926", bund: "#199e70", tm_etf: "#c98500", mm_etf: "#d55181",
    current: "#7f878e"
  };
  var COLORS = {};
  function readColors() {
    var style = getComputedStyle(document.documentElement);
    Object.keys(TOKENS).forEach(function (k) {
      COLORS[k] = style.getPropertyValue(TOKENS[k]).trim() || FALLBACK[k];
    });
  }
  var ORDER = ["call_money", "fixed_deposit", "bund", "tm_etf", "mm_etf", "current"];
  var DAY = 86400000;

  function el(name, attrs, parent) {
    var node = document.createElementNS(NS, name);
    Object.keys(attrs || {}).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    if (parent) parent.appendChild(node);
    return node;
  }
  function html(tag, text, cls, parent) {
    var node = document.createElement(tag);
    if (text !== undefined && text !== null) node.textContent = text;
    if (cls) node.className = cls;
    if (parent) parent.appendChild(node);
    return node;
  }
  function eur(x) {
    return "€" + Number(x).toLocaleString("en-GB", { minimumFractionDigits: 0, maximumFractionDigits: 0 });
  }
  function eur2(x) {
    return "€" + Number(x).toLocaleString("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  function parse(d) { return new Date(d + "T00:00:00Z").getTime(); }
  function fit(text, px, charPx) {
    var max = Math.floor(px / charPx);
    return text.length > max ? text.slice(0, Math.max(1, max - 1)).trimEnd() + "…" : text;
  }
  function monthLabel(t) {
    return new Date(t).toLocaleDateString("en-GB", { month: "short", year: "numeric", timeZone: "UTC" });
  }

  function render(root, data) {
    readColors();
    var chart = root.querySelector(".flow-chart");
    var panel = root.querySelector(".flow-detail");
    chart.textContent = "";
    var W = Math.max(chart.clientWidth || 900, 640);
    var SRC_W = 150, GOAL_W = 150, PAD = 44, BAR_H = 22, GAP = 10, TOP = 40;
    var x0 = SRC_W + PAD, x1 = W - GOAL_W - PAD;
    var t0 = parse(data.today);
    var t1 = data.dated ? parse(data.due) : t0 + 365 * DAY;
    if (t1 - t0 < 30 * DAY) t1 = t0 + 30 * DAY;
    function x(d) { return x0 + Math.max(0, Math.min(1, (parse(d) - t0) / (t1 - t0))) * (x1 - x0); }

    // Rows: one chain per row. A chain is a rung followed by what its payout goes into (a re-investment or
    // the call-money rung it's parked in), so the money's path reads left to right without connector lines.
    var byId = {};
    data.rungs.forEach(function (r) { byId[r.id] = r; });
    var chains = data.rungs.filter(function (r) { return !(r.parent && byId[r.parent]); }).map(function (root) {
      var chain = [root], cur = root;
      while (cur.child && byId[cur.child]) { cur = byId[cur.child]; chain.push(cur); }
      return chain;
    }).sort(function (a, b) { return a[0].start < b[0].start ? -1 : a[0].start > b[0].start ? 1 : 0; });
    var laneEnds = [], rungs = [];
    chains.forEach(function (chain) {
      var startX = x(chain[0].start);
      var lane = laneEnds.findIndex(function (end) { return end + 16 < startX; });
      if (lane < 0) { lane = laneEnds.length; laneEnds.push(0); }
      var prevEnd = null;
      chain.forEach(function (r, i) {
        var xs = prevEnd === null ? x(r.start) : Math.max(x(r.start), prevEnd + 2);
        r._xs = xs; r._xe = Math.max(x(r.end), xs + 8); r._lane = lane; r._y = TOP + lane * (BAR_H + GAP);
        r._first = i === 0; r._laneStart = startX;
        prevEnd = r._xe;
        rungs.push(r);
      });
      laneEnds[lane] = prevEnd;
    });
    var lanes = Math.max(laneEnds.length, 1);
    var H = Math.max(TOP + lanes * (BAR_H + GAP) + 24, 180);
    var svg = el("svg", { width: W, height: H, viewBox: "0 0 " + W + " " + H, role: "group",
      "aria-label": "Ladder for " + data.name }, chart);

    var defs = el("defs", {}, svg);
    ORDER.forEach(function (t) {
      var p = el("pattern", { id: "hatch-" + data.key + "-" + t, width: 6, height: 6,
        patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, defs);
      el("rect", { width: 6, height: 6, fill: COLORS[t], opacity: 0.45 }, p);
      el("line", { x1: 0, y1: 0, x2: 0, y2: 6, stroke: COLORS[t], "stroke-width": 3 }, p);
    });

    // Time axis (recessive): ticks every 3, 6 or 12 months depending on the span.
    var months = (t1 - t0) / (30.4 * DAY);
    var step = months > 36 ? 12 : months > 12 ? 6 : 3;
    var start = new Date(t0); start.setUTCDate(1);
    for (var m = 0; m <= months + 1; m += step) {
      var tick = Date.UTC(start.getUTCFullYear(), start.getUTCMonth() + m, 1);
      if (tick < t0 || tick > t1) continue;
      var tx = x0 + (tick - t0) / (t1 - t0) * (x1 - x0);
      el("line", { x1: tx, x2: tx, y1: 22, y2: H - 18, class: "grid" }, svg);
      el("text", { x: tx, y: 14, class: "axis", "text-anchor": "middle" }, svg).textContent =
        step === 12 ? String(new Date(tick).getUTCFullYear()) : monthLabel(tick);
    }
    el("text", { x: x0, y: H - 4, class: "axis" }, svg).textContent = "Today";
    if (data.dated) {
      el("line", { x1: x1, x2: x1, y1: 22, y2: H - 18, class: "due" }, svg);
      el("text", { x: x1, y: H - 4, class: "axis", "text-anchor": "end" }, svg).textContent =
        (data.reserve ? "Money ready" : "Goal date");
    }

    // Sources (left) and goal (right).
    var totalIn = data.sources.reduce(function (s, x) { return s + x.amount; }, 0) || 1;
    var maxAmount = Math.max.apply(null, data.rungs.map(function (r) { return r.amount; }).concat([1]));
    function width(a) { return Math.max(2, Math.min(18, 18 * a / maxAmount)); }
    var avail = H - TOP - 30, sy = TOP, srcPos = {};
    data.sources.forEach(function (s) {
      var h = Math.max(30, avail * s.amount / totalIn - 8);
      var g = el("g", { class: "node" }, svg);
      el("rect", { x: 0, y: sy, width: SRC_W, height: h, rx: 6, class: "node-box" }, g);
      el("text", { x: 10, y: sy + 15, class: "node-label" }, g).textContent = fit(s.label, SRC_W - 20, 6.6);
      el("text", { x: 10, y: sy + 29, class: "node-value" }, g).textContent = eur(s.amount);
      srcPos[s.id] = { y: sy, h: h, used: 0 };
      sy += h + 8;
    });
    var gh = Math.min(avail, 90), gy = TOP + (avail - gh) / 2;
    var goal = el("g", { class: "node goal" }, svg);
    el("rect", { x: W - GOAL_W, y: gy, width: GOAL_W, height: gh, rx: 6, class: "node-box goal-box" }, goal);
    el("text", { x: W - GOAL_W + 10, y: gy + 18, class: "node-label" }, goal).textContent = fit(data.name, GOAL_W - 20, 6.6);
    el("title", {}, goal).textContent = data.name;
    el("text", { x: W - GOAL_W + 10, y: gy + 36, class: "node-value" }, goal).textContent = eur(data.amount);
    el("text", { x: W - GOAL_W + 10, y: gy + 54, class: "axis" }, goal).textContent =
      data.dated ? new Date(parse(data.due)).toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric", timeZone: "UTC" }) : "any time";
    var goalIn = 0, finals = data.rungs.filter(function (r) { return !r.child; });
    var finalTotal = finals.reduce(function (s, r) { return s + r.value; }, 0) || 1;

    function link(xa, ya, xb, yb, w, cls) {
      var mx = (xa + xb) / 2;
      el("path", { d: "M" + xa + "," + ya + " C" + mx + "," + ya + " " + mx + "," + yb + " " + xb + "," + yb,
        class: "link " + (cls || ""), "stroke-width": w }, svg);
    }
    rungs.forEach(function (r) {
      var mid = r._y + BAR_H / 2;
      if (r.source && srcPos[r.source]) {
        var s = srcPos[r.source];
        var share = Math.min(s.h - 4, (s.h - 4) * r.amount / Math.max(1, sourceTotal(r.source)));
        link(SRC_W, s.y + 2 + s.used + share / 2, r._xs, mid, width(r.amount));
        s.used += share;
      }
      if (!r.child) {
        if (r._xe < x1 - 2 && data.dated) {
          el("line", { x1: r._xe, x2: x1, y1: mid, y2: mid, class: "parking" }, svg);
        }
        var share2 = (gh - 8) * r.value / finalTotal;
        link(data.dated ? x1 : r._xe, mid, W - GOAL_W, gy + 4 + goalIn + share2 / 2, width(r.value), "to-goal");
        goalIn += share2;
      }
    });
    function sourceTotal(id) {
      for (var i = 0; i < data.sources.length; i++) if (data.sources[i].id === id) return data.sources[i].amount;
      return 1;
    }

    // Bars last, so they sit on top of the links.
    rungs.forEach(function (r) {
      var color = COLORS[r.type] || COLORS.current;
      var held = r.status === "held";
      var g = el("g", { class: "bar" + (r.status === "planned" ? " planned" : "") + (held ? " held" : ""), tabindex: 0,
        role: "button", "aria-label": r.typeLabel + " at " + r.provider + ", " + eur(r.amount) + ", " + r.start + " to "
          + r.end + (r.status === "planned" ? " (planned)" : "") + (held ? " (done: you made this investment)" : "") }, svg);
      el("rect", { x: r._xs, y: r._y, width: r._xe - r._xs, height: BAR_H, rx: 4,
        fill: r.status === "planned" ? "url(#hatch-" + data.key + "-" + (COLORS[r.type] ? r.type : "current") + ")" : color,
        class: "bar-rect" }, g);
      el("title", {}, g).textContent = r.typeLabel + " · " + r.provider + " · " + eur2(r.amount) + " → " + eur2(r.value)
        + " · " + r.rate + " % p.a." + (r.status === "planned" ? " · planned at today's rates" : "")
        + (held ? " · ✓ done: you made this investment (Track goals)" : "");
      // A recorded investment gets a green check at the start of its bar; the label moves right to make room.
      var checkW = 0;
      if (held) {
        checkW = 18;
        el("circle", { cx: r._xs + 10, cy: r._y + BAR_H / 2, r: 8, class: "held-check" }, g);
        el("path", { d: "M" + (r._xs + 6) + " " + (r._y + BAR_H / 2) + " l3 3 l5 -6", class: "held-tick" }, g);
      }
      // Labels: the first bar of a row says what it is; follow-up bars only if their name fits inside.
      var widthPx = r._xe - r._xs - checkW, CH = 6.6;
      var full = eur(r.amount) + " · " + r.typeLabel + " · " + r.provider;
      var short = eur(r.amount) + " · " + r.provider;
      var text = null, inside = true, before = false;
      if (r._first) {
        if (widthPx > full.length * CH + 14) text = full;
        else if (widthPx > short.length * CH + 14) text = short;
        else if (r._xs - x0 > short.length * CH + 10) { text = short; inside = false; before = true; }
      } else if (!(byId[r.parent] && byId[r.parent].parkedAfter) && widthPx > r.provider.length * CH + 14) {
        text = r.provider;
      }
      if (text) {
        var t = el("text", { x: inside ? r._xs + 8 + checkW : r._xs - 6, y: r._y + 15, "text-anchor": before ? "end" : "start",
          class: "bar-label" + (inside ? " inside" : "") }, g);
        t.textContent = text;
      }
      function activate() {
        svg.querySelectorAll(".bar.selected").forEach(function (n) { n.classList.remove("selected"); });
        g.classList.add("selected");
        detail(panel, r, data);
      }
      g.addEventListener("click", activate);
      g.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); activate(); }
      });
    });

    legend(root.querySelector(".flow-legend"), data, rungs);
  }

  function legend(box, data, rungs) {
    if (!box) return;
    box.textContent = "";
    var seen = {};
    rungs.forEach(function (r) { seen[r.type] = r.typeLabel; });
    ORDER.forEach(function (t) {
      if (!seen[t]) return;
      var item = html("span", null, "legend-item", box);
      var sw = html("i", null, "swatch", item);
      sw.style.background = COLORS[t];
      item.appendChild(document.createTextNode(seen[t]));
    });
    if (rungs.some(function (r) { return r.status === "planned"; })) {
      var item = html("span", null, "legend-item", box);
      html("i", null, "swatch hatched", item);
      item.appendChild(document.createTextNode(data.rateMode === "forward" ? "Planned (at forward rates)" : "Planned (at today's rates)"));
    }
    if (rungs.some(function (r) { return r.status === "held"; })) {
      var done = html("span", null, "legend-item", box);
      html("i", "✓", "swatch held-swatch", done);
      done.appendChild(document.createTextNode("Done (recorded under Track goals)"));
    }
    var hint = html("span", "Click a bar for details and alternatives", "legend-hint", box);
    hint.setAttribute("aria-hidden", "true");
  }

  function table(parent, head, rows, numeric) {
    var wrap = html("div", null, "tbl flat", parent);
    var t = html("table", null, "detail-table", wrap);
    var tr = html("tr", null, null, html("thead", null, null, t));
    head.forEach(function (h, i) { html("th", h, numeric.indexOf(i) >= 0 ? "num" : null, tr); });
    var body = html("tbody", null, null, t);
    rows.forEach(function (row) {
      var r = html("tr", null, row.cls || null, body);
      row.cells.forEach(function (c, i) {
        // A cell is text, or a function that fills the cell (for two-line cells).
        if (typeof c === "function") c(html("td", null, numeric.indexOf(i) >= 0 ? "num" : null, r));
        else html("td", c, numeric.indexOf(i) >= 0 ? "num" : null, r);
      });
    });
    return t;
  }

  function detail(panel, r, data) {
    panel.textContent = "";
    panel.hidden = false;
    var head = html("div", null, "detail-head", panel);
    html("h4", r.typeLabel + " · " + r.provider, null, head);
    if (r.doneUrl) {  // a purchase due now: record it once done (Track goals → portfolio)
      var done = html("a", "I did this →", "btn btn-sm done-link", head);
      done.href = r.doneUrl;
    }
    var close = html("button", "Close", "btn btn-ghost btn-sm", head);
    close.type = "button";
    close.addEventListener("click", function () { panel.hidden = true; });
    if (r.badges.length) {
      var b = html("div", null, "badges", panel);
      r.badges.forEach(function (x) { html("span", x[1], "chip " + ({ new: "warn", tax: "warn", warn: "warn", risk: "bad", planned: "warn" }[x[0]] || ""), b); });
    }
    var grid = html("div", null, "detail-grid", panel);
    var left = html("div", null, null, grid);
    html("h5", "Terms", null, left);
    // Key figures first: issuer, rate, term & maturity; then amount, investment date, platform.
    // Everything else is folded under "More details".
    [r.keyTerms, r.planTerms].forEach(function (row) {
      if (!row || !row.length) return;
      var keys = html("div", null, "key-terms", left);
      row.forEach(function (k) {
        var tile = html("div", null, "key-term", keys);
        html("span", k[0], "key-label", tile);
        html("strong", k[1], "key-value", tile);
        if (k[2]) html("small", k[2], "key-note", tile);
      });
    });
    var more = html("details", null, "more-terms", left);
    html("summary", "More details", null, more);
    var dl = html("dl", null, "terms", more);
    r.terms.forEach(function (row) { html("dt", row[0], null, dl); html("dd", row[1], null, dl); });
    if (r.why) html("p", r.why, "muted small-print", left);

    var right = html("div", null, null, grid);
    html("h5", r.alternatives.length === 1 ? "The best alternative" : "The " + r.alternatives.length + " best alternatives", null, right);
    html("p", "Same amount, valued on the goal date, among " + r.considered + " options in our data. After fees and tax.", "muted small-print", right);
    if (r.alternatives.length) {
      table(right, ["Alternative", "Rate p.a.", "After tax", "vs chosen"], r.alternatives.map(function (a) {
        var product = a.label.indexOf(" – ") >= 0 ? a.label.split(" – ").slice(1).join(" – ") : a.label;
        return { cells: [function (td) {
          html("strong", a.provider, "alt-name", td);
          html("small", product + " · " + a.type + (a.bestOfType ? " · best of its type" : ""), "alt-sub", td);
          html("small", a.reason, "alt-why", td);
        }, a.rate.toFixed(2) + " %", eur2(a.afterTax), (a.diff >= 0 ? "+" : "−") + eur2(Math.abs(a.diff))] };
      }), [1, 2, 3]);
    } else {
      html("p", "No other eligible product for these dates.", "muted", right);
    }
    if (r.brokers.length) {
      html("h5", "Same product at each broker", null, right);
      table(right, ["Broker", "Order fee", "Value on goal date", "Account"], r.brokers.map(function (b) {
        return { cells: [b[0], b[1] === null ? "–" : eur2(b[1]), b[2] === null ? b[4] : eur2(b[2]), b[3] ? "you have it" : "new"] };
      }), [1, 2]);
    }
    panel.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }

  function init() {
    document.querySelectorAll("[data-flow]").forEach(function (root) {
      var script = document.getElementById(root.getAttribute("data-flow"));
      if (!script) return;
      var data = JSON.parse(script.textContent);
      root.classList.add("js");
      render(root, data);
      var timer;
      window.addEventListener("resize", function () {
        clearTimeout(timer);
        timer = setTimeout(function () { render(root, data); }, 150);
      });
      // Light/dark switch (static/js/ui.js): redraw with the other mode's colours. An open detail panel stays.
      document.addEventListener("themechange", function () { render(root, data); });
    });
    // "Tax over the plan" toggles the tax panel; its "Close" button ([data-close]) hides it again.
    document.querySelectorAll("[data-toggle]").forEach(function (button) {
      var target = document.getElementById(button.getAttribute("data-toggle"));
      if (!target) return;
      function show(open) {
        target.hidden = !open;
        button.setAttribute("aria-expanded", String(open));
        var hint = button.querySelector("u");
        if (hint) hint.textContent = open ? "hide details" : "show details";
      }
      show(false);
      button.addEventListener("click", function (e) {
        e.preventDefault();
        show(target.hidden);
        if (!target.hidden) target.scrollIntoView({ block: "start", behavior: "smooth" });
      });
      target.querySelectorAll("[data-close]").forEach(function (close) {
        close.addEventListener("click", function () {
          show(false);
          button.focus({ preventScroll: true });
          button.scrollIntoView({ block: "nearest", behavior: "smooth" });
        });
      });
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
