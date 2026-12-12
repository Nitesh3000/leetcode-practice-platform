"""Problem catalog: every problem is a row in problems.db. Folders <root>/NNNN-slug/problem.json are the authoring source that init() copies in."""
import html
import json
import os
import re
import sqlite3
import time
from contextlib import contextmanager

APP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.environ.get("LC_ROOT") or os.path.dirname(APP_DIR))
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LEGACY_RE = re.compile(r"^\d{4,5}-[a-z0-9]+(?:-[a-z0-9]+)*$")
PLATFORMS = ("LeetCode", "HackerRank", "Codeforces", "GeeksforGeeks", "Codewars", "AtCoder", "Custom")
STYLES = ("solution", "function", "design", "stdin", "sql")
DIFFICULTIES = ("Easy", "Medium", "Hard")


def valid_slug(slug):
    return bool(SLUG_RE.match(slug or ""))


CATALOG_DB = os.environ.get("LC_PROBLEMS_DB") or os.path.join(
    os.environ.get("LC_DATA") or os.path.join(APP_DIR, "data"), "problems.db")

# Every problem lives in this shared database (one row each, real columns; lists and test data as JSON text).
# The folders under ROOT (problem.json files) are only the authoring source: init() copies new or edited ones in.
_SCHEMA = """
CREATE TABLE IF NOT EXISTS problems (
    slug        TEXT PRIMARY KEY,
    number      INTEGER,
    code        TEXT,
    platform    TEXT NOT NULL DEFAULT 'LeetCode',
    style       TEXT NOT NULL DEFAULT 'solution',
    title       TEXT NOT NULL,
    difficulty  TEXT NOT NULL DEFAULT 'Unknown',
    tags        TEXT NOT NULL DEFAULT '[]',
    url         TEXT NOT NULL DEFAULT '',
    function    TEXT NOT NULL DEFAULT '',
    statement   TEXT NOT NULL DEFAULT '',
    hints       TEXT NOT NULL DEFAULT '[]',
    solutions   TEXT NOT NULL DEFAULT '[]',
    starter     TEXT NOT NULL DEFAULT '',
    tests       TEXT NOT NULL DEFAULT '[]',
    arg_types   TEXT NOT NULL DEFAULT '[]',
    return_type TEXT,
    compare     TEXT NOT NULL DEFAULT 'exact',
    lab         TEXT,
    verify      TEXT NOT NULL DEFAULT '',
    extra       TEXT NOT NULL DEFAULT '{}',
    source      TEXT NOT NULL DEFAULT 'file',
    sig         TEXT,
    updated     TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS problems_platform ON problems(platform, difficulty);
CREATE TABLE IF NOT EXISTS catalog_rev (id INTEGER PRIMARY KEY CHECK (id = 1), rev INTEGER NOT NULL);
INSERT OR IGNORE INTO catalog_rev(id, rev) VALUES (1, 0);
"""
_JSON_COLS = ("tags", "hints", "solutions", "tests", "arg_types", "lab")
_KNOWN = {"platform", "number", "code", "style", "title", "difficulty", "tags", "url", "function", "statement", "hints",
          "solutions", "starter", "tests", "arg_types", "return_type", "compare", "lab", "verify"}
_CACHE = {"rev": None, "rows": None, "checked": 0.0}
_READY = set()
_TTL = 1.0  # seconds between looks at the shared revision counter (another process may have added problems)


@contextmanager
def _catalog():
    os.makedirs(os.path.dirname(CATALOG_DB), exist_ok=True)
    con = sqlite3.connect(CATALOG_DB, timeout=30)
    con.row_factory = sqlite3.Row
    try:
        if CATALOG_DB not in _READY:
            con.executescript(_SCHEMA)
            _READY.add(CATALOG_DB)
        yield con
        con.commit()
    finally:
        con.close()


def _bump(con):
    con.execute("UPDATE catalog_rev SET rev = rev + 1 WHERE id = 1")


def _invalidate():
    _CACHE.update(rev=None, rows=None, checked=0.0)


