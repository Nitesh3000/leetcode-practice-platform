/* Web Worker: runs SQL with sql.js (SQLite compiled to WebAssembly). The page can kill and restart it if a query never ends. */
importScripts("/vendor/sqljs/sql-wasm.js", "/sqlengine.js");
let SQL = null;
const ready = initSqlJs({ locateFile: f => "/vendor/sqljs/" + f }).then(s => { SQL = s; postMessage({ type: "ready" }); }, e => postMessage({ type: "initerror", error: String(e && e.message || e) }));
onmessage = async e => {
  await ready;
  if (!SQL) return;
  const m = e.data;
  try {
    if (m.op === "judge") postMessage({ id: m.id, type: "done", out: SqlEng.judge(SQL, m.req) });
    else if (m.op === "trace") postMessage({ id: m.id, type: "done", out: SqlEng.trace(SQL, m.req) });
    else if (m.op === "tables") postMessage({ id: m.id, type: "done", out: SqlEng.tables(SQL, m.setup) });
  } catch (err) { postMessage({ id: m.id, type: "fail", error: String(err && err.message || err) }); }
};
