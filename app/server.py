"""LeetCode practice app: local Flask server.  Run:  python server.py [--port 8765] [--open]"""
import ast
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from datetime import date, datetime

from flask import Flask, abort, g, jsonify, request, send_from_directory

import learn
import notes_guide
import problems
import store
import suggest

import mimetypes

mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("text/javascript", ".mjs")
APP_DIR = os.path.dirname(os.path.abspath(__file__))
RUNNER = os.path.join(APP_DIR, "runner.py")
CASE_SECONDS = float(os.environ.get("LC_CASE_SECONDS", "3"))
HOSTED = os.environ.get("LC_HOSTED") == "1"      # public server: code runs in the visitor's browser, never here
AUTH = HOSTED or os.environ.get("LC_AUTH") == "1"  # accounts + a separate database per user
HOSTS = {"127.0.0.1", "localhost", "[::1]"}
if os.environ.get("LC_ALLOWED_HOSTS"):
    HOSTS |= {h.strip() for h in os.environ["LC_ALLOWED_HOSTS"].split(",") if h.strip()}
ANY_HOST = HOSTED and not os.environ.get("LC_ALLOWED_HOSTS")
INVITE = os.environ.get("LC_INVITE_CODE", "").strip()  # when set, creating an account needs this code
SANDBOX = os.environ.get("LC_SANDBOX", "1" if AUTH else "0") == "1"  # restrict what submitted code may touch
WORKER_ENV = ("PATH", "SYSTEMROOT", "SystemRoot", "WINDIR", "TEMP", "TMP", "TMPDIR", "LANG", "LC_ALL")  # all a worker is given
CSP = ("default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
       "font-src 'self'; connect-src 'self'; worker-src 'self' blob:; object-src 'none'; base-uri 'none'; "
       "form-action 'self'; frame-ancestors 'none'")
if AUTH:
    import auth
problems.CODE_BACKEND = (store.get_draft, store.set_draft)  # the user's code is stored in the database, never in problem folders
if os.environ.get("LC_SYNC") != "0":
    problems.init()  # copy new or edited problem.json folders into the problem database
    for _msg in learn.init()[2]:
        print("lesson file skipped:", _msg)