def _rows():
    """All problems, keyed by slug. Loaded with one query and kept until the catalog changes."""
    now = time.monotonic()
    if _CACHE["rows"] is not None and now - _CACHE["checked"] < _TTL:
        return _CACHE["rows"]
    with _catalog() as con:
        rev = con.execute("SELECT rev FROM catalog_rev WHERE id = 1").fetchone()[0]
        if _CACHE["rows"] is None or _CACHE["rev"] != rev:
            _CACHE["rows"] = {r["slug"]: dict(r) for r in con.execute("SELECT * FROM problems ORDER BY slug")}
            _CACHE["rev"] = rev
        _CACHE["checked"] = now
    return _CACHE["rows"]


def _row_values(slug, meta, source, sig=None):
    first = slug.split("-")[0]
    number = meta.get("number", int(first) if first.isdigit() else None)
    row = {
        "slug": slug,
        "number": number if isinstance(number, int) else None,
        "code": str(meta.get("code") or meta.get("number") or (first if first.isdigit() else "") or ""),
        "platform": meta.get("platform") or "LeetCode",
        "style": meta.get("style") if meta.get("style") in STYLES else "solution",
        "title": meta.get("title") or _title_from_slug(slug),
        "difficulty": meta.get("difficulty") or "Unknown",
        "url": meta.get("url") or "",
        "function": meta.get("function") or "",
        "statement": meta.get("statement") or "",
        "starter": meta.get("starter") or default_starter(meta.get("function")),
        "return_type": meta.get("return_type"),
        "compare": meta.get("compare") or "exact",
        "verify": meta.get("verify") or "",
        "extra": json.dumps({k: v for k, v in meta.items() if k not in _KNOWN}, ensure_ascii=False),
        "source": source,
        "sig": sig,
    }
    for c in _JSON_COLS:
        v = meta.get(c)
        row[c] = json.dumps(v, ensure_ascii=False) if v else ("null" if c == "lab" else "[]")
    return row


def _save(con, row):
    cols = list(row)
    con.execute("INSERT OR REPLACE INTO problems(%s, updated) VALUES (%s, datetime('now'))" % (", ".join(cols), ", ".join("?" * len(cols))),
                [row[c] for c in cols])


def init(force=False):
    """Copy new or edited problem.json folders from ROOT into the catalog. Problems created in the app are never touched.
    Returns (added, updated). Run at server start; `python app/problems.py --force` re-reads everything."""
    added = updated = 0
    try:
        names = sorted(os.listdir(ROOT))
    except OSError:
        names = []
    with _catalog() as con:
        known = {r["slug"]: (r["sig"], r["source"]) for r in con.execute("SELECT slug, sig, source FROM problems")}
        for n in names:
            path = os.path.join(ROOT, n, "problem.json")
            if not valid_slug(n) or not os.path.isfile(path):
                continue
            st = os.stat(path)
            sig = "%d:%d" % (st.st_mtime_ns, st.st_size)
            old = known.get(n)
            if old and (old[1] == "user" or (old[0] == sig and not force)):
                continue
            try:
                with open(path, encoding="utf-8") as f:
                    meta = json.load(f)
            except (OSError, ValueError):
                continue
            if not isinstance(meta, dict):
                continue
            _save(con, _row_values(n, meta, "file", sig))
            if old:
                updated += 1
            else:
                added += 1
        if added or updated:
            _bump(con)
    _invalidate()
    return added, updated


def _exists(slug):
    return valid_slug(slug) and slug in _rows()


def problem_dir(slug):
    """Raises KeyError for an unknown problem (kept under its old name; there is no folder to return any more)."""
    if not _exists(slug):
        raise KeyError(slug)
    return os.path.join(ROOT, slug)


def list_slugs():
    return list(_rows())


def _title_from_slug(slug):
    return " ".join(w.capitalize() for w in slug.split("-")[1:])


def default_starter(function):
    return "class Solution:\n    def %s(self):\n        pass\n" % (function or "solve")


def load_meta(slug):
    if not valid_slug(slug):
        raise KeyError(slug)
    r = _rows().get(slug)
    if r is None:
        raise KeyError(slug)
    return {
        "slug": slug,
        "number": r["number"],
        "platform": r["platform"],
        "pid": r["code"] or (str(r["number"]) if r["number"] else ""),
        "style": r["style"],
        "hints": json.loads(r["hints"] or "[]"),
        "solutions": json.loads(r["solutions"] or "[]"),
        "title": r["title"],
        "difficulty": r["difficulty"],
        "tags": json.loads(r["tags"] or "[]"),
        "url": r["url"],
        "function": r["function"],
        "statement": r["statement"],
        "starter": r["starter"],
        "tests": json.loads(r["tests"] or "[]"),
        "arg_types": json.loads(r["arg_types"] or "[]"),
        "return_type": r["return_type"],
        "compare": r["compare"],
        "lab": json.loads(r["lab"]) if r["lab"] else None,
        "verify": r["verify"],
        "has_json": True,
        "has_legacy": False,
    }


