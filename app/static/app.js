"use strict";
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const E = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const dur = s => { s = Math.round(s || 0); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60); return h ? `${h}h ${m}m` : m ? `${m}m ${s % 60}s` : `${s}s`; };
const ago = ts => { if (!ts) return "never"; const d = (Date.now() - new Date(ts)) / 1000; return d < 90 ? "just now" : d < 3600 ? Math.round(d / 60) + " min ago" : d < 86400 ? Math.round(d / 3600) + " h ago" : Math.round(d / 86400) + " d ago"; };
const today = () => new Date().toLocaleDateString("en-CA");

let cleanups = [];
const onCleanup = f => cleanups.push(f);

let HOSTED = false; // set from /api/me: in hosted mode the visitor's browser (Pyodide) runs the code, not the server
const SQLSET = new Set(); // slugs of SQL problems: these always run in the browser (sql.js), even on a local server
async function hostedExec(slug, kind, body) {
  const prep = await api("POST", `/api/problems/${slug}/${kind}-prepare`, body);
  if (SQLSET.has(slug)) {
    if (kind === "trace") {
      const c = prep.cases[0];
      const t = await SqlRun.trace({ code: body.code, setup: c.setup, expected: c.expected || null, ordered: !!c.ordered, verify: prep.req.verify });
      if (t.timeout) throw new Error("Time Limit Exceeded: the query ran for too long, so it could not be debugged.");
      return { sqlTrace: t, input_text: c.setup };
    }
    const out = await SqlRun.run(prep.req, prep.cases);
    return api("POST", `/api/problems/${slug}/${kind}-finish`, Object.assign({}, body, { fatal: out.fatal, results: out.results }));
  }
  let out;
  try { out = await PyRun.run(prep.req, prep.cases); }
  catch (e) { throw new Error("The in-browser Python engine could not start (" + e.message + "). Reload the page and try again."); }
  return api("POST", `/api/problems/${slug}/${kind}-finish`, Object.assign({}, body, { fatal: out.fatal, results: out.results }));
}
async function api(method, url, body) {
  if (method === "POST") { const m = url.match(/^\/api\/problems\/([^/]+)\/(run|trace)$/); if (m && (HOSTED || SQLSET.has(m[1]))) return hostedExec(m[1], m[2], body || {}); }
  const opt = { method, headers: { "Content-Type": "application/json" } };
  if (method !== "GET") opt.body = JSON.stringify(body || {});
  const r = await fetch(url, opt);
  let data = {};
  try { data = await r.json(); } catch { /* not json */ }
  if (r.status === 401) { if (location.hash !== "#/login") location.hash = "#/login"; throw new Error("Please sign in"); }
  if (!r.ok) throw new Error(data.error || r.statusText);
  return data;
}
let toastT;
function toast(msg, kind = "") {
  const t = $("#toast"); t.textContent = msg; t.className = kind; t.hidden = false;
  clearTimeout(toastT); toastT = setTimeout(() => (t.hidden = true), 4500);
}
function dialog(html) { $("#dlgBody").innerHTML = html; $("#dlg").showModal(); }
const guard = fn => async (...a) => { try { return await fn(...a); } catch (e) { if (e.message !== "Please sign in") toast(e.message, "bad"); } };

