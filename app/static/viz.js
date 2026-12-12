/* Visual debugger views. Pure functions: trace + step index -> HTML string.
   Everything is derived from the recorded steps, so stepping backwards is free. */
const Viz = (() => {
  const E = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  const isCx = v => v !== null && typeof v === "object" && "k" in v;
  const kind = v => v === null ? "none" : typeof v === "boolean" ? "bool" : typeof v === "number" ? "int" : typeof v === "string" ? "str" : v.k;
  const isPrim = v => v === null || typeof v !== "object" || (isCx(v) && v.k === "float");
  const LISTY = new Set(["list", "tuple", "deque"]);
  const isList = v => isCx(v) && LISTY.has(v.k) && Array.isArray(v.v);

  function pyRepr(v) {
    if (v === undefined) return "";
    if (v === null) return "None";
    if (typeof v === "boolean") return v ? "True" : "False";
    if (typeof v === "string") return "'" + v.replace(/'/g, "\\'") + "'";
    if (typeof v === "number") return String(v);
    if (v.k === "node") return v.t + "#" + v.n;
    return v.r !== undefined ? v.r : "?";
  }
  function show(v, max = 9) {
    let s;
    if (v === null) s = "None";
    else if (typeof v === "boolean") s = v ? "True" : "False";
    else if (typeof v === "number") s = String(v);
    else if (typeof v === "string") s = v === " " ? "␣" : v;
    else if (v.k === "float") s = v.r;
    else if (v.k === "node") s = "●";
    else if (v.k === "obj") s = v.t || "obj";
    else s = v.r || v.k;
    return s.length > max ? s.slice(0, max - 1) + "…" : s;
  }
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

  // ------------------------------------------------------------------ trace analysis (once per trace)
  function analyze(trace) {
    const steps = trace.steps;
    const firstSeen = {}, nodeVars = new Set(), calls = [], opResults = {};
    let maxDepth = 0, callStack = [];
    steps.forEach((s, i) => {
      if (s.d > maxDepth) maxDepth = s.d;
      for (const [name, v] of Object.entries(s.v)) {
        if (isCx(v) && v.k === "node") { nodeVars.add(name); if (firstSeen[v.n] === undefined) firstSeen[v.n] = i; }
        else if (isList(v)) v.v.forEach(x => { if (isCx(x) && x.k === "node" && firstSeen[x.n] === undefined) firstSeen[x.n] = i; });
      }
      if (s.e === "call") {
        const id = calls.length;
        const argv = Object.entries(s.v).slice(0, 4).map(([k, v]) => isCx(v) && v.k === "node" ? (s.g && s.g[v.n] ? show(s.g[v.n].v) : "node") : show(v, 10)).join(", ");
        calls.push({ id, parent: callStack.length ? callStack[callStack.length - 1] : null, fn: s.fn, label: s.fn + "(" + argv + ")", start: i, end: null, ret: undefined });
        callStack.push(id);
      } else if (s.e === "return") {
        const id = callStack.pop();
        if (id !== undefined) { calls[id].end = i; calls[id].ret = s.r; }
        if (s.op !== undefined && s.d === 1) opResults[s.op] = { step: i, ret: s.r };
      }
    });
    return { firstSeen, nodeVars, calls, opResults, maxDepth };
  }

  // ------------------------------------------------------------------ expression evaluation for pointers
  function ev(e, vars) {
    if (!e) return null;
    if (e.n !== undefined) { const x = vars[e.n]; return typeof x === "number" ? x : null; }
    if (e.c !== undefined) return e.c;
    if (e.neg) { const a = ev(e.neg, vars); return a === null ? null : -a; }
    const a = ev(e.a, vars), b = ev(e.b, vars);
    if (a === null || b === null) return null;
    switch (e.op) {
      case "+": return a + b; case "-": return a - b; case "*": return a * b;
      case "//": return b === 0 ? null : Math.floor(a / b);
      case "%": return b === 0 ? null : ((a % b) + b) % b;
    }
    return null;
  }
  const simpleName = e => e && e.n !== undefined;

  /* accesses for one array on the current line, evaluated: [{idx:[..dims], w, t}], plus persistent pointers */
  function accessInfo(name, step, ctx) {
    const list = (ctx.trace.ptrs || {})[name] || [];
    const vars = {};
    for (const [k, v] of Object.entries(step.v)) vars[k] = v;
    const now = [], persist = [];
    for (const a of list) {
      const dims = a.dims.map(d => {
        if (!d) return null;
        if (d.slice) return { slice: [d.slice[0] ? ev(d.slice[0], vars) : 0, d.slice[1] ? ev(d.slice[1], vars) : undefined], t: d.t };
        const val = ev(d.e, vars);
        return val === null ? null : { i: val, t: d.t, simple: simpleName(d.e) };
      });
      if (a.ln === step.ln) now.push({ dims, w: a.w });
      if (dims.length && dims[0] && dims[0].simple) persist.push({ dim: 0, i: dims[0].i, t: dims[0].t });
      if (dims.length > 1 && dims[1] && dims[1].simple) persist.push({ dim: 1, i: dims[1].i, t: dims[1].t });
    }
    return { now, persist };
  }

  // ------------------------------------------------------------------ cards
  const card = (title, sub, body, cls = "") =>
    `<div class="vcard ${cls}"><div class="vtitle"><b>${E(title)}</b><span>${E(sub || "")}</span></div>${body}</div>`;

  const WIN_LEFT = /^(l|left|lo|start|begin|slow|i|j0)$/, WIN_RIGHT = /^(r|right|hi|end|fast|j)$/;

  function oneDim(name, v, pv, step, ctx, opts = {}) {
    const items = v.v, n = items.length + (v.more || 0);
    const pitems = pv && isList(pv) ? pv.v : null;
    const info = accessInfo(name, step, ctx);
    const marks = items.map(() => []);
    const warns = [];
    const dimMarks = (a, lab) => {
      if (!a) return;
      if (a.slice) {
        const [lo, hi] = a.slice;
        for (let k = Math.max(0, lo || 0); k < Math.min(items.length, hi === undefined ? items.length : hi); k++) marks[k].push({ t: "", c: "rng" });
        return;
      }
      let idx = a.i;
      if (idx < -n || idx >= n) { warns.push(`${name}[${a.t}] → index ${idx} is out of range (IndexError)`); return; }
      if (idx < 0) { warns.push(`${name}[${a.t}] → index ${idx} wraps to ${n + idx} (Python negative index)`); idx += n; }
      if (idx < items.length) marks[idx].push({ t: a.t, c: lab });
    };
    info.persist.filter(p => p.dim === 0).forEach(p => {
      if (p.i >= 0 && p.i < items.length && !marks[p.i].some(m => m.t === p.t)) marks[p.i].push({ t: p.t, c: "ptr" });
    });
    info.now.forEach(a => { if (a.dims.length === 1) dimMarks(a.dims[0], a.w ? "wr" : "rd"); });
    // sliding window: highlight between a left-ish and right-ish pointer
    let win = null;
    const pm = info.persist.filter(p => p.dim === 0 && /^[A-Za-z_]\w*$/.test(p.t));
    const L = pm.find(p => WIN_LEFT.test(p.t)), R = pm.find(p => WIN_RIGHT.test(p.t) && p !== L);
    if (L && R && L.i <= R.i && L.i >= 0 && R.i < items.length && L.t !== R.t && /^(l|left|lo|start|begin)$/.test(L.t)) win = [L.i, R.i];
    const numeric = items.length >= 2 && items.every(x => typeof x === "number") && ctx.mode === "bars";
    const max = numeric ? Math.max(1, ...items.map(Math.abs)) : 1;
    const vertical = /stack|^st$|^stk$/i.test(name);
    let cells = items.map((x, k) => {
      const changed = pitems ? !same(pitems[k], x) : false;
      const cls = ["cell"];
      if (changed) cls.push("chg");
      if (win && k >= win[0] && k <= win[1]) cls.push("win");
      if (marks[k].some(m => m.c === "rd")) cls.push("rd");
      if (marks[k].some(m => m.c === "wr")) cls.push("wr");
      if (marks[k].some(m => m.c === "rng")) cls.push("rd");
      const mk = marks[k].filter(m => m.t).map(m => `<i class="mk ${m.c}">${E(m.t)}</i>`).join("");
      const body = numeric
        ? `<div class="bar" style="height:${Math.max(4, Math.round(Math.abs(x) / max * 70))}px"></div><div class="bv">${E(show(x))}</div>`
        : `<div class="bx">${E(show(x))}</div>`;
      return `<div class="cw${vertical ? " vert" : ""}"><span class="ix">${k}</span><div class="${cls.join(" ")}" title="${E(pyRepr(x))}">${body}</div><div class="mks">${mk}</div></div>`;
    });
    if (v.more) cells.push(`<div class="cw"><div class="cell more">+${v.more}</div></div>`);
    if (vertical) cells = cells.reverse();
    let extra = "";
    if (opts.heap && !vertical) extra = heapTree(items, pitems);
    const warn = warns.map(w => `<div class="warn">Note: ${E(w)}</div>`).join("");
    const grow = pitems && pitems.length !== items.length ? (items.length > pitems.length ? " (grew)" : " (shrank)") : "";
    return card(name, `${v.k}[${n}]${grow}`, `<div class="${vertical ? "stackcol" : "row1"}">${vertical ? '<span class="toplbl">top →</span>' : ""}${cells.join("")}</div>${warn}${extra}`, "arr");
  }

  function heapTree(items, pitems) {
    const nodes = {};
    items.forEach((x, k) => {
      nodes[k + 1] = { v: x, l: 2 * k + 1 < items.length ? 2 * k + 2 : undefined, r: 2 * k + 2 < items.length ? 2 * k + 3 : undefined };
    });
    return `<div class="sub">as a heap (tree view)</div>` + treeSvg(nodes, [1], {}, {}, () => "", pitems);
  }

  function twoDim(name, v, pv, step, ctx) {
    const rows = v.v.map(r => r.v || []);
    const prows = pv && isList(pv) && pv.v.every(isList) ? pv.v.map(r => r.v) : null;
    const nRows = rows.length, nCols = Math.max(...rows.map(r => r.length), 0);
    const info = accessInfo(name, step, ctx);
    const rd = new Set(), wr = new Set(), warns = [];
    const rowMark = {}, colMark = {};
    info.persist.forEach(p => { (p.dim === 0 ? rowMark : colMark)[p.i] = ((p.dim === 0 ? rowMark : colMark)[p.i] || []).concat(p.t); });
    info.now.forEach(a => {
      if (a.dims.length === 2 && a.dims[0] && a.dims[1] && !a.dims[0].slice && !a.dims[1].slice) {
        const r = a.dims[0].i, c = a.dims[1].i;
        if (r < -nRows || r >= nRows || c < -nCols || c >= nCols) { warns.push(`${name}[${a.dims[0].t}][${a.dims[1].t}] → (${r}, ${c}) is out of range`); return; }
        if (r < 0 || c < 0) warns.push(`${name}[${a.dims[0].t}][${a.dims[1].t}] → negative index wraps around`);
        (a.w ? wr : rd).add(((r + nRows) % nRows) + "," + ((c + nCols) % nCols));
      } else if (a.dims.length === 1 && a.dims[0] && !a.dims[0].slice) {
        const r = a.dims[0].i;
        if (r >= 0 && r < nRows) rows[r].forEach((_, c) => (a.w ? wr : rd).add(r + "," + c));
      }
    });
    // overlay: sets / lists of [r,c] pairs act as a "visited" mask
    const vis = new Set();
    for (const [k, x] of Object.entries(step.v)) {
      if (k === name || !isCx(x) || !x.v || !["set", "list", "tuple", "deque"].includes(x.k)) continue;
      if (x.v.length && x.v.every(p => isList(p) && p.v.length === 2 && p.v.every(q => typeof q === "number"))) x.v.forEach(p => vis.add(p.v[0] + "," + p.v[1]));
    }
    const dp = /dp|memo|table|cache|^f$|^g$|cost|ways|best/i.test(name);
    const maxv = nRows * nCols <= 400;
    let h = `<table class="grid2${dp ? " dp" : ""}"><tr><th></th>${Array.from({ length: nCols }, (_, c) => `<th class="${colMark[c] ? "mkh" : ""}">${c}${colMark[c] ? `<i class="mk ptr">${E(colMark[c][0])}</i>` : ""}</th>`).join("")}</tr>`;
    rows.forEach((r, ri) => {
      h += `<tr><th class="${rowMark[ri] ? "mkh" : ""}">${ri}${rowMark[ri] ? `<i class="mk ptr">${E(rowMark[ri][0])}</i>` : ""}</th>`;
      for (let c = 0; c < nCols; c++) {
        const x = r[c];
        const key = ri + "," + c;
        const cls = [];
        if (prows && prows[ri] && prows[ri][c] !== undefined && !same(prows[ri][c], x)) cls.push("chg");
        if (rd.has(key)) cls.push("rd");
        if (wr.has(key)) cls.push("wr");
        if (vis.has(key)) cls.push("vis");
        h += `<td class="${cls.join(" ")}" title="${E(pyRepr(x))}">${x === undefined ? "" : E(show(x, 7))}</td>`;
      }
      h += "</tr>";
    });
    h += "</table>";
    const expl = (() => {
      const lines = info.now.filter(a => a.dims.length === 2 && a.dims.every(d => d && !d.slice));
      if (!lines.length) return "";
      const wrs = lines.filter(a => a.w), rds = lines.filter(a => !a.w);
      const fmt = a => `${name}[${a.dims[0].i}][${a.dims[1].i}]`;
      if (!wrs.length && !rds.length) return "";
      return `<div class="sub">this line: ${wrs.length ? "writes <b>" + wrs.map(fmt).join(", ") + "</b>" : ""}${wrs.length && rds.length ? " using " : ""}${rds.length ? "reads <b>" + rds.map(fmt).join(", ") + "</b>" : ""}</div>`;
    })();
    const legend = `<div class="legend2"><i class="sw rd"></i>read <i class="sw wr"></i>written <i class="sw chg"></i>changed <i class="sw vis"></i>visited</div>`;
    return card(name, `${nRows}×${nCols}${maxv ? "" : " (large)"}`, h + expl + warns.map(w => `<div class="warn">Note: ${E(w)}</div>`).join("") + legend, "grid");
  }

  function stringCard(name, s, ps, step, ctx) {
    const items = Array.from(s);
    const info = accessInfo(name, step, ctx);
    const marks = items.map(() => []);
    const warns = [];
    info.persist.filter(p => p.dim === 0).forEach(p => { if (p.i >= 0 && p.i < items.length && !marks[p.i].some(m => m.t === p.t)) marks[p.i].push({ t: p.t, c: "ptr" }); });
    info.now.forEach(a => {
      const d = a.dims[0];
      if (!d || a.dims.length !== 1) return;
      if (d.slice) { for (let k = Math.max(0, d.slice[0] || 0); k < Math.min(items.length, d.slice[1] === undefined ? items.length : d.slice[1]); k++) marks[k].push({ t: "", c: "rng" }); return; }
      if (d.i < -items.length || d.i >= items.length) { warns.push(`${name}[${d.t}] → index ${d.i} is out of range (IndexError)`); return; }
      const idx = d.i < 0 ? d.i + items.length : d.i;
      marks[idx].push({ t: d.t, c: a.w ? "wr" : "rd" });
    });
    const pm = info.persist.filter(p => p.dim === 0);
    const L = pm.find(p => /^(l|left|lo|start|begin)$/.test(p.t)), R = pm.find(p => /^(r|right|hi|end)$/.test(p.t));
    const win = L && R && L.i <= R.i && R.i < items.length && L.i >= 0 ? [L.i, R.i] : null;
    const cells = items.slice(0, 80).map((ch, k) => {
      const cls = ["cell"];
      if (win && k >= win[0] && k <= win[1]) cls.push("win");
      if (marks[k].some(m => m.c === "rd" || m.c === "rng")) cls.push("rd");
      if (marks[k].some(m => m.c === "wr")) cls.push("wr");
      const mk = marks[k].filter(m => m.t).map(m => `<i class="mk ${m.c}">${E(m.t)}</i>`).join("");
      return `<div class="cw"><span class="ix">${k}</span><div class="${cls.join(" ")}"><div class="bx">${E(ch === " " ? "␣" : ch)}</div></div><div class="mks">${mk}</div></div>`;
    }).join("");
    const chg = ps !== undefined && ps !== s ? " (changed)" : "";
    return card(name, `str[${items.length}]${chg}`, `<div class="row1">${cells || '<span class="empty">"" (empty string)</span>'}</div>${warns.map(w => `<div class="warn">Note: ${E(w)}</div>`).join("")}`, "arr");
  }

  function dictCard(name, v, pv) {
    const prev = pv && pv.k === "dict" && pv.v ? new Map(pv.v.map(([k, x]) => [JSON.stringify(k), JSON.stringify(x)])) : null;
    const rows = (v.v || []).map(([k, x]) => {
      const key = JSON.stringify(k);
      let cls = "";
      if (prev) cls = !prev.has(key) ? "new" : prev.get(key) !== JSON.stringify(x) ? "chg" : "";
      return `<tr class="${cls}"><td>${E(pyRepr(k))}</td><td>${E(pyRepr(x))}</td></tr>`;
    }).join("");
    const n = (v.v || []).length + (v.more || 0);
    return card(name, `dict[${n}]`, `<table class="kv">${rows || '<tr><td colspan="2" class="empty">empty</td></tr>'}</table>${v.more ? `<div class="sub">+${v.more} more</div>` : ""}`, "dict");
  }

  function setCard(name, v, pv) {
    const prev = pv && pv.v ? new Set(pv.v.map(x => JSON.stringify(x))) : null;
    const chips = (v.v || []).map(x => `<span class="chip${prev && !prev.has(JSON.stringify(x)) ? " new" : ""}">${E(pyRepr(x))}</span>`).join("");
    return card(name, `${v.k}[${(v.v || []).length + (v.more || 0)}]`, `<div class="chips">${chips || '<span class="empty">empty</span>'}</div>`, "set");
  }

  function intervalCard(name, v) {
    const iv = v.v.filter(p => isList(p) && p.v.length === 2 && p.v.every(q => typeof q === "number")).map(p => p.v);
    if (!iv.length) return "";
    const lo = Math.min(...iv.map(p => p[0])), hi = Math.max(...iv.map(p => p[1]));
    const span = Math.max(1, hi - lo);
    const bars = iv.slice(0, 30).map((p, k) => `<div class="ivrow"><span class="ivl">${E(JSON.stringify(p))}</span><div class="ivtrack"><div class="ivbar" style="left:${(p[0] - lo) / span * 100}%;width:${Math.max(1.5, (p[1] - p[0]) / span * 100)}%"></div></div></div>`).join("");
    return card(name + " (intervals)", `${lo} … ${hi}`, bars, "iv");
  }

  // ------------------------------------------------------------------ trees and linked lists
  function nodeNames(step) {
    const by = {};
    for (const [k, v] of Object.entries(step.v)) {
      if (isCx(v) && v.k === "node") (by[v.n] = by[v.n] || []).push(k);
    }
    return by;
  }
  function nullNames(step, ctx) {
    return Object.entries(step.v).filter(([k, v]) => v === null && ctx.an.nodeVars.has(k)).map(([k]) => k);
  }

  function treeSvg(g, roots, names, touched, label, pitems) {
    const pos = {}; let xi = 0, maxD = 0; const seen = new Set();
    const go = (id, d) => {
      if (id === undefined || id === null || !g[id] || seen.has(id)) return;
      seen.add(id);
      go(g[id].l, d + 1);
      pos[id] = { x: xi++, y: d }; maxD = Math.max(maxD, d);
      go(g[id].r, d + 1);
    };
    roots.forEach((r, k) => { if (k) xi += 0.6; go(r, 0); });
    const W = 46, H = 58, pad = 26;
    const width = Math.max(120, xi * W + pad), height = (maxD + 1) * H + 34;
    let edges = "", nodes = "";
    for (const id of Object.keys(pos)) {
      const n = g[id], p = pos[id];
      [["l", n.l], ["r", n.r]].forEach(([side, c]) => {
        if (c !== undefined && pos[c]) edges += `<line x1="${p.x * W + pad}" y1="${p.y * H + 22}" x2="${pos[c].x * W + pad}" y2="${pos[c].y * H + 22}" class="edge"/>`;
      });
    }
    for (const id of Object.keys(pos)) {
      const n = g[id], p = pos[id], nm = names[id];
      const cls = ["tn"];
      if (nm && nm.length) cls.push("cur"); else if (touched[id] !== undefined) cls.push("seen");
      if (pitems && pitems[id - 1] !== undefined && false) cls.push("chg");
      nodes += `<g class="${cls.join(" ")}" transform="translate(${p.x * W + pad},${p.y * H + 22})"><circle r="17"/><text y="5" text-anchor="middle">${E(show(n.v, 5))}</text>${nm && nm.length ? `<text class="nm" y="34" text-anchor="middle">${E(nm.slice(0, 3).join(","))}</text>` : ""}</g>`;
    }
    return `<div class="svgwrap"><svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">${edges}${nodes}</svg></div>`;
  }

  function nodesCard(step, ctx, i) {
    const g = step.g;
    if (!g || !Object.keys(g).length) return "";
    const names = nodeNames(step);
    const touched = {};
    for (const id of Object.keys(g)) { const f = ctx.an.firstSeen[id]; if (f !== undefined && f <= i) touched[id] = f; }
    const ids = Object.keys(g).map(Number);
    const hasIn = new Set();
    ids.forEach(id => ["x", "l", "r"].forEach(k => { if (g[id][k] !== undefined) hasIn.add(g[id][k]); }));
    const lists = ids.filter(id => g[id].k === "l"), trees = ids.filter(id => g[id].k === "t");
    const verts = ids.filter(id => g[id].k === "g");
    let html = "";
    if (verts.length) html += nodeGraphCard(g, verts, names, touched);
    if (trees.length) {
      const roots = trees.filter(id => !hasIn.has(id));
      if (!roots.length) roots.push(trees[0]);
      html += card("tree", `${trees.length} node${trees.length === 1 ? "" : "s"}`, treeSvg(g, roots, names, touched) + legendTree(), "tree");
    }
    if (lists.length) {
      const roots = lists.filter(id => !hasIn.has(id));
      if (!roots.length) roots.push(lists[0]);
      const nulls = nullNames(step, ctx);
      const chains = roots.map(r => {
        const seen = new Set(); let id = r, out = "", cycle = null;
        while (id !== undefined && g[id]) {
          if (seen.has(id)) { cycle = id; break; }
          seen.add(id);
          const nm = names[id] || [];
          const cls = ["ll"]; if (nm.length) cls.push("cur"); else if (touched[id] !== undefined) cls.push("seen");
          const prevArrow = g[id].p !== undefined ? '<i class="pv" title="prev">↶</i>' : "";
          out += `<div class="llw"><div class="lbls">${nm.map(x => `<i class="mk ptr">${E(x)}</i>`).join("")}</div><div class="${cls.join(" ")}"><span>${E(show(g[id].v, 6))}</span>${prevArrow}</div></div>`;
          id = g[id].x;
          if (id !== undefined) out += '<div class="arrow">→</div>';
        }
        if (cycle !== null) out += `<div class="arrow">↩</div><div class="llw"><div class="lbls"></div><div class="ll cyc"><span>#${cycle}</span></div></div>`;
        else out += `<div class="arrow">→</div><div class="llw"><div class="lbls">${nulls.map(x => `<i class="mk ptr">${E(x)}</i>`).join("")}</div><div class="ll nul"><span>∅</span></div></div>`;
        const rnd = [...seen].filter(id => g[id].q !== undefined).map(id => `<span class="rp"><b>${E(show(g[id].v, 6))}</b> random → <b>${g[g[id].q] ? E(show(g[g[id].q].v, 6)) : "?"}</b></span>`);
        return `<div class="chain">${out}</div>` + (rnd.length ? `<div class="rands">${rnd.join("")}</div>` : "");
      });
      html += card("linked list", `${lists.length} node${lists.length === 1 ? "" : "s"}${roots.length > 1 ? `, ${roots.length} lists` : ""}`, chains.join("") + legendTree(), "list");
    }
    return html;
  }
  // graph made of node objects (Clone Graph): circular layout, one undirected edge per neighbour pair
  function nodeGraphCard(g, verts, names, touched) {
    // each connected group (e.g. the original graph and its copy) gets its own circle, side by side
    const par = {}; const find = x => par[x] === x ? x : (par[x] = find(par[x]));
    verts.forEach(id => par[id] = id);
    verts.forEach(id => (g[id].nb || []).forEach(nb => { if (par[nb] !== undefined) par[find(id)] = find(nb); }));
    const groups = {}; verts.forEach(id => (groups[find(id)] = groups[find(id)] || []).push(id));
    const P = {}; let x0 = 0, H = 0;
    Object.values(groups).forEach(ids => {
      const n = ids.length, R = n === 1 ? 0 : 24 + n * 10, size = 2 * R + 64;
      ids.forEach((id, k) => { const a = -Math.PI / 2 + 2 * Math.PI * k / n; P[id] = { x: x0 + size / 2 + R * Math.cos(a), y: 40 + R + R * Math.sin(a) }; });
      x0 += size; H = Math.max(H, 2 * R + 80);
    });
    let edges = ""; const drawn = new Set();
    for (const id of verts) for (const nb of g[id].nb || []) {
      if (!P[nb]) continue;
      const key = Math.min(id, nb) + "-" + Math.max(id, nb); if (drawn.has(key)) continue; drawn.add(key);
      edges += `<line x1="${P[id].x}" y1="${P[id].y}" x2="${P[nb].x}" y2="${P[nb].y}" class="edge"/>`;
    }
    const nodes = verts.map(id => {
      const nm = names[id] || [], cls = ["tn"]; if (nm.length) cls.push("cur"); else if (touched[id] !== undefined) cls.push("seen");
      return `<g class="${cls.join(" ")}" transform="translate(${P[id].x},${P[id].y})"><circle r="16"/><text y="5" text-anchor="middle">${E(show(g[id].v, 5))}</text>${nm.length ? `<text class="nm" y="-22" text-anchor="middle">${E(nm.slice(0, 3).join(","))}</text>` : ""}</g>`;
    }).join("");
    const n = verts.length, ng = Object.keys(groups).length;
    return card("graph", `${n} vertice${n === 1 ? "" : "s"}${ng > 1 ? `, ${ng} separate groups` : ""}`, `<div class="svgwrap"><svg width="${x0}" height="${H}" viewBox="0 0 ${x0} ${H}">${edges}${nodes}</svg></div>${legendTree()}`, "graph");
  }
  const legendTree = () => `<div class="legend2"><i class="sw cur"></i>pointed to now <i class="sw seen"></i>visited earlier</div>`;

  // ------------------------------------------------------------------ tries (nested dicts, or node objects with children)
  const END_KEY = /^(\$|#|end|is_end|isend|is_word|isword|word|terminal|eow|end_of_word|endofword|is_end_of_word|isendofword|leaf)$/i;
  const KIDS_ATTR = /^(children|child|kids|nxt|links|next_nodes)$/i;
  const truthy = x => x !== false && x !== null && x !== 0 && x !== undefined && !(isCx(x) && x.v && x.v.length === 0);
  const edgeKey = k => (typeof k === "string" && k.length === 1) || (typeof k === "number" && k >= 0 && k <= 9);
  /* one trie node from a dict snapshot ({'a': {...}, '$': True}) or from an object with a children dict/list; null if it is not one */
  function trieNode(v) {
    if (!isCx(v)) return null;
    if (v.k === "dict" && v.v) {
      const kids = []; let end = false;
      for (const [k, x] of v.v) {
        if (typeof k === "string" && END_KEY.test(k)) { if (truthy(x)) end = true; }  // "$" / "#" / "end" markers (checked first: "$" is one character long)
        else if (isCx(x) && x.k === "dict" && x.v && edgeKey(k)) kids.push([k, x]);
        else if (edgeKey(k) && typeof k === "string") return null;          // a single-character key holding a plain value: a counter dict, not a trie
      }
      return { id: v.i, kids, end };
    }
    if (v.k === "obj" && v.a) {
      const ka = Object.keys(v.a).find(a => KIDS_ATTR.test(a));
      if (!ka) return null;
      const c = v.a[ka], kids = [];
      if (isCx(c) && c.k === "dict" && c.v) c.v.forEach(([k, x]) => { if (isCx(x) && x.k === "obj" && x.a) kids.push([k, x]); });
      else if (isList(c)) c.v.forEach((x, idx) => { if (isCx(x) && x.k === "obj" && x.a) kids.push([c.v.length === 26 ? String.fromCharCode(97 + idx) : idx, x]); });
      else return null;
      const ea = Object.keys(v.a).find(a => END_KEY.test(a));
      return { id: v.i, kids, end: !!(ea && truthy(v.a[ea])), obj: true };
    }
    return null;
  }
  function trieModel(v) {
    let count = 0;
    let ok = true;
    const go = (x, depth) => {
      const t = trieNode(x);
      if (!t || ++count > 160 || depth > 30) { ok = false; return null; }   // one bad node means this is not a trie
      return { id: t.id, end: t.end, obj: !!t.obj, kids: t.kids.map(([k, c]) => [k, go(c, depth + 1)]).filter(e => e[1]) };
    };
    const m = go(v, 0);
    return ok && m && (m.kids.length || m.obj) ? m : null;
  }
  const trieIds = (m, out = new Set()) => { if (m.id !== undefined) out.add(m.id); m.kids.forEach(([, c]) => trieIds(c, out)); return out; };

  function trieCard(name, model, prevModel, pointers) {
    const prevIds = prevModel ? trieIds(prevModel) : null;
    const pos = new Map(); let leaf = 0, maxD = 0, count = 0;
    const lay = (n, d) => {
      count++; maxD = Math.max(maxD, d);
      if (!n.kids.length) { pos.set(n, { x: leaf++, y: d }); return; }
      n.kids.forEach(([, c]) => lay(c, d + 1));
      pos.set(n, { x: (pos.get(n.kids[0][1]).x + pos.get(n.kids[n.kids.length - 1][1]).x) / 2, y: d });
    };
    lay(model, 0);
    const W = 36, H = 52, pad = 24;
    const width = Math.max(120, leaf * W + pad * 2), height = (maxD + 1) * H + 34;
    let edges = "", nodes = "", ends = 0;
    // label each non-root node with the letter on the edge that leads to it
    const labelled = n => n.kids.forEach(([k, c]) => { c.key = String(k); labelled(c); });
    labelled(model);
    const draw = n => {
      const p = pos.get(n), px = p.x * W + pad, py = p.y * H + 22;
      n.kids.forEach(([, c]) => { const q = pos.get(c); edges += `<line x1="${px}" y1="${py}" x2="${q.x * W + pad}" y2="${q.y * H + 22}" class="edge"/>`; draw(c); });
      const names = (pointers[n.id] || []).filter(x => x !== name);
      const cls = ["tn"];
      if (names.length) cls.push("cur");
      if (prevIds && n.id !== undefined && !prevIds.has(n.id)) cls.push("new");
      if (n.end) { cls.push("endw"); ends++; }
      nodes += `<g class="${cls.join(" ")}" transform="translate(${px},${py})">${n.end ? '<circle r="20" class="ring"/>' : ""}<circle r="15"/><text y="5" text-anchor="middle">${E(n === model ? "root" : n.key)}</text>${names.length ? `<text class="nm" y="36" text-anchor="middle">${E(names.slice(0, 3).join(","))}</text>` : ""}</g>`;
    };
    draw(model);
    return card(name + " (trie)", `${count} node${count === 1 ? "" : "s"}, ${ends} word end${ends === 1 ? "" : "s"}`,
      `<div class="svgwrap"><svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">${edges}${nodes}</svg></div><div class="legend2"><i class="sw cur"></i>a variable points here <i class="sw new"></i>just added <i class="sw endw"></i>end of a word</div>`, "tree");
  }

  // ------------------------------------------------------------------ graphs
  function graphCard(step, ctx) {
    let adj = null, gname = null;
    for (const [k, v] of Object.entries(step.v)) {
      if (!isCx(v) || !v.v) continue;
      if (/^(graph|adj|adjacency|adj_list|neighbors|g|edges|connections|prerequisites|roads|flights|tickets)$/i.test(k) || /adj|graph/i.test(k)) {
        if (v.k === "dict" && v.v.every(([a, b]) => isList(b))) { adj = {}; v.v.forEach(([a, b]) => adj[a] = b.v.filter(x => typeof x === "number" || typeof x === "string")); gname = k; break; }
        if (isList(v) && v.v.length && v.v.every(r => isList(r) && r.v.every(x => typeof x === "number"))) {
          const allPairs = /edges|connections|prerequisites|roads|flights/i.test(k) && v.v.every(r => r.v.length === 2);
          adj = {};
          if (allPairs) v.v.forEach(r => { (adj[r.v[0]] = adj[r.v[0]] || []).push(r.v[1]); if (adj[r.v[1]] === undefined) adj[r.v[1]] = []; });
          else v.v.forEach((r, a) => adj[a] = r.v);
          gname = k; break;
        }
      }
    }
    if (!adj) return "";
    const verts = [...new Set([...Object.keys(adj), ...Object.values(adj).flat().map(String)])];
    if (verts.length > 30 || verts.length < 2) return "";
    const R = 40 + verts.length * 9, cx = R + 40, cy = R + 30;
    const P = {};
    verts.forEach((v, k) => { const a = -Math.PI / 2 + 2 * Math.PI * k / verts.length; P[v] = { x: cx + R * Math.cos(a), y: cy + R * Math.sin(a) }; });
    const curNames = /^(node|u|v|cur|curr|current|x|start|src|source|vertex|nei|neighbor|nb|nxt|next_node|w|y|city|course)$/i;
    const cur = new Set(), visited = new Set();
    for (const [k, v] of Object.entries(step.v)) {
      if (curNames.test(k) && (typeof v === "number" || typeof v === "string")) cur.add(String(v));
      if (/^(visited|seen|vis|visit|done|explored|dist|distance|parent|color|colors|indegree|state)$/i.test(k) && isCx(v) && v.v) {
        if (v.k === "set") v.v.forEach(x => visited.add(String(x)));
        else if (v.k === "dict") v.v.forEach(([a, b]) => { if (b !== false && b !== 0 || /dist/i.test(k)) visited.add(String(a)); });
        else if (isList(v) && /visited|seen|vis|visit|done|explored/i.test(k)) v.v.forEach((x, idx) => { if (x === true || x === 1) visited.add(String(idx)); });
      }
    }
    let edges = "";
    for (const a of Object.keys(adj)) for (const b of adj[a]) {
      if (!P[a] || !P[String(b)]) continue;
      const p = P[a], q = P[String(b)];
      const dx = q.x - p.x, dy = q.y - p.y, len = Math.hypot(dx, dy) || 1;
      edges += `<line x1="${p.x + dx / len * 15}" y1="${p.y + dy / len * 15}" x2="${q.x - dx / len * 18}" y2="${q.y - dy / len * 18}" class="edge" marker-end="url(#ah)"/>`;
    }
    const nodes = verts.map(v => `<g class="tn${cur.has(v) ? " cur" : visited.has(v) ? " seen" : ""}" transform="translate(${P[v].x},${P[v].y})"><circle r="15"/><text y="5" text-anchor="middle">${E(v)}</text></g>`).join("");
    const w = 2 * cx, h = 2 * cy;
    return card(gname + " (graph)", `${verts.length} vertices`, `<div class="svgwrap"><svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#8b949e"/></marker></defs>${edges}${nodes}</svg></div><div class="legend2"><i class="sw cur"></i>current <i class="sw seen"></i>visited</div>`, "graph");
  }

  // ------------------------------------------------------------------ recursion
  function callTreeCard(step, ctx, i) {
    const calls = ctx.an.calls;
    if (calls.length < 2 || ctx.an.maxDepth < 2) return "";
    if (calls.length > 150) return card("recursion", `${calls.length} calls`, `<div class="sub">Too many calls to draw (${calls.length}). The call stack below shows where you are.</div>`, "calls");
    const vis = calls.filter(c => c.start <= i);
    const children = {}; vis.forEach(c => { if (c.parent !== null) (children[c.parent] = children[c.parent] || []).push(c.id); });
    const pos = {}; let cx = 0, maxD = 0;
    const go = (id, d) => {
      const ch = children[id] || [];
      maxD = Math.max(maxD, d);
      if (!ch.length) { pos[id] = { x: cx++, y: d }; return; }
      ch.forEach(c => go(c, d + 1));
      pos[id] = { x: (pos[ch[0]].x + pos[ch[ch.length - 1]].x) / 2, y: d };
    };
    const roots = vis.filter(c => c.parent === null);
    if (!roots.length || !vis.some(c => c.parent !== null)) return "";  // no nested calls, nothing to draw as a tree
    roots.forEach((r, k) => { if (k) cx += 0.5; go(r.id, 0); });  // design problems make several top-level calls
    const maxLen = Math.max(...vis.map(c => c.label.length), 6);
    const W = Math.min(190, maxLen * 6.6 + 18), H = 50, pad = 12;
    const width = Math.max(160, cx * (W + 8) + pad * 2), height = (maxD + 1) * H + 14;
    const activeSet = new Set(); let topId = null;
    vis.forEach(c => { if (c.end === null || c.end > i) { activeSet.add(c.id); topId = c.id; } });
    let es = "", ns = "";
    vis.forEach(c => {
      if (c.parent === null) return;
      const p = pos[c.parent], q = pos[c.id];
      es += `<line x1="${p.x * (W + 8) + W / 2 + pad}" y1="${p.y * H + 24}" x2="${q.x * (W + 8) + W / 2 + pad}" y2="${q.y * H + 4}" class="edge"/>`;
    });
    vis.forEach(c => {
      const p = pos[c.id];
      const done = c.end !== null && c.end <= i;
      const cls = ["cn"]; if (c.id === topId) cls.push("cur"); else if (activeSet.has(c.id)) cls.push("act"); else if (done) cls.push("done");
      ns += `<g class="${cls.join(" ")}" transform="translate(${p.x * (W + 8) + pad},${p.y * H + 4})"><rect width="${W}" height="20" rx="5"/><text x="${W / 2}" y="14" text-anchor="middle">${E(c.label.length > 30 ? c.label.slice(0, 29) + "…" : c.label)}</text>${done ? `<text class="rv" x="${W / 2}" y="35" text-anchor="middle">→ ${E(show(c.ret, 18))}</text>` : ""}</g>`;
    });
    return card("recursion tree", `${vis.length} call${vis.length === 1 ? "" : "s"} so far`, `<div class="svgwrap"><svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">${es}${ns}</svg></div><div class="legend2"><i class="sw cur"></i>running now <i class="sw act"></i>waiting on a child <i class="sw done"></i>returned</div>`, "calls");
  }

  function stackCard(steps, i, ctx) {
    if (ctx.an.maxDepth < 2) return "";
    const s = steps[i];
    const frames = [];
    for (let d = 1; d <= s.d; d++) {
      let j = i; while (j >= 0 && steps[j].d !== d) j--;
      if (j < 0) continue;
      const f = steps[j];
      const args = Object.entries(f.v).slice(0, 5).map(([k, v]) => `${k}=${show(isCx(v) && v.k === "node" ? (steps[j].g && steps[j].g[v.n] ? steps[j].g[v.n].v : "node") : v, 14)}`).join(", ");
      frames.push(`<div class="frame${d === s.d ? " top" : ""}"><b>${E(f.fn)}</b><span>${E(args)}</span><em>line ${steps[j === i ? i : j].ln}</em></div>`);
    }
    return card("call stack", `depth ${s.d}`, `<div class="frames">${frames.reverse().join("")}</div>`, "stack");
  }

  function opsCard(ctx, i, step) {
    const tr = ctx.trace;
    if (!tr.ops) return "";
    const chips = tr.ops.map((op, k) => {
      const args = (tr.op_args[k] || []).map(a => JSON.stringify(a)).join(", ");
      const res = ctx.an.opResults[k];
      const done = res && res.step <= i;
      const cur = step.op === k;
      return `<div class="op${cur ? " cur" : done ? " done" : ""}"><b>${E(op)}(${E(args)})</b>${done ? `<em>→ ${E(show(res.ret, 20))}</em>` : ""}</div>`;
    }).join("");
    return card("operations", `${(step.op !== undefined ? step.op + 1 : 0)} / ${tr.ops.length}`, `<div class="ops">${chips}</div>`, "ops");
  }

  /* user-class objects that are not tries become one entry per attribute ("node.count"), so their fields get cards too */
  function expandVars(vars) {
    const out = [];
    for (const [k, v] of Object.entries(vars)) {
      if (isCx(v) && v.k === "obj" && v.a && !trieNode(v)) Object.entries(v.a).forEach(([a, x]) => out.push([k + "." + a, x]));
      else out.push([k, v]);
    }
    return out;
  }

  // ------------------------------------------------------------------ main
  function render(ctx, i) {
    const steps = ctx.trace.steps, step = steps[i];
    const prev = i > 0 && steps[i - 1].fn === step.fn && steps[i - 1].d === step.d ? steps[i - 1] : null;
    const out = [];
    out.push(opsCard(ctx, i, step));
    out.push(nodesCard(step, ctx, i));
    out.push(callTreeCard(step, ctx, i));
    const graph = graphCard(step, ctx);
    const entries = expandVars(step.v), pmap = prev ? Object.fromEntries(expandVars(prev.v)) : {};
    // tries: one card per trie; a variable pointing into a bigger trie is shown as a label on it, not as a second card
    const pointers = {}, tries = [];
    for (const [name, v] of entries) {
      if (isCx(v) && v.i !== undefined && (v.k === "dict" || v.k === "obj")) (pointers[v.i] = pointers[v.i] || []).push(name);
      const m = isCx(v) && (v.k === "dict" || v.k === "obj") ? trieModel(v) : null;
      if (m) tries.push({ name, m, size: trieIds(m).size });
    }
    const drawn = new Set(), trieCards = {}, trieHidden = new Set();
    tries.sort((a, b) => b.size - a.size).forEach(t => {
      if (t.m.id !== undefined && drawn.has(t.m.id)) { trieHidden.add(t.name); return; }
      trieIds(t.m).forEach(id => drawn.add(id));
      const pm = pmap[t.name] ? trieModel(pmap[t.name]) : null;
      trieCards[t.name] = trieCard(t.name, t.m, pm, pointers);
    });
    for (const [name, v] of entries) {
      if (trieCards[name]) { out.push(trieCards[name]); continue; }
      if (trieHidden.has(name)) continue;
      const pv = pmap[name];
      if (typeof v === "string") { if (v.length <= 80) out.push(stringCard(name, v, pv, step, ctx)); continue; }
      if (!isCx(v) || v.k === "node" || v.k === "float" || v.k === "obj") continue;
      if (isList(v)) {
        if (!v.v.length) { out.push(card(name, v.k + "[0]", '<span class="empty">empty</span>', "arr")); continue; }
        if (v.v.every(x => isPrim(x))) { out.push(oneDim(name, v, pv, step, ctx, { heap: /^(heap|h|pq|minheap|maxheap|hp)$/i.test(name.replace(/^self\./, "")) && v.v.every(x => typeof x === "number") })); continue; }
        if (v.v.every(x => isList(x) && x.v.every(isPrim))) {
          if (/interval|merged|meeting|segment|range|slot/i.test(name) && v.v.every(x => x.v.length === 2)) out.push(intervalCard(name, v));
          if (!(graph && /adj|graph|edges|connections|prerequisites/i.test(name)) || true) out.push(twoDim(name, v, pv, step, ctx));
          continue;
        }
        if (v.v.every(x => isCx(x) && x.k === "node")) { out.push(card(name, `${v.k}[${v.v.length}] of nodes`, `<div class="chips">${v.v.map(x => `<span class="chip">${E(step.g && step.g[x.n] ? show(step.g[x.n].v) : "node")}</span>`).join("")}</div>`, "set")); continue; }
        out.push(card(name, `${v.k}[${v.v.length}]`, `<div class="chips">${v.v.map(x => `<span class="chip">${E(pyRepr(x))}</span>`).join("")}</div>`, "set"));
        continue;
      }
      if (v.k === "dict") { out.push(dictCard(name, v, pv)); continue; }
      if (v.k === "set" || v.k === "frozenset") { out.push(setCard(name, v, pv)); continue; }
    }
    out.push(graph);
    out.push(stackCard(steps, i, ctx));
    const html = out.filter(Boolean).join("");
    return html || '<div class="sub">Nothing to draw at this step yet. Step forward and the picture appears as variables get values.</div>';
  }

  return { analyze, render, show, pyRepr, isCx };
})();
if (typeof module !== "undefined") module.exports = Viz;