CODE_BACKEND = None  # (get, set): the user's saved code lives in the user's database (set by the server)


def _legacy_solution(slug):
    """Code saved by older versions as <folder>/solution.py; read once, then it is kept in the database."""
    path = os.path.join(ROOT, slug, "solution.py")
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    return None


def read_code(slug, starter):
    saved = CODE_BACKEND[0](slug) if CODE_BACKEND else None
    if saved is None:
        saved = _legacy_solution(slug)
    return starter if saved is None else saved


def write_code(slug, code):
    if CODE_BACKEND:
        CODE_BACKEND[1](slug, code)


def text_to_html(text):
    """Tiny converter for the 'new problem' form: paragraphs, ``` fences, `inline code`."""
    out, buf, in_fence, fence = [], [], False, []

    def flush():
        if buf:
            para = html.escape(" ".join(buf))
            para = re.sub(r"`([^`]+)`", r"<code>\1</code>", para)
            out.append("<p>%s</p>" % para)
            buf.clear()

    for line in text.splitlines():
        if line.strip().startswith("```"):
            if in_fence:
                out.append("<pre>%s</pre>" % html.escape("\n".join(fence)))
                fence.clear()
                in_fence = False
            else:
                flush()
                in_fence = True
            continue
        if in_fence:
            fence.append(line)
        elif not line.strip():
            flush()
        else:
            buf.append(line.strip())
    flush()
    if fence:
        out.append("<pre>%s</pre>" % html.escape("\n".join(fence)))
    return "\n".join(out)


def slugify(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60].strip("-")
    return s or "problem"


# Statements typed or imported by a user are shown as HTML. Keep only plain formatting tags, no attributes except
# http(s) links, so a shared problem cannot run script in another user's browser.
_SAFE_TAGS = {"p", "b", "i", "em", "strong", "code", "pre", "ul", "ol", "li", "br", "sup", "sub", "table", "thead",
              "tbody", "tr", "th", "td", "h3", "h4", "blockquote", "a", "hr", "span"}
_DROP_CONTENT = {"script", "style", "iframe", "object", "embed", "svg", "math", "template", "textarea", "title", "noscript"}


