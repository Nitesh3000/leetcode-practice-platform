/* Page-side wrapper around sqlworker.js. SQL problems always run in the visitor's browser (sql.js), so no server ever runs user queries. */
const SqlRun = (() => {
  let worker = null, ready = null, seq = 0;
  const LIMIT_MS = 6000; // a query that runs longer than this is stopped (e.g. a runaway recursive CTE)

  function start() {
    worker = new Worker("/sqlworker.js");
    const w = worker;
    ready = new Promise((resolve, reject) => {
      const h = e => {
        if (e.data.type === "ready") { w.removeEventListener("message", h); resolve(); }
        else if (e.data.type === "initerror") { w.removeEventListener("message", h); reject(new Error(e.data.error)); }
      };
      w.addEventListener("message", h);
      w.addEventListener("error", ev => reject(new Error(ev.message || "worker failed to load")));
    });
    ready.catch(() => {});
  }
  function stop() { if (worker) { worker.terminate(); worker = null; } }

  async function call(op, payload, limit) {
    if (!worker) start();
    try { await ready; } catch (e) { stop(); throw new Error("The in-browser SQL engine could not start (" + e.message + "). Reload the page and try again."); }
    const w = worker, id = ++seq;
    return new Promise((resolve, reject) => {
      const t = setTimeout(() => { w.removeEventListener("message", on); stop(); resolve({ timeout: true }); }, limit || LIMIT_MS);
      const on = e => {
        if (e.data.id !== id) return;
        clearTimeout(t); w.removeEventListener("message", on);
        if (e.data.type === "fail") reject(new Error(e.data.error)); else resolve(e.data.out);
      };
      w.addEventListener("message", on);
      w.postMessage(Object.assign({ op, id }, payload));
    });
  }

  /* same shape as PyRun.run: returns {fatal, results} for /run-finish */
  async function run(req, cases) {
    const out = await call("judge", { req: Object.assign({}, req, { cases }) }, LIMIT_MS + 150 * cases.length);
    if (out.timeout) {
      const results = {};
      cases.forEach((c, k) => { results[c.index] = k === 0 ? { type: "case", i: c.index, status: "timeout", ms: LIMIT_MS, got: null, expected: null, stdout: "", eline: null, detail: null, error: "Time Limit Exceeded: the query ran for over " + LIMIT_MS / 1000 + " seconds. Check for a recursive query without an end, or a join with no ON condition." } : { type: "case", i: c.index, status: "skipped", ms: 0, got: null, expected: null, stdout: "", eline: null, error: null, detail: "Skipped because an earlier test timed out." }; });
      return { fatal: null, results };
    }
    return out;
  }
  const trace = (req) => call("trace", { req });
  const tables = (setup) => call("tables", { setup });
  function warm() { if (!worker) start(); }
  return { run, trace, tables, warm };
})();
