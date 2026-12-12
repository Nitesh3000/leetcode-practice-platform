"use strict";
/* AI and ML explainers. Plain maths only; everything runs in the page. */

/* ================================================================= gradient descent */
Widgets.register("gradient-descent", (host, props) => {
  const { $, $$, timers, reduced, whenVisible } = Widgets, T = timers();
  const SURF = {
    bowl: { f: x => x * x, g: x => 2 * x, x0: -4, y0: 0, y1: 25, name: "Smooth bowl" },
    bumpy: { f: x => 0.12 * x * x + 1.4 * Math.sin(1.7 * x), g: x => 0.24 * x + 2.38 * Math.cos(1.7 * x), x0: 4.2, y0: -2, y1: 5.2, name: "Bumpy surface" },
  };
  let surf = "bowl", lr = 0.1, mom = false, x = SURF.bowl.x0, v = 0, it = 0, trail = [], playing = false, over = false;
  const W = 520, H = 250, PX = 36, sx = X => PX + (X + 5) / 10 * (W - 2 * PX);
  const sy = Y => { const s = SURF[surf]; return H - 28 - (Y - s.y0) / (s.y1 - s.y0) * (H - 56); };
  host.innerHTML = `
    <div class="w-head"><div class="segs" role="group" aria-label="Surface"><button data-s="bowl" class="on">Smooth bowl</button><button data-s="bumpy">Bumpy surface</button></div><span class="sp"></span><label class="chk"><input type="checkbox" data-k="mom"> Momentum</label></div>
    <svg viewBox="0 0 ${W} ${H}" class="gdsvg" role="img" aria-label="A loss curve with a ball rolling down it"><path class="curve" d=""/><g class="trail"></g><line class="tan" x1="0" y1="0" x2="0" y2="0"/><circle class="ball" r="8" cx="0" cy="0"/><text class="lossl" x="${W - 12}" y="22" text-anchor="end"></text></svg>
    <div class="gdstat"><span>Step <b data-k="it">0</b></span><span>Loss <b data-k="loss">0</b></span><span class="verdict" data-k="verdict"></span></div>
    <div class="w-ctl"><button data-a="step">Step</button><button class="primary" data-a="play">Play</button><button data-a="reset">Reset</button>
      <label class="rng">Learning rate <b data-k="lrv">0.10</b><input type="range" min="0.01" max="1.1" step="0.01" value="0.1" data-k="lr" aria-label="Learning rate"></label></div>`;
  const ball = $(".ball", host), tan = $(".tan", host);
  function curve() {
    const s = SURF[surf]; let d = ""; for (let i = 0; i <= 200; i++) { const X = -5 + i / 20; d += (i ? "L" : "M") + sx(X).toFixed(1) + " " + sy(s.f(X)).toFixed(1); } $(".curve", host).setAttribute("d", d);
  }
  function verdict() {
    if (over) return ["Diverged: the steps got bigger and bigger.", "bad"];
    const s = SURF[surf]; if (Math.abs(s.g(x)) < 0.02 && it > 0) return ["Converged: the slope is almost flat.", "ok"];
    if (surf === "bowl") { const k = Math.abs(1 - 2 * lr); if (lr > 1) return ["Learning rate too high: it overshoots and diverges.", "bad"]; if (Math.abs(lr - 1) < 0.015) return ["It bounces between two points forever.", "warn"]; if (lr < 0.05) return ["Safe but slow.", "warn"]; }
    return ["Rolling downhill.", ""];
  }
  function paint() {
    const s = SURF[surf], X = Math.max(-5, Math.min(5, x)), Y = s.f(X), cx = sx(X), cy = sy(Y), len = 46;
    ball.setAttribute("cx", cx); ball.setAttribute("cy", cy);
    const dx = sx(X + 0.01) - sx(X), dy = sy(s.f(X + 0.01)) - sy(Y), m = Math.hypot(dx, dy) || 1;
    tan.setAttribute("x1", cx - dx / m * len); tan.setAttribute("y1", cy - dy / m * len); tan.setAttribute("x2", cx + dx / m * len); tan.setAttribute("y2", cy + dy / m * len);
    $(".trail", host).innerHTML = trail.slice(-24).map((p, i, a) => `<circle cx="${sx(Math.max(-5, Math.min(5, p))).toFixed(1)}" cy="${sy(s.f(Math.max(-5, Math.min(5, p)))).toFixed(1)}" r="3.5" style="opacity:${((i + 1) / a.length * 0.7).toFixed(2)}"/>`).join("");
    $('[data-k="it"]', host).textContent = it; $('[data-k="loss"]', host).textContent = Number.isFinite(Y) ? Y.toFixed(2) : "huge";
    const [t, c] = verdict(); const el = $('[data-k="verdict"]', host); el.textContent = t; el.className = "verdict " + c;
  }
  function step() {
    if (over) return; const s = SURF[surf];
    trail.push(x); v = mom ? 0.9 * v + s.g(x) : s.g(x); x -= lr * v; it++;
    if (!Number.isFinite(x) || Math.abs(x) > 40) { over = true; x = Math.sign(x || 1) * 5; pause(); }
    paint(); if (Math.abs(s.g(x)) < 0.02 || it >= 300) pause();
  }
  function reset() { pause(); const s = SURF[surf]; x = s.x0; v = 0; it = 0; trail = []; over = false; curve(); paint(); }
  function play() { if (over || it >= 300) reset(); playing = true; $('[data-a="play"]', host).textContent = "Pause"; T.every(step, 220); }
  function pause() { playing = false; T.clear(); const b = $('[data-a="play"]', host); if (b) b.textContent = "Play"; }
  host.addEventListener("click", e => {
    const s = e.target.closest("[data-s]"), a = e.target.dataset.a;
    if (s) { surf = s.dataset.s; $$("[data-s]", host).forEach(b => b.classList.toggle("on", b === s)); reset(); }
    if (a === "step") { pause(); step(); } if (a === "play") (playing ? pause() : play()); if (a === "reset") reset();
  });
  $('[data-k="lr"]', host).addEventListener("input", e => { lr = +e.target.value; $('[data-k="lrv"]', host).textContent = lr.toFixed(2); paint(); });
  $('[data-k="mom"]', host).addEventListener("change", e => { mom = e.target.checked; reset(); });
  reset();
  return { destroy: () => T.clear() };
});