def safe_html(text):
    from html import escape
    from html.parser import HTMLParser

    class P(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.out, self.skip = [], 0

        def handle_starttag(self, tag, attrs):
            if tag in _DROP_CONTENT:
                self.skip += 1
            elif not self.skip and tag in _SAFE_TAGS:
                extra = ""
                if tag == "a":
                    href = dict(attrs).get("href") or ""
                    if re.match(r"^https?://", href.strip(), re.I):
                        extra = ' href="%s" target="_blank" rel="noopener noreferrer"' % escape(href.strip(), quote=True)
                self.out.append("<%s%s>" % (tag, extra))

        def handle_endtag(self, tag):
            if tag in _DROP_CONTENT:
                self.skip = max(0, self.skip - 1)
            elif not self.skip and tag in _SAFE_TAGS and tag not in ("br", "hr"):
                self.out.append("</%s>" % tag)

        def handle_data(self, data):
            if not self.skip:
                self.out.append(escape(data, quote=False))

    p = P()
    p.feed(text)
    p.close()
    return "".join(p.out)


PREFIX = {"LeetCode": "", "HackerRank": "hr-", "Codeforces": "cf-", "GeeksforGeeks": "gfg-",
          "Codewars": "cw-", "AtCoder": "abc-", "Custom": "cu-"}


def _clean_tests(style, tests):
    if not isinstance(tests, list):
        raise ValueError("tests must be a list")
    for t in tests:
        if not isinstance(t, dict):
            raise ValueError("each test must be an object")
        if style == "stdin":
            if "input" not in t:
                raise ValueError('stdin tests need {"input": ..., "expected": ...}')
        elif style == "sql":
            if not isinstance(t.get("setup"), str) or not isinstance(t.get("expected"), dict) or not isinstance(t["expected"].get("rows"), list):
                raise ValueError('sql tests need {"setup": "CREATE/INSERT statements", "expected": {"columns": [...], "rows": [...]}}')
        elif style == "design":
            if not isinstance(t.get("ops"), list) or not isinstance(t.get("args"), list):
                raise ValueError('design tests need "ops" and "args" lists')
        elif not isinstance(t.get("args"), list):
            raise ValueError('tests must look like {"args": [...], "expected": ...}')
    return tests


def import_problem(data):
    """Add a problem (a problem.json-style dict) to the catalog database. Never overwrites an existing problem."""
    if not isinstance(data, dict):
        raise ValueError("problem must be an object")
    title = data.get("title") or ""
    if not isinstance(title, str):
        raise ValueError("title must be text")
    title = title.strip()
    if not title:
        raise ValueError("title is required")
    if len(title) > 200:
        raise ValueError("title is too long (200 characters at most)")
    platform = data.get("platform") or "LeetCode"
    if platform not in PLATFORMS:
        platform = "Custom"
    style = data.get("style") or "solution"
    if style not in STYLES:
        raise ValueError("style must be one of %s" % ", ".join(STYLES))
    difficulty = data.get("difficulty") or "Easy"
    if difficulty not in DIFFICULTIES:
        raise ValueError("difficulty must be Easy, Medium or Hard")
    function = data.get("function") or ""
    function = function.strip() if isinstance(function, str) else ""
    if style in ("solution", "function") and not re.match(r"^[A-Za-z_]\w*$", function):
        raise ValueError("Enter the name of the function you will write, one word like twoSum or solve (letters, digits, underscore).")
    number = data.get("number")
    number = int(number) if str(number or "").strip().isdigit() else None
    tests = _clean_tests(style, data.get("tests") or [])
    base = slugify(title)
    if platform == "LeetCode" and number:
        slug = "%04d-%s" % (number, base)
    else:
        slug = PREFIX.get(platform, "cu-") + ((str(number) + "-") if number else "") + base
        if not valid_slug(slug):
            slug = "cu-" + base
    if _exists(slug):
        raise FileExistsError(slug)
    starter = (data.get("starter") or "").rstrip()
    if not starter:
        starter = {"stdin": "# read from stdin, print to stdout\n", "sql": "-- Write one SELECT query (SQLite dialect)\nSELECT "}.get(style) or default_starter(function).rstrip()
    meta = {k: v for k, v in data.items() if k not in ("starter", "statement", "tests", "tags", "url", "title", "platform", "style", "difficulty", "function", "number")}
    stmt = data.get("statement") or ""
    if not isinstance(stmt, str):
        raise ValueError("statement must be text")
    stmt = safe_html(stmt) if re.search(r"<[A-Za-z/!]", stmt) else text_to_html(stmt)
    url = data.get("url") or ""
    url = url.strip() if isinstance(url, str) and re.match(r"^https?://", url.strip(), re.I) else ""
    if "hints" in meta:
        hints = meta["hints"]
        meta["hints"] = [safe_html(h) for h in hints if isinstance(h, str)] if isinstance(hints, list) else []
    tags = data.get("tags") or []
    if isinstance(tags, str):
        tags = tags.split(",")
    if not isinstance(tags, list):
        raise ValueError("tags must be a list or comma separated text")
    meta.update({
        "platform": platform, "number": number, "title": title, "difficulty": difficulty, "style": style,
        "tags": [str(t).strip() for t in tags if str(t).strip()], "url": url,
        "function": function, "statement": stmt, "starter": starter + "\n", "tests": tests,
    })
    with _catalog() as con:
        if con.execute("SELECT 1 FROM problems WHERE slug = ?", (slug,)).fetchone():
            raise FileExistsError(slug)
        _save(con, _row_values(slug, meta, "user"))
        _bump(con)
    _invalidate()
    return slug


def create_problem(data):
    return import_problem(data)


if __name__ == "__main__":
    import sys
    a, u = init(force="--force" in sys.argv)
    with _catalog() as con:
        n = con.execute("SELECT COUNT(*) FROM problems").fetchone()[0]
    print("catalog %s: %d problems (%d added, %d updated from %s)" % (CATALOG_DB, n, a, u, ROOT))
