# Project context (read this first)

Background for anyone, human or AI, picking this project up. It records why things are the way they are.

## Why it exists
Built for one learner (about 1.5 years of experience, switching jobs) who wanted a LeetCode-style platform on their own machine: write code, get real verdicts, and **see** what the code does step by step. The learner's SSSIHL Problem Solving Lab manual (weeks 1-10 plus a bonus week; some problems graded with a star) is the study roadmap, so those problems are tagged with `lab` (week, star).

## What is in it
- Flask 3 backend and SQLite (`app/server.py`, `store.py`, `problems.py`, `auth.py`, `suggest.py`), vanilla-JS single-page UI with hash routing (`app/static/app.js`, CodeMirror 5). No build step.
- 403 Python problems (Blind 75, interview core, all lab problems; 180 lab-tagged, 73 starred; packs H1-H8 added graphs, DP, strings/math, 36 stdin, 21 design) and 96 SQL problems (pack H7 plus pack 5: pivots, running totals, date ranges; pack 6: top-per-group with ties, hierarchies, interval overlap, recursive series, unpivot), all in `seed/<slug>/problem.json`.
- Pages: problems list (filters, lab filter), problem page (statement, hints, solutions, notes, history, tests, custom tests), dashboard (with a "Practice next" card from `suggest.py`: unfinished attempts, weak topics, level-ups, lab roadmap with the bonus week last), account page (change password, delete account), roadmap, patterns with quiz, spaced-repetition review, mock interview, add problem.
- Python debugger: `runner.py` traces a run into steps; `viz.js` draws trees, linked lists, graphs (clone graph), random pointers, DP tables, grids, strings, stacks, heaps, intervals, recursion/call trees and tries (nested-dict or node-object; a variable pointing into the trie is a label on it, new nodes are highlighted). `runner.py` shows `self.*` fields as variables, and gives dicts and objects ids so the UI knows which variable points where (nesting is bounded by `MAX_NEST` and `SNAP_BUDGET`).
- SQL: sql.js in a Web Worker (`sqlworker.js`, `sqlrun.js`), logic in `sqlengine.js` (judge, query-to-stages splitter, trace), debugger UI in `sqlviz.js`.

## Key design decisions
1. **Judging:** problems have styles `solution`, `function`, `design`, `stdin`, `sql`. Tests carry `args`/`ops`/`input`/`setup` plus `expected`; compare modes exact, unordered, unordered_nested; kinds such as `list_node`, `tree_node`, `graph_node`, `random_list`.
2. **Local mode** runs user code in a subprocess (`runner.py`, JSON-lines protocol, per-case watchdog).
3. **Hosted mode** (`LC_HOSTED=1`): the server never runs user code. The browser runs it (Pyodide in `pyworker.js`; sql.js for SQL) and posts raw results to `/run-finish` or `/trace-finish`, where the server computes the verdict. Hidden tests are visible to the browser, so an "Accepted" can be faked by a technical user. This is accepted and documented in `HOSTING.md`.
4. **SQL always runs in the browser**, local or hosted, via the same prepare/finish endpoints. The server only stores code and attempts.
5. **Auth** (hosted or `LC_AUTH=1`): scrypt password hashes, HttpOnly SameSite=Lax session cookie with hashed tokens, a separate database file per user (`store.use_db` contextvar), login throttling, CSRF guard on writes, password rules, change password (signs out other sessions) and delete account (`/api/account/password`, `/api/account/delete`).
6. **Authoring:** tests come from independent oracles, not from the reference solution. Coding: `tools/seedlib.py`. SQL: `tools/sqllib.py`, each reference query is checked against a pure-Python oracle and again in sql.js (`tools/check_sql_pack.py`, `tools/sqlcheck.js`). Problem text is written in original wording.
7. SQL dialect is **SQLite**, not MySQL; statements say so.

## Learn section (theory with animations)
Lessons are JSON files in `learn/` (format in `LEARN_SCHEMA.md`), copied into the catalog database by `app/learn.py` at server start (`python app/learn.py --force` validates them and prints PROBLEM lines). Four tracks: System design (design-a-system questions), Design fundamentals, Software engineering, AI and ML (theory only, no GPU or framework content). The page is rendered by `static/learn.js` from blocks (text, diagram, calc, widget, tradeoff, table, qa, flashcards). Diagrams are played step by step by `static/sdviz.js`; 16 interactive widgets live in `static/widgets*.js` and must be listed in `learn.WIDGETS` (a test checks the two lists agree). Progress and notes are per user (`learn_progress` table, included in the export). `learn/GAPS.md` lists topics still missing.

