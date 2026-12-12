// Run with node: checks the estimation calculator used by lesson pages.
const { SdCalc } = require("../app/static/sdviz.js");
const assert = require("assert");
const out = SdCalc.run([{ id: "a", value: 6 }, { id: "b", value: 4 }], [
  { id: "s", formula: "a + b * 2" }, { formula: "(a + b) / 4" }, { formula: "s * 2 - a" }, { formula: "a / 0" }, { formula: "-a + 10" },
]);
assert.deepStrictEqual(out.slice(0, 3), [14, 2.5, 22]);
assert.ok(!Number.isFinite(out[3]));
assert.strictEqual(out[4], 4);
assert.strictEqual(SdCalc.fmt(1536, "bytes"), "1.54 KB");
assert.strictEqual(SdCalc.fmt(1500000, "num"), "1.5 M");
for (const bad of ["a; process.exit()", "constructor", "a ** 2 )", "__proto__"]) {
  const r = SdCalc.run([{ id: "a", value: 1 }], [{ formula: bad }])[0];
  assert.ok(typeof r === "number" && (!Number.isFinite(r) || r === 1), "unsafe formula must not run: " + bad);
}
console.log("ok");
