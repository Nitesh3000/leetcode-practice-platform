"""Lessons: theory with animated visuals. Each lesson is a JSON file in <root>/learn/ made of blocks; init() copies them into the catalog database."""
import json
import os
import re
import time

import problems

TRACKS = ("System design", "Design fundamentals", "Backend and cloud", "Software engineering", "AI and ML", "CS fundamentals")
KINDS = ("design", "concept")
LEVELS = ("Starter", "Medium", "Hard")
NODE_KINDS = ("client", "service", "db", "cache", "queue", "lb", "cdn", "blob", "ml", "external", "worker")
# interactive widgets that static/widgets.js registers; tests/test_learn.py checks the two lists agree
WIDGETS = ("lru-cache", "load-balancer", "consistent-hash", "token-bucket", "gradient-descent", "softmax-temp", "bpe-merge", "embedding-space",
           "attention-heatmap", "bias-variance", "kmeans", "replication-lag", "btree-index", "queue-backlog", "hash-table", "sorting")
BLOCKS = ("text", "list", "columns", "callout", "diagram", "calc", "widget", "table", "tradeoff", "qa", "flashcards", "code")
FORMULA_RE = re.compile(r"^[A-Za-z0-9_+\-*/(). ]+$")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS lessons (
    slug     TEXT PRIMARY KEY,
    title    TEXT NOT NULL,
    track    TEXT NOT NULL,
    kind     TEXT NOT NULL,
    level    TEXT NOT NULL,
    position INTEGER NOT NULL DEFAULT 100,
    summary  TEXT NOT NULL DEFAULT '',
    body     TEXT NOT NULL,
    sig      TEXT,
    updated  TEXT NOT NULL DEFAULT (datetime('now'))
);
"""
_CACHE = {"rows": None, "checked": 0.0}
_READY = set()


def folder():
    return os.path.join(problems.ROOT, "learn")


def _prepare(con):
    if problems.CATALOG_DB not in _READY:
        con.executescript(_SCHEMA)
        _READY.add(problems.CATALOG_DB)


def _strs(v):
    return isinstance(v, list) and v and all(isinstance(x, str) and x.strip() for x in v)


def _box_w(n):
    """width the page gives a node box: it grows with its text, 144 at least"""
    return max(144, int(max(len(str(n["label"])) * 7.9, len(str(n.get("sub", ""))) * 6.7) + 44 + 0.999))


def _diagram_error(b):
    ids = set()
    for n in b.get("nodes") or []:
        if not isinstance(n, dict) or not n.get("id") or n.get("kind") not in NODE_KINDS or not n.get("label"):
            return "node %r needs an id, a label and a kind from %s" % (n, ", ".join(NODE_KINDS))
        if n["id"] in ids:
            return "duplicate node id %s" % n["id"]
        ids.add(n["id"])
        if not all(isinstance(n.get(a), (int, float)) for a in ("x", "y")):
            return "node %s needs numeric x and y" % n["id"]
        if len(str(n["label"])) > 15 or len(str(n.get("sub", ""))) > 18:
            return "node %s: label at most 15 characters and sub at most 18, so the text fits the box" % n["id"]
    ns = b["nodes"]
    for i, a in enumerate(ns):
        for c in ns[i + 1:]:
            if abs(a["x"] - c["x"]) < (_box_w(a) + _box_w(c)) / 2 + 6 and abs(a["y"] - c["y"]) < 60:
                return "nodes %s and %s overlap: keep centres at least 170 apart across or 64 apart down" % (a["id"], c["id"])
    byid = {n["id"]: n for n in ns}
    for e in b.get("edges") or []:
        p, q = byid.get(e.get("from")), byid.get(e.get("to"))
        if not p or not q:
            continue
        for n in ns:
            if n is p or n is q:
                continue
            hw, hh = _box_w(n) / 2 + 6, 32
            for k in range(3, 48):
                t = k / 50
                if abs(p["x"] + (q["x"] - p["x"]) * t - n["x"]) < hw and abs(p["y"] + (q["y"] - p["y"]) * t - n["y"]) < hh:
                    return "edge %s from %s to %s runs through node %s: move a node or add a step through it" % (e["id"], e["from"], e["to"], n["id"])
    if not ids or not b.get("steps"):
        return "a diagram needs nodes and steps"
    eids = set()
    for e in b.get("edges") or []:
        if not e.get("id") or e.get("from") not in ids or e.get("to") not in ids:
            return "edge %r points at an unknown node" % e
        if e["id"] in eids:
            return "duplicate edge id %s" % e["id"]
        eids.add(e["id"])
    shown_n, shown_e = set(), set()
    for i, s in enumerate(b["steps"], 1):
        if not s.get("title") or not s.get("text"):
            return "step %d needs a title and text" % i
        for k, universe in (("nodes", ids), ("edges", eids), ("flow", eids), ("focus", ids)):
            for ref in s.get(k, []):
                if ref not in universe:
                    return "step %d %s refers to unknown %s" % (i, k, ref)
        shown_n |= set(s.get("nodes", []))
        shown_e |= set(s.get("edges", []))
    if shown_n != ids:
        return "nodes never shown by a step: %s" % ", ".join(sorted(ids - shown_n))
    if shown_e != eids:
        return "edges never shown by a step: %s" % ", ".join(sorted(eids - shown_e))
    return None


def block_error(b):
    """The first thing wrong with one block, or None."""
    if not isinstance(b, dict) or b.get("type") not in BLOCKS:
        return "block type must be one of %s" % ", ".join(BLOCKS)
    t = b["type"]
    if t == "text":
        return None if isinstance(b.get("body"), str) and b["body"].strip() else "text needs a body"
    if t == "list":
        return None if _strs(b.get("items")) else "list needs items"
    if t == "columns":
        cols = b.get("columns")
        if not isinstance(cols, list) or not cols or not all(isinstance(c, dict) and c.get("title") and _strs(c.get("items")) for c in cols):
            return "columns need a title and items each"
    elif t == "callout":
        return None if b.get("body") and b.get("tone") in ("idea", "warn", "tip") else "callout needs a body and a tone (idea, warn or tip)"
    elif t == "diagram":
        return _diagram_error(b)
    elif t == "calc":
        ins, outs = b.get("inputs"), b.get("outputs")
        if not isinstance(ins, list) or not ins or not isinstance(outs, list) or not outs:
            return "calc needs inputs and outputs"
        names = set()
        for x in ins:
            if not x.get("id") or not x.get("label") or not isinstance(x.get("value"), (int, float)):
                return "calc input %r needs id, label and a numeric value" % x
            names.add(x["id"])
        for o in outs:
            if not o.get("label") or not isinstance(o.get("formula"), str) or not FORMULA_RE.match(o["formula"]):
                return "calc output %r needs a label and a formula using + - * / ( ) and names" % o
            for ident in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", o["formula"]):
                if ident not in names:
                    return "calc formula %r uses %r before it is defined" % (o["formula"], ident)
            if o.get("id"):
                names.add(o["id"])
    elif t == "widget":
        if b.get("name") not in WIDGETS:
            return "widget name must be one of %s" % ", ".join(WIDGETS)
    elif t == "table":
        cols, rows = b.get("columns"), b.get("rows")
        if not _strs(cols) or not isinstance(rows, list) or not rows or any(not isinstance(r, list) or len(r) != len(cols) for r in rows):
            return "table needs columns and rows that match them"
    elif t == "tradeoff":
        opts = b.get("options")
        if not b.get("decision") or not isinstance(opts, list) or len(opts) < 2 or not all(o.get("name") and o.get("pros") and o.get("cons") for o in opts):
            return "tradeoff needs a decision and at least two options with pros and cons"
    elif t == "qa":
        it = b.get("items")
        if not isinstance(it, list) or not it or not all(x.get("q") and x.get("a") for x in it):
            return "qa needs items with q and a"
    elif t == "flashcards":
        it = b.get("items")
        if not isinstance(it, list) or not it or not all(x.get("front") and x.get("back") for x in it):
            return "flashcards need items with front and back"
    elif t == "code":
        return None if isinstance(b.get("code"), str) and b["code"].strip() else "code needs code"
    return None


def validate(slug, d):
    def bad(msg):
        return "%s: %s" % (slug, msg)
    if not problems.valid_slug(slug):
        return bad("file name is not a valid slug")
    if not isinstance(d, dict):
        return bad("not an object")
    for k in ("title", "summary"):
        if not isinstance(d.get(k), str) or not d[k].strip():
            return bad("%s is missing" % k)
    if d.get("track") not in TRACKS:
        return bad("track must be one of %s" % ", ".join(TRACKS))
    if d.get("kind") not in KINDS:
        return bad("kind must be design or concept")
    if d.get("level") not in LEVELS:
        return bad("level must be one of %s" % ", ".join(LEVELS))
    blocks = d.get("blocks")
    if not isinstance(blocks, list) or not blocks:
        return bad("a lesson needs blocks")
    if not any(b.get("type") in ("diagram", "widget") for b in blocks if isinstance(b, dict)):
        return bad("every lesson needs at least one diagram or widget")
    for i, b in enumerate(blocks, 1):
        err = block_error(b)
        if err:
            return bad("block %d: %s" % (i, err))
    return None


def init(force=False):
    """Copy new or edited lesson files into the catalog. Returns (added, updated, errors)."""
    added = updated = 0
    errors = []
    try:
        names = sorted(os.listdir(folder()))
    except OSError:
        names = []
    with problems._catalog() as con:
        _prepare(con)
        known = {r["slug"]: r["sig"] for r in con.execute("SELECT slug, sig FROM lessons")}
        for n in names:
            if not n.endswith(".json"):
                continue
            slug = n[:-5]
            path = os.path.join(folder(), n)
            st = os.stat(path)
            sig = "%d:%d" % (st.st_mtime_ns, st.st_size)
            if known.get(slug) == sig and not force:
                continue
            try:
                with open(path, encoding="utf-8") as f:
                    d = json.load(f)
            except (OSError, ValueError) as e:
                errors.append("%s: %s" % (slug, e))
                continue
            err = validate(slug, d)
            if err:
                errors.append(err)
                continue
            con.execute("INSERT OR REPLACE INTO lessons(slug, title, track, kind, level, position, summary, body, sig) VALUES (?,?,?,?,?,?,?,?,?)",
                        (slug, d["title"], d["track"], d["kind"], d["level"], int(d.get("position", 100)), d["summary"],
                         json.dumps(d, ensure_ascii=False), sig))
            updated += slug in known
            added += slug not in known
    _CACHE["rows"] = None
    return added, updated, errors


def _rows():
    now = time.monotonic()
    if _CACHE["rows"] is not None and now - _CACHE["checked"] < 1.0:
        return _CACHE["rows"]
    with problems._catalog() as con:
        _prepare(con)
        rows = {r["slug"]: dict(r) for r in con.execute("SELECT slug, title, track, kind, level, position, summary, body FROM lessons")}
    _CACHE.update(rows=rows, checked=now)
    return rows


def list_lessons():
    order = {t: i for i, t in enumerate(TRACKS)}
    out = [{k: r[k] for k in ("slug", "title", "track", "kind", "level", "summary")} | {"position": r["position"]} for r in _rows().values()]
    return sorted(out, key=lambda r: (order.get(r["track"], 9), r["position"], r["title"]))


def get_lesson(slug):
    r = _rows().get(slug) if problems.valid_slug(slug) else None
    if r is None:
        raise KeyError(slug)
    d = json.loads(r["body"])
    d["slug"] = slug
    return d


def exists(slug):
    return problems.valid_slug(slug) and slug in _rows()


if __name__ == "__main__":
    import sys
    a, u, errs = init(force="--force" in sys.argv)
    print("lessons: %d added, %d updated" % (a, u))
    for e in errs:
        print("  PROBLEM:", e)
    raise SystemExit(1 if errs else 0)