app = Flask(__name__, static_folder=os.path.join(APP_DIR, "static"), static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 1_000_000  # no request body over 1 MB
MAX_CODE = 200_000
app.json.sort_keys = False  # keep variable order in debugger snapshots


# ------------------------------------------------------------------ guard
PUBLIC_API = {"/api/me", "/api/login", "/api/register", "/api/logout"}


@app.before_request
def guard():
    """Refuse anything not from our own page. Locally: only 127.0.0.1. Hosted: any host, but sign-in required."""
    host = request.host.rsplit(":", 1)[0] if not request.host.startswith("[") else request.host.split("]")[0] + "]"
    if not ANY_HOST and host not in HOSTS:
        abort(403)
    if request.method not in ("GET", "HEAD"):
        if request.mimetype != "application/json":
            abort(415)
        origin = request.headers.get("Origin")
        if origin and origin.split("://", 1)[-1] != request.host:
            abort(403)
        if request.headers.get("Sec-Fetch-Site") not in (None, "same-origin", "none"):
            abort(403)
    store.use_db(None)
    g.user = None
    if AUTH and request.path.startswith("/api/"):
        g.user = auth.user_for(request.cookies.get(auth.COOKIE))
        if g.user:
            store.use_db(auth.db_path(g.user[0]))
        elif request.path not in PUBLIC_API:
            return jsonify(error="Please sign in"), 401


def _secure():
    return request.is_secure or request.headers.get("X-Forwarded-Proto") == "https"


def _session_response(uid, name):
    resp = jsonify(user={"name": name})
    resp.set_cookie(auth.COOKIE, auth.new_session(uid), max_age=auth.SESSION_DAYS * 86400, httponly=True,
                    samesite="Lax", secure=_secure())
    return resp


def _ip():
    # X-Forwarded-For is client-controlled, so it is only believed when the operator says a trusted proxy sets it
    # (LC_TRUST_PROXY=1). Otherwise anyone could dodge the login throttle by sending a different header each time.
    if os.environ.get("LC_TRUST_PROXY") == "1" and request.headers.get("X-Forwarded-For"):
        return request.headers["X-Forwarded-For"].split(",")[-1].strip()
    return request.remote_addr or "?"


_invite_fails = {}


def _invite_ok(d):
    """True when no invite is needed or the right one was sent. Wrong guesses are limited per address."""
    if not INVITE:
        return True
    ip, now = _ip(), time.time()
    fails = [t for t in _invite_fails.get(ip, []) if now - t < 600]
    if len(fails) >= 10:
        raise PermissionError("Too many wrong invite codes. Try again in a few minutes.")
    import hmac
    if hmac.compare_digest(str(d.get("invite") or "").encode("utf-8"), INVITE.encode("utf-8")):
        return True
    _invite_fails[ip] = fails + [now]
    return False


@app.post("/api/register")
def api_register():
    if not AUTH:
        abort(404)
    d = body()
    try:
        if not _invite_ok(d):
            return jsonify(error="That invite code is not right. Ask whoever runs this server for it."), 403
    except PermissionError as e:
        return jsonify(error=str(e)), 429
    try:
        uid = auth.register(d.get("username"), d.get("password"), _ip())
    except PermissionError as e:
        return jsonify(error=str(e)), 429
    return _session_response(uid, d["username"].strip())


@app.post("/api/login")
def api_login():
    if not AUTH:
        abort(404)
    d = body()
    try:
        uid, name = auth.login(d.get("username"), d.get("password"), _ip())
    except PermissionError as e:
        return jsonify(error=str(e)), 429
    except ValueError as e:
        return jsonify(error=str(e)), 400
    return _session_response(uid, name)


@app.post("/api/logout")
def api_logout():
    if AUTH:
        auth.end_session(request.cookies.get(auth.COOKIE))
    resp = jsonify(ok=True)
    if AUTH:
        resp.delete_cookie(auth.COOKIE)
    return resp


@app.post("/api/account/password")
def api_change_password():
    if not AUTH:
        abort(404)
    d = body()
    try:
        auth.change_password(g.user[0], d.get("current"), d.get("new"), request.cookies.get(auth.COOKIE), _ip())
    except PermissionError as e:
        return jsonify(error=str(e)), 429
    return jsonify(ok=True)


@app.post("/api/account/delete")
def api_delete_account():
    if not AUTH:
        abort(404)
    try:
        auth.delete_account(g.user[0], body().get("password"), _ip())
    except PermissionError as e:
        return jsonify(error=str(e)), 429
    resp = jsonify(ok=True)
    resp.delete_cookie(auth.COOKIE)
    return resp


def check_code(code):
    if not isinstance(code, str):
        raise ValueError("code must be text")
    if len(code) > MAX_CODE:
        raise ValueError("Code is too long (limit %d characters)." % MAX_CODE)
    return code


@app.get("/api/export")
def api_export():
    """Download this user's progress, notes, attempts, custom tests and reviews as one JSON file."""
    data = {"exported_at": datetime.now().isoformat(timespec="seconds"), "user": g.user[1] if AUTH and getattr(g, "user", None) else None}
    data.update(store.export_all())
    resp = jsonify(data)
    resp.headers["Content-Disposition"] = 'attachment; filename="practice-export.json"'
    return resp


@app.get("/api/runner.py")
def api_runner_py():
    return send_from_directory(APP_DIR, "runner.py", mimetype="text/plain")


@app.errorhandler(KeyError)
def not_found(e):
    return jsonify(error="Not found: %s" % e), 404


@app.errorhandler(404)
def not_found_page(e):
    if request.path.startswith("/api/"):
        return jsonify(error="That address does not exist."), 404
    return e


@app.errorhandler(405)
def bad_method(e):
    if request.path.startswith("/api/"):
        return jsonify(error="That method is not allowed here."), 405
    return e


@app.errorhandler(413)
def too_big(e):
    return jsonify(error="That request is too large."), 413


@app.errorhandler(Exception)
def unexpected(e):
    from werkzeug.exceptions import HTTPException
    if isinstance(e, HTTPException):
        return e
    app.logger.exception("unhandled error")
    if request.path.startswith("/api/"):
        return jsonify(error="Something went wrong on the server. Try again."), 500
    return "Server error", 500


@app.after_request
def security_headers(resp):
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("X-Frame-Options", "DENY")
    resp.headers.setdefault("Referrer-Policy", "same-origin")
    resp.headers.setdefault("Content-Security-Policy", CSP)
    if request.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store"
    if HOSTED and _secure():
        resp.headers.setdefault("Strict-Transport-Security", "max-age=31536000")
    return resp


@app.errorhandler(ValueError)
def bad_request(e):
    return jsonify(error=str(e)), 400


def body():
    d = request.get_json(silent=True)
    return d if isinstance(d, dict) else {}


def text_field(d, name, default=""):
    """A string field from a JSON body; anything else is a client error (400), not a server crash."""
    v = d.get(name, default)
    if v is None:
        return default
    if not isinstance(v, str):
        raise ValueError("%s must be text" % name)
    return v


# ------------------------------------------------------------ parsing
def parse_value(text):
    text = text.strip()
    try:
        return json.loads(text)
    except ValueError:
        pass
    try:
        return ast.literal_eval(text)
    except (ValueError, SyntaxError):
        raise ValueError("Could not read %r. Use JSON or Python literals, e.g. [1,2,3] or \"abc\"." % text[:60])


def parse_args_text(text):
    lines = [ln for ln in (text or "").splitlines() if ln.strip()]
    if not lines:
        raise ValueError("Enter at least one argument (one parameter per line).")
    return [parse_value(ln) for ln in lines]


def build_case(style, args_text, expected_text="", check_text="", need_expected=True):
    """Turn user-entered test text into a runner case, according to the problem style."""
    expected_text, check_text = (expected_text or ""), (check_text or "").strip()
    if style == "sql":
        if not (args_text or "").strip():
            raise ValueError("Enter the table setup: CREATE TABLE and INSERT statements.")
        if len(args_text) > 200000:
            raise ValueError("The setup is too long.")
        case = {"setup": args_text.replace("\r\n", "\n")}
        if expected_text.strip():
            rows = parse_value(expected_text)
            if not (isinstance(rows, list) and all(isinstance(r, list) for r in rows)):
                raise ValueError("Expected rows must be a list of rows, like [[1, 'a'], [2, 'b']].")
            case["expected"] = {"columns": None, "rows": rows}
        elif need_expected:
            raise ValueError("Enter the expected rows, like [[1, 'a'], [2, 'b']].")
        return case
    if style == "stdin":
        if not (args_text or "").strip():
            raise ValueError("Enter the program input.")
        case = {"input": args_text.replace("\r\n", "\n")}
        if expected_text.strip():
            case["expected"] = expected_text.replace("\r\n", "\n")
        elif need_expected:
            raise ValueError("Enter the expected output.")
        return case
    if style == "design":
        lines = [ln for ln in (args_text or "").splitlines() if ln.strip()]
        if len(lines) != 2:
            raise ValueError("Design tests need two lines: the operations list, then the arguments list.")
        ops, argl = parse_value(lines[0]), parse_value(lines[1])
        if not (isinstance(ops, list) and isinstance(argl, list) and len(ops) == len(argl) and ops):
            raise ValueError("Operations and arguments must be lists of the same length.")
        case = {"ops": ops, "args": argl}
    else:
        case = {"args": parse_args_text(args_text)}
        if check_text:
            case["check"] = check_text
    if expected_text.strip():
        case["expected"] = parse_value(expected_text)
    elif need_expected and not check_text:
        raise ValueError("A test needs an expected value or a check expression.")
    return case


def case_input_text(style, case):
    """The text a person would type to recreate this case (inverse of build_case)."""
    if style == "stdin":
        return case.get("input", "")
    if style == "sql":
        return case.get("setup", "")
    if style == "design":
        return json.dumps(case["ops"]) + "\n" + json.dumps(case["args"])
    return "\n".join(json.dumps(a) for a in case["args"])


def expected_text_of(style, case):
    if "expected" not in case:
        return ""
    if style == "sql":
        return json.dumps(case["expected"].get("rows", []))
    return case["expected"] if style == "stdin" else json.dumps(case["expected"])


def all_cases(slug, meta):
    """Official tests (ids o0, o1, ...) followed by custom tests (c<id>)."""
    style, cases = meta["style"], []
    for i, t in enumerate(meta["tests"]):
        c = {k: t[k] for k in ("args", "ops", "input", "expected", "check", "setup", "ordered") if k in t}
        c.update(id="o%d" % i, label="official", example=bool(t.get("example")))
        cases.append(c)
    for t in store.list_custom_tests(slug):
        try:
            c = build_case(style, t["args_text"], t["expected_text"], t["check_text"])
        except ValueError as e:
            c = {"invalid": str(e)}
        c.update(id="c%d" % t["id"], label="custom", example=False)
        cases.append(c)
    return cases


def _expr_json(e):
    """Tiny arithmetic AST the browser can evaluate: names, ints, + - * // %, unary minus."""
    if isinstance(e, ast.Name):
        return {"n": e.id}
    if isinstance(e, ast.Constant) and isinstance(e.value, int) and not isinstance(e.value, bool):
        return {"c": e.value}
    if isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.USub):
        a = _expr_json(e.operand)
        return {"neg": a} if a else None
    if isinstance(e, ast.BinOp):
        ops = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.FloorDiv: "//", ast.Mod: "%"}
        op = ops.get(type(e.op))
        a, b = _expr_json(e.left), _expr_json(e.right)
        if op and a and b:
            return {"op": op, "a": a, "b": b}
    return None


