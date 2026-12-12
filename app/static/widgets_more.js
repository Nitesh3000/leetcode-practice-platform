"use strict";
/* More explainers: attention, bias and variance, k-means, replication lag, B-tree lookup, queue backlog, hash table, sorting. */

const rng = seed => { let s = seed >>> 0; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); };

/* ================================================================= attention heatmap */
Widgets.register("attention-heatmap", (host, props) => {
  const { $, $$, esc } = Widgets;
  const toks = props.tokens || ["The", "cat", "sat", "on", "the", "mat", "because", "it", "was", "tired"];
  const bonus = props.pairs || [[7, 1, 3.2], [9, 7, 1.6], [9, 1, 2.2], [2, 1, 2.6], [5, 3, 1.6], [5, 4, 1.8], [8, 7, 2.2], [6, 2, 1.4]];
  const n = toks.length;
  const W = Array.from({ length: n }, (_, i) => {
    const z = Array.from({ length: n }, (_, j) => -Math.abs(i - j) * 0.45 + (i === j ? 0.6 : 0) + bonus.filter(b => b[0] === i && b[1] === j).reduce((a, b) => a + b[2], 0));
    const m = Math.max(...z), e = z.map(v => Math.exp(v - m)), s = e.reduce((a, b) => a + b, 0); return e.map(v => v / s);
  });
  let q = toks.indexOf("it") >= 0 ? toks.indexOf("it") : 0, mode = "arcs";
  host.innerHTML = `
    <div class="w-head"><div class="segs" role="group" aria-label="View"><button data-m="arcs" class="on">One word</button><button data-m="grid">Full grid</button></div><span class="sp"></span><span class="muted small">Click a word to ask what it pays attention to</span></div>
    <div class="att"></div><div class="note" aria-live="polite"></div>`;
  const view = $(".att", host), note = $(".note", host), X = i => 40 + i * (480 / (n - 1));
  function paint() {
    if (mode === "arcs") {
      const arcs = toks.map((_, j) => { if (j === q) return ""; const w = W[q][j], x1 = X(q), x2 = X(j), mid = (x1 + x2) / 2, h = 30 + Math.abs(x1 - x2) * 0.32; return `<path class="arc" style="--w:${w.toFixed(3)}" d="M${x1} 150 Q${mid} ${150 - h} ${x2} 150" stroke-width="${(1 + w * 16).toFixed(1)}" opacity="${(0.15 + w * 1.4).toFixed(2)}"/>`; }).join("");
      view.innerHTML = `<svg viewBox="0 0 560 215" class="attsvg" role="img" aria-label="Attention from one word to the others">${arcs}${toks.map((t, i) => `<g class="atok ${i === q ? "q" : ""}" data-i="${i}" transform="translate(${X(i)} 176)"><rect x="-26" y="-14" width="52" height="28" rx="6"/><text text-anchor="middle" y="4">${esc(t)}</text></g>`).join("")}${toks.map((_, j) => `<text class="aw" x="${X(j)}" y="204" text-anchor="middle">${Math.round(W[q][j] * 100)}%</text>`).join("")}</svg>`;
      const top = W[q].map((w, j) => [w, j]).filter(x => x[1] !== q).sort((a, b) => b[0] - a[0]).slice(0, 2);
      note.innerHTML = `Reading <b>${esc(toks[q])}</b>, the model puts most weight on <b>${esc(toks[top[0][1]])}</b> (${Math.round(top[0][0] * 100)}%) and <b>${esc(toks[top[1][1]])}</b> (${Math.round(top[1][0] * 100)}%). Each row of weights sums to 100%, so attention is a way of splitting a fixed budget.`;
    } else {
      view.innerHTML = `<div class="tscroll"><table class="grid"><thead><tr><th></th>${toks.map(t => `<th>${esc(t)}</th>`).join("")}</tr></thead><tbody>${toks.map((t, i) => `<tr><th>${esc(t)}</th>${toks.map((_, j) => `<td style="--a:${W[i][j].toFixed(3)}" title="${esc(t)} attends to ${esc(toks[j])}: ${Math.round(W[i][j] * 100)}%"><i></i></td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
      note.textContent = "Rows are the word doing the reading, columns are the words it looks at. A dark cell means strong attention. In a language model the upper right triangle is blanked out so a word cannot look at the future.";
    }
  }
  host.addEventListener("click", e => {
    const t = e.target.closest(".atok"), m = e.target.closest("[data-m]");
    if (t) { q = +t.dataset.i; paint(); }
    if (m) { mode = m.dataset.m; $$("[data-m]", host).forEach(b => b.classList.toggle("on", b === m)); paint(); }
  });
  paint();
  return { destroy: () => {} };
});

/* ================================================================= bias and variance */
Widgets.register("bias-variance", (host, props) => {
  const { $, $$ } = Widgets;
  const f = x => Math.sin(2.6 * x), r1 = rng(7), r2 = rng(99), noise = r => (r() + r() + r() - 1.5) * 0.55;
  const tr = Array.from({ length: 14 }, (_, i) => { const x = -1 + 2 * i / 13; return [x, f(x) + noise(r1)]; });
  const te = Array.from({ length: 60 }, (_, i) => { const x = -0.97 + 1.94 * i / 59; return [x, f(x) + noise(r2)]; });
  function fit(d) {   // least squares on powers of x, solved by Gaussian elimination
    const m = d + 1, A = Array.from({ length: m }, () => Array(m + 1).fill(0));
    tr.forEach(([x, y]) => { for (let i = 0; i < m; i++) { for (let j = 0; j < m; j++) A[i][j] += Math.pow(x, i + j); A[i][m] += y * Math.pow(x, i); } });
    for (let i = 0; i < m; i++) A[i][i] += 1e-9;
    for (let i = 0; i < m; i++) { let p = i; for (let r = i + 1; r < m; r++) if (Math.abs(A[r][i]) > Math.abs(A[p][i])) p = r; [A[i], A[p]] = [A[p], A[i]]; for (let r = i + 1; r < m; r++) { const k = A[r][i] / A[i][i]; for (let c = i; c <= m; c++) A[r][c] -= k * A[i][c]; } }
    const co = Array(m).fill(0); for (let i = m - 1; i >= 0; i--) { let s = A[i][m]; for (let j = i + 1; j < m; j++) s -= A[i][j] * co[j]; co[i] = s / A[i][i]; }
    return x => co.reduce((a, c, i) => a + c * Math.pow(x, i), 0);
  }
  const mse = (g, d) => d.reduce((a, [x, y]) => a + (g(x) - y) ** 2, 0) / d.length;
  const res = Array.from({ length: 11 }, (_, i) => { const g = fit(i + 1 > 11 ? 11 : i); return { g, tr: mse(g, tr), te: mse(g, te) }; });   // degrees 0..10
  let deg = 1;
  host.innerHTML = `
    <div class="bvwrap"><svg viewBox="0 0 400 240" class="bvsvg" role="img" aria-label="Curve fitted to noisy points"><path class="truth" d=""/><path class="fitc" d=""/><g class="pts-tr"></g></svg>
      <svg viewBox="0 0 300 240" class="bvsvg" role="img" aria-label="Error against model complexity"><path class="el tr" d=""/><path class="el te" d=""/><line class="mk" y1="20" y2="210"/><text class="lg" x="150" y="12" text-anchor="middle">Error against complexity</text><text class="lg" x="150" y="234" text-anchor="middle">Polynomial degree 0 to 10</text></svg></div>
    <div class="gdstat"><span>Training error <b data-k="tr">0</b></span><span>Test error <b data-k="te">0</b></span><span class="verdict" data-k="v"></span></div>
    <div class="w-ctl"><label class="rng">Model complexity (degree) <b data-k="dv">1</b><input type="range" min="0" max="10" step="1" value="1" data-k="d" aria-label="Polynomial degree"></label></div>
    <div class="note">Dots are the training data. The dashed line is the real pattern. Raise the degree and watch the training error keep falling while the test error turns around.</div>`;
  const sx = x => 20 + (x + 1) / 2 * 360, sy = y => 120 - y * 68, ex = d => 30 + d / 10 * 250, emax = Math.max(...res.map(r => Math.min(r.te, 1.4)), 0.4), ey = v => 210 - Math.min(v, emax) / emax * 185;
  $(".truth", host).setAttribute("d", Array.from({ length: 80 }, (_, i) => { const x = -1 + i / 39.5; return (i ? "L" : "M") + sx(x).toFixed(1) + " " + sy(f(x)).toFixed(1); }).join(""));
  $(".pts-tr", host).innerHTML = tr.map(([x, y]) => `<circle cx="${sx(x).toFixed(1)}" cy="${sy(y).toFixed(1)}" r="4"/>`).join("");
  $(".el.tr", host).setAttribute("d", res.map((r, i) => (i ? "L" : "M") + ex(i).toFixed(1) + " " + ey(r.tr).toFixed(1)).join(""));
  $(".el.te", host).setAttribute("d", res.map((r, i) => (i ? "L" : "M") + ex(i).toFixed(1) + " " + ey(r.te).toFixed(1)).join(""));
  const best = res.reduce((b, r, i) => (r.te < res[b].te ? i : b), 0);
  function paint() {
    const g = res[deg].g, pts = Array.from({ length: 90 }, (_, i) => { const x = -1 + i / 44.5, y = Math.max(-3, Math.min(3, g(x))); return (i ? "L" : "M") + sx(x).toFixed(1) + " " + sy(y).toFixed(1); }).join("");
    $(".fitc", host).setAttribute("d", pts);
    const mk = $(".mk", host); mk.setAttribute("x1", ex(deg)); mk.setAttribute("x2", ex(deg));
    $('[data-k="tr"]', host).textContent = res[deg].tr.toFixed(3); $('[data-k="te"]', host).textContent = res[deg].te > 50 ? "huge" : res[deg].te.toFixed(3); $('[data-k="dv"]', host).textContent = deg;
    const v = $('[data-k="v"]', host), under = deg < best - 1, over = deg > best + 1;
    v.textContent = under ? "Underfitting: too simple, high bias" : over ? "Overfitting: memorising noise, high variance" : "A good balance";
    v.className = "verdict " + (under || over ? "warn" : "ok");
  }
  $('[data-k="d"]', host).addEventListener("input", e => { deg = +e.target.value; paint(); });
  paint();
  return { destroy: () => {} };
});

/* ================================================================= k-means */
Widgets.register("kmeans", (host, props) => {
  const { $, $$, timers, PALETTE } = Widgets, T = timers();
  const r = rng(11), centers = [[110, 70], [300, 90], [200, 190]], pts = [];
  centers.forEach(c => { for (let i = 0; i < 16; i++) pts.push([c[0] + (r() + r() + r() - 1.5) * 70, c[1] + (r() + r() + r() - 1.5) * 60]); });
  let k = 3, seed = 3, cents = [], assign = [], phase = 0, iter = 0, playing = false;
  host.innerHTML = `
    <div class="w-head"><span class="w-stat">Round <b data-k="it">0</b></span><span class="w-stat">Total distance to centres <b data-k="in">0</b></span><span class="sp"></span><span class="verdict" data-k="v"></span></div>
    <svg viewBox="0 0 400 260" class="kmsvg" role="img" aria-label="Points being grouped around moving centres"><g class="links"></g><g class="pts"></g><g class="cts"></g></svg>
    <div class="w-ctl"><button class="primary" data-a="step">Step</button><button data-a="play">Play</button><button data-a="reset">New random start</button><label class="rng">Clusters (k) <b data-k="kv">3</b><input type="range" min="1" max="6" step="1" value="3" data-k="k" aria-label="Number of clusters"></label></div>
    <div class="note" aria-live="polite"></div>`;
  const d2 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), note = $(".note", host);
  function init() { const rr = rng(seed * 7919); const idx = new Set(); while (idx.size < k) idx.add(Math.floor(rr() * pts.length)); cents = [...idx].map(i => pts[i].slice()); assign = pts.map(() => -1); phase = 0; iter = 0; pause(); note.textContent = "The centres start on random points. Each round has two moves: every point joins its nearest centre, then every centre moves to the middle of its points."; paint(); }
  function paint(moved) {
    const col = i => (i < 0 ? "var(--muted)" : PALETTE[i % PALETTE.length]);
    $(".links", host).innerHTML = pts.map((p, i) => (assign[i] >= 0 ? `<line x1="${p[0].toFixed(1)}" y1="${p[1].toFixed(1)}" x2="${cents[assign[i]][0].toFixed(1)}" y2="${cents[assign[i]][1].toFixed(1)}" style="stroke:${col(assign[i])}"/>` : "")).join("");
    $(".pts", host).innerHTML = pts.map((p, i) => `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="4.5" style="fill:${col(assign[i])}"/>`).join("");
    $(".cts", host).innerHTML = cents.map((c, i) => `<path class="cd" transform="translate(${c[0].toFixed(1)} ${c[1].toFixed(1)})" d="M0 -9L9 0L0 9L-9 0Z" style="fill:${col(i)}"/>`).join("");
    const inertia = assign[0] >= 0 ? pts.reduce((a, p, i) => a + d2(p, cents[assign[i]]), 0) : 0;
    $('[data-k="it"]', host).textContent = iter; $('[data-k="in"]', host).textContent = assign[0] >= 0 ? Math.round(inertia) : "-"; $('[data-k="kv"]', host).textContent = k;
  }
  function step() {
    if (phase === 0) {
      const before = assign.join(); assign = pts.map(p => { let b = 0; cents.forEach((c, i) => { if (d2(p, c) < d2(p, cents[b])) b = i; }); return b; }); phase = 1; iter++;
      note.innerHTML = "<b>Assign:</b> each point joined the nearest centre."; paint();
      if (before === assign.join()) { note.innerHTML = "<b>Converged:</b> no point changed group, so the centres will not move again."; $('[data-k="v"]', host).textContent = "Converged"; $('[data-k="v"]', host).className = "verdict ok"; pause(); phase = 0; }
      else $('[data-k="v"]', host).textContent = "";
    } else {
      cents = cents.map((c, i) => { const m = pts.filter((_, j) => assign[j] === i); return m.length ? [m.reduce((a, p) => a + p[0], 0) / m.length, m.reduce((a, p) => a + p[1], 0) / m.length] : c; }); phase = 0;
      note.innerHTML = "<b>Update:</b> each centre moved to the average position of its points."; paint(true);
    }
  }
  const pause = () => { playing = false; T.clear(); const b = $('[data-a="play"]', host); if (b) b.textContent = "Play"; };
  host.addEventListener("click", e => { const a = e.target.dataset.a; if (a === "step") { pause(); step(); } if (a === "play") { if (playing) pause(); else { playing = true; e.target.textContent = "Pause"; step(); T.every(step, 1100); } } if (a === "reset") { seed++; init(); } });
  $('[data-k="k"]', host).addEventListener("input", e => { k = +e.target.value; init(); });
  init();
  return { destroy: () => T.clear() };
});

/* ================================================================= replication lag */
Widgets.register("replication-lag", (host, props) => {
  const { $, $$, esc, timers } = Widgets, T = timers();
  let mode = "async", lag = 1, ver = 0, vals = [0, 0, 0], pending = 0;
  host.innerHTML = `
    <div class="w-head"><div class="segs" role="group" aria-label="Replication mode"><button data-m="async" class="on">Asynchronous</button><button data-m="sync">Synchronous</button></div><span class="sp"></span><label class="rng">Network delay <b data-k="lv">1.0</b>x<input type="range" min="0.2" max="3" step="0.2" value="1" data-k="l" aria-label="Network delay"></label></div>
    <div class="repl"><div class="rnode lead" data-n="0"><b>Leader</b><span class="rv">v0</span></div><div class="rfol"><div class="rnode" data-n="1"><b>Follower 1</b><span class="rv">v0</span></div><div class="rnode" data-n="2"><b>Follower 2</b><span class="rv">v0</span></div></div></div>
    <div class="note" aria-live="polite">Write a new version, then read it back from different machines.</div>
    <div class="w-ctl"><button class="primary" data-a="w">Write a new version</button><button data-a="r0">Read from leader</button><button data-a="r1">Read from follower 1</button><button data-a="r2">Read from follower 2</button></div>`;
  const nodes = $$(".rnode", host), note = $(".note", host), delay = [0, 700, 1700];
  const paint = () => nodes.forEach((n, i) => { $(".rv", n).textContent = "v" + vals[i]; });
  function flash(i) { nodes[i].classList.add("upd"); T.after(() => nodes[i].classList.remove("upd"), 700); }
  function send(i, v, done) {
    const d = delay[i] * lag, pk = document.createElement("i"); pk.className = "rdot2"; $(".repl", host).appendChild(pk);
    const lead = nodes[0].getBoundingClientRect(), to = nodes[i].getBoundingClientRect(), box = $(".repl", host).getBoundingClientRect();
    pk.style.left = (lead.right - box.left) + "px"; pk.style.top = (lead.top - box.top + lead.height / 2) + "px";
    requestAnimationFrame(() => { pk.style.transition = `transform ${d}ms linear`; pk.style.transform = `translate(${to.left - lead.right + 8}px, ${to.top - lead.top + (to.height - lead.height) / 2}px)`; });
    T.after(() => { pk.remove(); vals[i] = Math.max(vals[i], v); paint(); flash(i); done && done(); }, d);
  }
  function write() {
    const v = ++ver; vals[0] = v; paint(); flash(0); let left = 2;
    if (mode === "async") { note.innerHTML = `<b>Write v${v}</b> accepted by the leader and acknowledged straight away. The followers will catch up in a moment.`; send(1, v); send(2, v); }
    else { pending++; note.innerHTML = `<b>Write v${v}</b> is held back: the leader waits until both followers confirm before it acknowledges.`; const fin = () => { if (--left === 0) { pending--; note.innerHTML = `<b>Write v${v}</b> acknowledged after every copy had it. Safe, but the client waited for the slowest follower.`; } }; send(1, v, fin); send(2, v, fin); }
  }
  function read(i) {
    const got = vals[i], stale = got < ver;
    note.innerHTML = `Read from <b>${i === 0 ? "the leader" : "follower " + i}</b>: you get <b>v${got}</b>. ` + (stale ? `<b class="bad">Stale.</b> The latest write is v${ver}. This is replication lag.` : `<b class="ok">Up to date.</b>`);
    nodes[i].classList.add(stale ? "stale" : "fresh"); T.after(() => nodes[i].classList.remove("stale", "fresh"), 900);
  }
  host.addEventListener("click", e => { const m = e.target.closest("[data-m]"), a = e.target.dataset.a; if (m) { mode = m.dataset.m; $$("[data-m]", host).forEach(b => b.classList.toggle("on", b === m)); } if (a === "w") write(); if (a && a[0] === "r") read(+a[1]); });
  $('[data-k="l"]', host).addEventListener("input", e => { lag = +e.target.value; $('[data-k="lv"]', host).textContent = lag.toFixed(1); });
  return { destroy: () => T.clear() };
});

/* ================================================================= B-tree lookup */
Widgets.register("btree-index", (host, props) => {
  const { $, $$, timers } = Widgets, T = timers();
  const leaves = Array.from({ length: 9 }, (_, i) => [3 + i * 9, 6 + i * 9, 9 + i * 9]);          // keys 3..81 step 3
  const mids = [[12, 21], [39, 48], [66, 75]], root = [30, 57];
  let mode = "point";
  host.innerHTML = `
    <div class="w-head"><div class="segs" role="group" aria-label="Query"><button data-m="point" class="on">Find one key</button><button data-m="range">Range scan</button></div><span class="sp"></span>
      <label class="rng"><span data-k="lbl">Key</span><input type="number" min="1" max="85" value="48" data-k="k1" class="num" aria-label="Key"></label><label class="rng" data-k="hiw" hidden>to<input type="number" min="1" max="85" value="63" data-k="k2" class="num" aria-label="Upper key"></label><button class="primary" data-a="go">Search</button></div>
    <svg viewBox="0 0 640 240" class="btsvg" role="img" aria-label="A three level B-tree index"><g class="ln"></g><g class="nd"></g></svg>
    <div class="gdstat"><span>Index page reads <b data-k="ir">0</b></span><span>Full table scan would read <b data-k="fr">27</b> rows</span></div><div class="note" aria-live="polite">The tree has three levels, so any key is at most three page reads away. The table has 27 rows; a real one has millions and the tree only grows one level per few hundred times more rows.</div>`;
  const xr = 320, xm = [110, 320, 530], xl = leaves.map((_, i) => 40 + i * 70);
  const box = (x, y, keys, id, w) => `<g class="bn" data-id="${id}" transform="translate(${x - w / 2} ${y})"><rect width="${w}" height="30" rx="6"/>${keys.map((k, i) => `<text x="${(i + .5) * w / keys.length}" y="19" text-anchor="middle">${k}</text>`).join("")}</g>`;
  $(".ln", host).innerHTML = [0, 1, 2].map(i => `<line x1="${xr}" y1="40" x2="${xm[i]}" y2="95"/>`).join("") + leaves.map((_, i) => `<line x1="${xm[Math.floor(i / 3)]}" y1="125" x2="${xl[i]}" y2="185"/>`).join("") + leaves.slice(0, 8).map((_, i) => `<line class="sib" x1="${xl[i] + 31}" y1="200" x2="${xl[i + 1] - 31}" y2="200"/>`).join("");
  $(".nd", host).innerHTML = box(xr, 10, root, "r", 80) + mids.map((m, i) => box(xm[i], 95, m, "m" + i, 80)).join("") + leaves.map((l, i) => box(xl[i], 185, l, "l" + i, 62)).join("");
  const ids = id => $(`.bn[data-id="${id}"]`, host), clear = () => $$(".bn", host).forEach(n => n.classList.remove("on", "hit", "miss"));
  function search() {
    T.clear(); clear(); const k = +$('[data-k="k1"]', host).value, hi = mode === "range" ? +$('[data-k="k2"]', host).value : k, path = [];
    const m = root[0] > k ? 0 : root[1] > k ? 1 : 2, within = mids[m], l = m * 3 + (within[0] > k ? 0 : within[1] > k ? 1 : 2);
    path.push("r", "m" + m, "l" + l); let reads = 3, li = l; const found = leaves[l].includes(k);
    if (mode === "range") { while (li < 8 && leaves[li][2] < hi) { li++; path.push("l" + li); reads++; } }
    path.forEach((id, i) => T.after(() => { ids(id).classList.add("on"); $('[data-k="ir"]', host).textContent = Math.min(i + 1, path.length); }, i * 520));
    T.after(() => { const n = $(".note", host), last = ids(path[path.length - 1]); if (mode === "point") { last.classList.add(found ? "hit" : "miss"); n.innerHTML = found ? `Found <b>${k}</b> after <b>${reads}</b> page reads: root, middle, leaf. A full scan would have read up to 27 rows.` : `<b>${k}</b> is not in the table. The tree still answered in ${reads} page reads.`; } else { n.innerHTML = `Range scan: the tree found the first leaf in 3 reads, then followed the links between leaves. That is why B-trees are good at <b>BETWEEN</b> and <b>ORDER BY</b>, not only equality.`; } }, path.length * 520);
    $('[data-k="ir"]', host).textContent = 0;
  }
  host.addEventListener("click", e => { const mm = e.target.closest("[data-m]"), a = e.target.dataset.a; if (mm) { mode = mm.dataset.m; $$("[data-m]", host).forEach(b => b.classList.toggle("on", b === mm)); $('[data-k="hiw"]', host).hidden = mode === "point"; $('[data-k="lbl"]', host).textContent = mode === "point" ? "Key" : "From"; clear(); } if (a === "go") search(); });
  return { destroy: () => T.clear() };
});

/* ================================================================= queue backlog */
Widgets.register("queue-backlog", (host, props) => {
  const { $, $$, timers, whenVisible, reduced } = Widgets, T = timers();
  const PER = 4;                                 // messages one worker handles per second
  let rate = 10, workers = 2, depth = 0, hist = [], off = null, t = 0;
  host.innerHTML = `
    <div class="qbrow"><div class="qbcol"><b>Producers</b><span class="big" data-k="pr">10</span><small>messages per second</small></div><div class="qbq"><div class="qbfill"><i></i></div><div class="qbl"><span>Queue depth <b data-k="d">0</b></span><span>Wait for a new message <b data-k="w">0 s</b></span></div></div><div class="qbcol"><b>Workers</b><span class="big" data-k="wr">2</span><small>handling <span data-k="cap">8</span> per second</small></div></div>
    <svg viewBox="0 0 600 90" class="qbspark" role="img" aria-label="Queue depth over time"><path class="el te" d=""/><text class="lg" x="4" y="12">Depth over the last minute</text></svg>
    <div class="note" aria-live="polite"></div>
    <div class="w-ctl"><label class="rng">Incoming <b data-k="rv">10</b>/s<input type="range" min="0" max="40" step="1" value="10" data-k="r" aria-label="Incoming rate"></label><label class="rng">Workers <b data-k="wv">2</b><input type="range" min="1" max="10" step="1" value="2" data-k="w" aria-label="Workers"></label><button data-a="burst">Burst of 100</button><button data-a="clr">Empty queue</button></div>`;
  const spark = () => { const m = Math.max(50, ...hist); $(".el", host).setAttribute("d", hist.map((v, i) => (i ? "L" : "M") + (i * 10).toFixed(0) + " " + (80 - v / m * 62).toFixed(1)).join("")); };
  function paint() {
    const cap = workers * PER, wait = cap ? depth / cap : 0;
    $('[data-k="d"]', host).textContent = Math.round(depth); $('[data-k="w"]', host).textContent = wait < 1 ? "under 1 s" : wait > 3600 ? "hours" : Math.round(wait) + " s";
    $(".qbfill i", host).style.height = Math.min(100, depth / 2) + "%"; $('[data-k="cap"]', host).textContent = cap; $('[data-k="pr"]', host).textContent = rate; $('[data-k="wr"]', host).textContent = workers;
    const n = $(".note", host);
    n.innerHTML = rate > cap ? `<b class="bad">Falling behind.</b> ${rate} arrive each second but workers clear only ${cap}. The queue grows by ${rate - cap} a second, and so does the delay users feel. Add workers or slow the producers.` : depth > 5 ? `<b class="ok">Catching up.</b> Workers clear ${cap - rate} more per second than arrive, so the backlog drains.` : `<b class="ok">Keeping up.</b> The queue is nearly empty. Queues are for absorbing bursts, not for hiding a rate that is too high.`;
  }
  function tick() { depth = Math.max(0, depth + rate * 0.5 - workers * PER * 0.5); if (++t % 2 === 0) { hist.push(depth); if (hist.length > 60) hist.shift(); spark(); } paint(); }
  host.addEventListener("click", e => { const a = e.target.dataset.a; if (a === "burst") { depth += 100; paint(); } if (a === "clr") { depth = 0; hist = []; paint(); spark(); } });
  $('[data-k="r"]', host).addEventListener("input", e => { rate = +e.target.value; $('[data-k="rv"]', host).textContent = rate; paint(); });
  $('[data-k="w"]', host).addEventListener("input", e => { workers = +e.target.value; $('[data-k="wv"]', host).textContent = workers; paint(); });
  off = whenVisible(host, vis => { T.clear(); if (vis) T.every(tick, 500); });
  paint();
  return { destroy: () => { T.clear(); off && off(); } };
});

/* ================================================================= hash table */
Widgets.register("hash-table", (host, props) => {
  const { $, $$, esc, timers } = Widgets, T = timers();
  const WORDS = ["apple", "mango", "grape", "lemon", "peach", "plum", "kiwi", "pear", "melon", "berry", "cherry", "fig", "lime", "date", "guava"];
  let size = 4, table = [], count = 0, good = true, next = 0;
  const hash = s => { if (!good) return [...s].reduce((a, c) => a + c.charCodeAt(0), 0); let h = 2166136261; for (const c of s) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619) >>> 0; } return h; };
  host.innerHTML = `
    <div class="w-head"><div class="segs" role="group" aria-label="Hash function"><button data-h="good" class="on">Good hash</button><button data-h="bad">Weak hash (sum of letters)</button></div><span class="sp"></span><span class="w-stat">Items <b data-k="n">0</b></span><span class="w-stat">Buckets <b data-k="s">4</b></span><span class="w-stat">Load factor <b data-k="lf">0</b></span><span class="w-stat">Longest chain <b data-k="lc">0</b></span></div>
    <div class="htb"></div><div class="note" aria-live="polite">Insert a key. The hash function picks a bucket; keys that land in the same bucket form a chain. The table doubles when it gets more than 75% full.</div>
    <div class="w-ctl"><input type="text" data-k="in" maxlength="12" placeholder="type a key" aria-label="Key to insert"><button class="primary" data-a="add">Insert</button><button data-a="rand">Insert next fruit</button><button data-a="clr">Reset</button></div>`;
  const note = $(".note", host), reset = () => { size = 4; table = Array.from({ length: size }, () => []); count = 0; next = 0; paint(); note.textContent = "Insert a key. The hash function picks a bucket; keys that land in the same bucket form a chain. The table doubles when it gets more than 75% full."; };
  function paint(hot) {
    $(".htb", host).innerHTML = table.map((ch, i) => `<div class="hrow ${hot === i ? "hot" : ""}"><span class="hidx">${i}</span><div class="hch">${ch.map((k, j) => `<span class="hk ${hot === i && j === ch.length - 1 ? "new" : ""}">${esc(k)}</span>`).join("")}</div></div>`).join("");
    $('[data-k="n"]', host).textContent = count; $('[data-k="s"]', host).textContent = size; $('[data-k="lf"]', host).textContent = (count / size).toFixed(2); $('[data-k="lc"]', host).textContent = Math.max(0, ...table.map(c => c.length));
  }
  function insert(k) {
    k = k.trim(); if (!k) return; if (table.some(c => c.includes(k))) { note.innerHTML = `<b>${esc(k)}</b> is already in the table. Inserting a key that exists replaces its value and adds nothing.`; return; }
    const b = hash(k) % size; table[b].push(k); count++; paint(b); const coll = table[b].length > 1;
    note.innerHTML = `hash(<b>${esc(k)}</b>) mod ${size} = <b>${b}</b>. ` + (coll ? `<b class="bad">Collision</b>: bucket ${b} already held ${table[b].length - 1}, so the key joins the chain and lookups there now take ${table[b].length} steps.` : "The bucket was empty, so a lookup is a single step.");
    if (count / size > 0.75) T.after(grow, 900);
  }
  function grow() {
    if (count / size <= 0.75) return;   // an earlier resize already made room
    const all = table.flat(); size *= 2; table = Array.from({ length: size }, () => []); all.forEach(k => table[hash(k) % size].push(k)); paint();
    note.innerHTML = `<b>Resize.</b> The load factor passed 0.75, so the table doubled to ${size} buckets and every key was hashed again. One slow insert now keeps the average insert fast.`;
  }
  host.addEventListener("click", e => { const a = e.target.dataset.a, h = e.target.closest("[data-h]"); if (h) { good = h.dataset.h === "good"; $$("[data-h]", host).forEach(b => b.classList.toggle("on", b === h)); reset(); } if (a === "add") { const i = $('[data-k="in"]', host); insert(i.value); i.value = ""; i.focus(); } if (a === "rand") insert(WORDS[next++ % WORDS.length] + (next > WORDS.length ? Math.floor(next / WORDS.length) : "")); if (a === "clr") reset(); });
  $('[data-k="in"]', host).addEventListener("keydown", e => { if (e.key === "Enter") { insert(e.target.value); e.target.value = ""; } });
  reset();
  return { destroy: () => T.clear() };
});

/* ================================================================= sorting */
Widgets.register("sorting", (host, props) => {
  const { $, $$, timers } = Widgets, T = timers();
  const INFO = {
    bubble: ["Bubble sort", "O(n^2)", "O(1)", "Yes", "Swaps neighbours that are out of order. Simple, rarely the right choice."],
    insertion: ["Insertion sort", "O(n^2)", "O(1)", "Yes", "Grows a sorted prefix. Fast on nearly sorted data, which is why real libraries use it for small pieces."],
    selection: ["Selection sort", "O(n^2)", "O(1)", "No", "Finds the smallest and puts it first. Few swaps, always many comparisons."],
    merge: ["Merge sort", "O(n log n)", "O(n)", "Yes", "Split in halves, sort each, merge. Reliable speed, needs extra memory."],
    quick: ["Quick sort", "O(n log n) average, O(n^2) worst", "O(log n)", "No", "Partition around a pivot, then sort each side. Fast in practice; a bad pivot is the worst case."],
  };
  let algo = "bubble", frames = [], fi = 0, arr = [], playing = false;
  host.innerHTML = `
    <div class="w-head"><div class="segs" role="group" aria-label="Algorithm">${Object.entries(INFO).map(([k, v], i) => `<button data-s="${k}" class="${i ? "" : "on"}">${v[0].replace(" sort", "")}</button>`).join("")}</div><span class="sp"></span><span class="w-stat">Comparisons <b data-k="c">0</b></span><span class="w-stat">Writes <b data-k="w">0</b></span></div>
    <div class="bars" role="img" aria-label="Bars being sorted"></div>
    <div class="srow muted small"><span>Time <b data-k="t"></b></span><span>Extra space <b data-k="sp"></b></span><span>Stable <b data-k="st"></b></span></div><div class="note" aria-live="polite"></div>
    <div class="w-ctl"><button data-a="step">Step</button><button class="primary" data-a="play">Play</button><button data-a="shuf">Shuffle</button><label class="rng">Speed<input type="range" min="1" max="8" value="4" data-k="sp" aria-label="Speed"></label></div>`;
  const N = 16, shuffle = () => { const r = rng(Date.now()); arr = Array.from({ length: N }, (_, i) => i + 1); for (let i = N - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [arr[i], arr[j]] = [arr[j], arr[i]]; } };
  function record() {
    const a = arr.slice(), F = [{ a: a.slice(), hl: [], c: 0, w: 0 }]; let c = 0, w = 0;
    const snap = (hl, kind) => F.push({ a: a.slice(), hl, c, w, kind });
    const cmp = (i, j) => { c++; snap([i, j], "cmp"); }, swap = (i, j) => { [a[i], a[j]] = [a[j], a[i]]; w += 2; snap([i, j], "swap"); };
    if (algo === "bubble") { for (let i = 0; i < N - 1; i++) for (let j = 0; j < N - 1 - i; j++) { cmp(j, j + 1); if (a[j] > a[j + 1]) swap(j, j + 1); } }
    else if (algo === "insertion") { for (let i = 1; i < N; i++) for (let j = i; j > 0; j--) { cmp(j - 1, j); if (a[j - 1] > a[j]) swap(j - 1, j); else break; } }
    else if (algo === "selection") { for (let i = 0; i < N - 1; i++) { let m = i; for (let j = i + 1; j < N; j++) { cmp(m, j); if (a[j] < a[m]) m = j; } if (m !== i) swap(i, m); } }
    else if (algo === "quick") { const qs = (lo, hi) => { if (lo >= hi) return; const p = a[hi]; let s = lo; for (let j = lo; j < hi; j++) { cmp(j, hi); if (a[j] < p) { if (s !== j) swap(s, j); s++; } } if (s !== hi) swap(s, hi); qs(lo, s - 1); qs(s + 1, hi); }; qs(0, N - 1); }
    else { const ms = (lo, hi) => { if (hi - lo < 1) return; const mid = (lo + hi) >> 1; ms(lo, mid); ms(mid + 1, hi); const L = a.slice(lo, mid + 1), R = a.slice(mid + 1, hi + 1); let i = 0, j = 0, k = lo; while (i < L.length && j < R.length) { c++; snap([lo + i, mid + 1 + j], "cmp"); a[k] = L[i] <= R[j] ? L[i++] : R[j++]; w++; snap([k], "swap"); k++; } while (i < L.length) { a[k] = L[i++]; w++; snap([k], "swap"); k++; } while (j < R.length) { a[k] = R[j++]; w++; snap([k], "swap"); k++; } }; ms(0, N - 1); }
    F.push({ a: a.slice(), hl: [], c, w, kind: "done" }); frames = F; fi = 0;
  }
  function paint() {
    const f = frames[fi]; $(".bars", host).innerHTML = f.a.map((v, i) => `<i class="${f.hl.includes(i) ? f.kind : ""} ${f.kind === "done" ? "ok" : ""}" style="height:${v / N * 100}%"><b>${v}</b></i>`).join("");
    $('[data-k="c"]', host).textContent = f.c; $('[data-k="w"]', host).textContent = f.w;
    $(".note", host).innerHTML = f.kind === "done" ? `<b class="ok">Sorted</b> with ${f.c} comparisons and ${f.w} writes. ${INFO[algo][4]}` : `${INFO[algo][4]}`;
  }
  const setAlgo = () => { const i = INFO[algo]; $('[data-k="t"]', host).textContent = i[1]; $('[data-k="sp"]', host).textContent = i[2]; $('[data-k="st"]', host).textContent = i[3]; };
  function pause() { playing = false; T.clear(); const b = $('[data-a="play"]', host); if (b) b.textContent = "Play"; }
  const adv = () => { if (fi < frames.length - 1) { fi++; paint(); } if (fi >= frames.length - 1) pause(); };
  const speed = () => 520 - $('input[data-k="sp"]', host).value * 60;
  const rebuild = () => { pause(); record(); setAlgo(); paint(); };
  host.addEventListener("click", e => {
    const s = e.target.closest("[data-s]"), a = e.target.dataset.a;
    if (s) { algo = s.dataset.s; $$("[data-s]", host).forEach(b => b.classList.toggle("on", b === s)); rebuild(); }
    if (a === "step") { pause(); adv(); } if (a === "shuf") { shuffle(); rebuild(); }
    if (a === "play") { if (playing) pause(); else { if (fi >= frames.length - 1) { fi = 0; } playing = true; e.target.textContent = "Pause"; T.every(adv, speed()); } }
  });
  $('input[data-k="sp"]', host).addEventListener("input", () => { if (playing) { T.clear(); T.every(adv, speed()); } });
  shuffle(); rebuild();
  return { destroy: () => T.clear() };
});