/* ------------------------------------------------------------------ router */
const routes = [
  [/^#\/?$/, viewDash], [/^#\/problems$/, viewList], [/^#\/p\/([a-z0-9-]+)$/, viewProblem],
  [/^#\/learn\/?$/, viewLearn], [/^#\/learn\/([a-z0-9-]+)$/, viewLesson],
  [/^#\/review$/, viewReview], [/^#\/new$/, viewNew], [/^#\/login$/, viewLogin], [/^#\/account$/, viewAccount],
];
async function route() {
  cleanups.forEach(f => { try { f(); } catch { /* ignore */ } }); cleanups = [];
  const h = location.hash || "#/";
  const view = $("#view");
  view.className = ""; view.innerHTML = '<div class="muted">Loading…</div>';
  $$("nav a[data-nav]").forEach(a => a.classList.toggle("on", (h === "#/" && a.dataset.nav === "dash") || (h.startsWith("#/problems") || h.startsWith("#/p/")) && a.dataset.nav === "problems" || h.startsWith("#/" + a.dataset.nav)));
  for (const [re, fn] of routes) {
    const m = h.match(re);
    if (m) { try { await fn(...m.slice(1)); } catch (e) { if (e.message !== "Please sign in") view.innerHTML = `<div class="box err">${/^Not found/.test(e.message) ? "That problem or page does not exist. <a href=\"#/problems\">Browse problems</a>" : "Something went wrong: " + E(e.message)}</div>`; } refreshBadge(); return; }
  }
  view.innerHTML = '<div class="box">Page not found. <a href="#/">Go to the dashboard</a></div>';
}
async function refreshBadge() {
  try { const due = await api("GET", "/api/reviews"); const b = $("#dueBadge"); b.hidden = !due.length; b.textContent = due.length; } catch { /* signed out */ }
}
window.addEventListener("hashchange", route);

/* --------------------------------------------------------------- dashboard */
async function viewDash() {
  const [s, next, lessons] = await Promise.all([api("GET", "/api/stats"), api("GET", "/api/suggestions").catch(() => []), api("GET", "/api/learn").catch(() => [])]);
  const lstudy = lessons.filter(l => l.status === "studying"), lnext = lstudy[0] || lessons.find(l => l.status === "todo"), lconf = lessons.filter(l => l.status === "confident").length;
  const t = s.totals, pct = t.problems ? Math.round(t.solved / t.problems * 100) : 0;
  const diffs = ["Easy", "Medium", "Hard", "Unknown"].filter(d => s.by_difficulty[d]).map(d => {
    const x = s.by_difficulty[d];
    return `<div style="margin:8px 0"><div class="row"><span class="diff-${d}">${d}</span><span class="sp"></span><span class="muted small">${x.solved} / ${x.total}</span></div><div class="bar"><i style="width:${x.total ? x.solved / x.total * 100 : 0}%"></i></div></div>`;
  }).join("");
  const first = new Date(s.activity[0].date + "T00:00:00").getDay();
  const lvl = n => n === 0 ? "" : n === 1 ? "l1" : n <= 3 ? "l2" : n <= 6 ? "l3" : "l4";
  const heat = '<i style="visibility:hidden"></i>'.repeat(first) + s.activity.map(a => `<i class="${lvl(a.count)}" title="${a.date}: ${a.count} attempt${a.count === 1 ? "" : "s"}"></i>`).join("");
  const goal = Number(localStorage.getItem("lc.goal")) || 1, did = s.today.practised;
  const go = s.resume ? { slug: s.resume.slug, label: "Continue " + s.resume.title } : next.length ? { slug: next[0].slug, label: "Start " + next[0].title } : null;
  const fresh = !s.recent.length && !t.solved;
  $("#view").innerHTML = `
    <div class="row" style="margin-bottom:16px"><h1 style="margin:0">Dashboard</h1><span class="sp"></span>${go ? `<a class="btn primary" href="#/p/${go.slug}">${E(go.label)}</a>` : ""}</div>
    ${fresh ? `<div class="box intro"><h2>Start here</h2><p>Open a problem, write your solution and run it against the tests. When a test fails, Debug steps through your code and shows your data as it changes. Solved problems come back for review on a schedule.</p><div class="row"><a class="btn primary" href="#/roadmap">Follow the roadmap</a><a class="btn" href="#/problems">Browse all problems</a></div></div>` : ""}
    <div class="grid g4">
      <div class="box"><h2>Solved</h2><div class="stat">${t.solved}<small> / ${t.problems} (${pct}%)</small></div></div>
      <div class="box"><h2>Streak</h2><div class="stat">${s.streak.current}<small> day${s.streak.current === 1 ? "" : "s"} · best ${s.streak.longest}</small></div>
        <div class="goal"><div class="row small"><span>Today ${did} of ${goal}</span><span class="sp"></span><select id="goalSel" title="Daily goal" aria-label="Daily goal">${[1, 2, 3, 5].map(n => `<option value="${n}" ${n === goal ? "selected" : ""}>${n} a day</option>`).join("")}</select></div><div class="bar"><i style="width:${Math.min(100, did / goal * 100)}%"></i></div>
        <div class="muted small" style="margin-top:6px">One missed day a week keeps your streak</div></div></div>
      <div class="box"><h2>Reviews due</h2><div class="stat">${s.due_count}</div>${s.due_count ? '<a href="#/review">Start review →</a>' : '<span class="muted small">Nothing due today</span>'}</div>
      <div class="box"><h2>Time practised</h2><div class="stat">${dur(s.time_spent_s)}</div><span class="muted small">${t.attempted} in progress · ${t.todo} not started</span></div>
    </div>
    ${lessons.length ? `<div class="box" style="margin-top:14px"><div class="row"><h2 style="margin:0">Learn</h2><span class="sp"></span><span class="muted small">${lconf} of ${lessons.length} lessons confident</span></div><div class="bar" style="margin:10px 0"><i style="width:${lconf / lessons.length * 100}%"></i></div>${lnext ? `<p style="margin:0">${lstudy.length ? "Pick up where you left off" : "Start with"}: <a href="#/learn/${lnext.slug}">${E(lnext.title)}</a> <span class="muted small">(${E(lnext.track)})</span></p>` : `<p class="muted" style="margin:0">Everything is marked confident. Revisit the flashcards from time to time.</p>`}</div>` : ""}
    ${next.length ? `<div class="box" style="margin-top:14px"><h2>Practice next</h2><table class="list"><tbody>${next.map(n => `<tr><td><a href="#/p/${n.slug}">${E(n.title)}</a></td><td class="diff-${E(n.difficulty)}">${E(n.difficulty)}</td><td class="muted small">${E(n.reason)}</td></tr>`).join("")}</tbody></table></div>` : ""}
    <div class="grid g2" style="margin-top:14px">
      <div class="box"><h2>Last 12 weeks</h2><div class="heat">${heat}</div>
        <h2 style="margin-top:16px">Recent attempts</h2>
        ${s.recent.length ? `<table class="list"><tbody>${s.recent.map(a => `<tr><td><a href="#/p/${a.slug}">${E(a.title)}</a></td><td class="${a.all_passed ? "st-solved" : "muted"}">${a.passed}/${a.total} passed</td><td class="muted small">${ago(a.ts)}</td></tr>`).join("")}</tbody></table>` : '<div class="muted">No attempts yet</div>'}
      </div>
      <div class="box"><h2>By difficulty</h2>${diffs || '<span class="muted">No problems yet.</span>'}
        <h2 style="margin-top:16px">By topic</h2>
        <div>${s.by_tag.slice(0, 24).map(g => `<a class="tag" href="#/problems" data-tag="${E(g.tag)}">${E(g.tag)} ${g.solved}/${g.total}</a>`).join("") || '<span class="muted">No tags yet.</span>'}</div>
      </div>
    </div>
    <p class="muted small" style="margin-top:14px"><a href="/api/export" download>Download my data (JSON)</a></p>`;
  $$("[data-tag]").forEach(a => a.addEventListener("click", () => sessionStorage.setItem("lc.tag", a.dataset.tag)));
  $("#goalSel").onchange = e => { localStorage.setItem("lc.goal", e.target.value); viewDash(); };
}

/* ------------------------------------------------------------ problem list */
async function viewList() {
  const all = await api("GET", "/api/problems");
  const tags = [...new Set(all.flatMap(p => p.tags))].sort();
  const plats = [...new Set(all.map(p => p.platform))].sort();
  const pre = sessionStorage.getItem("lc.tag") || ""; sessionStorage.removeItem("lc.tag");
  $("#view").innerHTML = `
    <h1>Problems <span class="muted small">${all.length} total</span></h1>
    <div class="row" style="margin-bottom:12px">
      <input id="q" placeholder="Search title or number…" style="min-width:240px">
      <select id="fs"><option value="">Any status</option><option>todo</option><option>attempted</option><option>solved</option></select>
      <select id="fd"><option value="">Any difficulty</option><option>Easy</option><option>Medium</option><option>Hard</option></select>
      <select id="fp"><option value="">Any platform</option>${plats.map(p => `<option>${E(p)}</option>`).join("")}</select>
      <select id="ft"><option value="">Any topic</option>${tags.map(t => `<option ${t === pre ? "selected" : ""}>${E(t)}</option>`).join("")}</select>
      <select id="fo"><option value="num">Sort: number</option><option value="recent">Sort: recent attempt</option><option value="diff">Sort: difficulty</option></select>
      <select id="fl"><option value="">Any lab week</option><option value="any">Lab problems only</option><option value="star">Lab graded ★ only</option>${[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(w => `<option value="w${w}">Lab week ${w}</option>`).join("")}<option value="w0">Lab bonus set</option></select>
      <label style="display:inline;margin:0"><input type="checkbox" id="ffav"> Favourites only</label>
      <span class="sp"></span><button id="rnd">Random unsolved</button><button id="fclr" class="ghost">Clear filters</button>
    </div>
    <div class="box" style="padding:4px 8px"><table class="list"><thead><tr><th></th><th>#</th><th>Title</th><th>Platform</th><th>Difficulty</th><th>Topics</th><th>Review</th><th>Last</th></tr></thead><tbody id="rows"></tbody></table></div>`;
  const rank = { Easy: 1, Medium: 2, Hard: 3, Unknown: 4 };
  const FIDS = ["q", "fs", "fd", "fp", "ft", "fo", "ffav", "fl"];
  try {
    const saved = JSON.parse(localStorage.getItem("lc.filters") || "{}");
    FIDS.forEach(id => { if (id === "ft" && pre) return; const el = $("#" + id), v = saved[id]; if (v === undefined) return; if (el.type === "checkbox") el.checked = !!v; else { el.value = v; if (el.value !== v) el.value = ""; } });
  } catch { /* ignore a damaged saved value */ }
  const draw = () => {
    localStorage.setItem("lc.filters", JSON.stringify(Object.fromEntries(FIDS.map(id => [id, $("#" + id).type === "checkbox" ? $("#" + id).checked : $("#" + id).value]))));
    const q = $("#q").value.toLowerCase(), fs = $("#fs").value, fd = $("#fd").value, fp = $("#fp").value, ft = $("#ft").value, fav = $("#ffav").checked, so = $("#fo").value, fl = $("#fl").value;
    const labOk = p => !fl || (p.lab && (fl === "any" || (fl === "star" ? p.lab.star : "w" + p.lab.week === fl)));
    let rows = all.filter(p => (!q || (p.title + " " + p.pid).toLowerCase().includes(q)) && (!fs || p.status === fs) && (!fd || p.difficulty === fd) && (!fp || p.platform === fp) && (!ft || p.tags.includes(ft)) && (!fav || p.favorite) && labOk(p));
    rows.sort((a, b) => so === "recent" ? (b.last_attempt_at || "").localeCompare(a.last_attempt_at || "") : so === "diff" ? rank[a.difficulty] - rank[b.difficulty] || a.title.localeCompare(b.title) : a.platform.localeCompare(b.platform) || (a.number ?? 1e9) - (b.number ?? 1e9) || a.title.localeCompare(b.title));
    $("#rows").innerHTML = rows.map(p => `<tr><td class="st-${p.status}" title="${p.status}">${p.status === "solved" ? "✔" : p.status === "attempted" ? "◐" : "○"}</td><td class="muted">${E(p.pid)}</td>
      <td><a href="#/p/${p.slug}">${E(p.title)}</a>${p.favorite ? " ★" : ""}${p.lab ? ` <span class="tag" title="SSSIHL lab ${p.lab.week ? "week " + p.lab.week : "bonus set"}${p.lab.star ? ", graded" : ""}">${p.lab.week ? "L" + p.lab.week : "L+"}${p.lab.star ? "★" : ""}</span>` : ""}${p.has_json ? "" : ' <span class="tag">no tests yet</span>'}</td><td><span class="plat">${E(p.platform)}</span></td><td class="diff-${p.difficulty}">${p.difficulty}</td>
      <td>${p.tags.slice(0, 3).map(t => `<span class="tag">${E(t)}</span>`).join("")}</td><td class="muted small">${p.due ? (p.due <= today() ? '<b class="err">due</b>' : p.due) : ""}</td><td class="muted small">${ago(p.last_attempt_at)}</td></tr>`).join("") || '<tr><td colspan="8" class="muted">No problems match.</td></tr>';
  };
  ["q", "fs", "fd", "fp", "ft", "fo", "ffav", "fl"].forEach(id => $("#" + id).addEventListener("input", draw));
  $("#fclr").onclick = () => { FIDS.forEach(id => { const el = $("#" + id); if (el.type === "checkbox") el.checked = false; else el.value = id === "fo" ? "num" : ""; }); draw(); };
  $("#rnd").onclick = () => { const c = all.filter(p => p.status !== "solved" && p.has_tests); if (c.length) location.hash = "#/p/" + c[Math.floor(Math.random() * c.length)].slug; else toast("Nothing unsolved is left", "ok"); };
  draw();
}

/* ----------------------------------------------------------------- problem */
async function viewProblem(slug) {
  const P = await api("GET", `/api/problems/${slug}`);
  $("#view").className = "wide";
  const style = P.style;
  if (style === "sql") SQLSET.add(slug); else SQLSET.delete(slug);
  let session0 = Date.now(), dirty = false, saveT = null, hintsShown = 0, D = null, bps = new Set(), playTimer = null, curLine = null, errLine = null;
  const vizMode = { v: localStorage.getItem("lc.vizmode") || "cells" };
  const inputHelp = { solution: "One argument per line, in order, as JSON/Python literals.\nExample:\n[2,7,11,15]\n9", function: "One argument per line, in order, as JSON/Python literals.", design: "Line 1: the operations list\nLine 2: the arguments list\nExample:\n[\"LRUCache\",\"put\",\"get\"]\n[[2],[1,1],[1]]", stdin: "The exact text your program will read from stdin.", sql: "The tables for this test: CREATE TABLE and INSERT statements.\nExample:\nCREATE TABLE t (id INTEGER, name TEXT);\nINSERT INTO t VALUES (1, 'a'), (2, 'b');" }[style];
  const expHelp = style === "stdin" ? "Expected output" : style === "sql" ? 'Expected rows, as a list of rows, e.g. [[1, "a"], [2, "b"]]' : "Expected return value (JSON/Python literal)";

  $("#view").innerHTML = `
  <div class="pgrid">
    <div class="pcol">
      <div class="tabs" id="ltabs">${(style === "sql" ? ["desc:Description", "tables:Tables", "hints:Hints", "sol:Solutions", "notes:Notes", "hist:History"] : ["desc:Description", "hints:Hints", "sol:Solutions", "notes:Notes", "hist:History"]).map(t => `<button data-t="${t.split(":")[0]}">${t.split(":")[1]}</button>`).join("")}</div>
      <div class="pane" id="lpane"></div>
    </div>
    <div class="right">
      <div class="editorbox">
        <div class="toolbar">
          <button class="primary" id="bRun" title="Run all tests (Ctrl+Enter)">▶ Run all</button>
          <button id="bDbg" title="Debug the first failing/selected test">Debug</button>
          <button id="bReset" class="ghost">Reset to starter</button><span class="fsz" role="group" aria-label="Editor text size"><button class="ghost small" id="fsDn" title="Smaller text" aria-label="Smaller text">A-</button><button class="ghost small" id="fsUp" title="Larger text" aria-label="Larger text">A+</button></span>
          <span class="sp"></span><span id="mockbar" class="tag" hidden></span><button id="mockEnd" class="small danger" hidden>End interview</button><span class="muted small" id="saveSt">saved</span><span class="muted small mono" id="timer">0:00</span>
        </div>
        <div id="ed" style="flex:1;min-height:0;display:flex;flex-direction:column"></div>
      </div>
      <div class="bottom">
        <div class="tabs" id="btabs"><button data-t="tests" class="on">Test cases</button><button data-t="result">Result</button><button data-t="debug">Debugger</button></div>
        <div class="pane" id="bpane"></div>
      </div>
    </div>
  </div>`;

  /* ---- editor */
  const cm = CodeMirror($("#ed"), {
    value: P.code, mode: style === "sql" ? "text/x-sqlite" : "python", lineNumbers: true, indentUnit: 4, matchBrackets: true, autoCloseBrackets: true,
    gutters: ["CodeMirror-linenumbers", "bp"], extraKeys: {
      Tab: c => c.somethingSelected() ? c.indentSelection("add") : c.replaceSelection("    ", "end"),
      "Shift-Tab": c => c.indentSelection("subtract"), "Ctrl-Enter": () => runAll(), "Cmd-Enter": () => runAll(), "Ctrl-S": () => save(), "Cmd-S": () => save(),
    },
  });
  cm.getWrapperElement().style.flex = "1"; cm.getWrapperElement().style.minHeight = "0";
  const setFs = n => { n = Math.max(11, Math.min(22, n)); localStorage.setItem("lc.fs", n); cm.getWrapperElement().style.fontSize = n + "px"; cm.refresh(); };
  setFs(Number(localStorage.getItem("lc.fs")) || 14);
  $("#fsDn").onclick = () => setFs((Number(localStorage.getItem("lc.fs")) || 14) - 1);
  $("#fsUp").onclick = () => setFs((Number(localStorage.getItem("lc.fs")) || 14) + 1);
  setTimeout(() => cm.refresh(), 30);
  const save = async () => { clearTimeout(saveT); if (!dirty) return; await api("PUT", `/api/problems/${slug}/code`, { code: cm.getValue() }); dirty = false; $("#saveSt").textContent = "saved"; };
  cm.on("change", () => { dirty = true; $("#saveSt").textContent = "unsaved…"; clearTimeout(saveT); saveT = setTimeout(guard(save), 1500); if (D) { D.stale = true; if (D.ctl) D.ctl.setStale(true); } });
  cm.on("gutterClick", (c, n) => {
    const line = n + 1;
    if (bps.has(line)) { bps.delete(line); c.setGutterMarker(n, "bp", null); } else { bps.add(line); const m = document.createElement("span"); m.className = "bp-marker"; m.textContent = "●"; c.setGutterMarker(n, "bp", m); }
  });
  const tick = setInterval(() => { const s = Math.round((Date.now() - session0) / 1000); $("#timer").textContent = Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); }, 1000);
  const beat = setInterval(() => { if (document.visibilityState === "visible") api("POST", `/api/problems/${slug}/time`, { seconds: 30 }).catch(() => {}); }, 30000);
  onCleanup(() => { clearInterval(tick); clearInterval(beat); clearInterval(playTimer); document.removeEventListener("keydown", onKey); if (dirty) api("PUT", `/api/problems/${slug}/code`, { code: cm.getValue() }).catch(() => {}); });

  /* ---- mock interview */
  const mock = mockFor(slug);
  if (!mock && mockRunning()) $$("#ltabs [data-t=hints], #ltabs [data-t=sol]").forEach(b => (b.style.display = "none"));  // a mock is on: no peeking at other problems either
  if (mock) {
    $$("#ltabs [data-t=hints], #ltabs [data-t=sol]").forEach(b => (b.style.display = "none"));
    $("#mockbar").hidden = false; $("#mockEnd").hidden = false;
    const mt = setInterval(() => { const left = Math.max(0, Math.round((mock.end - Date.now()) / 1000)); $("#mockbar").textContent = "Time left " + Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0"); if (left <= 0) { clearInterval(mt); toast("Time is up! Wrap up and state your complexity.", "bad"); } }, 500);
    onCleanup(() => clearInterval(mt));
    $("#mockEnd").onclick = () => {
      const passed = lastResult && lastResult.verdict === "Accepted";
      sessionStorage.removeItem("lc.mock"); clearInterval(mt);
      dialog(`<h2>Interview finished</h2><p>${passed ? '<b class="st-solved">Your last run was Accepted.</b>' : '<b class="err">Your last run was not Accepted.</b> Keep this one on your list.'}</p>
        <p>Used ${Math.round((mock.minutes * 60000 - Math.max(0, mock.end - Date.now())) / 60000)} of ${mock.minutes} minutes.</p><p class="muted small">Check yourself: did you state the brute force first, handle edge cases, and say the time and space complexity?</p>
        <p>Hints and reference solutions are unlocked now.</p><button id="mDone" class="primary">OK</button>`);
      $("#mDone").onclick = () => { $("#dlg").close(); $$("#ltabs button").forEach(b => (b.style.display = "")); $("#mockbar").hidden = $("#mockEnd").hidden = true; };
    };
  }

  /* ---- left pane */
  let ltab = "desc";
  const setLeft = t => {
    ltab = t; $$("#ltabs button").forEach(b => b.classList.toggle("on", b.dataset.t === t));
    const pane = $("#lpane");
    if (t === "desc") {
      pane.innerHTML = `<div class="row"><h1 style="margin:0">${E(P.pid)}. ${E(P.title)}</h1><span class="sp"></span><button class="ghost" id="fav" title="Favourite">${P.progress.favorite ? "★" : "☆"}</button></div>
        <div class="row" style="margin:6px 0 12px"><span class="diff-${P.difficulty}"><b>${P.difficulty}</b></span><span class="plat">${E(P.platform)}</span>${P.tags.map(x => `<span class="tag">${E(x)}</span>`).join("")}
          <span class="sp"></span><select id="stSel">${["todo", "attempted", "solved"].map(s => `<option ${P.progress.status === s ? "selected" : ""}>${s}</option>`).join("")}</select></div>
        <div class="statement">${P.statement || '<p class="muted">No statement yet for this problem.</p>'}</div>
        ${P.has_solutions && !(!mock && mockRunning()) && !(mock) ? '<div class="watchbar"><button id="pvOpen" class="primary">👁 Picture the examples</button><span class="muted small">Draws the input and expected output. It does not show how to solve it.</span></div>' : ""}
        <div class="row small muted" style="margin-top:14px">${P.url ? `<a href="${E(P.url)}" target="_blank" rel="noopener">Open original ↗</a>` : ""}${P.has_legacy ? `<a href="/legacy/${slug}/" target="_blank">Classic debugger page ↗</a>` : ""}${P.review ? `<span>Next review: ${E(P.review.due)}</span>` : ""}${!P.has_json ? '<span class="err">No problem.json yet. Add one to enable tests.</span>' : ""}</div>`;
      if ($("#pvOpen")) $("#pvOpen").onclick = guard(() => (P.style === "sql" || SQLSET.has(slug)) ? setLeft("tables") : PVis.example(slug, P));
      $("#fav").onclick = guard(async () => { P.progress.favorite = P.progress.favorite ? 0 : 1; await api("PUT", `/api/problems/${slug}/favorite`, { favorite: !!P.progress.favorite }); setLeft("desc"); });
      $("#stSel").onchange = guard(async e => { const r = await api("PUT", `/api/problems/${slug}/status`, { status: e.target.value }); P.progress = r.progress; P.review = r.review; toast("Status: " + e.target.value, "ok"); });
    } else if (t === "tables") {
      const opts = [...P.official_tests.filter(x => x.example), ...P.custom_tests];
      pane.innerHTML = opts.length ? `<p class="muted">The tables your query runs on. Every test has its own data. SQLite dialect: use <code>IFNULL</code>, <code>julianday()</code>, <code>strftime()</code> instead of MySQL-only functions.</p><select id="tblSel">${opts.map((x, k) => `<option value="${k}">${x.example ? "Example " + (k + 1) : "Custom test"}</option>`).join("")}</select><div id="tblOut" style="margin-top:10px"></div>` : '<div class="muted">No example data yet.</div>';
      const show = async k => {
        const o = opts[k]; const out = $("#tblOut"); if (!o || !out) return; out.innerHTML = '<div class="muted">Loading…</div>';
        try {
          const tb = await SqlRun.tables(o.input_text || o.args_text);
          if (tb.timeout) throw new Error("timed out");
          out.innerHTML = tb.map(x => `<div class="vcard"><div class="vtitle"><b class="mono">${E(x.name)}</b><span>${x.total} row${x.total === 1 ? "" : "s"}</span></div>
            <details class="small"><summary class="muted">column types</summary><pre class="sqsql">${E(x.ddl)}</pre></details>
            <table class="sqt"><thead><tr>${x.cols.map(c => `<th>${E(c)}</th>`).join("")}</tr></thead><tbody>${x.rows.map(r => `<tr>${r.map(v => `<td class="${typeof v === "number" ? "num" : ""}">${v === null ? '<i class="nul">NULL</i>' : E(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`).join("");
        } catch (e) { out.innerHTML = `<div class="err">Could not load the tables: ${E(e.message)}</div>`; }
      };
      const sel = $("#tblSel"); if (sel) { sel.onchange = () => show(+sel.value); show(0); }
    } else if (t === "hints") {
      const hs = P.hints || [];
      pane.innerHTML = hs.length ? `<p class="muted">Hints go from gentle to nearly-the-answer. Try after each one.</p>${hs.slice(0, hintsShown).map((h, k) => `<div class="hintbox"><b>Hint ${k + 1}.</b> ${h}</div>`).join("")}${hintsShown < hs.length ? `<button id="moreHint">Show hint ${hintsShown + 1} of ${hs.length}</button>` : '<div class="muted">That is every hint. See the Solutions tab if you are still stuck.</div>'}` : '<div class="muted">No hints for this problem yet.</div>';
      const b = $("#moreHint"); if (b) b.onclick = () => { hintsShown++; setLeft("hints"); };
    } else if (t === "sol") {
      pane.innerHTML = P.has_solutions ? '<p class="muted">Try it yourself first. Reference solutions are one click away.</p><button id="showSol">Show reference solutions</button><div id="sols"></div>' : '<div class="muted">No reference solutions for this problem yet.</div>';
      const b = $("#showSol");
      if (b) b.onclick = guard(async () => {
        const sols = await api("GET", `/api/problems/${slug}/solutions`); b.remove();
        $("#sols").innerHTML = sols.map((s, k) => `<div class="sol"><div class="row"><b>${E(s.name)}</b><span class="tag">time ${E(s.time || "?")}</span><span class="tag">space ${E(s.space || "?")}</span><span class="sp"></span><button class="small" data-watch="${k}">▶ Watch it run</button><button class="small" data-use="${k}">Load into editor</button></div><p>${E(s.explanation || "")}</p><pre>${E(s.code)}</pre></div>`).join("");
        $$("[data-watch]").forEach(x => x.onclick = guard(() => PVis.open(slug, P, { sol: +x.dataset.watch })));
        $$("[data-use]").forEach(x => x.onclick = () => { if (confirm("Replace the code in your editor with this solution? Your current code stays in History if you have run it.")) { cm.setValue(sols[+x.dataset.use].code); toast("Loaded"); } });
      });
    } else if (t === "notes") {
      const solved = P.progress.status === "solved";
      pane.innerHTML = `<div id="guide">${solved ? '<div class="muted">Building your notes\u2026</div>' : '<div class="gbox"><b>Detailed notes unlock when you solve it.</b><div class="muted small">After your first accepted run you will find here: how you solved it, its time and space, how it can be optimised, how to approach it in an interview, and follow-up questions.</div></div>'}</div>
        <h3 class="gh">Additional notes</h3><p class="muted small">Your own words: the trick, what tripped you up, what to remember. They also show up when this problem comes up for review.</p><textarea id="notes" rows="8">${E(P.progress.notes)}</textarea><div class="muted small" id="notesSt"></div>`;
      if (solved) api("GET", `/api/problems/${slug}/guide`).then(g => { const el = $("#guide"); if (el) el.innerHTML = renderGuide(g); }).catch(e => { const el = $("#guide"); if (el) el.innerHTML = `<div class="err">${E(e.message)}</div>`; });
      let nt; $("#notes").oninput = e => { clearTimeout(nt); $("#notesSt").textContent = "saving…"; nt = setTimeout(guard(async () => { P.progress.notes = e.target.value; await api("PUT", `/api/problems/${slug}/notes`, { notes: e.target.value }); $("#notesSt").textContent = "saved"; }), 600); };
    } else if (t === "hist") {
      pane.innerHTML = P.attempts.length ? `<table class="list"><thead><tr><th>When</th><th>Result</th><th>Session</th><th></th></tr></thead><tbody>${P.attempts.map(a => `<tr><td>${ago(a.ts)}<div class="muted small">${E(a.ts.replace("T", " "))}</div></td><td class="${a.all_passed ? "st-solved" : "muted"}">${a.passed}/${a.total} passed</td><td class="muted">${a.session_s ? dur(a.session_s) : "–"}</td><td><button class="small" data-att="${a.id}">View code</button></td></tr>`).join("")}</tbody></table>` : '<div class="muted">No attempts yet. Run your code to start the history.</div>';
      $$("[data-att]").forEach(b => b.onclick = guard(async () => {
        const a = await api("GET", `/api/attempts/${b.dataset.att}`);
        dialog(`<h2>Attempt from ${E(a.ts.replace("T", " "))} — ${a.passed}/${a.total} passed</h2><pre>${E(a.code)}</pre><button id="loadAtt">Load into editor</button>`);
        $("#loadAtt").onclick = () => { cm.setValue(a.code); $("#dlg").close(); toast("Loaded into the editor"); };
      }));
    }
  };
  $("#ltabs").onclick = e => { if (e.target.dataset.t) setLeft(e.target.dataset.t); };
  setLeft("desc");

  /* ---- bottom pane */
  let btab = "tests", lastResult = null;
  const setBottom = t => { btab = t; if (t !== "debug" && D && D.ctl) { D.ctl.destroy(); D.ctl = null; } $(".pgrid").classList.toggle("dbgfocus", t === "debug"); $$("#btabs button").forEach(b => b.classList.toggle("on", b.dataset.t === t)); drawBottom(); };
  const drawBottom = () => ({ tests: drawTests, result: drawResult, debug: drawDebug }[btab])();
  $("#btabs").onclick = e => { if (e.target.dataset.t) setBottom(e.target.dataset.t); };

  const brief = txt => { txt = txt || ""; return txt.length > 140 ? txt.slice(0, 137).replace(/\n/g, " ⏎ ") + "…" : txt.replace(/\n/g, " ⏎ "); };
  const sqlBrief = txt => { const n = [...String(txt || "").matchAll(/create\s+table\s+(?:if\s+not\s+exists\s+)?["`]?(\w+)/gi)].map(m => m[1]); return n.length ? "tables: " + n.join(", ") : brief(txt); };
  function drawTests() {
    const row = (t, custom) => `<div class="case" data-id="${t.id}"><div class="hd"><span class="${custom ? "tag" : "plat"}">${custom ? "custom" : t.example ? "example" : "hidden"}</span><span class="mono small sp" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${E(style === "sql" ? sqlBrief(custom ? t.args_text : t.input_text) : brief(custom ? t.args_text : t.input_text))}${(custom ? t.expected_text : t.expected_text) ? ` <span class="muted">→ ${E(brief(custom ? t.expected_text : t.expected_text))}</span>` : t.check || t.check_text ? ` <span class="muted">check: ${E(t.check || t.check_text)}</span>` : ""}</span>
      <button class="small" data-run="${t.id}">▶ Run</button><button class="small" data-dbg="${t.id}">Debug</button>${custom ? `<button class="small danger" data-del="${t.db_id}">✕</button>` : ""}</div></div>`;
    $("#bpane").innerHTML = `
      ${P.official_tests.length ? "" : '<div class="muted" style="margin-bottom:8px">This problem has no built-in tests. Add your own below.</div>'}
      ${P.official_tests.map(t => row(t, false)).join("")}${P.custom_tests.map(t => row(t, true)).join("")}
      <h2 style="margin-top:14px">Add a test case or debug any input</h2>
      <label>Input</label><textarea id="tIn" rows="${style === "stdin" ? 4 : style === "sql" ? 6 : 3}" placeholder="${E(inputHelp)}"></textarea>
      <label>${expHelp}${style === "stdin" || style === "design" || style === "sql" ? "" : " (leave blank if you use a check)"}</label><textarea id="tExp" rows="${style === "stdin" ? 3 : 1}"></textarea>
      ${style === "stdin" || style === "design" || style === "sql" ? "" : '<label>Check expression (optional, advanced: e.g. nums[:result] == [1, 2])</label><input id="tChk" style="width:100%" class="mono">'}
      <div class="row" style="margin-top:10px"><button id="tAdd">Add test</button><button class="primary" id="tDbg">Debug this input</button><span class="muted small">${style === "sql" ? "Debug shows the rows after every part of your query, with animations." : "Debug shows every step, with pictures of your data."}</span></div>`;
    $$("#bpane [data-run]").forEach(b => b.onclick = e => { e.stopPropagation(); runAll([b.dataset.run]); });
    $$("#bpane [data-dbg]").forEach(b => b.onclick = e => { e.stopPropagation(); startDebug({ test_id: b.dataset.dbg }); });
    $$("#bpane [data-del]").forEach(b => b.onclick = guard(async e => { e.stopPropagation(); await api("DELETE", `/api/custom-tests/${b.dataset.del}`); P.custom_tests = P.custom_tests.filter(t => t.db_id != b.dataset.del); drawTests(); }));
    const grab = () => ({ args_text: $("#tIn").value, expected_text: $("#tExp").value, check_text: $("#tChk") ? $("#tChk").value : "" });
    $("#tAdd").onclick = guard(async () => { const t = await api("POST", `/api/problems/${slug}/custom-tests`, grab()); P.custom_tests.push(t); drawTests(); toast("Test added", "ok"); });
    $("#tDbg").onclick = () => startDebug(grab());
  }

  function renderResultsHtml(r) {
    if (r.fatal) return `<div class="verdict bad">${E(r.verdict)}</div><pre class="err">${E(r.fatal.error)}</pre>`;
    const cls = r.verdict.startsWith("Accepted") ? (r.verdict === "Accepted" ? "ok" : "warn") : "bad";
    const head = `<div class="verdict ${cls}">${E(r.verdict)}${r.case ? ` <span class="muted">· failed on test ${r.case} of ${r.total}</span>` : ""}<div class="small muted" style="font-weight:400">${r.passed}/${r.total} passed · total runtime ${r.runtime_ms} ms${r.subset ? " · (partial run, not recorded)" : ""}</div></div>`;
    return head + r.results.map((c, k) => {
      const open = c.status !== "pass" && !r.results.slice(0, k).some(x => x.status !== "pass") ? " open" : "";
      return `<div class="case${open}"><div class="hd"><span class="dot ${c.status}"></span><b>Test ${k + 1}</b><span class="plat">${c.label === "custom" ? "custom" : c.example ? "example" : "hidden"}</span><span class="muted small">${c.status}${c.ms ? " · " + c.ms + " ms" : ""}</span><span class="sp"></span>${c.id ? `<button class="small" data-dbg2="${c.id}">Debug</button>` : ""}</div>
        <div class="bd"><div class="lbl">Input</div><pre>${E(c.input_text)}</pre>
        ${c.error ? `<div class="lbl">Error</div><pre class="err">${E(c.error)}</pre>` : ""}
        ${c.got != null ? `<div class="lbl">Your output</div><pre>${E(c.got)}</pre>` : ""}
        ${c.expected != null ? `<div class="lbl">Expected</div><pre>${E(c.expected)}</pre>` : ""}
        ${c.detail ? `<div class="lbl">Note</div><pre class="err">${E(c.detail)}</pre>` : ""}
        ${c.stdout ? `<div class="lbl">Printed output</div><pre>${E(c.stdout)}</pre>` : ""}</div></div>`;
    }).join("");
  }
  function drawResult() {
    $("#bpane").innerHTML = lastResult ? renderResultsHtml(lastResult) : '<div class="muted">Run your code to see results here. <kbd>Ctrl</kbd> <kbd>Enter</kbd> runs every test.</div>';
    $$("#bpane .case > .hd").forEach(h => h.onclick = e => { if (!e.target.closest("button")) h.parentElement.classList.toggle("open"); });
    $$("#bpane [data-dbg2]").forEach(b => b.onclick = e => { e.stopPropagation(); startDebug({ test_id: b.dataset.dbg2 }); });
  }

  function clearErr() { if (errLine !== null) { cm.removeLineClass(errLine, "background", "err-line"); errLine = null; } }
  function markErr(line) { clearErr(); if (line) { errLine = line - 1; cm.addLineClass(errLine, "background", "err-line"); cm.scrollIntoView({ line: errLine, ch: 0 }, 80); } }

  const runAll = guard(async only => {
    clearErr(); setBottom("result"); $("#bpane").innerHTML = '<div class="muted">Running…</div>'; $("#bRun").disabled = true;
    try {
      dirty = false; $("#saveSt").textContent = "saved";
      const r = await api("POST", `/api/problems/${slug}/run`, { code: cm.getValue(), only, session_s: Math.round((Date.now() - session0) / 1000) });
      lastResult = r; if (r.progress) { P.progress = r.progress; P.review = r.review; }
      if (r.fatal) markErr(r.fatal.eline); else { const bad = r.results.find(c => c.eline); if (bad) markErr(bad.eline); }
      if (r.newly_solved) toast("Solved. Your first review is scheduled for tomorrow.", "ok");
      drawResult(); if (ltab === "desc") setLeft("desc");
      P.attempts = (await api("GET", `/api/problems/${slug}`)).attempts;
    } finally { $("#bRun").disabled = false; }
  });
  $("#bRun").onclick = () => runAll();
  $("#bDbg").onclick = () => {
    const failing = lastResult && lastResult.results && lastResult.results.find(c => c.status !== "pass");
    const first = P.official_tests[0] || P.custom_tests[0];
    if (failing) startDebug({ test_id: failing.id }); else if (first) startDebug({ test_id: first.id }); else { setBottom("tests"); toast("Add a test case first, then press Debug."); }
  };
  $("#bReset").onclick = guard(async () => { if (!confirm("Reset your code to the starter template?")) return; const r = await api("POST", `/api/problems/${slug}/reset`, {}); cm.setValue(r.code); });

  /* ---- debugger */
  const dbgBody = `
    <div class="dctl">
      <div class="row">
        <button id="dReset" title="Back to start (Home)">⟲</button><button id="dPrev" title="Step back (←)">◀ Back</button>
        <button id="dNext" class="primary" title="Step into / next (→ or F11)">Next ▶</button><button id="dOver" title="Step over (F10)">Over ⤼</button><button id="dOut" title="Step out (Shift+F11)">Out ⤴</button>
        <button id="dCont" title="Continue to next breakpoint (F8)">⏭ Continue</button><button id="dEnd" title="Run to the end (End)">End</button>
        <button id="dPlay" title="Play (Space)">▶ Play</button>
        <select id="dSpeed" title="Play speed"><option value="1200">slow</option><option value="600" selected>normal</option><option value="250">fast</option><option value="80">very fast</option></select>
        <span class="sp"></span><button id="dFocus" title="Give the debugger more room">⤢ Wide</button><span class="seg" id="vizSeg"><button data-m="cells">Cells</button><button data-m="bars">Bars</button></span><span class="muted small" id="dInfo"></span>
      </div>
      <input type="range" id="dScrub" min="0" max="0" value="0">
    </div>
    <div class="banner" id="dBanner"></div>
    <div class="dbg"><div id="dViz"></div><div><div class="vcard"><div class="vtitle"><b>Variables</b><span id="dFn"></span></div><table class="vars" id="dVars"></table></div><div class="vcard"><div class="vtitle"><b>Printed output</b></div><div class="out mono" id="dStdout"></div></div></div></div>`;
  function drawDebug() {
    if (D && D.sql) {
      if (D.ctl) D.ctl.destroy();
      $("#bpane").innerHTML = "";
      D.ctl = SqlViz.mount($("#bpane"), D.t, { cm, start: D.idx, onStage: k => { D.idx = k; }, wide: () => { $(".pgrid").classList.toggle("wideDbg"); cm.refresh(); } });
      if (D.stale) D.ctl.setStale(true);
      return;
    }
    if (!D) { $("#bpane").innerHTML = '<div class="muted">Pick <b>Debug</b> on any test case (or press the Debug button above the editor). You will see every step of your code and a live picture of your data: trees, linked lists, DP tables, grids, strings, stacks, graphs and recursion.<br><br>Click a line number in the editor to set a breakpoint.</div>'; return; }
    $("#bpane").innerHTML = dbgBody;
    $("#dReset").onclick = () => go(0); $("#dPrev").onclick = () => go(D.i - 1); $("#dNext").onclick = () => go(D.i + 1);
    $("#dOver").onclick = stepOver; $("#dOut").onclick = stepOut; $("#dCont").onclick = cont; $("#dEnd").onclick = () => { stop(); go(D.steps.length - 1); }; $("#dPlay").onclick = togglePlay;
    $("#dFocus").onclick = () => { const g = $(".pgrid"); g.classList.toggle("wideDbg"); cm.refresh(); };
    $("#dScrub").oninput = e => { stop(); go(+e.target.value); };
    $$("#vizSeg button").forEach(b => { b.classList.toggle("on", b.dataset.m === vizMode.v); b.onclick = () => { vizMode.v = b.dataset.m; localStorage.setItem("lc.vizmode", vizMode.v); $$("#vizSeg button").forEach(x => x.classList.toggle("on", x.dataset.m === vizMode.v)); paint(); }; });
    paint();
  }
  const startDebug = guard(async body => {
    stop(); clearErr(); setBottom("debug"); $("#bpane").innerHTML = '<div class="muted">Tracing your code…</div>';
    const code = cm.getValue(); dirty = false; $("#saveSt").textContent = "saved";
    const t = await api("POST", `/api/problems/${slug}/trace`, { code, ...body });
    if (t.sqlTrace) {
      if (D && D.ctl) D.ctl.destroy();
      const tr = t.sqlTrace;
      if (tr.fatal && !(tr.stages || []).length) { D = null; if (tr.errRange) { /* earlier statement failed */ } $("#bpane").innerHTML = `<div class="verdict bad">Your query could not run</div><pre class="err">${E(tr.fatal)}</pre>`; return; }
      D = { sql: true, t: tr, code, stale: false, ctl: null, idx: 0 };
      drawDebug(); return;
    }
    if (t.fatal) { D = null; markErr(t.fatal.eline); $("#bpane").innerHTML = `<div class="verdict bad">Your code could not start</div><pre class="err">${E(t.fatal.error)}</pre>`; return; }
    D = { t, steps: t.steps, i: 0, an: Viz.analyze(t), code, stale: false };
    if (t.error && !t.steps.length) { markErr(t.eline); }
    drawDebug();
  });
  const last = () => D.steps.length - 1;
  function go(i) { if (!D) return; D.i = Math.max(0, Math.min(last(), i)); paint(); }
  function stepOver() { if (!D) return; const d = D.steps[D.i].d; let j = D.i + 1; while (j < last() && D.steps[j].d > d) j++; go(j); }
  function stepOut() { if (!D) return; const d = D.steps[D.i].d; let j = D.i + 1; while (j < last() && D.steps[j].d >= d) j++; go(j); }
  function cont() { if (!D) return; let j = D.i + 1; while (j < last() && !(bps.has(D.steps[j].ln) && D.steps[j].e !== "return")) j++; go(j); }
  function stop() { clearInterval(playTimer); playTimer = null; const b = $("#dPlay"); if (b) b.textContent = "▶ Play"; }
  function togglePlay() {
    if (!D) return; if (playTimer) return stop();
    if (D.i >= last()) D.i = 0;
    $("#dPlay").textContent = "Pause";
    playTimer = setInterval(() => { if (D.i >= last() || (bps.has(D.steps[D.i].ln) && D.playedOnce && D.steps[D.i].e !== "return")) { stop(); return; } D.playedOnce = true; go(D.i + 1); }, +$("#dSpeed").value);
    $("#dSpeed").onchange = () => { if (playTimer) { stop(); togglePlay(); } };
  }
  function paint() {
    if (btab !== "debug" || !D || !$("#dViz")) return;
    const s = D.steps[D.i], prev = D.i > 0 && D.steps[D.i - 1].fn === s.fn && D.steps[D.i - 1].d === s.d ? D.steps[D.i - 1] : null;
    if (curLine !== null) cm.removeLineClass(curLine, "background", "cur-line");
    curLine = s ? s.ln - 1 : null;
    if (curLine !== null && !D.stale) { cm.addLineClass(curLine, "background", "cur-line"); cm.scrollIntoView({ line: curLine, ch: 0 }, 70); }
    const srcLine = (D.code.split("\n")[s.ln - 1] || "").trim();
    const isLast = D.i === last();
    let banner;
    if (s.e === "call") banner = `Entering <b>${E(s.fn)}</b>`;
    else if (s.e === "return") banner = `<b>${E(s.fn)}</b> returns <b class="mono">${E(Viz.pyRepr(s.r))}</b>`;
    else if (s.e === "exception") banner = `Exception raised: <b class="err">${E(s.x)}</b>`;
    else banner = `About to run <b>line ${s.ln}</b>: <span class="mono">${E(srcLine)}</span>`;
    if (s.op !== undefined && D.t.ops) banner = `<span class="tag">op ${s.op + 1}: ${E(D.t.ops[s.op])}</span> ` + banner;
    if (D.stale) banner += ' <span class="err">(code changed since this trace, press Debug again)</span>';
    if (isLast) {
      const t = D.t, ok = t.status === "pass";
      banner += `<div style="margin-top:6px">${t.error ? `<span class="err">${E(t.error.split("\n").slice(-1)[0])}</span>` : ""}${t.truncated ? ' <span class="err">Trace limit reached: the steps shown are partial.</span>' : ""}${t.got != null ? ` Result: <b class="mono">${E(t.got)}</b>` : ""}${t.expected != null ? ` · expected <span class="mono">${E(t.expected)}</span> ${ok ? '<b class="st-solved">✓ match</b>' : t.status === "fail" ? '<b class="err">✗ differs</b>' : ""}` : ""}</div>`;
    }
    const bn = $("#dBanner"); bn.innerHTML = banner; bn.className = "banner " + (s.e === "return" ? "ret" : s.e === "exception" ? "exc" : "");
    $("#dInfo").textContent = `Step ${D.i + 1} / ${D.steps.length}`;
    const sc = $("#dScrub"); sc.max = last(); sc.value = D.i;
    $("#dPrev").disabled = $("#dReset").disabled = D.i === 0; $("#dNext").disabled = $("#dOver").disabled = $("#dOut").disabled = $("#dCont").disabled = $("#dEnd").disabled = isLast;
    // variables
    $("#dFn").textContent = s.fn + (s.d > 1 ? ` (depth ${s.d})` : "");
    const rows = Object.entries(s.v).map(([k, v]) => {
      const pv = prev ? prev.v[k] : undefined;
      const cls = prev ? (pv === undefined ? "new" : JSON.stringify(pv) !== JSON.stringify(v) ? "chg" : "") : "";
      return `<tr class="${cls}"><td class="mono">${E(k)}</td><td class="mono">${E(Viz.pyRepr(v))}</td></tr>`;
    });
    if (s.e === "return") rows.push(`<tr class="new"><td class="mono">return</td><td class="mono">${E(Viz.pyRepr(s.r))}</td></tr>`);
    $("#dVars").innerHTML = rows.join("") || '<tr><td class="muted">no local variables yet</td></tr>';
    $("#dStdout").textContent = D.t.stdout.slice(0, s.o) || "(nothing printed yet)";
    $("#dViz").className = ""; $("#dViz").innerHTML = Viz.render({ trace: D.t, an: D.an, mode: vizMode.v }, D.i);
  }
  function onKey(e) {
    if (btab !== "debug" || !D || ["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName) || document.activeElement.closest(".CodeMirror")) return;
    if (D.sql) { if (D.ctl) D.ctl.key(e); return; }
    const k = e.key;
    if (k === "ArrowRight" || k === "F11" && !e.shiftKey) { e.preventDefault(); stop(); go(D.i + 1); }
    else if (k === "ArrowLeft") { e.preventDefault(); stop(); go(D.i - 1); }
    else if (k === "F10") { e.preventDefault(); stepOver(); } else if (k === "F11" && e.shiftKey) { e.preventDefault(); stepOut(); }
    else if (k === "F8") { e.preventDefault(); cont(); } else if (k === "Home") { e.preventDefault(); stop(); go(0); } else if (k === "End") { e.preventDefault(); stop(); go(last()); }
    else if (k === " ") { e.preventDefault(); togglePlay(); }
  }
  document.addEventListener("keydown", onKey);
  drawBottom();
}

/* ------------------------------------------------------------------ review */
function renderGuide(g) {
  const y = g.yours || {}, ap = g.approaches || [];
  const cplx = y.sql ? "" : `<div class="gcx"><div><span class="muted small">Time (estimated from your code)</span><b class="mono">${E(y.time || "?")}</b></div><div><span class="muted small">Extra space (estimated)</span><b class="mono">${E(y.space || "?")}</b></div></div>
      <ul class="small">${(y.why || []).map(w => `<li>${E(w)}</li>`).join("")}</ul><p class="muted small">This estimate is read from your loops, sorting, recursion and containers. It is a heuristic: check it against the table below and your own reasoning.</p>`;
  return `<section class="gsec"><h3 class="gh">1. How you solved it</h3><pre class="mono gcode">${E(y.code || "(no accepted code found)")}</pre>${cplx}</section>
    <section class="gsec"><h3 class="gh">2. Approaches and their cost</h3>${ap.length ? `<table class="list"><thead><tr><th>Approach</th><th>Time</th><th>Space</th></tr></thead><tbody>${ap.map(a => `<tr><td>${E(a.name)}</td><td class="mono">${E(a.time || "?")}</td><td class="mono">${E(a.space || "?")}</td></tr>`).join("")}</tbody></table>` : '<p class="muted">No reference approaches recorded for this problem.</p>'}</section>
    <section class="gsec"><h3 class="gh">3. How it can be optimised</h3><ul>${(g.optimize || []).map(o => `<li>${E(o)}</li>`).join("")}</ul></section>
    <section class="gsec"><h3 class="gh">4. How to approach it in an interview</h3><ol>${(g.interview || []).map(o => `<li>${E(o)}</li>`).join("")}</ol></section>
    <section class="gsec"><h3 class="gh">5. Follow-up questions</h3>${(g.followups || []).map(f => `<details class="gfu"><summary>${E(f.q)}</summary><p>${E(f.a)}</p></details>`).join("")}</section>`;
}

async function viewReview() {
  const due = await api("GET", "/api/reviews"), all = await api("GET", "/api/problems");
  const upcoming = all.filter(p => p.due && p.due > today() && p.status === "solved").sort((a, b) => a.due.localeCompare(b.due));
  $("#view").innerHTML = `<h1>Review</h1>
    <p class="muted">These are problems you solved before. Try to re-solve each one (or at least explain the idea), then rate how it went. The next review is scheduled for you.</p>
    <div id="cards">${due.map(card).join("") || '<div class="box">Nothing is due today. Come back tomorrow, or <a href="#/problems">solve something new</a>.</div>'}</div>
    ${upcoming.length ? `<h2 style="margin-top:22px;color:var(--muted)">COMING UP</h2><div class="box"><table class="list"><tbody>${upcoming.slice(0, 15).map(p => `<tr><td><a href="#/p/${p.slug}">${E(p.title)}</a></td><td class="muted">${p.due}</td></tr>`).join("")}</tbody></table></div>` : ""}`;
  function card(p) {
    return `<div class="box" style="margin-bottom:10px" data-slug="${p.slug}"><div class="row"><b><a href="#/p/${p.slug}">${E(p.pid)}. ${E(p.title)}</a></b><span class="diff-${p.difficulty}">${p.difficulty}</span>${p.tags.slice(0, 3).map(t => `<span class="tag">${E(t)}</span>`).join("")}<span class="sp"></span><span class="muted small">due ${p.due} · reviewed ${p.reps}×</span></div>
      <div class="row" style="margin-top:10px"><a href="#/p/${p.slug}"><button>Open problem</button></a><span class="sp"></span><span class="muted small">How did it go?</span>
      ${[["again", "Again", "danger"], ["hard", "Hard", ""], ["good", "Good", "good"], ["easy", "Easy", "primary"]].map(([r, l, c]) => `<button class="${c}" data-rate="${r}">${l}</button>`).join("")}</div></div>`;
  }
  $$("[data-rate]").forEach(b => b.onclick = guard(async () => {
    const box = b.closest("[data-slug]"); const r = await api("POST", `/api/problems/${box.dataset.slug}/review`, { rating: b.dataset.rate });
    toast(`Next review in ${r.review.interval_days} day${r.review.interval_days == 1 ? "" : "s"} (${r.review.due})`, "ok"); refreshBadge(); await viewReview();  // re-render so "Coming up" shows the problem just rated
  }));
}

/* --------------------------------------------------------------- add / new */
async function viewNew() {
  $("#view").innerHTML = `<h1>Add problems</h1>
  <div class="grid g2">
    <div class="box"><h2>Create one</h2>
      <div class="row"><div><label>Platform</label><select id="nPlat">${["LeetCode", "HackerRank", "Codeforces", "GeeksforGeeks", "Codewars", "AtCoder", "Custom"].map(p => `<option>${p}</option>`).join("")}</select></div>
      <div><label>Number / id (optional)</label><input id="nNum" style="width:110px" placeholder="e.g. 1"></div><div><label>Difficulty</label><select id="nDiff"><option>Easy</option><option>Medium</option><option>Hard</option></select></div>
      <div><label>Style</label><select id="nStyle"><option value="solution">class Solution (LeetCode)</option><option value="function">plain function</option><option value="design">design (class + operations)</option><option value="stdin">stdin / stdout program</option></select></div></div>
      <label>Title</label><input id="nTitle" style="width:100%"><label>Function name (method or function; ignored for design/stdin)</label><input id="nFn" style="width:100%" class="mono">
      <label>Topics (comma separated)</label><input id="nTags" style="width:100%" placeholder="array, hash-table"><label>Link (optional)</label><input id="nUrl" style="width:100%">
      <label>Statement (blank line = new paragraph, \`code\`, \`\`\` fences)</label><textarea id="nStmt" rows="6"></textarea>
      <label>Starter code</label><textarea id="nStarter" rows="5" placeholder="class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:\n        pass"></textarea>
      <label>Tests as JSON (optional, you can add tests later in the editor)</label><textarea id="nTests" rows="4" placeholder='[{"args": [[2,7,11,15], 9], "expected": [0,1], "example": true}]'></textarea>
      <div style="margin-top:10px"><button class="primary" id="nGo">Create problem</button></div></div>
    <div class="box"><h2>Import problem.json</h2><p class="muted small">Paste one problem.json object, a list of them, or {"problems": [...]}. See PROBLEM_SCHEMA.md for the format. Existing problems are skipped, not overwritten.</p><textarea id="iJson" rows="14" placeholder='{"platform": "LeetCode", "number": 1, "title": "Two Sum", ...}'></textarea><div style="margin-top:10px"><button class="primary" id="iGo">Import</button></div><div id="iOut" class="small" style="margin-top:8px"></div></div>
  </div>`;
  $("#nGo").onclick = guard(async () => {
    let tests = []; const tj = $("#nTests").value.trim();
    if (tj) { try { tests = JSON.parse(tj); } catch { throw new Error("The tests box is not valid JSON."); } }
    const r = await api("POST", "/api/problems", { platform: $("#nPlat").value, number: $("#nNum").value.trim() || null, title: $("#nTitle").value, difficulty: $("#nDiff").value, style: $("#nStyle").value, function: $("#nFn").value.trim(), tags: $("#nTags").value.split(","), url: $("#nUrl").value.trim(), statement: $("#nStmt").value, starter: $("#nStarter").value, tests });
    toast("Created", "ok"); location.hash = "#/p/" + r.slug;
  });
  $("#iGo").onclick = guard(async () => {
    let data; try { data = JSON.parse($("#iJson").value); } catch { throw new Error("That is not valid JSON."); }
    if (data && data.problems) data = data.problems;
    const r = await api("POST", "/api/import", { problems: data });
    $("#iOut").innerHTML = `<div class="st-solved">Created: ${r.created.map(s => `<a href="#/p/${s}">${E(s)}</a>`).join(", ") || "none"}</div>${r.skipped.length ? `<div class="err">Skipped: ${r.skipped.map(E).join("; ")}</div>` : ""}`;
  });
}


/* ----------------------------------------------------------------- roadmap */
routes.push([/^#\/roadmap$/, viewRoadmap], [/^#\/patterns$/, viewPatterns], [/^#\/mock$/, viewMock]);

async function viewRoadmap() {
  const all = await api("GET", "/api/problems");
  const lab = all.filter(p => p.lab);
  if (!lab.length) { $("#view").innerHTML = '<h1>Roadmap</h1><div class="box">No lab-tagged problems found. Run <code>python tools/apply_lab.py</code> on your problems folder.</div>'; return; }
  const weeks = [...new Set(lab.map(p => p.lab.week))].sort((a, b) => (a || 99) - (b || 99));
  const done = p => p.status === "solved";
  const star = lab.filter(p => p.lab.star), sd = star.filter(done).length;
  const next = (star.filter(p => !done(p) && p.has_tests).sort((a, b) => (a.lab.week || 99) - (b.lab.week || 99))[0]) || lab.filter(p => !done(p) && p.has_tests)[0];
  $("#view").innerHTML = `<h1>Roadmap <span class="muted small">SSSIHL Problem Solving Lab, weeks 1 to 10 and the bonus hard set</span></h1>
    <div class="grid g3" style="margin-bottom:14px">
      <div class="box"><h2>Overall</h2><div class="stat">${lab.filter(done).length}<small> / ${lab.length}</small></div><div class="bar"><i style="width:${lab.filter(done).length / lab.length * 100}%"></i></div></div>
      <div class="box"><h2>★ Graded problems</h2><div class="stat">${sd}<small> / ${star.length}</small></div><div class="bar"><i style="width:${star.length ? sd / star.length * 100 : 0}%"></i></div></div>
      <div class="box"><h2>Up next</h2>${next ? `<a href="#/p/${next.slug}"><b>${E(next.title)}</b></a> <span class="muted small">week ${next.lab.week || "bonus"}${next.lab.star ? " ★" : ""}</span>` : '<span class="muted">All done</span>'}</div>
    </div>
    ${weeks.map(w => {
      const ps = lab.filter(p => p.lab.week === w).sort((a, b) => b.lab.star - a.lab.star || a.title.localeCompare(b.title));
      const d = ps.filter(done).length;
      return `<div class="box" style="margin-bottom:10px"><div class="row"><h2 style="margin:0">${w ? "Week " + w : "Bonus: hard problems"}</h2><span class="muted small">${d} / ${ps.length} solved</span><span class="sp"></span><div class="bar" style="width:160px"><i style="width:${d / ps.length * 100}%"></i></div></div>
      <div style="margin-top:8px">${ps.map(p => `<a class="tag" style="${done(p) ? "border-color:var(--ok);color:var(--ok)" : p.has_tests ? "" : "opacity:.5"}" href="#/p/${p.slug}">${done(p) ? "✔ " : ""}${p.lab.star ? "★ " : ""}${E(p.title)}</a>`).join("")}</div></div>`;
    }).join("")}
    <p class="muted small">★ marks the problems the lab grades. Dimmed items exist in the manual but have no tests in your folder yet.</p>`;
}

/* ---------------------------------------------------------------- patterns */
async function viewPatterns() {
  const pats = await api("GET", "/api/patterns");
  const solved = p => p.problems.filter(x => x.status === "solved").length;
  $("#view").innerHTML = `<h1>Patterns <span class="muted small">recognise the pattern, then the code writes itself</span></h1>
    <div class="row" style="margin-bottom:12px"><button class="primary" id="pq">🎯 Pattern quiz: guess the pattern</button><span class="muted small">Read a problem, pick which pattern it needs. This is the interview skill.</span></div>
    <div id="pqbox"></div>
    <div class="grid g2">${pats.map((p, i) => `<div class="box"><div class="row"><h2 style="margin:0">${E(p.name)}</h2><span class="sp"></span><span class="muted small">${solved(p)} / ${p.problems.length} solved · ${E(p.complexity)}</span></div>
      <p style="margin:8px 0 4px"><b>Use it when</b></p><ul style="margin:0 0 8px 18px;padding:0">${p.cues.map(c => `<li>${E(c)}</li>`).join("")}</ul>
      <p style="margin:6px 0"><b>The idea.</b> ${E(p.idea)}</p>
      <pre class="mono" style="margin:6px 0">${E(p.template)}</pre>
      <button class="small" data-copy="${i}">Copy template</button>
      <div style="margin-top:8px">${p.problems.slice(0, 40).map(x => `<a class="tag" style="${x.status === "solved" ? "border-color:var(--ok);color:var(--ok)" : ""}" href="#/p/${x.slug}">${E(x.title)}</a>`).join("")}</div></div>`).join("")}</div>`;
  $$("[data-copy]").forEach(b => b.onclick = () => { navigator.clipboard.writeText(pats[+b.dataset.copy].template).then(() => toast("Template copied", "ok")); });
  $("#pq").onclick = guard(async () => {
    const pool = []; pats.forEach(p => p.problems.forEach(x => pool.push({ slug: x.slug, pat: p.id })));
    const slugs = [...new Set(pool.map(x => x.slug))];
    const slug = slugs[Math.floor(Math.random() * slugs.length)];
    const P = await api("GET", `/api/problems/${slug}`);
    const right = new Set(pool.filter(x => x.slug === slug).map(x => x.pat));
    const wrong = pats.filter(p => !right.has(p.id)).sort(() => Math.random() - .5).slice(0, 3);
    const rp = pats.filter(p => right.has(p.id)); const opts = [rp[0], ...wrong].sort(() => Math.random() - .5);
    $("#pqbox").innerHTML = `<div class="box" style="margin-bottom:14px"><h2>Which pattern fits? <span class="muted small">(titles hidden, only the statement)</span></h2><div class="statement">${P.statement}</div>
      <div class="row" style="margin-top:10px">${opts.map(o => `<button data-o="${o.id}">${E(o.name)}</button>`).join("")}</div><div id="pqres" style="margin-top:10px"></div></div>`;
    $$("#pqbox [data-o]").forEach(b => b.onclick = () => {
      const ok = right.has(b.dataset.o);
      $("#pqres").innerHTML = `<b class="${ok ? "st-solved" : "err"}">${ok ? "Correct!" : "Not quite."}</b> This is <a href="#/p/${slug}">${E(P.title)}</a>; it uses ${rp.map(x => `<b>${E(x.name)}</b>`).join(" / ")}. <button class="small" id="pqn">Another</button>`;
      $("#pqn").onclick = () => $("#pq").click();
    });
    $("#pqbox").scrollIntoView({ behavior: "smooth" });
  });
}

/* ------------------------------------------------------------ mock interview */
async function viewMock() {
  const all = await api("GET", "/api/problems");
  const m = JSON.parse(sessionStorage.getItem("lc.mock") || "null");
  $("#view").innerHTML = `<h1>Mock interview</h1><div class="grid g2"><div class="box"><p class="muted">A random problem, a countdown, no hints and no solutions until you finish, just like the real thing. Talk through your approach out loud as you code.</p>
    <label>Difficulty</label><select id="mDiff"><option>Easy</option><option selected>Medium</option><option>Hard</option><option value="">Any</option></select>
    <label>Which problems</label><select id="mSrc"><option value="unsolved">Not solved yet</option><option value="star">Lab ★ graded only</option><option value="solved">Ones I solved (revision)</option><option value="all">Anything</option></select>
    <label>Minutes</label><select id="mMin"><option>20</option><option selected>35</option><option>45</option><option>60</option></select>
    <div style="margin-top:12px"><button class="primary" id="mGo">Start the interview</button></div><div class="err small" id="mErr"></div></div>
    <div class="box"><h2>While you are in it</h2><ul style="margin:0 0 0 18px"><li>Restate the problem and ask about edge cases first.</li><li>Say the brute force and its cost, then improve it.</li><li>Run your code on the examples before declaring done.</li><li>State time and space complexity at the end.</li></ul>${m ? `<p style="margin-top:12px">An interview is in progress: <a href="#/p/${m.slug}">resume</a></p>` : ""}</div></div>`;
  $("#mGo").onclick = () => {
    const d = $("#mDiff").value, src = $("#mSrc").value;
    let c = all.filter(p => p.has_tests && (!d || p.difficulty === d));
    if (src === "unsolved") c = c.filter(p => p.status !== "solved"); else if (src === "solved") c = c.filter(p => p.status === "solved"); else if (src === "star") c = c.filter(p => p.lab && p.lab.star);
    if (!c.length) { $("#mErr").textContent = "No problem matches those choices. Try 'Any' difficulty or 'Anything'."; return; }
    const p = c[Math.floor(Math.random() * c.length)];
    sessionStorage.setItem("lc.mock", JSON.stringify({ slug: p.slug, end: Date.now() + (+$("#mMin").value) * 60000, minutes: +$("#mMin").value }));
    location.hash = "#/p/" + p.slug;
  };
}
function mockRunning() { try { const m = JSON.parse(sessionStorage.getItem("lc.mock") || "null"); return !!(m && Date.now() < m.end); } catch (e) { return false; } }
function mockFor(slug) { const m = JSON.parse(sessionStorage.getItem("lc.mock") || "null"); return m && m.slug === slug ? m : null; }

/* ------------------------------------------------------------------- login */
async function viewLogin() {
  const me = await fetch("/api/me").then(r => r.json()).catch(() => ({}));
  if (!me.auth || me.user) { location.hash = "#/"; return; }
  $("#view").innerHTML = `<div class="box" style="max-width:380px;margin:40px auto"><h1>Sign in</h1>
    <label>Username</label><input id="lUser" style="width:100%" autocomplete="username"><label>Password</label><input id="lPass" type="password" style="width:100%" autocomplete="current-password">
    ${me.invite_required ? '<label>Invite code (only to create an account)</label><input id="lInv" style="width:100%" autocomplete="off">' : ""}
    <div class="row" style="margin-top:12px"><button class="primary" id="lIn">Sign in</button><button id="lUp">Create account</button></div><div class="err small" id="lErr" style="margin-top:8px"></div></div>`;
  const go = path => async () => { if (!$("#lUser").value.trim() || !$("#lPass").value) { $("#lErr").textContent = "Enter your username and password."; return; } try { await api("POST", path, { username: $("#lUser").value, password: $("#lPass").value, invite: $("#lInv") ? $("#lInv").value : undefined }); location.hash = "#/"; location.reload(); } catch (e) { $("#lErr").textContent = e.message; } };
  $("#lIn").onclick = go("/api/login"); $("#lUp").onclick = go("/api/register");
  ["#lUser", "#lPass"].forEach(id => $(id).addEventListener("keydown", e => { if (e.key === "Enter") go("/api/login")(); }));
}

/* ----------------------------------------------------------------- account */
async function viewAccount() {
  const me = await fetch("/api/me").then(r => r.json()).catch(() => ({}));
  if (!me.auth || !me.user) { location.hash = me.auth ? "#/login" : "#/"; return; }
  $("#view").innerHTML = `<h1>Account</h1><p class="muted">Signed in as <b>${E(me.user.name)}</b>.</p>
    <p><a href="/api/export" download>Download my data (JSON)</a> <span class="muted small">progress, notes, attempts, reviews</span></p>
    <div class="grid g2">
      <div class="box"><h2>Change password</h2>
        <label>Current password</label><input id="aCur" type="password" style="width:100%" autocomplete="current-password">
        <label>New password <span class="muted small">(8 or more characters)</span></label><input id="aNew" type="password" style="width:100%" autocomplete="new-password">
        <label>New password again</label><input id="aNew2" type="password" style="width:100%" autocomplete="new-password">
        <div class="row" style="margin-top:12px"><button class="primary" id="aSave">Change password</button></div>
        <div class="small" id="aMsg" style="margin-top:8px"></div>
        <p class="muted small">Changing your password signs you out everywhere else.</p></div>
      <div class="box"><h2>Delete account</h2>
        <p class="muted small">Permanently deletes your account and all your progress, notes, saved code and attempts. This cannot be undone.</p>
        <label>Type your password to confirm</label><input id="dPass" type="password" style="width:100%" autocomplete="current-password">
        <div class="row" style="margin-top:12px"><button id="dGo" style="color:#c0392b">Delete my account</button></div>
        <div class="err small" id="dErr" style="margin-top:8px"></div></div>
    </div>`;
  const msg = (t, bad) => { const m = $("#aMsg"); m.textContent = t; m.className = "small " + (bad ? "err" : "st-solved"); };
  $("#aSave").onclick = async () => {
    if ($("#aNew").value !== $("#aNew2").value) return msg("The two new passwords don't match.", true);
    try { await api("POST", "/api/account/password", { current: $("#aCur").value, new: $("#aNew").value }); msg("Password changed.");
      $("#aCur").value = $("#aNew").value = $("#aNew2").value = ""; } catch (e) { msg(e.message, true); }
  };
  $("#dGo").onclick = async () => {
    if (!$("#dPass").value) { $("#dErr").textContent = "Enter your password first."; return; }
    if (!confirm("Delete your account and all its data? This cannot be undone.")) return;
    try { await api("POST", "/api/account/delete", { password: $("#dPass").value }); location.hash = "#/login"; location.reload(); }
    catch (e) { $("#dErr").textContent = e.message; }
  };
}

window.addEventListener("DOMContentLoaded", async () => {
  const me = await fetch("/api/me").then(r => r.json()).catch(() => ({}));
  HOSTED = !!me.hosted;
  document.body.classList.toggle("signed-out", !!me.auth && !me.user);
  const tb = $("#themeBtn"), paintTheme = () => { const t = document.documentElement.dataset.theme; tb.textContent = t === "light" ? "Dark mode" : "Light mode"; tb.title = "Switch to " + (t === "light" ? "dark" : "light") + " mode"; };
  tb.onclick = () => { const t = document.documentElement.dataset.theme === "light" ? "dark" : "light"; document.documentElement.dataset.theme = t; localStorage.setItem("lc.theme", t); paintTheme(); window.dispatchEvent(new Event("themechange")); };
  paintTheme();
  if (HOSTED) { const nl = document.querySelector('#nav a[href="#/new"]'); if (nl) nl.remove(); if (me.user) PyRun.warm(); }
  if (me.auth && me.user) { const n = $("#nav"); const u = document.createElement("a"); u.href = "#/account"; u.textContent = me.user.name; n.appendChild(u); const o = document.createElement("a"); o.href = "#"; o.textContent = "sign out"; o.onclick = async e => { e.preventDefault(); await api("POST", "/api/logout", {}); location.hash = "#/login"; location.reload(); }; n.appendChild(o); }
  route();
});
