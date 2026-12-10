// Runs the judge (runner.py) inside Pyodide, in a Web Worker, so hosted mode never executes user code on the server.
import { loadPyodide } from "/vendor/pyodide/pyodide.mjs";

let runner;
const ready = (async () => {
  const py = await loadPyodide({ indexURL: "/vendor/pyodide/" });
  const src = await (await fetch("/api/runner.py")).text();
  py.FS.writeFile("/runner.py", src);
  py.runPython("import sys\nsys.path.insert(0, '/')\nimport runner");
  runner = py.pyimport("runner");
  postMessage({ type: "ready" });
})().catch(e => postMessage({ type: "initerror", error: String(e && e.message || e) }));

onmessage = async e => {
  await ready;
  if (!runner) return;
  try {
    runner.run_request(JSON.stringify(e.data.req), s => postMessage(JSON.parse(s)));
  } catch (err) {
    postMessage({ type: "fatal", error: "The judge crashed: " + String(err && err.message || err).split("\n").slice(-3).join(" "), eline: null });
  }
};
