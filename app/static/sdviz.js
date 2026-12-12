"use strict";
/* System design helpers: SdViz draws a step-by-step architecture diagram, SdCalc evaluates the estimation formulas. */

/* ---------------------------------------------------------------- calculator (no eval) */
const SdCalc = (() => {
  function tokens(src) {
    const out = [], re = /\s*(?:(\d+\.?\d*(?:e[+-]?\d+)?)|([A-Za-z_][A-Za-z0-9_]*)|([-+*/()]))/gy;
    let m, last = 0;
    while (last < src.length && (m = re.exec(src))) { out.push(m[1] !== undefined ? { n: parseFloat(m[1]) } : m[2] !== undefined ? { id: m[2] } : { op: m[3] }); last = re.lastIndex; }
    if (src.slice(last).trim()) throw new Error("bad formula");
    return out;
  }
  function evaluate(src, vars) {
    const t = tokens(String(src)); let i = 0;
    const peek = () => t[i], take = () => t[i++];
    function atom() {
      const k = take();
      if (!k) throw new Error("bad formula");
      if (k.n !== undefined) return k.n;
      if (k.id !== undefined) { if (!(k.id in vars)) throw new Error("unknown " + k.id); return vars[k.id]; }
      if (k.op === "(") { const v = sum(); if (!take() || t[i - 1].op !== ")") throw new Error("bad formula"); return v; }
      if (k.op === "-") return -atom();
      throw new Error("bad formula");
    }
    function product() { let v = atom(); while (peek() && (peek().op === "*" || peek().op === "/")) { const o = take().op, r = atom(); v = o === "*" ? v * r : v / r; } return v; }
    function sum() { let v = product(); while (peek() && (peek().op === "+" || peek().op === "-")) { const o = take().op, r = product(); v = o === "+" ? v + r : v - r; } return v; }
    const v = sum();
    if (i !== t.length) throw new Error("bad formula");
    return v;
  }
  /** inputs: [{id, value}], outputs: [{id?, formula}] -> array of numbers (NaN when a formula cannot be evaluated) */
  function run(inputs, outputs) {
    const vars = {}; (inputs || []).forEach(x => { vars[x.id] = Number(x.value); });
    return (outputs || []).map(o => { try { const v = evaluate(o.formula, vars); if (o.id) vars[o.id] = v; return Number.isFinite(v) ? v : NaN; } catch { return NaN; } });
  }
  function fmt(v, kind) {
    if (!Number.isFinite(v)) return "n/a";
    const steps = kind === "bytes" ? [[1e15, "PB"], [1e12, "TB"], [1e9, "GB"], [1e6, "MB"], [1e3, "KB"], [1, "B"]] : [[1e12, "T"], [1e9, "B"], [1e6, "M"], [1e3, "K"], [1, ""]];
    const a = Math.abs(v);
    for (const [size, unit] of steps) if (a >= size) { const x = v / size; return (Math.abs(x) >= 100 ? x.toFixed(0) : Math.abs(x) >= 10 ? x.toFixed(1) : x.toFixed(2)).replace(/\.?0+$/, "") + (unit ? " " + unit : ""); }
    return a === 0 ? "0" : v < 1 ? v.toPrecision(2) : String(Math.round(v * 100) / 100);
  }
  return { evaluate, run, fmt };
})();