/* ================================================================= softmax, temperature, top-k, top-p */
Widgets.register("softmax-temp", (host, props) => {
  const { $, $$, esc, timers, reduced } = Widgets, T = timers();
  const toks = props.tokens || ["the", "a", "cat", "dog", "banana"], logits = props.logits || [3.2, 2.4, 1.6, 1.0, -0.6];
  let temp = 1, k = toks.length, p = 1, counts = toks.map(() => 0), total = 0, last = -1;
  host.innerHTML = `
    <div class="w-head"><span class="muted small">Next-word scores from a language model, turned into probabilities</span></div>
    <div class="sm">${toks.map((t, i) => `<div class="smrow" data-i="${i}"><span class="smt mono">${esc(t)}</span><div class="smbar"><i></i></div><b class="smp">0%</b><div class="smc" title="Times sampled"><i></i></div></div>`).join("")}</div>
    <div class="smstrip" aria-hidden="true"><div class="smsegs"></div><i class="smpin"></i></div>
    <div class="note" aria-live="polite"></div>
    <div class="w-ctl smctl">
      <label class="rng">Temperature <b data-k="tv">1.0</b><input type="range" min="0.1" max="2.5" step="0.1" value="1" data-k="t" aria-label="Temperature"></label>
      <label class="rng">Top-k <b data-k="kv">${toks.length}</b><input type="range" min="1" max="${toks.length}" step="1" value="${toks.length}" data-k="k" aria-label="Top-k"></label>
      <label class="rng">Top-p <b data-k="pv">1.00</b><input type="range" min="0.1" max="1" step="0.05" value="1" data-k="p" aria-label="Top-p"></label>
      <button class="primary" data-a="one">Sample a word</button><button data-a="many">Sample 50</button><button data-a="clr">Clear tally</button></div>`;
  const rows = $$(".smrow", host), note = $(".note", host);
  function dist() {
    const z = logits.map(l => l / temp), m = Math.max(...z), e = z.map(v => Math.exp(v - m)), s = e.reduce((a, b) => a + b, 0), pr = e.map(v => v / s);
    const order = pr.map((v, i) => i).sort((a, b) => pr[b] - pr[a]); const keep = new Set(); let cum = 0;
    for (const i of order) { if (keep.size >= k) break; keep.add(i); cum += pr[i]; if (cum >= p) break; }
    const kept = [...keep].reduce((a, i) => a + pr[i], 0);
    return { pr, keep, final: pr.map((v, i) => (keep.has(i) ? v / kept : 0)) };
  }
  function paint() {
    const d = dist(); const max = Math.max(...counts, 1);
    rows.forEach((r, i) => {
      r.classList.toggle("out", !d.keep.has(i)); r.classList.toggle("last", i === last);
      $(".smbar i", r).style.width = (d.final[i] * 100).toFixed(1) + "%"; $(".smp", r).textContent = (d.final[i] * 100).toFixed(d.final[i] > 0 && d.final[i] < 0.1 ? 1 : 0) + "%";
      $(".smc i", r).style.width = counts[i] / max * 100 + "%";
    });
    let acc = 0; $(".smsegs", host).innerHTML = d.final.map((v, i) => { const s = `<i style="left:${acc * 100}%;width:${v * 100}%;background:var(--chart${i % 5})" title="${esc(toks[i])}"></i>`; acc += v; return v > 0 ? s : ""; }).join("");
    note.innerHTML = temp < 0.4 ? "Low temperature: the top word takes almost everything, so output is predictable." : temp > 1.6 ? "High temperature: unlikely words get a real chance, so output gets creative and error-prone." : "Raise or lower the temperature to flatten or sharpen the bars. Top-k and top-p cut off the long tail.";
    return d;
  }
  function sample(animate) {
    const d = paint(); let r = Math.random(), acc = 0, pick = toks.length - 1;
    for (let i = 0; i < toks.length; i++) { acc += d.final[i]; if (r < acc) { pick = i; break; } }
    counts[pick]++; total++; last = pick;
    const pin = $(".smpin", host); if (animate && !reduced()) { pin.style.opacity = 1; pin.style.left = (r * 100).toFixed(1) + "%"; T.after(() => { pin.style.opacity = 0; }, 900); }
    paint();
  }
  host.addEventListener("click", e => { const a = e.target.dataset.a; if (a === "one") sample(true); if (a === "many") for (let i = 0; i < 50; i++) sample(false); if (a === "clr") { counts = toks.map(() => 0); last = -1; paint(); } });
  $('[data-k="t"]', host).addEventListener("input", e => { temp = +e.target.value; $('[data-k="tv"]', host).textContent = temp.toFixed(1); paint(); });
  $('[data-k="k"]', host).addEventListener("input", e => { k = +e.target.value; $('[data-k="kv"]', host).textContent = k; paint(); });
  $('[data-k="p"]', host).addEventListener("input", e => { p = +e.target.value; $('[data-k="pv"]', host).textContent = p.toFixed(2); paint(); });
  paint();
  return { destroy: () => T.clear() };
});

