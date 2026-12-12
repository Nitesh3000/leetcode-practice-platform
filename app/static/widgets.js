"use strict";
/* Interactive, animated explainers for the Learn section. Each widget is registered by name; lesson files refer to them with {"type":"widget","name":...}. */

const Widgets = (() => {
  const reg = {};
  const reduced = () => !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);

  /** timers that are all cleared together when the page changes */
  function timers() {
    const ids = [];
    return {
      every(fn, ms) { const id = setInterval(fn, ms); ids.push(["i", id]); return id; },
      after(fn, ms) { const id = setTimeout(fn, ms); ids.push(["t", id]); return id; },
      clear() { ids.forEach(([k, id]) => (k === "i" ? clearInterval(id) : clearTimeout(id))); ids.length = 0; },
    };
  }
  /** call `on(true/false)` as the widget scrolls into and out of view, so nothing animates off screen */
  function whenVisible(host, on) {
    if (!("IntersectionObserver" in window)) { on(true); return () => {}; }
    const o = new IntersectionObserver(es => es.forEach(e => on(e.isIntersecting)), { threshold: 0.25 });
    o.observe(host); return () => o.disconnect();
  }
  const $ = (s, el) => el.querySelector(s), $$ = (s, el) => [...el.querySelectorAll(s)];
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const PALETTE = ["var(--accent)", "var(--ok)", "var(--warn)", "var(--orange)", "var(--purple)", "var(--bad)"];

  function register(name, factory) { reg[name] = factory; }
  function mount(name, host, props) {
    if (!reg[name]) throw new Error("unknown widget " + name);
    host.classList.add("w");
    return reg[name](host, props || {});
  }
  return { register, mount, names: () => Object.keys(reg).sort(), timers, whenVisible, reduced, $, $$, esc, PALETTE };
})();

