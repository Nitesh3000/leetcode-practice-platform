# LeetCode Practice Platform

A practice platform you run yourself: Flask + SQLite backend, vanilla-JS single-page UI, no build step.

- **255 coding problems** (Blind 75, interview core, the full SSSIHL problem-solving lab roadmap) with hidden tests, hints, reference solutions, notes, spaced-repetition review, dashboard, patterns quiz and mock-interview mode.
- **58 SQL problems** (joins, GROUP BY/HAVING, windows, CTEs, recursive queries, DML). Queries run in the browser with sql.js.
- **Step-through debugger** for Python with live pictures of trees, linked lists, graphs, DP tables, grids, heaps, stacks, intervals and recursion trees. The **SQL debugger** shows the rows after every stage of a query (CTEs, FROM/JOIN, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT) with animations.
- **Hosted mode**: code runs in the visitor's browser (Pyodide for Python, sql.js for SQL), never on the server. Accounts use scrypt-hashed passwords and a separate encrypted-per-user database. See `HOSTING.md` for what that does and does not protect.

## Run it

Needs Python 3.10+.

```
pip install -r app/requirements.txt
python app/server.py          # http://127.0.0.1:8765
```

On Windows double-click `start.bat`; on macOS/Linux run `./start.sh`. Hosted test: `LC_HOSTED=1 LC_PORT=8766 python app/server.py`.

Problems live in `seed/<slug>/problem.json` (format: `PROBLEM_SCHEMA.md`). Copy the seed folders to your problems folder (`LC_ROOT`, default: the folder next to `app/`).

## Authoring problems

`tools/seedlib.py` (coding) and `tools/sqllib.py` (SQL) build problems whose tests come from independent oracles. Rebuild with `python tools/build_seed.py && python tools/apply_lab.py`. SQL checks: `node tools/sqlcheck.js`.

Problem statements are written in original wording; titles and numbers refer to the public LeetCode problems.