def _text(e):
    try:
        return ast.unparse(e)
    except Exception:
        return "?"


def pointer_map(code):
    """Static analysis for the debugger's live views. For every array / string / grid that is indexed in the
    code, list each access (the cells a line will read or write): {arr: [{ln, w, dims: [{e, t} | {slice} | null]}]}.
    `ln` is the line the access belongs to (the statement or compound-statement header), `w` = it is written."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return {}
    out = {}

    def dim_of(idx):
        if isinstance(idx, ast.Slice):
            lo = _expr_json(idx.lower) if idx.lower is not None else None
            hi = _expr_json(idx.upper) if idx.upper is not None else None
            return {"slice": [lo, hi], "t": _text(idx)}
        j = _expr_json(idx)
        return {"e": j, "t": _text(idx)} if j else None

    def collect(node, ln):
        subs = [n for n in ast.walk(node) if isinstance(n, ast.Subscript)]
        inner = {id(n.value) for n in subs if isinstance(n.value, ast.Subscript)}
        for n in subs:
            if id(n) in inner:
                continue
            chain, cur = [], n
            while isinstance(cur, ast.Subscript):
                chain.append(cur.slice)
                cur = cur.value
            if not isinstance(cur, ast.Name):
                continue
            rec = {"ln": ln, "w": isinstance(n.ctx, ast.Store), "dims": [dim_of(i) for i in reversed(chain)]}
            lst = out.setdefault(cur.id, [])
            if rec not in lst:
                lst.append(rec)
        for n in ast.walk(node):
            if isinstance(n, ast.For) and isinstance(n.iter, ast.Call) and getattr(n.iter.func, "id", None) == "enumerate" \
                    and n.iter.args and isinstance(n.iter.args[0], ast.Name) and isinstance(n.target, ast.Tuple) \
                    and n.target.elts and isinstance(n.target.elts[0], ast.Name):
                rec = {"ln": ln, "w": False, "dims": [dim_of(n.target.elts[0])]}
                lst = out.setdefault(n.iter.args[0].id, [])
                if rec not in lst:
                    lst.append(rec)

    def stmt(s):
        ln = s.lineno
        if isinstance(s, (ast.If, ast.While)):
            collect(s.test, ln)
            for b in s.body + s.orelse:
                stmt(b)
        elif isinstance(s, (ast.For, ast.AsyncFor)):
            collect(s.target, ln)
            collect(s.iter, ln)
            for b in s.body + s.orelse:
                stmt(b)
        elif isinstance(s, (ast.With, ast.AsyncWith)):
            for it in s.items:
                collect(it.context_expr, ln)
            for b in s.body:
                stmt(b)
        elif isinstance(s, ast.Try):
            for b in s.body + s.orelse + s.finalbody:
                stmt(b)
            for h in s.handlers:
                for b in h.body:
                    stmt(b)
        elif isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            for b in s.body:
                stmt(b)
        else:
            collect(s, ln)

    for s in tree.body:
        stmt(s)
    return out


# ------------------------------------------------------------ worker
def _call_worker(payload, timeout):
    kwargs = {}
    if os.name == "nt":
        kwargs["creationflags"] = 0x08000000  # CREATE_NO_WINDOW
    # The worker gets only what it needs to start, not the server's whole environment.
    env = {k: os.environ[k] for k in WORKER_ENV if k in os.environ}
    env.update(PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    if SANDBOX:
        env["LC_SANDBOX"] = "1"
        env["LC_WORKER_MEMORY_MB"] = os.environ.get("LC_WORKER_MEMORY_MB", "1024")
    with tempfile.TemporaryDirectory() as tmp:
        try:
            p = subprocess.run([sys.executable, "-X", "utf8", RUNNER], input=json.dumps(payload).encode("utf-8"),
                               capture_output=True, timeout=timeout, cwd=tmp, env=env, **kwargs)
            out, err, timed_out = p.stdout, p.stderr, False
        except subprocess.TimeoutExpired as e:
            out, err, timed_out = e.stdout or b"", e.stderr or b"", True
    events = []
    for line in out.decode("utf-8", "replace").splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                events.append(json.loads(line))
            except ValueError:
                pass
    return events, err.decode("utf-8", "replace")[-1500:], timed_out


def _param_names(meta):
    """Parameter names from the problem's own starter, so `check` expressions keep working if the learner renames parameters."""
    if meta["style"] not in ("solution", "function") or not meta.get("function"):
        return []
    try:
        tree = ast.parse(meta["starter"])
    except SyntaxError:
        return []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == meta["function"]:
            return [a.arg for a in node.args.args if a.arg != "self"]
    return []