/* ================================================================= LRU / FIFO cache */
Widgets.register("lru-cache", (host, props) => {
  const { $, $$, esc, timers } = Widgets, T = timers();
  const cap = props.capacity || 4, seq = (props.sequence || "A B C A D E A B F A C D A E").split(/\s+/);
  let policy = "lru", pos = 0, cache = [], hits = 0, misses = 0, running = false;
  host.innerHTML = `
    <div class="w-head"><div class="segs" role="group" aria-label="Eviction policy"><button data-p="lru" class="on">LRU</button><button data-p="fifo">FIFO</button></div><span class="sp"></span>
      <span class="w-stat">Hits <b data-k="h">0</b></span><span class="w-stat">Misses <b data-k="m">0</b></span><span class="w-stat">Hit rate <b data-k="r">0%</b></span></div>
    <div class="req" aria-label="Requests"></div>
    <div class="slots" style="--cap:${cap}"><div class="slot-bg">${Array.from({ length: cap }, () => "<i></i>").join("")}</div><div class="items"></div></div>
    <div class="slot-labels"><span data-k="front"></span><span data-k="back"></span></div>
    <div class="note" aria-live="polite"></div>
    <div class="w-ctl"><button data-a="step">Next request</button><button class="primary" data-a="play">Play</button><button data-a="reset">Reset</button></div>`;
  const items = $(".items", host), reqEl = $(".req", host), note = $(".note", host);
  const els = {};
  const render = () => { reqEl.innerHTML = seq.map((k, i) => `<span class="chip ${i < pos ? (host.dataset["r" + i] || "") : ""} ${i === pos ? "next" : ""}">${esc(k)}</span>`).join(""); };
  const layout = () => cache.forEach((k, i) => { els[k].style.transform = `translateX(calc(${i} * (var(--slot-w) + var(--slot-gap))))`; });
  const stats = () => { $('[data-k="h"]', host).textContent = hits; $('[data-k="m"]', host).textContent = misses; const t = hits + misses; $('[data-k="r"]', host).textContent = t ? Math.round(hits / t * 100) + "%" : "0%"; };
  const labels = () => { $('[data-k="front"]', host).textContent = policy === "lru" ? "Most recently used" : "Newest"; $('[data-k="back"]', host).textContent = policy === "lru" ? "Evicted next: least recently used" : "Evicted next: oldest"; };
  function add(k) {
    const e = document.createElement("div"); e.className = "item enter"; e.textContent = k; items.appendChild(e); els[k] = e;
    e.style.transform = "translateX(calc(-1 * (var(--slot-w) + var(--slot-gap)))) translateY(-18px)";
    requestAnimationFrame(() => requestAnimationFrame(() => { e.classList.remove("enter"); layout(); }));
  }
  function step() {
    if (pos >= seq.length) { pause(); return; }
    const k = seq[pos], i = cache.indexOf(k);
    let result;
    if (i >= 0) {
      hits++; result = "hit"; els[k].classList.add("hit"); T.after(() => els[k] && els[k].classList.remove("hit"), 700);
      if (policy === "lru") { cache.splice(i, 1); cache.unshift(k); }
      note.innerHTML = `<b class="ok">Hit</b> ${esc(k)} is already cached` + (policy === "lru" ? ", so it moves to the front." : ". FIFO leaves the order alone.");
    } else {
      misses++; result = "miss"; let gone = null;
      if (cache.length >= cap) { gone = cache.pop(); const g = els[gone]; g.classList.add("evict"); T.after(() => { g.remove(); }, 600); delete els[gone]; }
      cache.unshift(k); add(k);
      note.innerHTML = `<b class="bad">Miss</b> ${esc(k)} is fetched from the database` + (gone ? `, and ${esc(gone)} is evicted to make room.` : ".");
    }
    host.dataset["r" + pos] = result; pos++; render(); layout(); stats();
    if (pos >= seq.length) pause(true);
  }
  function reset() {
    pause(); pos = 0; cache = []; hits = misses = 0; items.innerHTML = ""; Object.keys(els).forEach(k => delete els[k]);
    Object.keys(host.dataset).filter(k => /^r\d+$/.test(k)).forEach(k => delete host.dataset[k]);
    note.textContent = "Requests arrive from the left. A hit is served from memory; a miss goes to the database."; render(); stats(); labels();
  }
  function play() { if (pos >= seq.length) reset(); running = true; $('[data-a="play"]', host).textContent = "Pause"; step(); T.every(step, 1300); }
  function pause(done) { running = false; T.clear(); $('[data-a="play"]', host).textContent = done ? "Replay" : "Play"; }
  host.addEventListener("click", e => {
    const p = e.target.closest("[data-p]"), a = e.target.dataset.a;
    if (p) { policy = p.dataset.p; $$("[data-p]", host).forEach(b => b.classList.toggle("on", b === p)); reset(); }
    if (a === "step") { pause(); step(); } if (a === "play") (running ? pause() : play()); if (a === "reset") reset();
  });
  reset();
  return { destroy: () => T.clear() };
});