## Rebuilding problems
`python tools/build_seed.py && python tools/apply_lab.py` (build_seed rewrites every problem.json and drops lab tags, so always re-apply them). Problem folders in the learner's working folder also hold `solution.py` / `solution.sql` and are not in this repo.

## Quality process that was followed
Strict QA by driving the real UI in Chrome: every reference solution run through the real app (510/510 Python via Pyodide, 109/109 SQL queries), traces rendered through `viz.js` for every problem, mobile and narrow layouts, malformed-input fuzzing of the API (several 500s found and fixed), duplicate-slug and verdict bugs fixed. SQL animations were verified structurally; they cannot run in a background browser tab (the view falls back to the final state after a timeout).

## Known limits and ideas
- Hosted mode cannot prevent cheating on verdicts (see HOSTING.md); no deployed instance has been set up.
- The hosted server must be restarted to pick up Python changes; static files are live.
- Mock interview and roadmap pages were not re-tested after the last changes.
- Storage: all problems are rows in `app/data/problems.db` (`problems.py` reads only from it; `LC_PROBLEMS_DB` overrides the path). `problems.init()` imports new/edited `<root>/*/problem.json` at server start (signature = mtime+size; rows created in the app have `source=user` and are never overwritten). After `tools/build_seed.py` + `tools/apply_lab.py` + copying folders to the root, just restart the server (or run `python app/problems.py`). Saved code lives in the `drafts` table, not `solution.py` (an old `solution.py` is still read as a fallback). Tests that add a folder after the server started must call `server.problems.init()`.
- Server behaviours to keep: it does not open a browser unless started with `--open`; `X-Forwarded-For` is ignored unless `LC_TRUST_PROXY=1` (throttle bypass otherwise); statements, hints and URLs of created/imported problems go through `problems.safe_html` / an http(s) check (shared problems in login mode); non-text JSON fields return 400, never 500; custom tests must match the solution's parameter count.
- Worker guards (login mode): `LC_INVITE_CODE`, `LC_SANDBOX`, `LC_WORKER_MEMORY_MB`; the worker environment is a short whitelist (`WORKER_ENV` in server.py); `runner.py` `_enter_sandbox()` limits memory and installs an audit-hook guard (no file writes, no reads outside the Python library, no sockets, subprocesses, sqlite3, ctypes or gc). It is bypassable by a determined user, so keep the warning in HOSTING.md. Every response carries a Content-Security-Policy, so no inline scripts: the theme start-up code lives in `static/theme-init.js`.
- Tests: `python -m pytest tests -q` (API, accounts, suggestions, debugger pictures via Node). There are no browser-driven UI tests; page-level checks are manual Chrome QA plus the scripts under `tools/`.
- Gotchas: the generators write LF line endings but a Windows clone is CRLF, so `build_seed.py` makes every `problem.json` look modified (restore the unchanged ones with `git checkout`). A local `.git/info/exclude` pattern for numbered folders also hides new `seed/NNNN-*` folders from `git status`. Run `build_seed.py` and `apply_lab.py` together; hosted-mode (Pyodide) behaviour of the runner changes was not re-tested.
- Ideas: more SQL problems (pivot, date ranges), animations for more Python data-structure steps, a deployed demo.

## Watch a solution run, and the six Learn tracks

- Every problem page has "Watch an example run" (and "Watch it run" on each reference solution). `static/pvis.js` traces the reference solution on an example (`POST /api/problems/<slug>/trace` with `nosave: true`, so the user's saved code is not touched) and plays it with `viz.js` (Python) or `sqlviz.js` (SQL). Checked: all 403 non-SQL problems trace and render; SQL checked on one problem.
- Learn now has six tracks: System design, Design fundamentals, Backend and cloud, Software engineering, AI and ML, CS fundamentals (227 lessons). Positions are 10, 20, 30... per track in study order. 43 lessons were added from a resume-keyword gap list (Django, DRF, FastAPI, asyncio, PostgreSQL, MySQL, SQLAlchemy, AWS, Docker, Jenkins, Prometheus, diffusion, watermarking, metrics, voice agents, OCR, RAG, Qdrant, Hugging Face, PyTorch theory, maths). Still to write: SQL interview patterns, IAM/VPC, Caddy/nginx, AWS AI services, LLM-as-judge follow-ups already done, fuzzy matching, adversarial robustness, legacy migration, integrations, networks, DBMS theory, compilers, architecture, algorithm analysis, Gemini-style platform follow-ups. These lessons are agent-written and not yet fact-checked by a person.