/* ---------------------------------------------------------------- diagram */
const SdViz = (() => {
  const NS = "http://www.w3.org/2000/svg";
  const W = 144, H = 52;
  const GLYPH = {
    client: "M2 3h12v8H2z M6 14h4 M8 11v3",
    service: "M8 1.5l5.5 3v7L8 14.5l-5.5-3v-7z M2.5 4.5L8 7.5l5.5-3 M8 7.5v7",
    db: "M3 4c0-1.4 2.2-2.5 5-2.5s5 1.1 5 2.5-2.2 2.5-5 2.5S3 5.4 3 4z M3 4v8c0 1.4 2.2 2.5 5 2.5s5-1.1 5-2.5V4 M3 8c0 1.4 2.2 2.5 5 2.5s5-1.1 5-2.5",
    cache: "M9 1.5L3.5 9H8l-1 5.5L12.5 7H8z",
    queue: "M2 4h12 M2 8h12 M2 12h12",
    lb: "M8 1.5v5 M8 6.5L3 13.5 M8 6.5l5 7",
    cdn: "M8 1.5a6.5 6.5 0 1 0 0 13a6.5 6.5 0 0 0 0-13z M1.5 8h13 M8 1.5c-3 3-3 10 0 13 M8 1.5c3 3 3 10 0 13",
    blob: "M1.5 4h5l1.5 2h6.5v7.5h-13z",
    ml: "M8 1.5l5.5 3.2v6.6L8 14.5l-5.5-3.2V4.7z M8 6.2a1.8 1.8 0 1 0 0 3.6 1.8 1.8 0 0 0 0-3.6z",
    external: "M6 3H2.5v10.5H13V10 M9 2.5h4.5V7 M13.5 2.5L7.5 8.5",
    worker: "M8 5.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z M8 1.5v2 M8 12.5v2 M1.5 8h2 M12.5 8h2 M3.4 3.4l1.4 1.4 M11.2 11.2l1.4 1.4 M3.4 12.6l1.4-1.4 M11.2 4.8l1.4-1.4",
  };
  const el = (name, attrs = {}, text) => { const e = document.createElementNS(NS, name); for (const k in attrs) e.setAttribute(k, attrs[k]); if (text !== undefined) e.textContent = text; return e; };
  const reduced = () => window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /** point where the line from (cx,cy) toward (tx,ty) leaves the node rectangle */
  function edgePoint(n, tx, ty, pad = 3) {
    const w = (n.w || W) / 2 + pad, h = (n.h || H) / 2 + pad, dx = tx - n.x, dy = ty - n.y;
    if (!dx && !dy) return [n.x, n.y];
    const s = Math.min(dx ? w / Math.abs(dx) : Infinity, dy ? h / Math.abs(dy) : Infinity);
    return [n.x + dx * s, n.y + dy * s];
  }

  function mount(host, diagram, onStep) {
    const nodes = diagram.nodes.map(n => Object.assign({}, n)), byId = Object.fromEntries(nodes.map(n => [n.id, n]));
    const edges = (diagram.edges || []).map(e => Object.assign({}, e)), steps = diagram.steps;
    nodes.forEach(n => { if (!n.w) n.w = Math.max(W, Math.ceil(Math.max(String(n.label).length * 7.9, String(n.sub || "").length * 6.7) + 44)); });   // box grows with its text
    const pad = 28;
    const minX = Math.min(...nodes.map(n => n.x - (n.w || W) / 2)) - pad, maxX = Math.max(...nodes.map(n => n.x + (n.w || W) / 2)) + pad;
    const minY = Math.min(...nodes.map(n => n.y - (n.h || H) / 2)) - pad - 14, maxY = Math.max(...nodes.map(n => n.y + (n.h || H) / 2)) + pad;
    const svg = el("svg", { viewBox: `${minX} ${minY} ${maxX - minX} ${maxY - minY}`, class: "sd-svg", role: "img", "aria-label": diagram.alt || "Architecture diagram" });
    const defs = el("defs");
    const marker = el("marker", { id: "sdArrow", viewBox: "0 0 10 10", refX: "9", refY: "5", markerWidth: "7", markerHeight: "7", orient: "auto-start-reverse" });
    marker.appendChild(el("path", { d: "M1 1.5L9 5L1 8.5", class: "sd-arrowhead" })); defs.appendChild(marker); svg.appendChild(defs);

    // pairs that have a connection both ways are drawn side by side
    const pairKey = e => [e.from, e.to].sort().join("|"), pairs = {};
    edges.forEach(e => { (pairs[pairKey(e)] = pairs[pairKey(e)] || []).push(e); });
    const gEdges = el("g"), gNodes = el("g"), gPk = el("g"), gLbl = el("g");
    edges.forEach(e => {
      const a = byId[e.from], b = byId[e.to], sib = pairs[pairKey(e)], off = sib.length > 1 ? (sib.indexOf(e) - (sib.length - 1) / 2) * 14 : 0;
      const len = Math.hypot(b.x - a.x, b.y - a.y) || 1, nx = -(b.y - a.y) / len * off, ny = (b.x - a.x) / len * off;
      const p1 = edgePoint(a, b.x + nx, b.y + ny), p2 = edgePoint(b, a.x + nx, a.y + ny);
      const d = `M${(p1[0] + nx).toFixed(1)} ${(p1[1] + ny).toFixed(1)}L${(p2[0] + nx).toFixed(1)} ${(p2[1] + ny).toFixed(1)}`;
      e._d = d; e._len = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]);
      const g = el("g", { class: "sd-edge", "data-id": e.id });
      const path = el("path", { d, "marker-end": "url(#sdArrow)", "stroke-dasharray": e._len, "stroke-dashoffset": e._len });
      g.appendChild(path);
      if (e.label) {
        // the label sits on the line in a small pill; if the gap is too short for it, it goes just above the boxes
        const lw = e.label.length * 6.4 + 12, mx = (p1[0] + p2[0]) / 2 + nx;
        let my = (p1[1] + p2[1]) / 2 + ny;
        if (e._len < lw + 10 && Math.abs(b.x - a.x) >= Math.abs(b.y - a.y)) my = Math.min(a.y, b.y) - H / 2 - 12;
        const lg = el("g", { class: "sd-lbl", "data-id": e.id });
        lg.appendChild(el("rect", { x: (mx - lw / 2).toFixed(1), y: (my - 9).toFixed(1), width: lw.toFixed(1), height: 18, rx: 9, class: "sd-pill" }));
        lg.appendChild(el("text", { x: mx.toFixed(1), y: (my + 4).toFixed(1), class: "sd-elabel", "text-anchor": "middle" }, e.label));
        e._lg = lg; gLbl.appendChild(lg);
      }
      e._g = g; e._path = path; gEdges.appendChild(g);
    });
    nodes.forEach(n => {
      const w = n.w || W, h = n.h || H;
      const g = el("g", { class: "sd-node k-" + n.kind, transform: `translate(${n.x - w / 2} ${n.y - h / 2})`, "data-id": n.id });
      const gi = el("g", { class: "sd-in" });
      gi.appendChild(el("rect", { width: w, height: h, rx: 8, class: "sd-box" }));
      const gl = el("g", { class: "sd-glyph", transform: `translate(10 ${(h - 16) / 2})` }); gl.appendChild(el("path", { d: GLYPH[n.kind] || GLYPH.service })); gi.appendChild(gl);
      gi.appendChild(el("text", { x: 34, y: n.sub ? h / 2 - 4 : h / 2 + 4.5, class: "sd-label" }, String(n.label)));
      if (n.sub) gi.appendChild(el("text", { x: 34, y: h / 2 + 12, class: "sd-sub" }, n.sub));
      g.appendChild(gi); n._g = g; gNodes.appendChild(g);
    });
    svg.appendChild(gEdges); svg.appendChild(gNodes); svg.appendChild(gPk); svg.appendChild(gLbl);
    host.innerHTML = ""; host.appendChild(svg);

    let cur = -1, timer = null, playing = false;
    function show(i) {
      i = Math.max(0, Math.min(steps.length - 1, i)); cur = i;
      const nodeOn = new Set(), edgeOn = new Set();
      for (let k = 0; k <= i; k++) { (steps[k].nodes || []).forEach(x => nodeOn.add(x)); (steps[k].edges || []).forEach(x => edgeOn.add(x)); }
      const s = steps[i], focus = new Set(s.focus && s.focus.length ? s.focus : s.nodes || []), flow = new Set(s.flow || []);
      nodes.forEach(n => { n._g.classList.toggle("on", nodeOn.has(n.id)); n._g.classList.toggle("now", focus.has(n.id)); });
      edges.forEach(e => {
        e._g.classList.toggle("on", edgeOn.has(e.id)); e._g.classList.toggle("now", flow.has(e.id));
        if (e._lg) { e._lg.classList.toggle("on", edgeOn.has(e.id)); e._lg.classList.toggle("now", flow.has(e.id)); }
        e._path.setAttribute("stroke-dashoffset", edgeOn.has(e.id) ? 0 : e._len);
      });
      gPk.innerHTML = "";
      if (!reduced()) edges.filter(e => flow.has(e.id)).forEach((e, k) => {
        const c = el("circle", { r: 4, class: "sd-packet" });
        c.appendChild(el("animateMotion", { path: e._d, dur: "1.6s", begin: (k * 0.25) + "s", repeatCount: 3, calcMode: "spline", keyTimes: "0;1", keySplines: "0.4 0 0.2 1" }));
        gPk.appendChild(c);
      });
      if (onStep) onStep(i, steps.length);
    }
    function stop() { playing = false; clearInterval(timer); timer = null; if (onStep) onStep(cur, steps.length, false); }
    function play() {
      if (cur >= steps.length - 1) show(0);
      playing = true; clearInterval(timer);
      timer = setInterval(() => { if (cur >= steps.length - 1) { stop(); return; } show(cur + 1); }, 3200);
      if (onStep) onStep(cur, steps.length, true);
    }
    show(0);
    return { show, next: () => { stop(); show(cur + 1); }, prev: () => { stop(); show(cur - 1); }, play, stop, toggle: () => (playing ? stop() : play()), get index() { return cur; }, get playing() { return playing; }, destroy: stop };
  }
  return { mount };
})();

if (typeof module !== "undefined") module.exports = { SdCalc };