/* ================================================================= byte-pair encoding */
Widgets.register("bpe-merge", (host, props) => {
  const { $, $$, esc, timers, reduced } = Widgets, T = timers();
  const corpus = props.corpus || { low: 5, lower: 2, newest: 6, widest: 3 };
  const fresh = () => Object.entries(corpus).map(([w, n]) => ({ w, n, t: [...w, "_"] }));
  let words = fresh(), merges = [], hl = null, auto = false;
  host.innerHTML = `
    <div class="w-head"><span class="muted small">Start with single letters. Repeatedly merge the most common neighbouring pair into one token. "_" marks the end of a word.</span></div>
    <div class="bpe"><div class="bpew"></div><div class="bpeside"><h4>Most common pairs</h4><div class="pairs"></div><h4>Merges so far</h4><ol class="mlist"></ol><div class="muted small">Vocabulary: <b data-k="v">0</b> tokens</div></div></div>
    <div class="w-ctl"><button class="primary" data-a="next">Merge next pair</button><button data-a="auto">Auto</button><button data-a="reset">Reset</button></div>`;
  const pairCounts = () => { const m = new Map(); words.forEach(({ t, n }) => { for (let i = 0; i < t.length - 1; i++) { const k = t[i] + "\u0001" + t[i + 1]; m.set(k, (m.get(k) || 0) + n); } }); return [...m.entries()].sort((a, b) => b[1] - a[1]); };
  function paint() {
    const pc = pairCounts(), top = pc[0] ? pc[0][0].split("\u0001") : null;
    $(".bpew", host).innerHTML = words.map(({ w, n, t }) => `<div class="bw"><span class="muted small bwn">${esc(w)} × ${n}</span><div class="bt">${t.map((s, i) => `<span class="tok ${hl && t[i] === hl[0] && t[i + 1] === hl[1] ? "hl" : ""} ${hl && i > 0 && t[i - 1] === hl[0] && t[i] === hl[1] ? "hl" : ""} ${s.length > 1 ? "multi" : ""}">${esc(s)}</span>`).join("")}</div></div>`).join("");
    $(".pairs", host).innerHTML = pc.slice(0, 5).map(([k, c], i) => { const [a, b] = k.split("\u0001"); return `<div class="pr ${i === 0 ? "top" : ""}"><span class="mono">${esc(a)} ${esc(b)}</span><b>${c}</b></div>`; }).join("") || '<div class="muted small">Nothing left to merge.</div>';
    $(".mlist", host).innerHTML = merges.map(([a, b]) => `<li><span class="mono">${esc(a)}</span> + <span class="mono">${esc(b)}</span> becomes <span class="mono tok multi">${esc(a + b)}</span></li>`).join("");
    const vocab = new Set(); words.forEach(x => x.t.forEach(s => vocab.add(s))); $('[data-k="v"]', host).textContent = vocab.size;
    $('[data-a="next"]', host).disabled = !top;
    return top;
  }
  function next() {
    const top = paint(); if (!top) { stop(); return; }
    hl = top; paint();
    T.after(() => {
      words.forEach(x => { const out = []; for (let i = 0; i < x.t.length; i++) { if (i < x.t.length - 1 && x.t[i] === top[0] && x.t[i + 1] === top[1]) { out.push(top[0] + top[1]); i++; } else out.push(x.t[i]); } x.t = out; });
      merges.push(top); hl = null; paint();
    }, reduced() ? 0 : 650);
  }
  function stop() { auto = false; T.clear(); $('[data-a="auto"]', host).textContent = "Auto"; }
  host.addEventListener("click", e => {
    const a = e.target.dataset.a;
    if (a === "next") { stop(); next(); }
    if (a === "auto") { if (auto) { stop(); return; } auto = true; $('[data-a="auto"]', host).textContent = "Stop"; next(); T.every(() => (pairCounts().length ? next() : stop()), 1500); }
    if (a === "reset") { stop(); words = fresh(); merges = []; hl = null; paint(); }
  });
  paint();
  return { destroy: () => T.clear() };
});

