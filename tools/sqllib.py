"""Helpers for authoring SQL practice problems (style "sql").

A pack file (tools/seed_packSQL*.py) defines PROBLEMS, a list of specs made with sql_spec(...).
Every spec is checked at build time:
  * the reference SQL (each entry of `solutions`) is run with Python's sqlite3 on every test dataset and must
    return exactly what the independent Python `oracle` returns for that dataset;
  * the starter must not be a working answer.
build_seed.py writes seed/<slug>/problem.json from the checked specs (tests contain the setup SQL and the rows).

Dataset format (what examples / edge / gen produce): {"Table": [row, row, ...]} where a row is a list of values in
the column order of that table's CREATE TABLE. Values: int, float, str, None.
"""
import html
import json
import os
import random
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SEED_DIR = os.path.normpath(os.path.join(HERE, "..", "seed"))
LEETCODE = "https://leetcode.com/problems/%s/"


def esc(s):
    return html.escape(str(s), quote=False)


def sol(name, time, space, explanation, code):
    return {"name": name, "time": time, "space": space, "explanation": explanation, "code": code.strip("\n") + "\n"}


def lit(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, (int, float)):
        return repr(v)
    return "'" + str(v).replace("'", "''") + "'"


def setup_sql(schema, data):
    """CREATE statements followed by one INSERT per table (tables in schema order; empty tables get no INSERT)."""
    out = [schema.strip()]
    order = [t for t in tables_of(schema)]
    for t in data:
        assert t in order, "dataset has table %r which is not in the schema" % t
    for t in order:
        rows = data.get(t, [])
        if rows:
            out.append("INSERT INTO %s VALUES\n%s;" % (t, ",\n".join("  (" + ", ".join(lit(v) for v in r) + ")" for r in rows)))
    return "\n".join(out) + "\n"


def tables_of(schema):
    db = sqlite3.connect(":memory:")
    db.executescript(schema)
    names = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid")]
    db.close()
    return names


def run_sql(schema, data, code, verify=None):
    """-> (columns, rows) of the LAST result set the code produces (or of `verify` run after the code)."""
    db = sqlite3.connect(":memory:")
    try:
        db.executescript(setup_sql(schema, data))
        cols, rows = None, None
        if verify:
            db.executescript(code)
            cur = db.execute(verify)
            return [d[0] for d in cur.description], [list(r) for r in cur.fetchall()]
        # execute the (single) statement
        cur = db.execute(code.strip().rstrip(";"))
        return [d[0] for d in cur.description], [list(r) for r in cur.fetchall()]
    finally:
        db.close()


def _norm(v):
    if v is None:
        return ("N",)
    if isinstance(v, (int, float)):
        return ("n", round(float(v), 6))
    return ("s", str(v))


def same_rows(a, b, ordered):
    ka = [tuple(_norm(v) for v in r) for r in a]
    kb = [tuple(_norm(v) for v in r) for r in b]
    return ka == kb if ordered else sorted(ka) == sorted(kb)


def table_html(cols, rows, limit=12):
    head = "".join("<th>%s</th>" % esc(c) for c in cols)
    body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % ("NULL" if v is None else esc(v)) for v in r) for r in rows[:limit])
    more = '<tr><td colspan="%d">&hellip; %d more rows</td></tr>' % (len(cols), len(rows) - limit) if len(rows) > limit else ""
    if not rows:
        body = '<tr><td colspan="%d"><i>(no rows)</i></td></tr>' % len(cols)
    return '<table class="ex"><thead><tr>%s</tr></thead><tbody>%s%s</tbody></table>' % (head, body, more)


def schema_html(schema):
    db = sqlite3.connect(":memory:")
    db.executescript(schema)
    out = []
    for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid").fetchall():
        info = db.execute("PRAGMA table_info(%s)" % name).fetchall()
        rows = "".join("<tr><td><code>%s</code></td><td>%s</td></tr>" % (esc(c[1]), esc((c[2] or "").lower() + (" (primary key)" if c[5] else ""))) for c in info)
        out.append("<p><b>Table <code>%s</code></b></p><table class=\"ex\"><thead><tr><th>Column</th><th>Type</th></tr></thead><tbody>%s</tbody></table>" % (esc(name), rows))
    db.close()
    return "\n".join(out)


def sql_spec(**kw):
    """Required keys: slug number title difficulty tags url desc schema starter hints solutions oracle examples edge gen.
    Optional: ordered (default False), verify (SQL run after the learner's statements; for INSERT/UPDATE/DELETE problems),
    random_tests (default 8), note (extra HTML after the examples), example_notes (list of strings, one per example)."""
    for k in ("slug", "number", "title", "difficulty", "tags", "url", "desc", "schema", "starter", "hints", "solutions", "oracle", "examples", "edge", "gen"):
        assert k in kw, "%s: missing %s" % (kw.get("slug"), k)
    kw.setdefault("ordered", False)
    kw.setdefault("verify", None)
    kw.setdefault("random_tests", 8)
    kw.setdefault("note", "")
    kw.setdefault("example_notes", [])
    assert "sql" in kw["tags"], "%s: tags must include 'sql'" % kw["slug"]
    return kw


