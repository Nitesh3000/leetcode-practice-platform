/* SQL debugger view: shows the rows after every logical stage of a query, with animations.
   SqlViz.mount(container, trace, {cm, code}) -> controller {destroy, key, setStale}
   trace = {stages: [{kind, title, sql, range, clause, cols, rows, total, error, final, ...}], error} from SqlEng.trace. */
const SqlViz = (() => {
  const E = s => String(s === null || s === undefined ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const LABEL = { from: "FROM", join: "JOIN", where: "WHERE", group: "GROUP BY", agg: "SELECT", having: "HAVING", select: "SELECT", distinct: "DISTINCT", order: "ORDER BY", limit: "LIMIT", cte: "WITH", set: "UNION", result: "RESULT", compare: "CHECK", dml: "TABLE" };
  const isKey = c => /^__k\d+$/.test(c);
  const norm = v => (v === null || v === undefined ? "N" : typeof v === "number" ? "n" + (Number.isInteger(v) ? v : Number(v.toFixed(6))) : "s" + v);
  const rkey = r => r.map(norm).join("\u0001");
  const val = v => (v === null || v === undefined ? '<i class="nul">NULL</i>' : E(typeof v === "number" ? String(v) : v));
  const GROUP_COLORS = ["#4f9cf9", "#3fb950", "#e3b341", "#a371f7", "#f0883e", "#39c5cf", "#ff7b72", "#d2a8ff"];

  /* how did the rows change from the previous stage to this one? */
  function diff(prev, cur) {
    if (!prev || !cur || cur.error || prev.error || !cur.cols || !prev.cols) return { mode: "none" };
    const pc = prev.cols.filter(c => !isKey(c)), cc = cur.cols.filter(c => !isKey(c));
    const same = pc.length === cc.length && pc.every((c, i) => c === cc[i]);
    const capped = prev.total > prev.rows.length || cur.total > cur.rows.length;
    if (same && !capped) {
      const pi = prev.cols.map((c, i) => (isKey(c) ? -1 : i)).filter(i => i >= 0), ci = cur.cols.map((c, i) => (isKey(c) ? -1 : i)).filter(i => i >= 0);
      const pk = prev.rows.map(r => rkey(pi.map(i => r[i]))), ck = cur.rows.map(r => rkey(ci.map(i => r[i])));
      const q = new Map(); pk.forEach((k, i) => { if (!q.has(k)) q.set(k, []); q.get(k).push(i); });
      const from = ck.map(k => { const a = q.get(k); return a && a.length ? a.shift() : -1; });
      const matched = new Set(from.filter(i => i >= 0));
      const removed = prev.rows.map((_, i) => i).filter(i => !matched.has(i));
      const order = from.every((f, i) => f === -1 || true) && from.some((f, i) => f !== -1 && f !== i);
      let mode = removed.length ? "filter" : order ? "reorder" : "same";
      if (from.includes(-1)) mode = "transform";
      return { mode, from, removed };
    }
    const added = cc.filter(c => !pc.includes(c));
    const prefix = pc.length <= cc.length && pc.every((c, i) => c === cc[i]);
    return { mode: prefix && added.length ? "join" : "transform", added };
  }

  function mount(box, trace, opt) {
    const stages = trace.stages || [];
    const cm = opt.cm;
    let i = opt.start || 0, play = null, token = 0, marks = [], stale = false, destroyed = false;
    const speedKey = "lc.sqlspeed";
    box.innerHTML = `
      <div class="dctl"><div class="row">
        <button id="sqReset" title="Back to the first step (Home)">⟲</button><button id="sqPrev" title="Previous step (←)">◀ Back</button>
        <button id="sqNext" class="primary" title="Next step (→)">Next ▶</button><button id="sqEnd" title="Jump to the end (End)">⏩ End</button>
        <button id="sqPlay" title="Play (Space)">▶ Play</button>
        <select id="sqSpeed" title="Play speed"><option value="2600">slow</option><option value="1700">normal</option><option value="1000">fast</option></select>
        <span class="sp"></span><button id="sqFocus" title="Give the debugger more room">⤢ Wide</button><span class="muted small" id="sqInfo"></span>
      </div><div class="sqrail" id="sqRail"></div><input type="range" id="sqScrub" min="0" max="${Math.max(0, stages.length - 1)}" value="0"></div>
      <div class="banner" id="sqBanner"></div>
      <div class="sqmain"><div class="sqtbl" id="sqTbl"></div><div class="sqside" id="sqSide"></div></div>`;
    const $ = s => box.querySelector(s);
    const sp = $("#sqSpeed"); sp.value = localStorage.getItem(speedKey) || "1700";
    sp.onchange = () => { localStorage.setItem(speedKey, sp.value); if (play) { pause(); toggle(); } };

    function clearMarks() { marks.forEach(m => m.clear()); marks = []; }
    function highlight(st) {
      clearMarks();
      if (!cm || stale || !st || !st.range) return;
      const [a, b] = st.range;
      if (a == null || b == null || b <= a) return;
      try { marks.push(cm.markText(cm.posFromIndex(a), cm.posFromIndex(b), { className: "sql-hl" })); cm.scrollIntoView({ from: cm.posFromIndex(a), to: cm.posFromIndex(b) }, 60); } catch (e) { /* range outside the text */ }
    }

    function rail() {
      let tag = null, html = "";
      stages.forEach((s, k) => {
        const t = s.title.includes(" · ") ? s.title.split(" · ")[0] : (s.kind === "cte" && s.title.startsWith("WITH ") ? s.title.replace(" → result", "") : null);
        if (t !== tag) { tag = t; html += t ? `<span class="sqtag">${E(t)}</span>` : (k > 0 ? '<span class="sqtag">main query</span>' : ""); }
        const n = s.error ? "✗" : s.kind === "compare" ? (s.ok ? "✓" : "✗") : s.total;
        html += `<button class="sqpill ${k === i ? "on" : ""} ${k < i ? "past" : ""} ${s.error || (s.kind === "compare" && !s.ok) ? "bad" : ""} k-${s.kind}" data-k="${k}" title="${E(s.title)}"><b>${LABEL[s.kind] || s.kind}</b><span>${n}${s.kind === "group" ? "" : s.error || s.kind === "compare" ? "" : s.total === 1 ? " row" : " rows"}</span></button>`;
      });
      $("#sqRail").innerHTML = html || '<span class="muted">Nothing to show.</span>';
      $("#sqRail").querySelectorAll("[data-k]").forEach(b => b.onclick = () => { pause(); go(+b.dataset.k); });
      const on = $("#sqRail").querySelector(".on"); if (on) on.scrollIntoView({ block: "nearest", inline: "nearest" });
    }

    function tableHtml(cols, rows, o) {
      o = o || {};
      const keyIdx = cols.map((c, k) => (isKey(c) ? k : -1)).filter(k => k >= 0);
      const show = cols.map((c, k) => k).filter(k => !isKey(cols[k]));
      let gid = [];
      if (keyIdx.length) {
        const ids = new Map();
        gid = rows.map(r => { const k = keyIdx.map(x => norm(r[x])).join("|"); if (!ids.has(k)) ids.set(k, ids.size); return ids.get(k); });
      }
      const head = `<tr><th class="rn">#</th>${keyIdx.length ? '<th class="gk">group</th>' : ""}${show.map(k => `<th class="${o.newCols && o.newCols.includes(cols[k]) ? "newcol" : ""}">${E(cols[k])}</th>`).join("")}</tr>`;
      const body = rows.map((r, n) => {
        const cls = [o.rowCls && o.rowCls[n]].filter(Boolean).join(" ");
        const g = keyIdx.length ? `<td class="gk"><span class="gchip" style="background:${GROUP_COLORS[gid[n] % GROUP_COLORS.length]}">${gid[n] + 1}</span> ${keyIdx.map(x => val(r[x])).join(", ")}</td>` : "";
        const style = keyIdx.length ? ` style="--g:${GROUP_COLORS[gid[n] % GROUP_COLORS.length]}"` : "";
        return `<tr data-n="${n}" class="${cls}"${style}><td class="rn">${n + 1}</td>${g}${show.map(k => `<td class="${o.newCols && o.newCols.includes(cols[k]) ? "newcol" : ""}${typeof r[k] === "number" ? " num" : ""}">${val(r[k])}</td>`).join("")}</tr>`;
      }).join("");
      return `<table class="sqt"><thead>${head}</thead><tbody>${body || `<tr><td class="empty" colspan="${show.length + 1 + (keyIdx.length ? 1 : 0)}">no rows</td></tr>`}</tbody></table>`;
    }

    function sortedForGroups(cur) {
      const ki = cur.cols.map((c, k) => (isKey(c) ? k : -1)).filter(k => k >= 0);
      if (!ki.length) return cur;
      const idx = cur.rows.map((_, n) => n);
      const first = new Map(); cur.rows.forEach((r, n) => { const k = ki.map(x => norm(r[x])).join("|"); if (!first.has(k)) first.set(k, n); });
      idx.sort((a, b) => first.get(ki.map(x => norm(cur.rows[a][x])).join("|")) - first.get(ki.map(x => norm(cur.rows[b][x])).join("|")) || a - b);
      return Object.assign({}, cur, { rows: idx.map(n => cur.rows[n]), perm: idx });
    }

    function sqlSide(st) {
      if (!st || !st.sql) return "";
      return `<div class="vcard"><div class="vtitle"><b>Query run for this step</b></div><pre class="sqsql">${E(st.sql.replace(/^\s+/, ""))}</pre></div>`;
    }

    function banner(st, prev, df) {
      if (st.error) return `<span class="err"><b>This step fails:</b> ${E(st.error)}</span><div class="muted small" style="margin-top:4px">${E(st.title)}. Fix the highlighted part of your query.</div>`;
      const n = st.total, pn = prev ? prev.total : 0, c = E(st.clause || "");
      const rows = x => x + (x === 1 ? " row" : " rows");
      switch (st.kind) {
        case "from": return `<b>FROM</b> <code>${c}</code>: start with every row of this table. <b>${rows(n)}</b>, ${st.cols.length} columns.`;
        case "join": { const left = /\bleft\b/i.test(c), nul = left && st.rows.some(r => r.slice(prev ? prev.cols.length : 0).every(v => v === null)); return `<b>JOIN</b> <code>${c}</code>: glue on columns from another table wherever the condition matches. <b>${rows(pn)} → ${rows(n)}</b>.${nul ? " Rows with no match stay, with <b>NULL</b> in the new columns." : ""}`; }
        case "where": return `<b>WHERE</b> <code>${c}</code> keeps a row only when this is true. <b>${rows(pn)} → ${rows(n)}</b> (${pn - n} removed).`;
        case "group": { const ids = new Set(); const ki = st.cols.map((x, k) => (isKey(x) ? k : -1)).filter(k => k >= 0); st.rows.forEach(r => ids.add(ki.map(x => norm(r[x])).join("|"))); return `<b>GROUP BY</b> <code>${c}</code>: rows with the same value go into the same group, shown by colour. <b>${ids.size} group${ids.size === 1 ? "" : "s"}</b> from ${rows(n)}.`; }
        case "agg": return `<b>SELECT</b> after grouping: each group collapses into <b>one row</b> and the aggregate functions (COUNT, SUM, ...) are computed per group. <b>${rows(pn)} → ${rows(n)}</b>.`;
        case "having": return `<b>HAVING</b> <code>${c}</code> filters whole groups, after they are computed. <b>${rows(pn)} → ${rows(n)}</b> (${pn - n} removed).`;
        case "select": return st.agg && n === 1 && pn !== 1 ? `<b>SELECT</b> <code>${c}</code>: the aggregate function looks at all rows and returns <b>one row</b>.` : `<b>SELECT</b> <code>${c}</code>: pick or compute the output columns (${st.cols.length}). ${df.mode === "transform" || df.mode === "join" ? "New or changed columns are highlighted." : ""}`;
        case "distinct": return `<b>DISTINCT</b> removes repeated rows. <b>${rows(pn)} → ${rows(n)}</b>.`;
        case "order": return `<b>ORDER BY</b> <code>${c}</code>: the same rows, sorted.${df.mode === "same" ? " (They were already in this order.)" : ""}`;
        case "limit": return `<b>LIMIT</b> keeps only the first rows after sorting. <b>${rows(pn)} → ${rows(n)}</b>.`;
        case "cte": return `The <b>WITH</b> table <code>${E(st.cteName || st.title.replace("WITH ", ""))}</code> now holds these <b>${rows(n)}</b>. Later steps read from it like a normal table.`;
        case "set": return `<b>${E(st.clause || "UNION")}</b> combines the results. <b>${rows(n)}</b>.`;
        case "dml": return st.error ? "" : `${E(st.title)}: <b>${rows(n)}</b> now in the table.${prev && prev.rows ? ` Before: ${prev.total}.` : ""}`;
        case "result": return `<b>Result of your query</b>: ${rows(n)}.`;
        default: return E(st.title);
      }
    }

    function compareView(st) {
      const exp = st.expRows || [], got = st.rows || [];
      const ec = new Map(); exp.forEach(r => ec.set(rkey(r), (ec.get(rkey(r)) || 0) + 1));
      const gc = new Map(); got.forEach(r => gc.set(rkey(r), (gc.get(rkey(r)) || 0) + 1));
      const gcls = got.map(r => { const k = rkey(r); if ((ec.get(k) || 0) > 0) { ec.set(k, ec.get(k) - 1); return "okrow"; } return "extra"; });
      const ec2 = new Map(); exp.forEach(r => ec2.set(rkey(r), (ec2.get(rkey(r)) || 0) + 1));
      const ecls = exp.map(r => { const k = rkey(r); if ((gc.get(k) || 0) > 0) { gc.set(k, gc.get(k) - 1); return "okrow"; } return "miss"; });
      const ecols = st.expCols || exp[0] ? (st.expCols || (exp[0] || []).map((_, k) => "col" + (k + 1))) : [];
      return `<div class="sqcmp"><div><div class="lbl">Your output (${st.total} rows)</div>${tableHtml(st.cols, got, { rowCls: gcls })}</div>
        <div><div class="lbl">Expected (${st.expTotal} rows)</div>${tableHtml(ecols, exp, { rowCls: ecls })}</div></div>
        <div class="sqleg"><span class="okrow">matches</span> <span class="extra">your row is not expected</span> <span class="miss">expected row is missing from your output</span></div>`;
    }

    const rm = [];
    async function render(animate) {
      const my = ++token;
      const st = stages[i], prev = i > 0 ? stages[i - 1] : null;
      if (opt.onStage) opt.onStage(i);
      $("#sqInfo").textContent = stages.length ? `Step ${i + 1} / ${stages.length}` : "";
      $("#sqScrub").value = i; $("#sqPrev").disabled = $("#sqReset").disabled = i === 0; $("#sqNext").disabled = $("#sqEnd").disabled = i >= stages.length - 1;
      rail(); highlight(st);
      const tbl = $("#sqTbl"), side = $("#sqSide");
      if (!st) { tbl.innerHTML = ""; $("#sqBanner").innerHTML = trace.error ? `<span class="err">${E(trace.error)}</span>` : "Nothing to show."; return; }
      const df = (st.kind === "compare" || st.kind === "dml" && !prev) ? { mode: "none" } : diff(prev && prev.kind !== "compare" ? prev : null, st);
      $("#sqBanner").innerHTML = banner(st, prev, df) + (stale ? ' <span class="err">(your code changed since this trace, press Debug again)</span>' : "");
      $("#sqBanner").className = "banner" + (st.error ? " exc" : st.kind === "compare" ? (st.ok ? " ret" : " exc") : "");
      let extra = sqlSide(st);
      if (st.kind === "compare") {
        tbl.innerHTML = (st.ok ? '<div class="verdict ok">✓ Your output matches the expected output for this test.</div>' : `<div class="verdict bad">✗ Different from expected.<div class="small" style="font-weight:400;white-space:pre-wrap;margin-top:4px">${E(st.detail || "")}</div></div>`) + compareView(st);
        side.innerHTML = ""; return;
      }
      if (st.error) { tbl.innerHTML = `<div class="verdict bad">Error in this step</div><pre class="err">${E(st.error)}</pre>`; side.innerHTML = extra; return; }
      const cur = st.kind === "group" ? sortedForGroups(st) : st;
      if (st.kind === "group" && cur.perm && df.from && cur.perm.some((p, n) => p !== n)) df.mode = "reorder";
      const nWide = (st.cols || []).filter(c => !isKey(c)).length;
      const meta = `<div class="sqmeta"><b>${E(st.title)}</b><span class="muted small">${st.total} row${st.total === 1 ? "" : "s"} × ${nWide} column${nWide === 1 ? "" : "s"}${st.total > st.rows.length ? ` (showing the first ${st.rows.length})` : ""}</span></div>`;
      const removedBox = (df.mode === "filter" && df.removed.length) ? `<details class="sqrem"><summary>${df.removed.length} row${df.removed.length === 1 ? "" : "s"} removed by this step</summary>${tableHtml(prev.cols.filter(c => !isKey(c)), df.removed.map(r => prev.rows[r].filter((_, k) => !isKey(prev.cols[k]))), { rowCls: df.removed.map(() => "gone") })}</details>` : "";
      const finalHtml = () => { tbl.innerHTML = meta + tableHtml(cur.cols, cur.rows, { newCols: df.added }) + removedBox; side.innerHTML = extra; };
      if (!animate || my !== token || !tbl.animate || matchMedia("(prefers-reduced-motion: reduce)").matches) { finalHtml(); return; }
      side.innerHTML = extra;
      const fin = anim => Promise.race([Promise.all(anim.map(a => a.finished.catch(() => {}))), new Promise(r => setTimeout(r, 2400))]); // the timeout keeps the view correct if the browser pauses animations (hidden tab)
      try {
        if (df.mode === "filter") {
          // show the previous rows, flash the doomed ones red and fade them out, then settle on the new state
          const pcols = prev.cols, flags = prev.rows.map((_, n) => (df.removed.includes(n) ? "doomed" : "keepr"));
          tbl.innerHTML = meta + tableHtml(pcols, prev.rows, { rowCls: flags });
          const rows = [...tbl.querySelectorAll("tbody tr")];
          await new Promise(r => setTimeout(r, 450)); if (my !== token) return;
          const gone = rows.filter(r => r.classList.contains("doomed")), kept = rows.filter(r => r.classList.contains("keepr"));
          const a = [];
          gone.forEach((r, k) => a.push(r.animate([{ background: "rgba(248,81,73,.45)", opacity: 1 }, { background: "rgba(248,81,73,.45)", opacity: .9, offset: .35 }, { opacity: 0, transform: "translateX(40px)" }], { duration: 900, delay: k * 90, fill: "forwards", easing: "ease-in" })));
          kept.forEach(r => a.push(r.animate([{ background: "rgba(63,185,80,.35)" }, { background: "transparent" }], { duration: 900, easing: "ease-out" })));
          await fin(a); if (my !== token) return;
          if (gone.length) { gone.forEach(r => { r.style.display = "none"; }); await new Promise(r => setTimeout(r, 120)); }
          if (my !== token) return; finalHtml();
          return;
        }
        if (df.mode === "reorder") {
          finalHtml();
          const rows = [...tbl.querySelectorAll("tbody tr")]; if (!rows.length) return;
          const h = rows[0].getBoundingClientRect().height;
          const perm = st.kind === "group" && cur.perm ? cur.perm : null;
          const a = [];
          rows.forEach((r, n) => {
            const old = df.from[perm ? perm[n] : n]; if (old < 0 || old === n) return;
            a.push(r.animate([{ transform: `translateY(${(old - n) * h}px)`, background: "rgba(79,156,249,.35)", position: "relative", zIndex: 2 }, { transform: "none", background: "transparent" }], { duration: 1100, easing: "cubic-bezier(.2,.8,.2,1)" }));
          });
          await fin(a); return;
        }
        // transform / join / none: fade the new table in row by row, flash new columns
        finalHtml();
        const rows = [...tbl.querySelectorAll("tbody tr")], a = [];
        rows.slice(0, 40).forEach((r, k) => a.push(r.animate([{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], { duration: 380, delay: Math.min(k * 45, 700), fill: "backwards", easing: "ease-out" })));
        tbl.querySelectorAll(".newcol").forEach(c => a.push(c.animate([{ background: "rgba(163,113,247,.5)" }, { background: "rgba(163,113,247,.14)" }], { duration: 1400, easing: "ease-out" })));
        await fin(a);
      } catch (e) { if (my === token) finalHtml(); }
    }

    function go(k, animate) { if (!stages.length) return; const prevI = i; i = Math.max(0, Math.min(stages.length - 1, k)); render(animate === undefined ? i === prevI + 1 : animate); }
    function pause() { clearInterval(play); play = null; const b = $("#sqPlay"); if (b) b.textContent = "▶ Play"; }
    function toggle() {
      if (play) return pause();
      if (i >= stages.length - 1) go(0, false);
      $("#sqPlay").textContent = "⏸ Pause";
      play = setInterval(() => { if (i >= stages.length - 1) { pause(); return; } go(i + 1, true); }, +sp.value);
    }
    $("#sqReset").onclick = () => { pause(); go(0, false); };
    $("#sqPrev").onclick = () => { pause(); go(i - 1, false); };
    $("#sqNext").onclick = () => { pause(); go(i + 1, true); };
    $("#sqEnd").onclick = () => { pause(); go(stages.length - 1, false); };
    $("#sqPlay").onclick = toggle;
    $("#sqScrub").oninput = e => { pause(); go(+e.target.value, false); };
    $("#sqFocus").onclick = () => { opt.wide && opt.wide(); };
    // open on the first step that fails or on the first step otherwise
    i = Math.min(i, Math.max(0, stages.length - 1)); render(!opt.start);
    return {
      destroy() { destroyed = true; pause(); clearMarks(); token++; },
      setStale(v) { stale = v; if (v) clearMarks(); else highlight(stages[i]); if (!destroyed) { const b = $("#sqBanner"); if (b && v && !/changed since/.test(b.textContent)) b.insertAdjacentHTML("beforeend", ' <span class="err">(your code changed since this trace, press Debug again)</span>'); } },
      key(e) {
        const k = e.key;
        if (k === "ArrowRight") { e.preventDefault(); pause(); go(i + 1, true); }
        else if (k === "ArrowLeft") { e.preventDefault(); pause(); go(i - 1, false); }
        else if (k === "Home") { e.preventDefault(); pause(); go(0, false); }
        else if (k === "End") { e.preventDefault(); pause(); go(stages.length - 1, false); }
        else if (k === " ") { e.preventDefault(); toggle(); }
      },
    };
  }
  return { mount, diff };
})();
if (typeof module !== "undefined") module.exports = SqlViz;