def base_request(meta, code, mode):
    return {"mode": mode, "style": meta["style"], "verify": meta.get("verify") or "", "code": code, "function": meta["function"], "arg_types": meta["arg_types"],
            "return_type": meta["return_type"], "compare": meta["compare"], "case_seconds": CASE_SECONDS,
            "max_steps": 3000, "param_names": _param_names(meta)}


_RESULT_KEYS = {"type": str, "i": int, "status": str, "ms": int, "got": str, "expected": str, "stdout": str,
                "error": str, "eline": int, "detail": str, "steps": list, "truncated": str, "stdout_full": str,
                "names": list}


def client_executor(data):
    """Hosted mode: the visitor's browser ran the code (Pyodide) and sends the raw per-case results back.
    Only shapes are checked; a cheated result can only change that user's own progress."""
    def ex(meta, code, cases, mode="test"):
        fatal = data.get("fatal")
        if isinstance(fatal, dict):
            return {"type": "fatal", "error": str(fatal.get("error", "Error"))[:2000],
                    "eline": fatal.get("eline") if isinstance(fatal.get("eline"), int) else None}, {}
        out = {}
        raw = data.get("results")
        if not isinstance(raw, dict):
            raw = {}
        limit = len(cases)
        for k, r in list(raw.items())[:limit + 5]:
            if not isinstance(r, dict) or not str(k).isdigit() or int(k) >= limit:
                continue
            clean = {key: r[key] for key, typ in _RESULT_KEYS.items() if isinstance(r.get(key), typ)}
            for key in ("got", "expected", "stdout", "error", "detail", "stdout_full"):
                if key in clean:
                    clean[key] = clean[key][:5000]
            if isinstance(clean.get("steps"), list):
                clean["steps"] = clean["steps"][:3500]
            if isinstance(clean.get("names"), list):
                clean["names"] = [n for n in clean["names"][:50] if isinstance(n, str)]
            if clean.get("status") not in ("pass", "fail", "error", "timeout", "skipped", "partial"):
                clean["status"] = "error"
            out[int(k)] = clean
        return None, out
    return ex


def execute(meta, code, cases, mode="test"):
    """Run cases in worker processes. Returns (fatal_or_None, {index: result})."""
    base = base_request(meta, code, mode)
    todo = [dict(c, index=i) for i, c in enumerate(cases)]
    results, restarts = {}, 0
    while todo and restarts < 12:
        timeout = (CASE_SECONDS + (20 if mode == "trace" else 2)) * len(todo) + 5
        events, stderr, timed_out = _call_worker(dict(base, cases=todo), timeout)
        for ev in events:
            if ev["type"] == "fatal":
                return ev, results
            if ev["type"] in ("case", "trace"):
                results[ev["i"]] = ev
            elif ev["type"] == "timeout":
                results[ev["i"]] = {"type": "case", "i": ev["i"], "status": "timeout", "ms": int(CASE_SECONDS * 1000),
                                    "error": "Time Limit Exceeded (over %gs)" % CASE_SECONDS, "got": None,
                                    "expected": None, "stdout": "", "eline": None, "detail": None}
        todo = [c for c in todo if c["index"] not in results]
        if mode == "test" and any(r["status"] == "timeout" for r in results.values()):
            # like a judge: after the first Time Limit Exceeded, don't burn seconds on the remaining cases
            for c in todo:
                results[c["index"]] = {"type": "case", "i": c["index"], "status": "skipped", "ms": 0, "error": None,
                                       "got": None, "expected": None, "stdout": "", "eline": None,
                                       "detail": "Skipped because an earlier test timed out."}
            break
        if not todo or any(e["type"] == "done" for e in events):
            break
        if not any(e["type"] in ("case", "trace", "timeout") for e in events):
            first = todo.pop(0)
            msg = "The test process stopped unexpectedly." + ((" Details:\n" + stderr) if stderr.strip() else "")
            if timed_out:
                msg = "Time Limit Exceeded (the test process did not respond)."
            results[first["index"]] = {"type": "case", "i": first["index"], "status": "timeout" if timed_out else "error",
                                       "ms": 0, "error": msg, "got": None, "expected": None, "stdout": "",
                                       "eline": None, "detail": None}
        restarts += 1
    return None, results


