// node tests/viz_render.js <trace.json> <step-index|last>  -> prints the debugger HTML for that step
const fs = require("fs"), path = require("path");
const Viz = require(path.join(__dirname, "..", "app/static/viz.js"));
const trace = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const i = process.argv[3] === "last" ? trace.steps.length - 1 : +process.argv[3];
process.stdout.write(Viz.render({ trace, an: Viz.analyze(trace), mode: "cells" }, i));