def build_sql_tests(spec):
    """-> list of tests {setup, expected: {columns, rows}, ordered, example}; also validates every solution."""
    schema, ordered, verify = spec["schema"], spec["ordered"], spec["verify"]
    ref = spec["solutions"][0]["code"]
    tests = []
    datasets = [(d, True) for d in spec["examples"]] + [(d, False) for d in spec["edge"]]
    rng = random.Random(spec["slug"])
    for _ in range(spec["random_tests"]):
        datasets.append((spec["gen"](rng), False))
    for data, example in datasets:
        want = spec["oracle"](json.loads(json.dumps(data)))
        cols, got = run_sql(schema, data, ref, verify)
        assert same_rows(got, want, ordered), "%s: reference SQL disagrees with the Python oracle\n data=%s\n oracle=%s\n sql=%s" % (spec["slug"], json.dumps(data)[:600], want[:10], got[:10])
        for s in spec["solutions"][1:]:
            c2, g2 = run_sql(schema, data, s["code"], verify)
            assert same_rows(g2, want, ordered), "%s: solution %r disagrees with the oracle" % (spec["slug"], s["name"])
        tests.append({"setup": setup_sql(schema, data), "expected": {"columns": cols, "rows": want if not ordered else want}, "ordered": ordered, "example": example})
    # tests must not all be empty and the starter must not already pass
    assert any(t["expected"]["rows"] for t in tests), "%s: every expected result is empty" % spec["slug"]
    assert len({json.dumps(t["expected"]["rows"]) for t in tests}) > 2, "%s: tests are too alike" % spec["slug"]
    try:
        _, got = run_sql(schema, spec["examples"][0], spec["starter"], verify)
        assert not same_rows(got, spec["oracle"](json.loads(json.dumps(spec["examples"][0]))), ordered), "%s: the starter already solves the problem" % spec["slug"]
    except sqlite3.Error:
        pass
    return tests


def make_statement(spec):
    exs = spec["examples"]
    if spec["verify"]:
        how = "<p class=\"muted\">Write SQL statements that change the table. The judge then reads the table back with <code>%s</code> and compares it with the expected rows.</p>" % esc(spec["verify"])
    elif spec["ordered"]:
        how = "<p class=\"muted\">Write a single SQLite query. The order of the rows matters here.</p>"
    else:
        how = "<p class=\"muted\">Write a single SQLite query. The order of the rows does not matter.</p>"
    parts = [spec["desc"].strip(), "<h4>Tables</h4>", schema_html(spec["schema"]), how]
    for k, data in enumerate(exs[:2]):
        cols, rows = run_sql(spec["schema"], data, spec["solutions"][0]["code"], spec["verify"])
        want = spec["oracle"](json.loads(json.dumps(data)))
        parts.append("<p><b>Example %d</b></p>" % (k + 1))
        for t in tables_of(spec["schema"]):
            if t in data or data == {}:
                db = sqlite3.connect(":memory:")
                db.executescript(spec["schema"])
                tcols = [c[1] for c in db.execute("PRAGMA table_info(%s)" % t).fetchall()]
                db.close()
                parts.append("<p>Input: <code>%s</code></p>%s" % (esc(t), table_html(tcols, data.get(t, []))))
        parts.append("<p>Output:</p>" + table_html(cols, want))
        if k < len(spec["example_notes"]) and spec["example_notes"][k]:
            parts.append("<p>%s</p>" % spec["example_notes"][k])
    if spec["note"]:
        parts.append(spec["note"])
    return "\n".join(parts)


def write_sql_problem(spec):
    tests = build_sql_tests(spec)
    meta = {
        "platform": "LeetCode", "number": spec["number"], "code": str(spec["number"]), "title": spec["title"],
        "difficulty": spec["difficulty"], "tags": spec["tags"], "url": spec["url"], "style": "sql", "function": "",
        "statement": make_statement(spec), "hints": spec["hints"], "starter": spec["starter"].rstrip("\n") + "\n",
    }
    if spec["verify"]:
        meta["verify"] = spec["verify"]
    meta["tests"] = tests
    meta["solutions"] = spec["solutions"]
    folder = os.path.join(SEED_DIR, spec["slug"])
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "problem.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return len(tests)


# ---------------------------------------------------------------- small generators authors can reuse
def pick(rng, seq):
    return seq[rng.randrange(len(seq))]


NAMES = ["Ana", "Ben", "Cara", "Dev", "Eli", "Fay", "Gus", "Hana", "Ivan", "Jo", "Kai", "Lena", "Mo", "Nia", "Omar", "Pia", "Quin", "Raj", "Sia", "Tom"]


def date_str(rng, y0=2024, days=60):
    import datetime
    d = datetime.date(y0, 1, 1) + datetime.timedelta(days=rng.randrange(days))
    return d.isoformat()
