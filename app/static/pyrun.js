/* Browser-side judge for hosted mode: sends a prepared request to the Pyodide worker and collects per-case results.
   A watchdog stops runaway code (infinite loops) by killing the worker, like the local server's per-case timeout. */
const PyRun = (() => {
  const SLOWDOWN = 2.5; // Pyodide is a bit slower than native Python, so allow more time per case
  let worker = null, ready = null;

  function start() {
    worker = new Worker("/pyworker.js", { type: "module" });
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
  function warm() { if (!worker) start(); }

  async function run(req, cases) {
    if (!worker) start();
    try { await ready; } catch (e) { stop(); throw e; }
    const w = worker, results = {};
    let fatal = null;
    const perCase = (req.case_seconds * SLOWDOWN + (req.mode === "trace" ? 12 : 0)) * 1000 + 400;
    return new Promise(resolve => {
      let timer = null;
      const done = () => { clearTimeout(timer); w.removeEventListener("message", on); resolve({ fatal, results }); };
      const arm = () => { clearTimeout(timer); timer = setTimeout(onTimeout, perCase); };
      const on = e => {
        const ev = e.data;
        if (ev.type === "fatal") { fatal = ev; done(); }
        else if (ev.type === "case" || ev.type === "trace") { results[ev.i] = ev; arm(); }
        else if (ev.type === "done") done();
      };
      const onTimeout = () => {
        w.removeEventListener("message", on);
        if (worker === w) { stop(); setTimeout(warm, 50); } // a fresh engine for the next run
        const next = cases.find(c => !(c.index in results));
        if (next) results[next.index] = { type: "case", i: next.index, status: "timeout", ms: Math.round(req.case_seconds * 1000), got: null, expected: null,
          stdout: "", eline: null, detail: null, error: "Time Limit Exceeded (over " + req.case_seconds + "s)" };
        if (req.mode === "test") {
          cases.filter(c => !(c.index in results)).forEach(c => results[c.index] = { type: "case", i: c.index, status: "skipped", ms: 0,
            got: null, expected: null, stdout: "", eline: null, error: null, detail: "Skipped because an earlier test timed out." });
        }
        clearTimeout(timer); resolve({ fatal: null, results });
      };
      w.addEventListener("message", on);
      arm();
      w.postMessage({ req: Object.assign({}, req, { cases }) });
    });
  }
  return { run, warm };
})();