# --------------------------------------------------------------- routes
@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/legacy/<slug>/")
def legacy(slug):
    problems.problem_dir(slug)
    abort(404)  # problems no longer have standalone pages; everything is served from the database


def summary(slug, prog, reviews):
    m = problems.load_meta(slug)
    p = prog.get(slug) or {}
    r = reviews.get(slug)
    return {"slug": slug, "number": m["number"], "pid": m["pid"], "platform": m["platform"], "title": m["title"],
            "difficulty": m["difficulty"], "tags": m["tags"], "style": m["style"],
            "status": p.get("status", "todo"), "favorite": bool(p.get("favorite")),
            "last_attempt_at": p.get("last_attempt_at"), "time_spent_s": p.get("time_spent_s", 0),
            "due": r["due"] if r else None, "lab": m.get("lab"), "has_tests": len(m["tests"]) > 0, "has_json": m["has_json"]}


@app.get("/api/patterns")
def api_patterns():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "patterns.json"), encoding="utf-8") as f:
        pats = json.load(f)
    prog = store.all_progress()
    metas = [(s, problems.load_meta(s)) for s in problems.list_slugs()]
    for p in pats:
        p["problems"] = [{"slug": s, "title": m["title"], "pid": m["pid"], "difficulty": m["difficulty"],
                          "status": (prog.get(s) or {}).get("status", "todo")}
                         for s, m in metas if m["tests"] and _fits_pattern(p, set(m["tags"]))]
    return jsonify(pats)


TREE_TAGS = {"tree", "binary-tree", "binary-search-tree"}
GRAPH_TAGS = {"graph", "union-find", "topological-sort"}


def _fits_pattern(p, tags):
    """Tag match with two refinements: a plain DFS tag only means 'tree DFS' for tree problems, and a matrix
    only counts as a graph problem when it is searched with DFS/BFS (so Spiral Matrix is not a graph problem)."""
    if not (set(p["tags"]) & tags):
        return False
    if p["id"] == "tree-dfs":
        return bool(tags & TREE_TAGS) or ("depth-first-search" in tags and not tags & (GRAPH_TAGS | {"matrix", "backtracking"}))
    if p["id"] == "graph":
        return bool(tags & GRAPH_TAGS) or ("matrix" in tags and bool(tags & {"depth-first-search", "breadth-first-search"}))
    return True


@app.get("/api/me")
def api_me():
    if AUTH:
        u = auth.user_for(request.cookies.get(auth.COOKIE))
        user = {"name": u[1]} if u else None
        return jsonify(auth=True, hosted=HOSTED, user=user, invite_required=bool(INVITE))
    return jsonify(auth=False, hosted=False, user=None)


@app.get("/api/problems")
def api_list():
    prog, reviews = store.all_progress(), store.all_reviews()
    return jsonify([summary(s, prog, reviews) for s in problems.list_slugs()])


@app.post("/api/problems")
def api_create():
    if HOSTED:
        abort(403)
    limit = int(os.environ.get("LC_MAX_CREATED") or 100)
    if AUTH and store.count_created() >= limit:
        raise ValueError("You have created the maximum of %d problems." % limit)
    try:
        slug = problems.create_problem(body())
        store.add_created(slug)
    except FileExistsError as e:
        return jsonify(error="A folder for that problem already exists: %s" % e), 409
    except (TypeError, KeyError):
        raise ValueError("Fill in the title and function name.")
    return jsonify(slug=slug)


@app.post("/api/import")
def api_import():
    if HOSTED:
        abort(403)
    """Add one or many problems from problem.json objects (a single object or a list)."""
    data = body().get("problems")
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list) or not data:
        raise ValueError("Send {\"problems\": [ ... ]} with at least one problem.json object.")
    if len(data) > 200:
        raise ValueError("Import at most 200 problems at a time.")
    limit = int(os.environ.get("LC_MAX_CREATED") or 100)
    created, skipped = [], []
    for item in data:
        try:
            if AUTH and store.count_created() >= limit:
                raise ValueError("limit of %d created problems reached" % limit)
            created.append(problems.import_problem(item))
            store.add_created(created[-1])
        except FileExistsError as e:
            skipped.append("%s (already exists)" % e)
        except (ValueError, TypeError, KeyError) as e:
            skipped.append("%s (%s)" % ((item or {}).get("title", "?") if isinstance(item, dict) else "?", e))
    return jsonify(created=created, skipped=skipped)


@app.get("/api/problems/<slug>")
def api_problem(slug):
    meta = problems.load_meta(slug)
    prog = store.get_progress(slug)
    style = meta["style"]
    official = []
    for i, t in enumerate(meta["tests"]):
        official.append({"id": "o%d" % i, "input_text": case_input_text(style, t),
                         "expected_text": expected_text_of(style, t), "check": t.get("check"),
                         "example": bool(t.get("example"))})
    return jsonify({
        **{k: meta[k] for k in ("slug", "number", "pid", "platform", "title", "difficulty", "tags", "url", "function",
                                "style", "statement", "hints", "starter", "has_json", "has_legacy")},
        "code": problems.read_code(slug, meta["starter"]),
        "has_solutions": len(meta["solutions"]) > 0,
        "official_tests": official,
        "custom_tests": [{"id": "c%d" % t["id"], "db_id": t["id"], "args_text": t["args_text"],
                          "expected_text": t["expected_text"], "check_text": t["check_text"]}
                         for t in store.list_custom_tests(slug)],
        "progress": prog,
        "review": store.get_review(slug),
        "attempts": store.list_attempts(slug, 30),
    })


