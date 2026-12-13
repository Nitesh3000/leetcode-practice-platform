"use strict";
/* Watch a reference solution run on an example: a big dialog with the code, the live picture of the data
   (trees, lists, grids, DP tables ... drawn by viz.js) and play / step controls.
   SQL problems use the stage view from sqlviz.js instead.
   PVis.open(slug, P, { sol: index }) */
const PVis = (() => {
  let sols = null, slugOf = null, ctl = null;

  const reduced = () => window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  function destroy() {
    if (ctl) { ctl.stop(); if (ctl.sql) ctl.sql.destroy(); ctl = null; }
  }

  async function open(slug, P, opt) {
    opt = opt || {};
    destroy();
    const isSql = P.style === "sql" || SQLSET.has(slug);
    const examples = (P.official_tests || []).filter(t => t.example);
    const tests = examples.length ? examples : (P.official_tests || []).slice(0, 2);
    if (!P.has_solutions) { toast("This problem has no reference solution to animate yet."); return; }
    if (!tests.length) { toast("This problem has no example test to run."); return; }
    if (slugOf !== slug || !sols) { sols = await api("GET", `/api/problems/${slug}/solutions`); slugOf = slug; }
    const solIdx = Math.min(opt.sol != null ? opt.sol : sols.length - 1, sols.length - 1);
    dialog(`<div class="pvw" id="pv">
      <div class="row pvhead"><h2 style="margin:0">Watch it run</h2><span class="sp"></span>
        <label class="small muted">Solution <select id="pvSol">${sols.map((s, k) => `<option value="${k}" ${k === solIdx ? "selected" : ""}>${E(s.name)}${s.time ? " · " + E(s.time) : ""}</option>`).join("")}</select></label>
        <label class="small muted">Example <select id="pvEx">${tests.map((t, k) => `<option value="${k}">${k + 1}</option>`).join("")}</select></label></div>
      <p class="muted small" id="pvIdea"></p>
      <div id="pvBody"><div class="muted">Running the solution…</div></div></div>`);
    $("#dlg").classList.add("pvdlg");
    const dlg = $("#dlg");
    const onClose = () => { destroy(); dlg.classList.remove("pvdlg"); dlg.removeEventListener("close", onClose); };
    dlg.addEventListener("close", onClose);
    const load = async () => {
      destroy();
      const s = sols[+$("#pvSol").value], t = tests[+$("#pvEx").value];
      $("#pvIdea").textContent = s.explanation || "";
      const body = $("#pvBody"); body.innerHTML = '<div class="muted">Running the solution…</div>';
      try {
        const tr = await api("POST", `/api/problems/${slug}/trace`, { code: s.code, test_id: t.id, nosave: true });
        if (!$("#pvBody")) return;
        if (tr.sqlTrace) { drawSql(body, tr.sqlTrace, s.code); return; }
        if (tr.fatal) { body.innerHTML = `<pre class="err">${E(tr.fatal.error)}</pre>`; return; }
        if (!tr.steps || !tr.steps.length) { body.innerHTML = `<div class="muted">This solution produced no steps to show.${tr.error ? " " + E(tr.error.split("\n").slice(-1)[0]) : ""}</div>`; return; }
        drawPy(body, tr, s.code);
      } catch (e) { if ($("#pvBody")) $("#pvBody").innerHTML = `<div class="err">${E(e.message)}</div>`; }
    };
    $("#pvSol").onchange = load; $("#pvEx").onchange = load;
    load();
  }

  /* Picture of the examples for the description tab: the input drawn as the data structure it is, and the expected output.
     It never shows code, steps or an approach. The picture is the first frame of a trace (only the arguments exist then). */
  async function example(slug, P) {
    destroy();
    const examples = (P.official_tests || []).filter(t => t.example);
    const tests = examples.length ? examples : (P.official_tests || []).slice(0, 2);
    if (!tests.length) { toast("This problem has no example to draw."); return; }
    if (slugOf !== slug || !sols) { sols = await api("GET", `/api/problems/${slug}/solutions`); slugOf = slug; }
    dialog(`<div class="pvw" id="pv"><div class="row pvhead"><h2 style="margin:0">Picture the example</h2><span class="sp"></span>
        <label class="small muted">Example <select id="pvEx">${tests.map((t, k) => `<option value="${k}">${k + 1}</option>`).join("")}</select></label></div>
      <p class="muted small">This only draws the input and the expected output. It does not show how to solve it.</p>
      <div id="pvBody"><div class="muted">Drawing…</div></div></div>`);
    const dlg = $("#dlg"); dlg.classList.add("pvdlg");
    const onClose = () => { dlg.classList.remove("pvdlg"); dlg.removeEventListener("close", onClose); };
    dlg.addEventListener("close", onClose);
    const load = async () => {
      const t = tests[+$("#pvEx").value], body = $("#pvBody");
      body.innerHTML = '<div class="muted">Drawing…</div>';
      try {
        const tr = await api("POST", `/api/problems/${slug}/trace`, { code: sols[sols.length - 1].code, test_id: t.id, nosave: true });
        if (!$("#pvBody")) return;
        let pic = "";
        if (tr.steps && tr.steps.length) { try { pic = Viz.render({ trace: tr, an: Viz.analyze(tr), mode: localStorage.getItem("lc.vizmode") || "cells" }, 0); } catch (e) { pic = ""; } }
        body.innerHTML = `<div class="vcard"><div class="vtitle"><b>Input</b></div>${pic || `<pre class="mono">${E(t.input_text || t.input || "")}</pre>`}</div>
          <div class="vcard"><div class="vtitle"><b>Expected output</b></div><pre class="mono">${E(t.expected_text != null ? t.expected_text : "(any valid answer)")}</pre></div>`;
      } catch (e) { if ($("#pvBody")) $("#pvBody").innerHTML = `<div class="err">${E(e.message)}</div>`; }
    };
    $("#pvEx").onchange = load; load();
  }

  function drawSql(body, trace, code) {
    body.innerHTML = '<div id="pvSql"></div>';
    const sql = SqlViz.mount($("#pvSql"), trace, { code, start: 0 });
    ctl = { stop() {}, sql };
  }

  function drawPy(body, t, code) {
    const lines = code.split("\n");
    const an = Viz.analyze(t);
    let i = 0, timer = null, mode = localStorage.getItem("lc.vizmode") || "cells";
    const last = t.steps.length - 1;
    body.innerHTML = `
      <div class="pvctl row">
        <button id="pvReset" title="Back to start">⟲</button><button id="pvPrev" title="Back (←)">◀</button>
        <button id="pvPlay" class="primary" title="Play or pause (Space)">▶ Play</button><button id="pvNext" title="Next (→)">▶|</button>
        <select id="pvSpeed" title="Speed"><option value="1100">slow</option><option value="550" selected>normal</option><option value="220">fast</option><option value="70">very fast</option></select>
        <input type="range" id="pvScrub" min="0" max="${last}" value="0" aria-label="Step">
        <span class="muted small" id="pvInfo"></span></div>
      <div class="banner" id="pvBanner"></div>
      <div class="pvgrid">
        <div class="pvcode"><pre class="mono" id="pvCode">${lines.map((l, k) => `<span class="pvl" data-n="${k + 1}"><i>${k + 1}</i>${E(l) || " "}</span>`).join("")}</pre></div>
        <div><div id="pvViz"></div>
          <div class="vcard"><div class="vtitle"><b>Variables</b><span id="pvFn"></span></div><table class="vars" id="pvVars"></table></div></div>
      </div>`;
    const stop = () => { clearInterval(timer); timer = null; const b = $("#pvPlay"); if (b) b.textContent = "▶ Play"; };
    const go = k => { i = Math.max(0, Math.min(last, k)); paint(); };
    function paint() {
      if (!$("#pvViz")) { stop(); return; }
      const s = t.steps[i], prev = i > 0 && t.steps[i - 1].fn === s.fn && t.steps[i - 1].d === s.d ? t.steps[i - 1] : null;
      $$("#pvCode .pvl.cur").forEach(x => x.classList.remove("cur"));
      const row = $(`#pvCode .pvl[data-n="${s.ln}"]`);
      if (row) { row.classList.add("cur"); const box = row.closest(".pvcode"); if (box) { const top = row.offsetTop, h = box.clientHeight; if (top < box.scrollTop + 20 || top > box.scrollTop + h - 40) box.scrollTop = Math.max(0, top - h / 3); } }
      const src = (lines[s.ln - 1] || "").trim();
      let banner;
      if (s.e === "call") banner = `Entering <b>${E(s.fn)}</b>`;
      else if (s.e === "return") banner = `<b>${E(s.fn)}</b> returns <b class="mono">${E(Viz.pyRepr(s.r))}</b>`;
      else if (s.e === "exception") banner = `Exception raised: <b class="err">${E(s.x)}</b>`;
      else banner = `Line <b>${s.ln}</b>: <span class="mono">${E(src)}</span>`;
      if (s.op !== undefined && t.ops) banner = `<span class="tag">op ${s.op + 1}: ${E(t.ops[s.op])}</span> ` + banner;
      if (i === last && t.status) banner += ` <span class="${t.status === "pass" ? "ok" : "err"}"><b>${t.status === "pass" ? "Matches the expected output" : E(t.status)}</b></span>`;
      const bn = $("#pvBanner"); bn.innerHTML = banner; bn.className = "banner " + (s.e === "return" ? "ret" : s.e === "exception" ? "exc" : "");
      $("#pvInfo").textContent = `Step ${i + 1} / ${last + 1}`;
      $("#pvScrub").value = i;
      $("#pvPrev").disabled = $("#pvReset").disabled = i === 0; $("#pvNext").disabled = i === last;
      $("#pvFn").textContent = s.fn + (s.d > 1 ? ` (depth ${s.d})` : "");
      const rows = Object.entries(s.v).map(([k, v]) => {
        const pv = prev ? prev.v[k] : undefined;
        const cls = prev ? (pv === undefined ? "new" : JSON.stringify(pv) !== JSON.stringify(v) ? "chg" : "") : "";
        return `<tr class="${cls}"><td class="mono">${E(k)}</td><td class="mono">${E(Viz.pyRepr(v))}</td></tr>`;
      });
      if (s.e === "return") rows.push(`<tr class="new"><td class="mono">return</td><td class="mono">${E(Viz.pyRepr(s.r))}</td></tr>`);
      $("#pvVars").innerHTML = rows.join("") || '<tr><td class="muted">no local variables yet</td></tr>';
      $("#pvViz").innerHTML = Viz.render({ trace: t, an, mode }, i);
      if (i >= last) stop();
    }
    const play = () => {
      if (timer) return stop();
      if (i >= last) i = 0;
      $("#pvPlay").textContent = "Pause";
      timer = setInterval(() => go(i + 1), +$("#pvSpeed").value);
    };
    $("#pvReset").onclick = () => { stop(); go(0); }; $("#pvPrev").onclick = () => { stop(); go(i - 1); }; $("#pvNext").onclick = () => { stop(); go(i + 1); };
    $("#pvPlay").onclick = play; $("#pvScrub").oninput = e => { stop(); go(+e.target.value); };
    $("#pvSpeed").onchange = () => { if (timer) { stop(); play(); } };
    const key = e => {
      if (!$("#pvViz") || ["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement.tagName) || (e.key === " " && document.activeElement.tagName === "BUTTON")) return;
      if (e.key === "ArrowRight") { e.preventDefault(); stop(); go(i + 1); } else if (e.key === "ArrowLeft") { e.preventDefault(); stop(); go(i - 1); } else if (e.key === " ") { e.preventDefault(); play(); }
    };
    document.addEventListener("keydown", key);
    ctl = { stop() { stop(); document.removeEventListener("keydown", key); } };
    go(0);
    if (!reduced()) setTimeout(() => { if (ctl && !timer && i === 0) play(); }, 500);
  }

  return { open, example };
})();
