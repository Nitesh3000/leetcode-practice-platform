# Project context (read this first)

Background for anyone, human or AI, picking this project up. It records why things are the way they are.

## Why it exists
Built for one learner (about 1.5 years of experience, switching jobs) who wanted a LeetCode-style platform on their own machine: write code, get real verdicts, and **see** what the code does step by step. The learner's SSSIHL Problem Solving Lab manual (weeks 1-10 plus a bonus week; some problems graded with a star) is the study roadmap, so those problems are tagged with `lab` (week, star).

## What is in it
- Flask 3 backend and SQLite (`app/server.py`, `store.py`, `problems.py`, `auth.py`), vanilla-JS single-page UI with hash routing (`app/static/app.js`, CodeMirror 5). No build step.
- 255 Python problems (Blind 75, interview core, all lab problems; 180 lab-tagged, 73 starred) and 58 SQL problems, all in `seed/<slug>/problem.json`.
- Pages: problems list (filters, lab filter), problem page (statement, hints, solutions, notes, history, tests, custom tests), dashboard, roadmap, patterns with quiz, spaced-repetition review, mock interview, add problem.
- Python debugger: `runner.py` traces a run into steps; `viz.js` draws trees, linked lists, graphs (clone graph), random pointers, DP tables, grids, strings, stacks, heaps, intervals, recursion/call trees.
- SQL: sql.js in a Web Worker (`sqlworker.js`, `sqlrun.js`), logic in `sqlengine.js` (judge, query-to-stages splitter, trace), debugger UI in `sqlviz.js`.

## Key design decisions
1. **Judging:** problems have styles `solution`, `function`, `design`, `stdin`, `sql`. Tests carry `args`/`ops`/`input`/`setup` plus `expected`; compare modes exact, unordered, unordered_nested; kinds such as `list_node`, `tree_node`, `graph_node`, `random_list`.
2. **Local mode** runs user code in a subprocess (`runner.py`, JSON-lines protocol, per-case watchdog).
3. **Hosted mode** (`LC_HOSTED=1`): the server never runs user code. The browser runs it (Pyodide in `pyworker.js`; sql.js for SQL) and posts raw results to `/run-finish` or `/trace-finish`, where the server computes the verdict. Hidden tests are visible to the browser, so an "Accepted" can be faked by a technical user. This is accepted and documented in `HOSTING.md`.
4. **SQL always runs in the browser**, local or hosted, via the same prepare/finish endpoints. The server only stores code and attempts.
5. **Auth** (hosted or `LC_AUTH=1`): scrypt password hashes, HttpOnly SameSite=Lax session cookie with hashed tokens, a separate database file per user (`store.use_db` contextvar), login throttling, CSRF guard on writes.
6. **Authoring:** tests come from independent oracles, not from the reference solution. Coding: `tools/seedlib.py`. SQL: `tools/sqllib.py`, each reference query is checked against a pure-Python oracle and again in sql.js (`tools/check_sql_pack.py`, `tools/sqlcheck.js`). Problem text is written in original wording.
7. SQL dialect is **SQLite**, not MySQL; statements say so.

## Rebuilding problems
`python tools/build_seed.py && python tools/apply_lab.py` (build_seed rewrites every problem.json and drops lab tags, so always re-apply them). Problem folders in the learner's working folder also hold `solution.py` / `solution.sql` and are not in this repo.

## Quality process that was followed
Strict QA by driving the real UI in Chrome: every reference solution run through the real app (510/510 Python via Pyodide, 109/109 SQL queries), traces rendered through `viz.js` for every problem, mobile and narrow layouts, malformed-input fuzzing of the API (several 500s found and fixed), duplicate-slug and verdict bugs fixed. SQL animations were verified structurally; they cannot run in a background browser tab (the view falls back to the final state after a timeout).

## Known limits and ideas
- Hosted mode cannot prevent cheating on verdicts (see HOSTING.md); no deployed instance has been set up.
- The hosted server must be restarted to pick up Python changes; static files are live.
- Mock interview and roadmap pages were not re-tested after the last changes.
- No automated test suite for the UI; checks are scripts under `tools/` plus manual Chrome QA.
- Ideas: more SQL problems (pivot, date ranges), animations for more Python data-structure steps, a deployed demo.