@app.get("/api/problems/<slug>/solutions")
def api_solutions(slug):
    return jsonify(problems.load_meta(slug)["solutions"])


@app.put("/api/problems/<slug>/code")
def api_save_code(slug):
    problems.problem_dir(slug)
    problems.write_code(slug, check_code(body().get("code", "")))
    return jsonify(ok=True)


@app.post("/api/problems/<slug>/reset")
def api_reset(slug):
    meta = problems.load_meta(slug)
    problems.write_code(slug, meta["starter"])
    return jsonify(code=meta["starter"])


def public_case(res, case, style):
    return {"id": case["id"], "label": case.get("label"), "example": case.get("example", False),
            "status": res["status"], "got": res.get("got"), "expected": res.get("expected"),
            "stdout": res.get("stdout", ""), "error": res.get("error"), "eline": res.get("eline"),
            "ms": res.get("ms", 0), "detail": res.get("detail"), "check": case.get("check"),
            "input_text": case_input_text(style, case)}


def verdict_of(out, fatal=None):
    if fatal:
        return {"verdict": "Compile Error" if "SyntaxError" in fatal["error"] else "Runtime Error", "case": None}
    for i, r in enumerate(out):
        if r["status"] != "pass":
            name = {"fail": "Wrong Answer", "timeout": "Time Limit Exceeded", "error": "Runtime Error",
                    "partial": "Runtime Error"}.get(r["status"], "Wrong Answer")
            if r["label"] == "custom":
                name += " (custom test)"
            return {"verdict": name, "case": i + 1}
    return {"verdict": "Accepted", "case": None}


def _run_cases(slug, meta, data):
    cases = all_cases(slug, meta)
    only = data.get("only")
    if only:
        cases = [c for c in cases if c["id"] in set(only)]
    return cases, bool(only), [c for c in cases if "invalid" not in c]


def client_side(meta):
    """Hosted mode runs every problem in the visitor's browser; SQL problems always do (sql.js), even locally."""
    return HOSTED or meta["style"] == "sql"


@app.post("/api/problems/<slug>/run-prepare")
def api_run_prepare(slug):
    data = body()
    meta = problems.load_meta(slug)
    if not client_side(meta):
        abort(404)
    if not meta["function"] and meta["style"] in ("solution", "function"):
        raise ValueError("This problem has no function name yet, so it can't be run.")
    if not meta["tests"] and not store.list_custom_tests(slug):
        raise ValueError("This problem has no tests yet. Add a custom test first.")
    _, _, runnable = _run_cases(slug, meta, data)
    code = data.get("code", "")
    problems.write_code(slug, check_code(code))
    return jsonify(req=base_request(meta, code, "test"), cases=[dict(c, index=i) for i, c in enumerate(runnable)])


@app.post("/api/problems/<slug>/run-finish")
def api_run_finish(slug):
    if not client_side(problems.load_meta(slug)):
        abort(404)
    data = body()
    return _run(slug, data, client_executor(data))


@app.post("/api/problems/<slug>/run")
def api_run(slug):
    if HOSTED or problems.load_meta(slug)["style"] == "sql":
        abort(403)
    return _run(slug, body(), execute)


def _run(slug, data, execute):
    meta = problems.load_meta(slug)
    style = meta["style"]
    code = data.get("code", "")
    problems.write_code(slug, check_code(code))
    if not meta["function"] and style in ("solution", "function"):
        raise ValueError("This problem has no problem.json with a function name yet, so it can't be run.")
    if not meta["tests"] and not store.list_custom_tests(slug):
        raise ValueError("This problem has no tests yet. Add a custom test first.")
    cases, subset, runnable = _run_cases(slug, meta, data)
    fatal, results = execute(meta, code, runnable)
    if fatal:
        if not subset:
            store.record_attempt(slug, 0, len(cases), False, data.get("session_s", 0), code)
        return jsonify(fatal={"error": fatal["error"], "eline": fatal.get("eline")}, **verdict_of([], fatal))
    index_of = {c["id"]: i for i, c in enumerate(runnable)}
    out, passed = [], 0
    for c in cases:
        if "invalid" in c:
            out.append({"id": c["id"], "label": c["label"], "status": "error", "error": c["invalid"],
                        "input_text": "", "stdout": "", "ms": 0})
            continue
        res = results.get(index_of[c["id"]]) or {"status": "error", "error": "No result."}
        out.append(public_case(res, c, style))
        passed += res["status"] == "pass"
    official = [r for r in out if r["label"] == "official"]
    all_official = bool(official) and all(r["status"] == "pass" for r in official) and not subset
    newly_solved = False
    if not subset:
        newly_solved = store.record_attempt(slug, passed, len(out), all_official, data.get("session_s", 0), code)
    v = verdict_of(out)
    if all_official and passed != len(out) and "(custom test)" in v["verdict"]:
        v = {"verdict": "Accepted on official tests (a custom test failed)", "case": v["case"]}
    return jsonify(results=out, passed=passed, total=len(out), all_official=all_official, newly_solved=newly_solved,
                   runtime_ms=sum(r.get("ms", 0) for r in out), subset=subset,
                   progress=store.get_progress(slug), review=store.get_review(slug), **v)


