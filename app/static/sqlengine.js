/* SQL engine shared by the browser worker (sqlworker.js) and the Node test harness.
   - judge():   run a query on each test's tables and compare with the expected rows
   - trace():   split a query into its logical stages (FROM, JOIN, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT, CTEs)
                and run each stage so the debugger can show the rows after every step.
   Nothing here touches the DOM. */
(function (root) {
  "use strict";
  const ROW_CAP = 200; // rows kept per stage for display; the real count is kept in `total`

  /* ---------------------------------------------------------------- tokenizer */
  function tokenize(s) {
    const T = [], n = s.length;
    let i = 0, d = 0;
    const push = (t, j, depth) => { T.push({ t, s: s.slice(i, j), i, e: j, d: depth === undefined ? d : depth }); i = j; };
    while (i < n) {
      const c = s[i];
      if (/\s/.test(c)) { let j = i + 1; while (j < n && /\s/.test(s[j])) j++; push("ws", j); continue; }
      if (c === "-" && s[i + 1] === "-") { let j = s.indexOf("\n", i); if (j < 0) j = n; push("c", j); continue; }
      if (c === "/" && s[i + 1] === "*") { let j = s.indexOf("*/", i + 2); j = j < 0 ? n : j + 2; push("c", j); continue; }
      if (c === "'" || c === '"' || c === "`") {
        let j = i + 1;
        while (j < n) { if (s[j] === c) { if (s[j + 1] === c) { j += 2; continue; } break; } j++; }
        push(c === "'" ? "str" : "id", Math.min(n, j + 1)); continue;
      }
      if (/[A-Za-z_]/.test(c)) { let j = i + 1; while (j < n && /[A-Za-z0-9_$]/.test(s[j])) j++; push("w", j); continue; }
      if (/[0-9]/.test(c)) { let j = i + 1; while (j < n && /[0-9.]/.test(s[j])) j++; push("num", j); continue; }
      if (c === "(") { push("p", i + 1, d); d++; continue; }
      if (c === ")") { d = Math.max(0, d - 1); push("p", i + 1, d); continue; }
      push("p", i + 1);
    }
    return T;
  }
  const sigOf = T => T.filter(t => t.t !== "ws" && t.t !== "c");
  const up = t => (t && t.t === "w" ? t.s.toUpperCase() : null);
  const unq = s => (/^["`]/.test(s) ? s.slice(1, -1).replace(/""/g, '"') : s);
  const squash = s => s.replace(/\s+/g, " ").trim();
  const clip = (s, n) => (s.length > n ? s.slice(0, n - 1) + "…" : s);

  /* split a text at depth-0 occurrences of a punctuation character, returns [{text, start, end}] relative to text */
  function splitTop(text, ch) {
    const sig = sigOf(tokenize(text)), out = [];
    let from = 0;
    const cut = (a, b) => { const piece = text.slice(a, b); const lead = piece.length - piece.trimStart().length; const t = piece.trim(); if (t) out.push({ text: t, start: a + lead, end: a + lead + t.length }); };
    for (const t of sig) if (t.s === ch && t.d === 0 && t.t === "p") { cut(from, t.i); from = t.e; }
    cut(from, text.length);
    return out;
  }

  /* statements separated by depth-0 semicolons */
  function splitStatements(code) {
    const T = tokenize(code), out = [];
    let from = 0;
    const cut = (a, b) => { const piece = code.slice(a, b); if (sigOf(tokenize(piece)).length) { const lead = piece.length - piece.trimStart().length; const t = piece.trim(); out.push({ text: t, start: a + lead, end: a + lead + t.length }); } };
    for (const t of T) if (t.s === ";" && t.t === "p") { cut(from, t.i); from = t.e; }
    cut(from, code.length);
    return out;
  }

  /* ---------------------------------------------------------------- query structure */
  /* WITH ... main. Returns {ctes:[{name, colsText, start, end, bodyStart, bodyEnd}], recursive, main:{start,end}} in coordinates of `src`. */
  function analyze(src) {
    const sig = sigOf(tokenize(src));
    let a = 0, end = sig.length;
    while (end > 0 && sig[end - 1].s === ";") end--;
    if (a >= end) throw new Error("Empty query.");
    const res = { ctes: [], recursive: false, main: null };
    if (up(sig[a]) === "WITH") {
      a++;
      if (up(sig[a]) === "RECURSIVE") { res.recursive = true; a++; }
      for (;;) {
        const nameTok = sig[a++];
        if (!nameTok) throw new Error("Incomplete WITH clause.");
        let colsText = "";
        if (sig[a] && sig[a].s === "(" && sig[a].d === 0) { let b = a + 1; while (b < end && !(sig[b].s === ")" && sig[b].d === 0)) b++; colsText = src.slice(sig[a].i, sig[b].e); a = b + 1; }
        if (up(sig[a]) !== "AS") throw new Error("Expected AS after the name of a WITH table.");
        a++;
        if (up(sig[a]) === "NOT") a++;
        if (up(sig[a]) === "MATERIALIZED") a++;
        const open = sig[a];
        if (!open || open.s !== "(") throw new Error("Expected ( after AS in the WITH clause.");
        let b = a + 1; while (b < end && !(sig[b].s === ")" && sig[b].d === 0)) b++;
        const close = sig[b];
        if (!close) throw new Error("Missing ) in the WITH clause.");
        res.ctes.push({ name: unq(nameTok.s), colsText, start: nameTok.i, end: close.e, bodyStart: open.e, bodyEnd: close.i });
        a = b + 1;
        if (a < end && sig[a].s === "," && sig[a].d === 0) { a++; continue; }
        break;
      }
    }
    if (a >= end) throw new Error("There is no SELECT after the WITH clause.");
    res.main = { start: sig[a].i, end: sig[end - 1].e };
    return res;
  }

  /* split a main query on UNION / INTERSECT / EXCEPT at depth 0 */
  function setBranches(src, start, end) {
    const text = src.slice(start, end), sig = sigOf(tokenize(text));
    const cuts = [];
    for (let k = 0; k < sig.length; k++) {
      const w = up(sig[k]);
      if (sig[k].d === 0 && (w === "UNION" || w === "INTERSECT" || w === "EXCEPT")) {
        let e = sig[k].e;
        if (up(sig[k + 1]) === "ALL") e = sig[k + 1].e;
        cuts.push({ a: sig[k].i, b: e, op: squash(text.slice(sig[k].i, e)).toUpperCase() });
      }
    }
    if (!cuts.length) return null;
    const parts = []; let from = 0;
    for (const c of cuts) { parts.push([from, c.a]); from = c.b; }
    parts.push([from, text.length]);
    return { parts: parts.map(([a, b]) => ({ start: start + a, end: start + b })), ops: cuts.map(c => c.op) };
  }

  /* clauses of one plain SELECT. Offsets are relative to the original source (base + local). */
  function clauses(text, base) {
    const sig = sigOf(tokenize(text));
    if (!sig.length || up(sig[0]) !== "SELECT") return null;
    const marks = [];
    const seen = {};
    for (let k = 0; k < sig.length; k++) {
      const t = sig[k]; if (t.d !== 0) continue;
      let w = up(t); if (!w) continue;
      let kind = null, skip = 0;
      if (w === "SELECT" && k === 0) kind = "select";
      else if (w === "FROM") kind = "from";
      else if (w === "WHERE") kind = "where";
      else if (w === "GROUP" && up(sig[k + 1]) === "BY") { kind = "group"; skip = 1; }
      else if (w === "HAVING") kind = "having";
      else if (w === "WINDOW") kind = "window";
      else if (w === "ORDER" && up(sig[k + 1]) === "BY") { kind = "order"; skip = 1; }
      else if (w === "LIMIT") kind = "limit";
      else if (w === "OFFSET") kind = "offset";
      if (kind && !seen[kind]) { seen[kind] = 1; marks.push({ kind, k, c: k + 1 + skip }); }
    }
    const out = {};
    marks.forEach((m, idx) => {
      const nextK = idx + 1 < marks.length ? marks[idx + 1].k : sig.length;
      if (m.c >= nextK) { out[m.kind] = { text: "", kwStart: base + sig[m.k].i, start: base + sig[m.k].e, end: base + sig[m.k].e }; return; }
      const a = sig[m.c], b = sig[nextK - 1];
      out[m.kind] = { text: text.slice(a.i, b.e), kwStart: base + sig[m.k].i, start: base + a.i, end: base + b.e };
    });
    if (out.select) {
      const t = out.select.text, sg = sigOf(tokenize(t));
      if (sg.length && (up(sg[0]) === "DISTINCT" || up(sg[0]) === "ALL")) {
        out.distinct = up(sg[0]) === "DISTINCT";
        const rest = t.slice(sg[0].e).trim();
        out.select = Object.assign({}, out.select, { text: rest, start: out.select.end - rest.length });
      }
    }
    return out;
  }

  /* FROM text split into: first source, then one piece per JOIN / comma */
  function fromPieces(text) {
    const sig = sigOf(tokenize(text));
    const cuts = [];
    for (let k = 0; k < sig.length; k++) {
      const t = sig[k]; if (t.d !== 0) continue;
      if (t.s === "," && t.t === "p") cuts.push(t.i);
      else if (up(t) === "JOIN") {
        let j = k;
        while (j > 0 && ["NATURAL", "LEFT", "RIGHT", "FULL", "INNER", "CROSS", "OUTER"].includes(up(sig[j - 1])) && sig[j - 1].d === 0) j--;
        cuts.push(sig[j].i);
      }
    }
    const uniq = [...new Set(cuts)].sort((a, b) => a - b).filter(c => c > 0);
    const pieces = []; let from = 0;
    for (const c of uniq) { pieces.push([from, c]); from = c; }
    pieces.push([from, text.length]);
    return pieces.map(([a, b]) => ({ a, b, text: text.slice(a, b).replace(/^\s*,\s*/, "").trim(), cum: text.slice(0, b).trim(), isJoin: a > 0 }));
  }

  /* select list items (expr, alias) */
  function selectItems(text) {
    return splitTop(text, ",").map(p => {
      const sig = sigOf(tokenize(p.text));
      let alias = null, exprText = p.text;
      const n = sig.length;
      if (n >= 3 && up(sig[n - 2]) === "AS" && sig[n - 2].d === 0) { alias = unq(sig[n - 1].s); exprText = p.text.slice(0, sig[n - 2].i).trim(); }
      else if (n >= 2 && (sig[n - 1].t === "w" || sig[n - 1].t === "id") && sig[n - 1].d === 0 && sig[n - 2].d === 0 && !(sig[n - 2].t === "p" && sig[n - 2].s !== ")") && !["DISTINCT"].includes(up(sig[n - 1])) && sig[n - 2].s !== "." && !["+", "-", "*", "/", "%", "||", "=", "<", ">", "AND", "OR", "NOT", "IS", "IN", "LIKE", "BETWEEN", "THEN", "ELSE", "WHEN", "CASE", "BY", "OVER"].includes(up(sig[n - 2]) || sig[n - 2].s)) {
        alias = unq(sig[n - 1].s); exprText = p.text.slice(0, sig[n - 1].i).trim();
      }
      return { text: p.text, expr: exprText, alias };
    });
  }

  /* ---------------------------------------------------------------- stage planning */
  const KIND_LABEL = { from: "FROM", join: "JOIN", where: "WHERE", group: "GROUP BY", agg: "SELECT (per group)", having: "HAVING", select: "SELECT", distinct: "DISTINCT", order: "ORDER BY", limit: "LIMIT", cte: "WITH", set: "SET", result: "Result" };

  function planSelect(src, cl, prefix, tag) {
    const st = [];
    const mk = (kind, title, sql, range, extra) => st.push(Object.assign({ kind, title: (tag ? tag + " · " : "") + title, sql, range, clause: "" }, extra || {}));
    const sel = cl.select ? cl.select.text : "*";
    const win = cl.window ? " WINDOW " + cl.window.text : "";
    const where = cl.where ? " WHERE " + cl.where.text : "";
    const fromT = cl.from ? cl.from.text : "";
    const q = (list, from, tail) => prefix + "SELECT " + list + (from ? " FROM " + from : "") + (tail || "");
    if (cl.from) {
      const pcs = fromPieces(fromT);
      pcs.forEach((p, idx) => {
        if (idx === 0) mk("from", "FROM " + clip(squash(p.text), 40), q("*", p.cum), [cl.from.kwStart, cl.from.start + p.b], { clause: squash(p.text) });
        else mk("join", clip(squash(p.text), 52), q("*", p.cum), [cl.from.start + p.a, cl.from.start + p.b], { clause: squash(p.text) });
      });
    }
    if (cl.where) mk("where", "WHERE " + clip(squash(cl.where.text), 46), q("*", fromT, where), [cl.where.kwStart, cl.where.end], { clause: squash(cl.where.text) });
    const items = cl.select ? selectItems(cl.select.text) : [];
    let groupSql = "";
    if (cl.group) {
      const keys = splitTop(cl.group.text, ",").map(k => {
        let e = k.text;
        if (/^\d+$/.test(e) && items[+e - 1]) e = items[+e - 1].expr;
        else { const al = items.find(it => it.alias && it.alias.toLowerCase() === unq(e).toLowerCase()); if (al) e = al.expr; }
        return e;
      });
      const kcols = keys.map((e, i) => "(" + e + ') AS "__k' + (i + 1) + '"').join(", ");
      mk("group", "GROUP BY " + clip(squash(cl.group.text), 44), q(kcols + ", *", fromT, where), [cl.group.kwStart, cl.group.end], { clause: squash(cl.group.text), keys: keys.length });
      groupSql = " GROUP BY " + cl.group.text;
    }
    const base = (extraTail, distinct) => prefix + "SELECT " + (distinct ? "DISTINCT " : "") + sel + (fromT ? " FROM " + fromT : "") + where + groupSql + (extraTail || "") + win;
    const selRange = cl.select ? [cl.select.kwStart, cl.select.end] : null;
    const isAgg = !!cl.group || /\b(count|sum|avg|min|max|total|group_concat)\s*\(/i.test(sel.replace(/'[^']*'/g, "") ) && !/\bover\s*\(/i.test(sel);
    let tail = "";
    if (cl.having) {
      mk(cl.group ? "agg" : "select", cl.group ? "SELECT per group" : "SELECT " + clip(squash(sel), 40), base(""), selRange, { clause: squash(sel), agg: isAgg });
      tail = " HAVING " + cl.having.text;
      mk("having", "HAVING " + clip(squash(cl.having.text), 44), base(tail), [cl.having.kwStart, cl.having.end], { clause: squash(cl.having.text) });
      if (cl.distinct) { mk("distinct", "DISTINCT", base(tail, true), selRange, { clause: "DISTINCT" }); }
    } else {
      mk(cl.group ? "agg" : "select", (cl.group ? "SELECT per group: " : "SELECT ") + clip(squash(sel), 40), base(""), selRange, { clause: squash(sel), agg: isAgg });
      if (cl.distinct) mk("distinct", "DISTINCT", base("", true), selRange, { clause: "DISTINCT" });
    }
    const d = !!cl.distinct;
    if (cl.order) {
      tail += " ORDER BY " + cl.order.text;
      mk("order", "ORDER BY " + clip(squash(cl.order.text), 44), base(tail, d), [cl.order.kwStart, cl.order.end], { clause: squash(cl.order.text) });
    }
    if (cl.limit) {
      tail += " LIMIT " + cl.limit.text + (cl.offset ? " OFFSET " + cl.offset.text : "");
      mk("limit", "LIMIT " + clip(squash(cl.limit.text), 20) + (cl.offset ? " OFFSET " + squash(cl.offset.text) : ""), base(tail, d), [cl.limit.kwStart, (cl.offset || cl.limit).end], { clause: squash(cl.limit.text) });
    }
    return st;
  }

  /* ---------------------------------------------------------------- running */
  function cellOut(v) { return v instanceof Uint8Array ? "x'" + Array.from(v.slice(0, 8)).map(b => b.toString(16).padStart(2, "0")).join("") + "'" : v; }

  /* run every statement of `sql`; returns the last result set {cols, rows} or null if no statement produced columns */
  function execAll(db, sql) {
    let last = null;
    for (const st of db.iterateStatements(sql)) {
      const names = st.getColumnNames();
      if (names.length) { const rows = []; while (st.step()) rows.push(st.get().map(cellOut)); last = { cols: names, rows }; }
      else st.step();
    }
    return last;
  }

  function fmtVal(v) { return v === null || v === undefined ? "NULL" : typeof v === "string" ? v : String(v); }
  function fmtTable(cols, rows, max) {
    max = max || 30;
    const shown = rows.slice(0, max);
    const c = cols && cols.length ? cols : (rows[0] || []).map((_, i) => "col" + (i + 1));
    const w = c.map((h, i) => Math.min(30, Math.max(String(h).length, ...shown.map(r => fmtVal(r[i]).length))));
    const line = r => r.map((v, i) => { let s = fmtVal(v); if (s.length > 30) s = s.slice(0, 29) + "…"; return s.padEnd(w[i]); }).join(" | ").trimEnd();
    const out = [line(c), w.map(x => "-".repeat(x)).join("-+-")];
    shown.forEach(r => out.push(line(r)));
    if (rows.length > max) out.push("… " + (rows.length - max) + " more rows");
    if (!rows.length) out.push("(no rows)");
    return out.join("\n");
  }

  /* ---------------------------------------------------------------- comparing */
  function norm(v) {
    if (v === null || v === undefined) return "N";
    if (typeof v === "number") return "n" + (Number.isInteger(v) ? v : Number(v.toFixed(6)));
    if (typeof v === "boolean") return "n" + (v ? 1 : 0);
    return "s" + v;
  }
  const rowKey = r => r.map(norm).join("\u0001");

  function compare(gotCols, gotRows, exp, ordered) {
    const er = exp.rows || [];
    if (exp.columns && exp.columns.length && gotCols.length !== exp.columns.length)
      return { ok: false, detail: "Expected " + exp.columns.length + " column(s) (" + exp.columns.join(", ") + ") but your query returned " + gotCols.length + " (" + gotCols.join(", ") + ")." };
    if (er.length && gotRows.length && gotRows[0].length !== er[0].length)
      return { ok: false, detail: "Expected " + er[0].length + " column(s) per row but your query returned " + gotRows[0].length + "." };
    const gk = gotRows.map(rowKey), ek = er.map(rowKey);
    const count = m => { const o = new Map(); m.forEach(k => o.set(k, (o.get(k) || 0) + 1)); return o; };
    const gc = count(gk), ec = count(ek);
    const missing = [], extra = [];
    ek.forEach((k, i) => { if ((gc.get(k) || 0) > 0) gc.set(k, gc.get(k) - 1); else missing.push(er[i]); });
    gk.forEach((k, i) => { if ((ec.get(k) || 0) > 0) ec.set(k, ec.get(k) - 1); else extra.push(gotRows[i]); });
    if (missing.length || extra.length) {
      const parts = [];
      if (gotRows.length !== er.length) parts.push("Your query returned " + gotRows.length + " row(s); " + er.length + " expected.");
      if (missing.length) parts.push("Missing row" + (missing.length > 1 ? "s" : "") + ": " + missing.slice(0, 3).map(r => JSON.stringify(r)).join(", ") + (missing.length > 3 ? " …" : ""));
      if (extra.length) parts.push("Unexpected row" + (extra.length > 1 ? "s" : "") + ": " + extra.slice(0, 3).map(r => JSON.stringify(r)).join(", ") + (extra.length > 3 ? " …" : ""));
      return { ok: false, detail: parts.join("\n"), missing, extra };
    }
    if (ordered) {
      for (let i = 0; i < gk.length; i++) if (gk[i] !== ek[i]) return { ok: false, detail: "The rows are right but the order is wrong. Row " + (i + 1) + " should be " + JSON.stringify(er[i]) + " but is " + JSON.stringify(gotRows[i]) + ". Add or fix ORDER BY.", missing: [], extra: [] };
    }
    return { ok: true, missing: [], extra: [] };
  }

  /* ---------------------------------------------------------------- judge */
  function judge(SQL, req) {
    const results = {};
    const code = String(req.code || "");
    if (!code.trim()) return { fatal: { error: "Write a query first." }, results };
    for (const c of req.cases) {
      const t0 = Date.now();
      const base = { type: "case", i: c.index, stdout: "", eline: null, detail: null, error: null, got: null, expected: null };
      const db = new SQL.Database();
      try {
        try { db.exec(c.setup); } catch (e) { results[c.index] = Object.assign(base, { status: "error", error: "The test's table setup failed: " + e.message, ms: 0 }); continue; }
        let out;
        try {
          out = execAll(db, code);
          if (req.verify) out = execAll(db, req.verify);
        } catch (e) {
          results[c.index] = Object.assign(base, { status: "error", error: String(e.message || e), ms: Date.now() - t0 }); continue;
        }
        if (!out) { results[c.index] = Object.assign(base, { status: "error", error: "Your code ran but produced no result set. Write a SELECT query.", ms: Date.now() - t0 }); continue; }
        const exp = c.expected || { rows: [] };
        const cmp = compare(out.cols, out.rows, exp, !!c.ordered);
        results[c.index] = Object.assign(base, {
          status: cmp.ok ? "pass" : "fail", ms: Date.now() - t0,
          got: fmtTable(out.cols, out.rows), expected: fmtTable(exp.columns, exp.rows || []),
          detail: cmp.ok ? null : cmp.detail,
        });
      } finally { db.close(); }
    }
    return { fatal: null, results };
  }

  /* ---------------------------------------------------------------- tables of a setup (for the "Tables" tab) */
  function tables(SQL, setup) {
    const db = new SQL.Database();
    try {
      db.exec(setup);
      const names = (db.exec("SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid")[0] || { values: [] }).values;
      return names.map(([name, ddl]) => {
        const r = execAll(db, 'SELECT * FROM "' + name.replace(/"/g, '""') + '"');
        return { name, ddl, cols: r.cols, rows: r.rows.slice(0, ROW_CAP), total: r.rows.length };
      });
    } finally { db.close(); }
  }

  /* ---------------------------------------------------------------- trace */
  function runStage(db, sql) {
    try {
      const r = execAll(db, sql);
      if (!r) return { error: "This step produced no columns." };
      return { cols: r.cols, rows: r.rows.slice(0, ROW_CAP), total: r.rows.length };
    } catch (e) { return { error: String(e.message || e) }; }
  }

  function trace(SQL, req) {
    const code = String(req.code || "");
    const exp = req.expected || null;
    const db = new SQL.Database();
    const stages = [];
    let fatal = null;
    try {
      try { db.exec(req.setup); } catch (e) { return { fatal: "The test's table setup failed: " + e.message, stages: [] }; }
      if (!code.trim()) return { fatal: "Write a query first.", stages: [] };
      const stmts = splitStatements(code);
      if (!stmts.length) return { fatal: "Write a query first.", stages: [] };
      const lastStmt = stmts[stmts.length - 1];
      const first = up(sigOf(tokenize(lastStmt.text))[0]);
      const selectLike = first === "SELECT" || first === "WITH" || first === "VALUES";
      if (!selectLike && req.verify) return traceDml(db, req, stmts, exp);
      if (!selectLike) return { fatal: "This problem expects a SELECT query (SQLite dialect). Your last statement starts with " + (first || "?") + ".", stages: [] };

      // earlier statements run for their side effects (CREATE VIEW, temp tables, ...)
      for (const s of stmts.slice(0, -1)) { try { db.exec(s.text); } catch (e) { return { fatal: e.message, stages: [], errRange: [s.start, s.end] }; } }

      const src = code, off = lastStmt.start, text = lastStmt.text;
      let info;
      try { info = analyze(text); } catch (e) { info = null; }
      let stop = false;
      const pushStage = sp => {
        if (stop) return;
        const r = runStage(db, sp.sql);
        const st = Object.assign({}, sp, r);
        if (sp.range) st.range = sp.range;
        stages.push(st);
        if (r.error) stop = true;
      };
      const shift = list => list.map(s => Object.assign({}, s, { range: s.range ? [s.range[0] + off, s.range[1] + off] : null }));
      if (info) {
        const withKw = info.ctes.length ? "WITH " + (info.recursive ? "RECURSIVE " : "") : "";
        const prefixFor = k => (k === 0 ? "" : withKw + info.ctes.slice(0, k).map(c => text.slice(c.start, c.end)).join(", ") + " ");
        const cteStages = [];
        info.ctes.forEach((c, k) => {
          const bodyText = text.slice(c.bodyStart, c.bodyEnd);
          const tag = "WITH " + c.name;
          let plan = null;
          const br = setBranches(text, c.bodyStart, c.bodyEnd);
          if (!br && !info.recursive) {
            const cl = clauses(bodyText, c.bodyStart);
            if (cl) plan = planSelect(text, cl, prefixFor(k), tag);
          }
          const resSql = prefixFor(k + 1) + 'SELECT * FROM "' + c.name.replace(/"/g, '""') + '"';
          if (!plan) plan = [{ kind: "cte", title: tag + " → result", sql: resSql, range: [c.start, c.end], clause: "", cteName: c.name }];
          else plan.push({ kind: "cte", title: tag + " → result", sql: resSql, range: [c.start, c.end], clause: "", cteName: c.name });
          cteStages.push(...plan);
        });
        const ctePrefix = prefixFor(info.ctes.length);
        const br = setBranches(text, info.main.start, info.main.end);
        let mainPlan = [];
        if (br) {
          br.parts.forEach((p, k) => {
            const cl = clauses(text.slice(p.start, p.end), p.start);
            if (cl) mainPlan.push(...planSelect(text, cl, ctePrefix, "part " + (k + 1)));
            else mainPlan.push({ kind: "set", title: "part " + (k + 1), sql: ctePrefix + text.slice(p.start, p.end), range: [p.start, p.end], clause: "" });
          });
          mainPlan.push({ kind: "set", title: br.ops.join(" / "), sql: ctePrefix + text.slice(info.main.start, info.main.end), range: [info.main.start, info.main.end], clause: br.ops.join(" ") });
        } else {
          const cl = clauses(text.slice(info.main.start, info.main.end), info.main.start);
          if (cl) mainPlan = planSelect(text, cl, ctePrefix, "");
        }
        shift(cteStages).forEach(pushStage);
        shift(mainPlan).forEach(pushStage);
      }
      // the authoritative result: the query exactly as written
      if (!stop) {
        const res = runStage(db, text);
        const last = stages[stages.length - 1];
        const same = last && !last.error && last.total === res.total && res.cols && JSON.stringify(last.cols) === JSON.stringify(res.cols) && JSON.stringify(last.rows) === JSON.stringify(res.rows);
        if (same) { last.final = true; last.title = last.title + "  ✓ result"; }
        else stages.push(Object.assign({ kind: "result", title: "Result of your query", sql: text, range: [off, off + text.length], clause: "", final: true }, res));
        if (res.error) stop = true;
      }
      if (exp && !stop) {
        const r = stages[stages.length - 1];
        if (r && !r.error) {
          const full = execAll(db, text);
          const cmp = compare(full.cols, full.rows, exp, !!req.ordered);
          stages.push({
            kind: "compare", title: "Compare with the expected output", sql: "", range: null, clause: "", ok: cmp.ok, detail: cmp.detail || null,
            cols: full.cols, rows: full.rows.slice(0, ROW_CAP), total: full.rows.length,
            expCols: exp.columns || null, expRows: (exp.rows || []).slice(0, ROW_CAP), expTotal: (exp.rows || []).length,
            missing: (cmp.missing || []).slice(0, 20), extra: (cmp.extra || []).slice(0, 50), ordered: !!req.ordered,
          });
        }
      }
      const err = stages.find(s => s.error);
      if (err) fatal = err.error;
      return { fatal: null, error: fatal, stages, offset: off };
    } finally { db.close(); }
  }

  /* INSERT / UPDATE / DELETE problems: show the table before, then after each statement */
  function traceDml(db, req, stmts, exp) {
    const stages = [];
    const snap = (title, sp) => {
      const r = runStage(db, req.verify);
      stages.push(Object.assign({ kind: "dml", title, sql: req.verify, range: sp, clause: "" }, r));
      return r;
    };
    snap("Table before your statements", null);
    for (let k = 0; k < stmts.length; k++) {
      const s = stmts[k];
      try { db.exec(s.text); } catch (e) { stages.push({ kind: "dml", title: "Statement " + (k + 1), sql: s.text, range: [s.start, s.end], clause: "", error: String(e.message || e) }); return { fatal: null, error: String(e.message || e), stages, offset: 0 }; }
      snap("After statement " + (k + 1) + ": " + clip(squash(s.text), 40), [s.start, s.end]);
    }
    const last = stages[stages.length - 1];
    if (exp && last && !last.error) {
      const full = execAll(db, req.verify);
      const cmp = compare(full.cols, full.rows, exp, !!req.ordered);
      stages.push({ kind: "compare", title: "Compare with the expected table", sql: "", range: null, clause: "", ok: cmp.ok, detail: cmp.detail || null, cols: full.cols, rows: full.rows.slice(0, ROW_CAP), total: full.rows.length, expCols: exp.columns || null, expRows: (exp.rows || []).slice(0, ROW_CAP), expTotal: (exp.rows || []).length, missing: (cmp.missing || []).slice(0, 20), extra: (cmp.extra || []).slice(0, 50), ordered: !!req.ordered });
    }
    return { fatal: null, error: null, stages, offset: 0 };
  }

  root.SqlEng = { tokenize, splitStatements, analyze, clauses, planSelect, setBranches, fromPieces, selectItems, execAll, compare, judge, trace, tables, fmtTable, KIND_LABEL, ROW_CAP };
  if (typeof module !== "undefined" && module.exports) module.exports = root.SqlEng;
})(typeof self !== "undefined" ? self : this);
