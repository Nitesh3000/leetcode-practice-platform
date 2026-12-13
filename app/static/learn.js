"use strict";
/* Learn section: the lesson list and the block-based lesson page. Uses helpers from app.js ($, $$, E, api, toast, onCleanup). */

const STATUS = { todo: "Not started", studying: "Studying", confident: "Confident" };
const motionOK = () => !(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);

/** text with **bold** and `code`, escaped first so lesson files cannot inject markup */
function rich(s) {
  return E(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");
}
const paras = s => String(s).split(/\n\n+/).map(p => `<p>${rich(p)}</p>`).join("");

/* ---------------------------------------------------------------- list */
async function viewLearn() {
  const all = await api("GET", "/api/learn");
  const tracks = [...new Set(all.map(l => l.track))];
  const done = l => l.status === "confident";
  $("#view").innerHTML = `
    <div class="learn-head"><h1>Learn</h1><p class="muted">Short lessons with something to watch or play with in every one. Pick a track, or follow the order inside it.</p>
      <div class="lfilter"><input type="search" id="lq" placeholder="Search lessons, for example cache or attention" aria-label="Search lessons" value="${E(sessionStorage.getItem("lc.lq") || "")}">
        <div class="seg" role="group" aria-label="Show">${[["all", "All"], ["todo", "Not started"], ["studying", "Studying"], ["confident", "Confident"]].map(([k, v]) => `<button data-f="${k}" class="${(sessionStorage.getItem("lc.lf") || "all") === k ? "on" : ""}">${v}</button>`).join("")}</div><span class="muted small" id="lcount"></span></div></div>
    ${tracks.map(t => {
      const ls = all.filter(l => l.track === t), n = ls.filter(done).length;
      return `<section class="track"><div class="row"><h2>${E(t)}</h2><span class="muted small">${n} of ${ls.length} confident</span></div>
        <div class="lgrid">${ls.map(l => `<a class="lcard" href="#/learn/${l.slug}" data-status="${l.status}">
          <div class="row small muted"><span>${l.kind === "design" ? "Design question" : "Concept"}</span><span class="sp"></span><span class="lvl lvl-${l.level}">${E(l.level)}</span></div>
          <h3>${E(l.title)}</h3><p>${E(l.summary)}</p>
          <div class="lstat"><i class="dot s-${l.status}"></i>${STATUS[l.status] || "Not started"}</div></a>`).join("")}</div></section>`;
    }).join("") || '<div class="box muted">No lessons yet.</div>'}`;
  const apply = () => {
    const q = $("#lq").value.trim().toLowerCase(), f = sessionStorage.getItem("lc.lf") || "all";
    let shown = 0;
    sessionStorage.setItem("lc.lq", $("#lq").value);
    $$(".lcard").forEach(c => { const ok = (f === "all" || c.dataset.status === f) && (!q || c.textContent.toLowerCase().includes(q)); c.hidden = !ok; shown += ok ? 1 : 0; });
    $$(".track").forEach(t => { t.hidden = !$$(".lcard:not([hidden])", t).length; });
    $("#lcount").textContent = shown === all.length ? all.length + " lessons" : shown ? shown + " of " + all.length + " lessons" : "No lesson matches. Clear the search or the filter.";
  };
  $("#lq").addEventListener("input", apply);
  $$("[data-f]").forEach(btn => { btn.onclick = () => { sessionStorage.setItem("lc.lf", btn.dataset.f); $$("[data-f]").forEach(x => x.classList.toggle("on", x === btn)); apply(); }; });
  apply();
  reveal($$(".lcard"));
}

/* ---------------------------------------------------------------- reveal on scroll */
let io = null;
function reveal(els) {
  if (!motionOK() || !("IntersectionObserver" in window)) { els.forEach(e => e.classList.add("in")); return; }
  if (!io) io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px" });
  els.forEach((e, i) => { e.style.setProperty("--d", Math.min(i, 6) * 40 + "ms"); io.observe(e); });
  onCleanup(() => { io && io.disconnect(); io = null; });
}

/* ---------------------------------------------------------------- blocks */
const heading = b => (b.heading ? `<h2 id="h-${slugify(b.heading)}">${E(b.heading)}</h2>` : "");
const slugify = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

const BLOCK = {
  text: b => `${heading(b)}<div class="prose">${paras(b.body)}</div>`,
  list: b => `${heading(b)}<ul class="tickl">${b.items.map(i => `<li>${rich(i)}</li>`).join("")}</ul>`,
  columns: b => `${heading(b)}<div class="cols" style="--n:${b.columns.length}">${b.columns.map(c => `<div class="col"><h3>${E(c.title)}</h3><ul>${c.items.map(i => `<li>${rich(i)}</li>`).join("")}</ul></div>`).join("")}</div>`,
  callout: b => `<div class="callout tone-${b.tone}">${b.title ? `<b>${E(b.title)}</b>` : ""}<div>${paras(b.body)}</div></div>`,
  table: b => `${heading(b)}<div class="tscroll"><table class="list"><thead><tr>${b.columns.map(c => `<th>${E(c)}</th>`).join("")}</tr></thead><tbody>${b.rows.map(r => `<tr>${r.map(c => `<td>${rich(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`,
  code: b => `${heading(b)}<pre class="lcode"><code>${E(b.code)}</code></pre>${b.caption ? `<p class="muted small">${rich(b.caption)}</p>` : ""}`,
  tradeoff: b => `${heading(b)}<div class="trade"><div class="decision">${rich(b.decision)}</div><div class="cols" style="--n:${b.options.length}">${b.options.map(o => `<div class="col opt ${b.pick === o.name ? "picked" : ""}"><h3>${E(o.name)}${b.pick === o.name ? ' <span class="pick">Our pick</span>' : ""}</h3><div class="pro"><span>For</span>${rich(o.pros)}</div><div class="con"><span>Against</span>${rich(o.cons)}</div></div>`).join("")}</div>${b.why ? `<p class="why">${rich(b.why)}</p>` : ""}</div>`,
  qa: b => `${heading(b)}<div class="qa">${b.items.map((x, i) => `<div class="qai"><button class="qq" aria-expanded="false" data-i="${i}"><span>${rich(x.q)}</span><i class="chev"></i></button><div class="qaw"><div class="qar">${paras(x.a)}</div></div></div>`).join("")}</div>`,
  flashcards: b => `${heading(b)}<div class="fc" data-n="${b.items.length}"><div class="fcard" tabindex="0" role="button" aria-label="Flip card"><div class="face front"></div><div class="face back"></div></div><div class="row fcbar"><button class="small" data-fc="prev">Previous</button><span class="muted small fcn"></span><button class="small" data-fc="flip">Flip</button><button class="small" data-fc="next">Next</button></div></div>`,
  widget: b => `${heading(b)}<div class="widget" data-w="${E(b.name)}"></div>${b.caption ? `<p class="muted small wcap">${rich(b.caption)}</p>` : ""}`,
  diagram: b => `${heading(b)}<div class="sd"><div class="sd-stage"></div><div class="sd-panel"><div class="sd-dots"></div><div class="sd-text"><h3></h3><p></p></div><div class="sd-ctl"><button class="small" data-sd="prev">Back</button><button class="small primary" data-sd="play">Play</button><button class="small" data-sd="next">Next</button><span class="muted small sd-count"></span></div></div></div>${b.caption ? `<p class="muted small wcap">${rich(b.caption)}</p>` : ""}`,
  calc: b => `${heading(b)}<div class="calc"><div class="cin">${b.inputs.map(x => `<label>${E(x.label)}<input type="number" step="any" min="0" data-in="${E(x.id)}" value="${x.value}">${x.unit ? `<small>${E(x.unit)}</small>` : ""}</label>`).join("")}</div><div class="cout">${b.outputs.map((o, i) => `<div class="cres"><div class="cv" data-out="${i}">0</div><div class="cl">${E(o.label)}${o.note ? `<small>${rich(o.note)}</small>` : ""}</div></div>`).join("")}</div></div>`,
};

/* ---------------------------------------------------------------- behaviours */
function wireDiagram(sec, b) {
  const stage = $(".sd-stage", sec), dots = $(".sd-dots", sec), h = $(".sd-text h3", sec), p = $(".sd-text p", sec), playBtn = $('[data-sd="play"]', sec), count = $(".sd-count", sec);
  dots.innerHTML = b.steps.map((s, i) => `<button class="sdot" data-i="${i}" aria-label="Step ${i + 1}: ${E(s.title)}"><i></i><span>${i + 1}</span></button>`).join("");
  const c = SdViz.mount(stage, b, (i, n, isPlaying) => {
    $$(".sdot", dots).forEach((d, k) => { d.classList.toggle("done", k < i); d.classList.toggle("cur", k === i); });
    const s = b.steps[i];
    h.textContent = s.title; p.innerHTML = rich(s.text);
    p.parentElement.classList.remove("swap"); void p.parentElement.offsetWidth; p.parentElement.classList.add("swap");
    count.textContent = `Step ${i + 1} of ${n}`;
    if (isPlaying !== undefined) playBtn.textContent = isPlaying ? "Pause" : (i >= n - 1 ? "Replay" : "Play");
    $('[data-sd="prev"]', sec).disabled = i === 0; $('[data-sd="next"]', sec).disabled = i >= n - 1;
  });
  $('[data-sd="prev"]', sec).onclick = c.prev; $('[data-sd="next"]', sec).onclick = c.next; playBtn.onclick = c.toggle;
  dots.addEventListener("click", e => { const d = e.target.closest(".sdot"); if (d) { c.stop(); c.show(+d.dataset.i); } });
  onCleanup(c.destroy);
}

function wireCalc(sec, b) {
  const outs = $$("[data-out]", sec), shown = outs.map(() => 0);
  const recompute = (animate) => {
    const inputs = $$("[data-in]", sec).map(i => ({ id: i.dataset.in, value: i.value === "" ? 0 : +i.value }));
    SdCalc.run(inputs, b.outputs).forEach((v, k) => {
      const el = outs[k], kind = b.outputs[k].fmt, unit = b.outputs[k].unit ? " " + b.outputs[k].unit : "";
      if (!animate || !motionOK() || !Number.isFinite(v)) { el.textContent = SdCalc.fmt(v, kind) + unit; shown[k] = Number.isFinite(v) ? v : 0; return; }
      const from = shown[k], t0 = performance.now();
      const tick = now => { const f = Math.min(1, (now - t0) / 350), e = 1 - Math.pow(1 - f, 3), cur = from + (v - from) * e; el.textContent = SdCalc.fmt(cur, kind) + unit; if (f < 1) requestAnimationFrame(tick); else shown[k] = v; };
      requestAnimationFrame(tick);
    });
  };
  $$("[data-in]", sec).forEach(i => i.addEventListener("input", () => recompute(true)));
  recompute(false);
}

function wireQa(sec) {
  sec.addEventListener("click", e => { const q = e.target.closest(".qq"); if (!q) return; const open = q.getAttribute("aria-expanded") !== "true"; q.setAttribute("aria-expanded", open); q.parentElement.classList.toggle("open", open); });
}

function wireFlash(sec, b) {
  const card = $(".fcard", sec), front = $(".front", card), back = $(".back", card), n = b.items.length, num = $(".fcn", sec);
  let i = 0;
  const paint = () => { card.classList.remove("flipped"); front.innerHTML = `<small>Question</small><div>${rich(b.items[i].front)}</div>`; back.innerHTML = `<small>Answer</small><div>${rich(b.items[i].back)}</div>`; num.textContent = `${i + 1} of ${n}`; };
  const flip = () => card.classList.toggle("flipped");
  card.onclick = flip; card.onkeydown = e => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); flip(); } if (e.key === "ArrowRight") { i = (i + 1) % n; paint(); } if (e.key === "ArrowLeft") { i = (i - 1 + n) % n; paint(); } };
  sec.addEventListener("click", e => { const t = e.target.dataset.fc; if (!t) return; if (t === "flip") flip(); else { i = (i + (t === "next" ? 1 : n - 1)) % n; paint(); } });
  paint();
}