/* ================================================================= load balancer */
Widgets.register("load-balancer", (host, props) => {
  const { $, $$, timers, reduced, whenVisible } = Widgets, T = timers(), L = timers();  // T: requests in flight, L: the sending loop
  const N = 3; let strategy = "rr", rr = 0, slow = false, total = 0, running = false, off = null;
  const servers = Array.from({ length: N }, (_, i) => ({ name: "Server " + "ABC"[i], conns: 0, served: 0, el: null }));
  host.innerHTML = `
    <div class="w-head"><div class="segs" role="group" aria-label="Strategy"><button data-s="rr" class="on">Round robin</button><button data-s="least">Least connections</button><button data-s="random">Random</button></div><span class="sp"></span>
      <label class="chk"><input type="checkbox" data-k="slow"> Make Server C slow</label></div>
    <div class="lbstage"><div class="lbin"><div class="lbnode">Load balancer</div></div><div class="lbservers">${servers.map((s, i) => `<div class="srv" data-i="${i}"><div class="srvh"><b>${s.name}</b><span class="muted small"><b data-c>0</b> active · <span data-d>0</span> served</span></div><div class="conns"></div></div>`).join("")}</div></div>
    <div class="note" aria-live="polite">Each square is an open request. Watch how the choice of strategy spreads them out.</div>
    <div class="w-ctl"><button class="primary" data-a="play">Pause</button><button data-a="burst">Send 6 at once</button></div>`;
  const stage = $(".lbstage", host);
  servers.forEach((s, i) => { s.el = $(`.srv[data-i="${i}"]`, host); });
  const paint = () => servers.forEach(s => { $("[data-c]", s.el).textContent = s.conns; $("[data-d]", s.el).textContent = s.served; });
  function pick() {
    if (strategy === "rr") return rr++ % N;
    if (strategy === "random") return Math.floor(Math.random() * N);
    let best = 0; servers.forEach((s, i) => { if (s.conns < servers[best].conns) best = i; }); return best;
  }
  function send() {
    const i = pick(), s = servers[i], dot = document.createElement("i"); dot.className = "rdot";
    const from = $(".lbnode", host).getBoundingClientRect(), to = s.el.getBoundingClientRect(), st = stage.getBoundingClientRect();
    dot.style.left = (from.right - st.left - 8) + "px"; dot.style.top = (from.top - st.top + from.height / 2 - 5) + "px"; stage.appendChild(dot);
    const land = () => {
      dot.remove(); s.conns++; total++; paint();
      const c = document.createElement("i"); c.className = "conn"; $(".conns", s.el).appendChild(c); requestAnimationFrame(() => c.classList.add("in"));
      const life = (2200 + Math.random() * 1600) * (slow && i === 2 ? 3.2 : 1);
      T.after(() => { c.classList.remove("in"); T.after(() => c.remove(), 250); s.conns--; s.served++; paint(); }, life);
    };
    if (reduced()) { land(); return; }
    requestAnimationFrame(() => { dot.style.transition = "transform .55s var(--ease)"; dot.style.transform = `translate(${to.left - from.right + 16}px, ${to.top + 22 - from.top - from.height / 2}px)`; });
    T.after(land, 560);
  }
  const start = () => { running = true; L.clear(); L.every(send, 620); $('[data-a="play"]', host).textContent = "Pause"; };
  const stop = () => { running = false; L.clear(); $('[data-a="play"]', host).textContent = "Resume"; };
  host.addEventListener("click", e => {
    const s = e.target.closest("[data-s]"), a = e.target.dataset.a;
    if (s) { strategy = s.dataset.s; $$("[data-s]", host).forEach(b => b.classList.toggle("on", b === s)); }
    if (a === "play") (running ? stop() : start());
    if (a === "burst") for (let k = 0; k < 6; k++) T.after(send, k * 120);
  });
  $('[data-k="slow"]', host).addEventListener("change", e => { slow = e.target.checked; });
  off = whenVisible(host, vis => { if (vis && !reduced() && !running && !host.dataset.manual) start(); else if (!vis && running) { running = false; L.clear(); } });
  $('[data-a="play"]', host).addEventListener("click", () => { host.dataset.manual = "1"; });
  return { destroy: () => { T.clear(); L.clear(); off && off(); } };
});

