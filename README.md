# LeetCode Practice Platform

A practice platform you run yourself: Flask + SQLite backend, vanilla-JS single-page UI, no build step.

- **403 coding problems** (Blind 75, interview core, the full SSSIHL problem-solving lab roadmap, plus graphs, DP, strings, math and 36 Codeforces/AtCoder-style stdin programs and 21 design problems) with hidden tests, hints, reference solutions, notes, spaced-repetition review, dashboard with a "Practice next" card (picks problems from your attempts and weak topics), patterns quiz and mock-interview mode.
- **96 SQL problems** (joins, GROUP BY/HAVING, windows, CTEs, recursive queries, pivots, unpivot, running totals, date ranges, hierarchies, overlapping intervals, DML). Queries run in the browser with sql.js.
- **Step-through debugger** for Python with live pictures of trees, linked lists, graphs, DP tables, grids, heaps, stacks, intervals and recursion trees. Design problems also show the object's own fields (`self.stack`, `self.cache`, ...), and tries are drawn as trees with a marker on the node your variable points at. The **SQL debugger** shows the rows after every stage of a query (CTEs, FROM/JOIN, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT) with animations.
- **Hosted mode**: code runs in the visitor's browser (Pyodide for Python, sql.js for SQL), never on the server. Accounts use scrypt-hashed passwords and a separate database file per user, with an Account page to change the password or delete the account. See `HOSTING.md` for what that does and does not protect.

## Where the data lives

Everything is in SQLite under `app/data/`: **`problems.db`** holds every problem (statement, hints, tests, reference solutions, topics) as one row each; `lcapp.db` (or one `users/<id>.db` per account in login mode) holds your progress, notes, saved code, attempts, custom tests and reviews; `auth.db` holds accounts. The `problem.json` folders in the project root are only the authoring source: the server copies new or edited ones into `problems.db` every time it starts (`python app/problems.py` does the same on demand, `--force` re-reads all). Problems you create in the app go straight into `problems.db` and no folder is written.

## Run it

Needs Python 3.10+.

```
pip install -r app/requirements.txt
python app/server.py          # http://127.0.0.1:8765  (does not open a browser; add --open if you want that)
```

On Windows double-click `start.bat`; on macOS/Linux run `./start.sh`. Hosted test: `LC_HOSTED=1 LC_PORT=8766 python app/server.py`.

Login without hosting: `LC_AUTH=1 python app/server.py` (several accounts, code still runs on your machine).

Problems live in `seed/<slug>/problem.json` (format: `PROBLEM_SCHEMA.md`). Copy the seed folders to your problems folder (`LC_ROOT`, default: the folder next to `app/`).

## Tests

```
pip install pytest
python -m pytest tests -q
```

Covers the API in local and login mode, accounts, the suggestions engine, and the debugger pictures (the picture tests need Node). Each test uses its own temporary data folder.

## Lessons

The Learn page holds animated theory lessons for system design, fundamentals, software engineering and AI/ML. Add or edit a lesson as `learn/<slug>.json` (see `LEARN_SCHEMA.md`), then restart the server or run `python app/learn.py --force`; problems in a file are printed and the file is skipped.

## Authoring problems

`tools/seedlib.py` (coding) and `tools/sqllib.py` (SQL) build problems whose tests come from independent oracles. Rebuild with `python tools/build_seed.py && python tools/apply_lab.py`. SQL checks: `node tools/sqlcheck.js`.

Problem statements are written in original wording; titles and numbers refer to the public LeetCode problems.