function wireWidget(sec, b) {
  const host = $(".widget", sec);
  try { const w = Widgets.mount(b.name, host, b.props || {}); if (w && w.destroy) onCleanup(w.destroy); }
  catch (e) { host.innerHTML = `<div class="box err">This visual could not start: ${E(e.message)}</div>`; }
}

/* ---------------------------------------------------------------- lesson page */
async function viewLesson(slug) {
  const L = await api("GET", `/api/learn/${slug}`);
  const heads = L.blocks.filter(b => b.heading);
  $("#view").innerHTML = `
    <article class="lesson">
      <header class="lhead"><div class="muted small"><a href="#/learn">Learn</a> / ${E(L.track)} / ${L.kind === "design" ? "Design question" : "Concept"} / <span class="lvl lvl-${L.level}">${E(L.level)}</span></div>
        <h1>${E(L.title)}</h1><p class="lead">${rich(L.summary)}</p>
        <div class="seg" role="group" aria-label="Your progress">${Object.entries(STATUS).map(([k, v]) => `<button data-st="${k}" class="${L.progress.status === k ? "on" : ""}">${v}</button>`).join("")}</div></header>
      <div class="lbody"><div class="lcontent">${L.blocks.map((b, i) => `<section class="lb lb-${b.type}" data-i="${i}">${BLOCK[b.type](b)}</section>`).join("")}
        <section class="lb lb-notes"><h2 id="h-your-notes">Your notes</h2><textarea id="lnotes" rows="5" placeholder="Anything you want to remember">${E(L.progress.notes || "")}</textarea><div class="muted small" id="lsave">Saved on this device's account</div></section></div>
        <aside class="toc" aria-label="On this page">${heads.concat([{ heading: "Your notes" }]).map(b => `<a href="#/learn/${slug}" data-h="h-${slugify(b.heading)}">${E(b.heading)}</a>`).join("")}</aside></div>
    </article>`;
  const secs = $$(".lb");
  L.blocks.forEach((b, i) => {
    const s = secs[i];
    if (b.type === "diagram") wireDiagram(s, b); else if (b.type === "calc") wireCalc(s, b); else if (b.type === "qa") wireQa(s);
    else if (b.type === "flashcards") wireFlash(s, b); else if (b.type === "widget") wireWidget(s, b);
  });
  reveal(secs);
  // progress buttons and notes
  $$(".seg button").forEach(btn => btn.onclick = guard(async () => { await api("PUT", `/api/learn/${slug}/progress`, { status: btn.dataset.st }); $$(".seg button").forEach(x => x.classList.toggle("on", x === btn)); toast(STATUS[btn.dataset.st], "ok"); }));
  let t = null;
  $("#lnotes").addEventListener("input", () => { clearTimeout(t); $("#lsave").textContent = "Saving"; t = setTimeout(guard(async () => { await api("PUT", `/api/learn/${slug}/progress`, { notes: $("#lnotes").value }); $("#lsave").textContent = "Saved"; }), 700); });
  // table of contents: jump and highlight the section being read
  $$(".toc a").forEach(a => a.addEventListener("click", e => { e.preventDefault(); const h = document.getElementById(a.dataset.h); if (h) h.scrollIntoView({ behavior: motionOK() ? "smooth" : "auto", block: "start" }); }));
  const hs = $$(".lb h2");
  const spy = () => { let cur = null; hs.forEach(h => { if (h.getBoundingClientRect().top < 140) cur = h.id; }); $$(".toc a").forEach(a => a.classList.toggle("on", a.dataset.h === cur)); };
  window.addEventListener("scroll", spy, { passive: true }); onCleanup(() => window.removeEventListener("scroll", spy)); spy();
}