def _trace_case(slug, meta, data):
    style = meta["style"]
    if not meta["function"] and style in ("solution", "function"):
        raise ValueError("This problem has no function name yet, so it can't be debugged.")
    if data.get("test_id"):
        case = next((c for c in all_cases(slug, meta) if c["id"] == data["test_id"]), None)
        if case is None:
            raise KeyError(data["test_id"])
        if "invalid" in case:
            raise ValueError(case["invalid"])
    else:
        case = build_case(style, text_field(data, "args_text"), text_field(data, "expected_text"), text_field(data, "check_text"),
                          need_expected=False)
        case["id"] = "adhoc"
    return case


@app.post("/api/problems/<slug>/trace-prepare")
def api_trace_prepare(slug):
    data = body()
    meta = problems.load_meta(slug)
    if not client_side(meta):
        abort(404)
    code = data.get("code", "")
    code = check_code(code)
    if not data.get("nosave"):  # "nosave": a reference-solution walkthrough must not overwrite the user's saved code
        problems.write_code(slug, code)
    case = _trace_case(slug, meta, data)
    return jsonify(req=base_request(meta, code, "trace"), cases=[dict(case, index=0)])


@app.post("/api/problems/<slug>/trace-finish")
def api_trace_finish(slug):
    if not client_side(problems.load_meta(slug)):
        abort(404)
    data = body()
    return _trace(slug, data, client_executor(data))


@app.post("/api/problems/<slug>/trace")
def api_trace(slug):
    if HOSTED or problems.load_meta(slug)["style"] == "sql":
        abort(403)
    return _trace(slug, body(), execute)


def _trace(slug, data, execute):
    meta = problems.load_meta(slug)
    style = meta["style"]
    code = check_code(data.get("code", ""))
    if not data.get("nosave"):
        problems.write_code(slug, code)
    case = _trace_case(slug, meta, data)
    fatal, results = execute(meta, code, [case], mode="trace")
    if fatal:
        return jsonify(fatal={"error": fatal["error"], "eline": fatal.get("eline")})
    res = results.get(0) or {"status": "error", "error": "No result.", "steps": []}
    return jsonify(status=res["status"], steps=res.get("steps", []), truncated=res.get("truncated"),
                   got=res.get("got"), expected=res.get("expected"), error=res.get("error"), eline=res.get("eline"),
                   stdout=res.get("stdout_full", ""), names=res.get("names", []), detail=res.get("detail"),
                   input_text=case_input_text(style, case), ptrs=pointer_map(code), style=style,
                   ops=case.get("ops"), op_args=case.get("args") if style == "design" else None)


@app.get("/api/problems/<slug>/guide")
def api_guide(slug):
    """Study notes for a solved problem: the user's accepted code, its estimated complexity, other approaches,
    how to approach it in an interview, and follow-up questions."""
    meta = problems.load_meta(slug)
    if (store.get_progress(slug) or {}).get("status") != "solved":
        return jsonify(error="Solve the problem first and the notes appear here."), 403
    code = ""
    for a in store.list_attempts(slug, 50):
        if a.get("all_passed"):
            full = store.get_attempt(a["id"])
            code = (full or {}).get("code") or ""
            break
    if not code:
        code = problems.read_code(slug, meta.get("starter") or "")
    return jsonify(notes_guide.build(meta, code, meta.get("tags") or [], meta.get("style")))


@app.put("/api/problems/<slug>/notes")
def api_notes(slug):
    problems.problem_dir(slug)
    store.set_notes(slug, text_field(body(), "notes"))
    return jsonify(ok=True)


@app.put("/api/problems/<slug>/status")
def api_status(slug):
    problems.problem_dir(slug)
    store.set_status(slug, body().get("status"))
    return jsonify(progress=store.get_progress(slug), review=store.get_review(slug))


@app.put("/api/problems/<slug>/favorite")
def api_favorite(slug):
    problems.problem_dir(slug)
    store.set_favorite(slug, bool(body().get("favorite")))
    return jsonify(ok=True)


@app.post("/api/problems/<slug>/time")
def api_time(slug):
    problems.problem_dir(slug)
    try:
        secs = int(float(body().get("seconds", 0)))
    except (TypeError, ValueError):
        raise ValueError("seconds must be a number")
    store.add_time(slug, secs)
    return jsonify(ok=True)


def _param_count(meta):
    """Number of parameters the solution function takes (self excluded), read from the starter code; 0 if unknown."""
    fn = meta.get("function")
    try:
        for node in ast.walk(ast.parse(meta.get("starter") or "")):
            if isinstance(node, ast.FunctionDef) and node.name == fn:
                a = node.args
                names = [x.arg for x in a.posonlyargs + a.args]
                if names and names[0] == "self":
                    names = names[1:]
                return 0 if (a.vararg or a.kwarg or a.defaults) else len(names)
    except SyntaxError:
        pass
    return 0


@app.post("/api/problems/<slug>/custom-tests")
def api_add_test(slug):
    meta = problems.load_meta(slug)
    d = body()
    t = {"args_text": text_field(d, "args_text").rstrip(), "expected_text": text_field(d, "expected_text").rstrip(),
         "check_text": text_field(d, "check_text").strip()}
    case = build_case(meta["style"], t["args_text"], t["expected_text"], t["check_text"])  # validates
    want = _param_count(meta)
    if meta["style"] in ("solution", "function") and want and len(case.get("args", [])) != want:
        raise ValueError("This problem takes %d argument%s (one per line); you gave %d." % (want, "" if want == 1 else "s", len(case.get("args", []))))
    test_id = store.add_custom_test(slug, t["args_text"], t["expected_text"], t["check_text"])
    return jsonify(id="c%d" % test_id, db_id=test_id, **t)