/* ================================================================= embeddings */
Widgets.register("embedding-space", (host, props) => {
  const { $, $$, esc } = Widgets;
  const O = [210, 160], GROUP = { animals: 0, fruit: 1, vehicles: 2 };
  const WORDS = [
    ["cat", "animals", 66, -26, 0], ["dog", "animals", 108, -62], ["horse", "animals", 150, -44], ["lion", "animals", 78, -104], ["elephant", "animals", 188, -112],
    ["apple", "fruit", -92, -34], ["banana", "fruit", -138, -66], ["mango", "fruit", -78, -92], ["grape", "fruit", -132, -14],
    ["car", "vehicles", -40, 80], ["bus", "vehicles", 16, 112], ["train", "vehicles", 70, 76], ["bike", "vehicles", -96, 108],
  ];
  let metric = "cos", q = [92, -52];
  host.innerHTML = `
    <div class="w-head"><div class="segs" role="group" aria-label="Distance"><button data-m="cos" class="on">Cosine similarity</button><button data-m="euc">Euclidean distance</button></div><span class="sp"></span><span class="muted small">Drag the diamond or click a word</span></div>
    <div class="emb"><svg viewBox="0 0 420 320" class="embsvg" role="img" aria-label="Words placed in a two-dimensional embedding space"><line class="axis" x1="0" y1="160" x2="420" y2="160"/><line class="axis" x1="210" y1="0" x2="210" y2="320"/><g class="links"></g><g class="pts"></g><path class="qd" d="M0 -9L9 0L0 9L-9 0Z"/></svg>
      <div class="embside"><h4>Nearest to the query</h4><div class="nn"></div><p class="muted small embnote"></p></div></div>`;
  const svg = $(".embsvg", host), qd = $(".qd", host);
  const vec = w => [w[2], w[3]], cos = (a, b) => (a[0] * b[0] + a[1] * b[1]) / ((Math.hypot(a[0], a[1]) * Math.hypot(b[0], b[1])) || 1), euc = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  function paint() {
    const sc = WORDS.map(w => ({ w, s: metric === "cos" ? cos(q, vec(w)) : -euc(q, vec(w)) })).sort((a, b) => b.s - a.s), top = sc.slice(0, 3), set = new Set(top.map(t => t.w[0]));
    $(".pts", host).innerHTML = WORDS.map(w => `<g class="pt g${GROUP[w[1]]} ${set.has(w[0]) ? "near" : ""}" data-w="${w[0]}" transform="translate(${O[0] + w[2]} ${O[1] + w[3]})"><circle r="6"/><text y="-11" text-anchor="middle">${w[0]}</text></g>`).join("");
    $(".links", host).innerHTML = top.map(t => `<line x1="${O[0] + q[0]}" y1="${O[1] + q[1]}" x2="${O[0] + t.w[2]}" y2="${O[1] + t.w[3]}"/>`).join("") + (metric === "cos" ? `<line class="ray" x1="${O[0]}" y1="${O[1]}" x2="${O[0] + q[0] * 2.2}" y2="${O[1] + q[1] * 2.2}"/>` : "");
    qd.setAttribute("transform", `translate(${O[0] + q[0]} ${O[1] + q[1]})`);
    $(".nn", host).innerHTML = top.map(t => { const v = metric === "cos" ? t.s : euc(q, vec(t.w)); return `<div class="nnr"><span>${esc(t.w[0])}</span><div class="bar"><i style="width:${metric === "cos" ? Math.max(0, v) * 100 : Math.max(4, 100 - v / 2.6)}%"></i></div><b>${metric === "cos" ? v.toFixed(2) : Math.round(v)}</b></div>`; }).join("");
    $(".embnote", host).textContent = metric === "cos" ? "Cosine similarity compares direction only. Anything pointing the same way as the query scores near 1, however far from the centre it sits. Elephant is a long vector, but it still points the same way as the other animals." : "Euclidean distance compares positions. Short vectors near the centre now look close to everything, and long vectors such as elephant look far away even when they mean something similar.";
  }
  const toSvg = e => { const r = svg.getBoundingClientRect(), s = 420 / r.width; return [(e.clientX - r.left) * s - O[0], (e.clientY - r.top) * s - O[1]]; };
  let drag = false;
  qd.addEventListener("pointerdown", e => { drag = true; qd.setPointerCapture(e.pointerId); e.preventDefault(); });
  qd.addEventListener("pointermove", e => { if (!drag) return; const p = toSvg(e); q = [Math.max(-200, Math.min(200, p[0])), Math.max(-150, Math.min(150, p[1]))]; paint(); });
  qd.addEventListener("pointerup", () => { drag = false; });
  svg.addEventListener("click", e => { const g = e.target.closest(".pt"); if (g) { const w = WORDS.find(x => x[0] === g.dataset.w); q = [w[2] * 0.7, w[3] * 0.7]; paint(); } });
  host.addEventListener("click", e => { const m = e.target.closest("[data-m]"); if (m) { metric = m.dataset.m; $$("[data-m]", host).forEach(b => b.classList.toggle("on", b === m)); paint(); } });
  paint();
  return { destroy: () => {} };
});
