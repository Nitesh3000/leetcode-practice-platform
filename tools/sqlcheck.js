// Node check for the SQL problems, using the same sql.js build and engine the browser uses.
//   node tools/sqlcheck.js [seed-dir]
// For every SQL problem: every reference solution must pass every test (judge), and the staged trace of the first
// solution must run without a failing stage and end with a matching "compare" stage.
const fs = require("fs"), path = require("path");
const root = path.join(__dirname, "..");
const initSqlJs = require(path.join(root, "app/static/vendor/sqljs/sql-wasm.js"));
const Eng = require(path.join(root, "app/static/sqlengine.js"));
(async () => {
  const SQL = await initSqlJs();
  const dir = process.argv[2] || path.join(root, "seed");
  let bad = 0, n = 0, stagesTotal = 0, kinds = {};
  for (const slug of fs.readdirSync(dir).sort()) {
    const f = path.join(dir, slug, "problem.json");
    if (!fs.existsSync(f)) continue;
    const p = JSON.parse(fs.readFileSync(f, "utf8"));
    if (p.style !== "sql") continue;
    n++;
    const cases = p.tests.map((t, i) => ({ index: i, setup: t.setup, expected: t.expected, ordered: !!t.ordered }));
    const fail = m => { bad++; console.log("FAIL", slug, m); };
    if (!p.solutions.length) fail("no solutions");
    for (const s of p.solutions) {
      const r = Eng.judge(SQL, { code: s.code, verify: p.verify || "", cases });
      if (r.fatal) { fail(s.name + ": " + r.fatal.error); continue; }
      for (const c of cases) { const x = r.results[c.index]; if (x.status !== "pass") fail(`${s.name} test ${c.index}: ${x.status} ${x.error || x.detail}`); }
    }
    // the starter must not pass all tests
    const st = Eng.judge(SQL, { code: p.starter, verify: p.verify || "", cases });
    if (!st.fatal && cases.every(c => st.results[c.index].status === "pass")) fail("starter passes every test");
    // trace the first solution on every test
    const code = p.solutions[0].code;
    for (const c of cases) {
      const t = Eng.trace(SQL, { code, setup: c.setup, expected: c.expected, ordered: c.ordered, verify: p.verify || "" });
      if (t.fatal || t.error) { fail("trace test " + c.index + ": " + (t.fatal || t.error)); continue; }
      const last = t.stages[t.stages.length - 1];
      if (!last || last.kind !== "compare" || !last.ok) fail("trace test " + c.index + ": no passing compare stage");
      t.stages.forEach(s => { stagesTotal++; kinds[s.kind] = (kinds[s.kind] || 0) + 1; if (s.range && (s.range[0] < 0 || s.range[1] > code.length + 1)) fail("bad range " + JSON.stringify(s.range)); });
    }
  }
  console.log(`${n} SQL problems checked, ${stagesTotal} stages`, JSON.stringify(kinds), bad ? bad + " FAILURES" : "ALL OK");
  process.exit(bad ? 1 : 0);
})();