@app.delete("/api/custom-tests/<int:test_id>")
def api_del_test(test_id):
    store.delete_custom_test(test_id)
    return jsonify(ok=True)


@app.get("/api/attempts/<int:attempt_id>")
def api_attempt(attempt_id):
    a = store.get_attempt(attempt_id)
    if not a:
        raise KeyError(attempt_id)
    return jsonify(a)


@app.get("/api/reviews")
def api_reviews():
    prog, reviews = store.all_progress(), store.all_reviews()
    today = date.today().isoformat()
    due = []
    for slug in problems.list_slugs():
        r = reviews.get(slug)
        if r and r["due"] <= today and (prog.get(slug) or {}).get("status") == "solved":
            s = summary(slug, prog, reviews)
            s["interval_days"], s["reps"] = r["interval_days"], r["reps"]
            due.append(s)
    due.sort(key=lambda x: x["due"])
    return jsonify(due)


@app.post("/api/problems/<slug>/review")
def api_rate(slug):
    problems.problem_dir(slug)
    return jsonify(review=store.rate_review(slug, body().get("rating")))


@app.get("/api/suggestions")
def api_suggestions():
    prog, reviews = store.all_progress(), store.all_reviews()
    items = [summary(s, prog, reviews) for s in problems.list_slugs()]
    return jsonify(suggest.suggest(items, store.attempt_summary()))


@app.get("/api/learn")
def api_learn():
    prog = store.all_learn_progress()
    return jsonify([dict(d, status=(prog.get(d["slug"]) or {}).get("status", "todo")) for d in learn.list_lessons()])


@app.get("/api/learn/<slug>")
def api_lesson(slug):
    d = learn.get_lesson(slug)  # unknown name -> 404 through the KeyError handler
    d["progress"] = store.all_learn_progress().get(slug) or {"slug": slug, "status": "todo", "notes": "", "updated": ""}
    return jsonify(d)


@app.put("/api/learn/<slug>/progress")
def api_learn_progress(slug):
    if not learn.exists(slug):
        raise KeyError(slug)
    data = body()
    status = data.get("status")
    if status is not None and status not in ("todo", "studying", "confident"):
        raise ValueError("status must be todo, studying or confident")
    notes = text_field(data, "notes", None) if "notes" in data else None
    if notes is not None and len(notes) > 20000:
        raise ValueError("Notes are too long (limit 20000 characters).")
    return jsonify(store.set_learn_progress(slug, status, notes))


@app.get("/api/stats")
def api_stats():
    prog, reviews = store.all_progress(), store.all_reviews()
    items = [summary(s, prog, reviews) for s in problems.list_slugs()]
    by_diff, by_tag = {}, {}
    for it in items:
        d = by_diff.setdefault(it["difficulty"], {"total": 0, "solved": 0})
        d["total"] += 1
        d["solved"] += it["status"] == "solved"
        for t in it["tags"]:
            g = by_tag.setdefault(t, {"tag": t, "total": 0, "solved": 0})
            g["total"] += 1
            g["solved"] += it["status"] == "solved"
    titles = {it["slug"]: it for it in items}
    recent = []
    for a in store.recent_attempts(10):
        it = titles.get(a["slug"])
        if it:
            recent.append(dict(a, title=it["title"], number=it["number"]))
    today = date.today().isoformat()
    due = [it for it in items if it["due"] and it["due"] <= today and it["status"] == "solved"]
    started = [it for it in items if it["status"] == "attempted" and it.get("last_attempt_at")]
    resume = None
    if started:
        r = max(started, key=lambda it: it["last_attempt_at"])
        resume = {"slug": r["slug"], "title": r["title"], "difficulty": r["difficulty"]}
    return jsonify({
        "totals": {"problems": len(items), "solved": sum(i["status"] == "solved" for i in items),
                   "attempted": sum(i["status"] == "attempted" for i in items),
                   "todo": sum(i["status"] == "todo" for i in items)},
        "by_difficulty": by_diff,
        "by_tag": sorted(by_tag.values(), key=lambda x: (-x["total"], x["tag"])),
        "streak": store.streaks(), "today": store.today_counts(), "resume": resume,
        "activity": store.activity(84), "due": due[:8], "due_count": len(due),
        "recent": recent, "time_spent_s": store.total_time(),
    })


def main():
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=int(os.environ.get("LC_PORT", "8765")))
    ap.add_argument("--open", action="store_true", help="open the app in your browser after starting (off by default)")
    ap.add_argument("--no-browser", action="store_true", help=argparse.SUPPRESS)  # old flag, now the default
    a = ap.parse_args()
    if HOSTED:
        print("HOSTED mode: accounts on, code runs in the visitor's browser. Use gunicorn for production (pip install gunicorn):")
        print("  gunicorn -w 2 -b 0.0.0.0:$PORT --chdir app server:app")
        app.run(host="0.0.0.0", port=int(os.environ.get("PORT", a.port)), threaded=True, use_reloader=False)
        return
    url = "http://127.0.0.1:%d/" % a.port
    print("LeetCode practice app")
    print("  problem database:", problems.CATALOG_DB, "(authoring folders:", problems.ROOT + ")")
    print("  open:", url, " (Ctrl+C to stop)")
    if a.open and not a.no_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    app.run(host="127.0.0.1", port=a.port, threaded=True, use_reloader=False)


if __name__ == "__main__":
    main()