/* ================================================================= consistent hashing */
Widgets.register("consistent-hash", (host, props) => {
  const { $, $$, timers, PALETTE } = Widgets, T = timers();
  const KEYS = 24, R = 104, CX = 180, CY = 150;
  const keyAng = i => (i * 137.508) % 360, keyHash = i => ((i + 1) * 2654435761 >>> 0) % 1000;
  const serverAng = [28, 150, 262, 95, 205, 322];       // where each server sits on the ring (degrees)
  let n = 3, mode = "ring", vnodes = false, prev = null;
  host.innerHTML = `
    <div class="w-head"><div class="segs" role="group" aria-label="Method"><button data-m="ring" class="on">Hash ring</button><button data-m="mod">Hash mod N</button></div><span class="sp"></span>
      <label class="chk"><input type="checkbox" data-k="vn"> Virtual nodes</label></div>
    <div class="chwrap"><svg viewBox="0 0 360 300" class="chsvg" role="img" aria-label="Hash ring with servers and keys"><circle cx="${CX}" cy="${CY}" r="${R}" class="ring"/><g class="g-arcs"></g><g class="g-keys"></g><g class="g-srv"></g></svg>
      <div class="chside"><div class="bigstat"><b data-k="moved">0</b><span>keys moved when the last server change happened</span></div><div class="loads" aria-label="Keys per server"></div></div></div>
    <div class="note" aria-live="polite">Add a server and see how many keys have to move.</div>
    <div class="w-ctl"><button data-a="add">Add a server</button><button data-a="rm">Remove a server</button></div>`;
  const pt = (deg, r = R) => [CX + r * Math.cos((deg - 90) * Math.PI / 180), CY + r * Math.sin((deg - 90) * Math.PI / 180)];
  const positions = () => { const out = []; for (let s = 0; s < n; s++) for (let v = 0; v < (vnodes ? 4 : 1); v++) out.push({ s, a: (serverAng[s] + v * 83 + v * v * 11) % 360 }); return out.sort((x, y) => x.a - y.a); };
  const owner = i => {
    if (mode === "mod") return keyHash(i) % n;
    const ps = positions(), a = keyAng(i), nx = ps.find(p => p.a >= a) || ps[0]; return nx.s;
  };
  function draw(movedSet) {
    const keys = $(".g-keys", host), srv = $(".g-srv", host);
    keys.innerHTML = Array.from({ length: KEYS }, (_, i) => { const [x, y] = pt(keyAng(i)); return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="5.5" class="kdot ${movedSet && movedSet.has(i) ? "moved" : ""}" style="fill:${PALETTE[owner(i)]}"/>`; }).join("");
    const ps = positions();
    srv.innerHTML = ps.map(p => { const [x, y] = pt(p.a, R + 24); const [x2, y2] = pt(p.a, R); return `<line x1="${x2.toFixed(1)}" y1="${y2.toFixed(1)}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" class="stick"/><g class="sn"><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${vnodes ? 10 : 13}" style="fill:${PALETTE[p.s]}"/><text x="${x.toFixed(1)}" y="${(y + 4).toFixed(1)}" text-anchor="middle">${p.s + 1}</text></g>`; }).join("");
    const counts = Array(n).fill(0); for (let i = 0; i < KEYS; i++) counts[owner(i)]++;
    $(".loads", host).innerHTML = counts.map((c, s) => `<div class="load"><span>Server ${s + 1}</span><div class="bar"><i style="width:${c / KEYS * 100 * 2.2}%;background:${PALETTE[s]}"></i></div><b>${c}</b></div>`).join("");
  }
  function change(delta) {
    const nn = n + delta; if (nn < 2 || nn > 6) return;
    const before = Array.from({ length: KEYS }, (_, i) => owner(i)); n = nn;
    const moved = new Set(); for (let i = 0; i < KEYS; i++) if (owner(i) !== before[i]) moved.add(i);
    $('[data-k="moved"]', host).textContent = `${moved.size} of ${KEYS} (${Math.round(moved.size / KEYS * 100)}%)`;
    $(".note", host).innerHTML = mode === "ring" ? `Only the keys between the new server and its neighbour moved. Everything else stayed put.` : `Because the answer is hash mod ${n}, almost every key lands on a different server. That is why plain modulo hashing makes cache clusters hard to resize.`;
    draw(moved); T.after(() => draw(null), 1100);
  }
  host.addEventListener("click", e => {
    const m = e.target.closest("[data-m]"), a = e.target.dataset.a;
    if (m) { mode = m.dataset.m; $$("[data-m]", host).forEach(b => b.classList.toggle("on", b === m)); $('[data-k="vn"]', host).disabled = mode === "mod"; $('[data-k="moved"]', host).textContent = "0"; draw(null); }
    if (a === "add") change(1); if (a === "rm") change(-1);
  });
  $('[data-k="vn"]', host).addEventListener("change", e => { vnodes = e.target.checked; $('[data-k="moved"]', host).textContent = "0"; draw(null); });
  draw(null);
  return { destroy: () => T.clear() };
});

/* ================================================================= token bucket */
Widgets.register("token-bucket", (host, props) => {
  const { $, $$, timers, reduced, whenVisible } = Widgets, T = timers(), L = timers();  // T: one-off bursts, L: refill and steady traffic
  const CAP = props.capacity || 8; let tokens = CAP, rate = 2, ok = 0, no = 0, auto = false, off = null;
  const log = [];
  host.innerHTML = `
    <div class="w-head"><span class="w-stat">Refill <b data-k="rate">2</b> tokens per second</span><span class="sp"></span><span class="w-stat">Allowed <b class="ok" data-k="ok">0</b></span><span class="w-stat">Rejected <b class="bad" data-k="no">0</b></span></div>
    <div class="bucket"><div class="tokens">${Array.from({ length: CAP }, () => '<i class="tk"><b></b></i>').join("")}</div><div class="bucketlbl muted small">Bucket holds up to ${CAP} tokens. Each request spends one.</div></div>
    <div class="ticks" aria-label="Recent requests"></div>
    <div class="note" aria-live="polite">Send a request, or a burst, and see when the bucket runs dry.</div>
    <div class="w-ctl"><button class="primary" data-a="one">Send a request</button><button data-a="burst">Burst of 10</button><label class="chk"><input type="checkbox" data-k="auto"> Steady traffic, 3 per second</label>
      <label class="rng">Refill rate <input type="range" min="1" max="6" step="1" value="2" data-k="rng" aria-label="Refill rate"></label></div>`;
  const tk = $$(".tk", host), tickEl = $(".ticks", host), note = $(".note", host);
  function paint() {
    tk.forEach((e, i) => { const f = Math.max(0, Math.min(1, tokens - i)); e.firstElementChild.style.transform = `scaleY(${f})`; e.classList.toggle("full", f >= 1); });
    $('[data-k="ok"]', host).textContent = ok; $('[data-k="no"]', host).textContent = no;
    tickEl.innerHTML = log.slice(-30).map(v => `<i class="${v ? "a" : "r"}"></i>`).join("");
  }
  function request() {
    if (tokens >= 1) { tokens -= 1; ok++; log.push(1); note.innerHTML = `<b class="ok">Allowed.</b> One token spent, ${Math.floor(tokens)} left.`; }
    else { no++; log.push(0); note.innerHTML = `<b class="bad">Rejected (HTTP 429).</b> The bucket is empty. The client must wait for a refill.`; }
    paint();
  }
  const refill = () => { tokens = Math.min(CAP, tokens + rate * 0.1); paint(); };
  const run = () => { L.clear(); L.every(refill, 100); if (auto) L.every(request, 333); };
  host.addEventListener("click", e => { const a = e.target.dataset.a; if (a === "one") request(); if (a === "burst") for (let k = 0; k < 10; k++) T.after(request, k * (reduced() ? 0 : 90)); });
  $('[data-k="rng"]', host).addEventListener("input", e => { rate = +e.target.value; $('[data-k="rate"]', host).textContent = rate; });
  $('[data-k="auto"]', host).addEventListener("change", e => { auto = e.target.checked; run(); });
  off = whenVisible(host, vis => { if (vis) run(); else L.clear(); });
  paint();
  return { destroy: () => { T.clear(); L.clear(); off && off(); } };
});
