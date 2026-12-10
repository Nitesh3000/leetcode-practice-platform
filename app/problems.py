"""Problem folders: <root>/NNNN-slug/{problem.json, solution.py}."""
import html
import json
import os
import re

APP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.environ.get("LC_ROOT") or os.path.dirname(APP_DIR))
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LEGACY_RE = re.compile(r"^\d{4,5}-[a-z0-9]+(?:-[a-z0-9]+)*$")
PLATFORMS = ("LeetCode", "HackerRank", "Codeforces", "GeeksforGeeks", "Codewars", "AtCoder", "Custom")
STYLES = ("solution", "function", "design", "stdin", "sql")
DIFFICULTIES = ("Easy", "Medium", "Hard")


def valid_slug(slug):
    return bool(SLUG_RE.match(slug or ""))


def problem_dir(slug):
    if not valid_slug(slug):
        raise KeyError(slug)
    path = os.path.join(ROOT, slug)
    if not os.path.isdir(path):
        raise KeyError(slug)
    return path


def list_slugs():
    try:
        names = os.listdir(ROOT)
    except OSError:
        return []
    out = []
    for n in names:
        folder = os.path.join(ROOT, n)
        if valid_slug(n) and os.path.isdir(folder) and (
                LEGACY_RE.match(n) or os.path.isfile(os.path.join(folder, "problem.json"))):
            out.append(n)
    return sorted(out)


def _title_from_slug(slug):
    return " ".join(w.capitalize() for w in slug.split("-")[1:])


def default_starter(function):
    return "class Solution:\n    def %s(self):\n        pass\n" % (function or "solve")


def load_meta(slug):
    folder = problem_dir(slug)
    meta = {}
    path = os.path.join(folder, "problem.json")
    has_json = os.path.isfile(path)
    if has_json:
        with open(path, encoding="utf-8") as f:
            meta = json.load(f)
    first = slug.split("-")[0]
    number = int(first) if first.isdigit() else None
    out = {
        "slug": slug,
        "number": meta.get("number", number),
        "platform": meta.get("platform") or "LeetCode",
        "pid": str(meta.get("code") or meta.get("number") or number or ""),
        "style": meta.get("style") if meta.get("style") in STYLES else "solution",
        "hints": meta.get("hints") or [],
        "solutions": meta.get("solutions") or [],
        "title": meta.get("title") or _title_from_slug(slug),
        "difficulty": meta.get("difficulty") or "Unknown",
        "tags": meta.get("tags") or [],
        "url": meta.get("url") or "",
        "function": meta.get("function") or "",
        "statement": meta.get("statement") or "",
        "starter": meta.get("starter") or default_starter(meta.get("function")),
        "tests": meta.get("tests") or [],
        "arg_types": meta.get("arg_types") or [],
        "return_type": meta.get("return_type"),
        "compare": meta.get("compare") or "exact",
        "lab": meta.get("lab") or None,
        "verify": meta.get("verify") or "",
        "has_json": has_json,
        "has_legacy": os.path.isfile(os.path.join(folder, "index.html")),
    }
    return out


def code_path(slug):
    return os.path.join(problem_dir(slug), "solution.py")


CODE_BACKEND = None  # (get, set) functions when code is kept per user in the database instead of solution.py


def read_code(slug, starter):
    if CODE_BACKEND:
        saved = CODE_BACKEND[0](slug)
        return starter if saved is None else saved
    path = code_path(slug)
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    return starter


def write_code(slug, code):
    if CODE_BACKEND:
        CODE_BACKEND[1](slug, code)
        return
    path = code_path(slug)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(code)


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
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s or "problem"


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
    """Create a problem folder from a problem.json-style dict. Never overwrites an existing folder."""
    if not isinstance(data, dict):
        raise ValueError("problem must be an object")
    title = (data.get("title") or "").strip()
    if not title:
        raise ValueError("title is required")
    platform = data.get("platform") or "LeetCode"
    if platform not in PLATFORMS:
        platform = "Custom"
    style = data.get("style") or "solution"
    if style not in STYLES:
        raise ValueError("style must be one of %s" % ", ".join(STYLES))
    difficulty = data.get("difficulty") or "Easy"
    if difficulty not in DIFFICULTIES:
        raise ValueError("difficulty must be Easy, Medium or Hard")
    function = (data.get("function") or "").strip()
    if style in ("solution", "function") and not re.match(r"^[A-Za-z_]\w*$", function):
        raise ValueError("function name must be a valid Python identifier")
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
    folder = os.path.join(ROOT, slug)
    if os.path.exists(folder):
        raise FileExistsError(slug)
    starter = (data.get("starter") or "").rstrip()
    if not starter:
        starter = {"stdin": "# read from stdin, print to stdout\n", "sql": "-- Write one SELECT query (SQLite dialect)\nSELECT "}.get(style) or default_starter(function).rstrip()
    meta = {k: v for k, v in data.items() if k not in ("starter", "statement", "tests", "tags", "url", "title", "platform", "style", "difficulty", "function", "number")}
    stmt = data.get("statement") or ""
    if "<" not in stmt:
        stmt = text_to_html(stmt)
    tags = data.get("tags") or []
    if isinstance(tags, str):
        tags = tags.split(",")
    meta.update({
        "platform": platform, "number": number, "title": title, "difficulty": difficulty, "style": style,
        "tags": [str(t).strip() for t in tags if str(t).strip()], "url": data.get("url") or "",
        "function": function, "statement": stmt, "starter": starter + "\n", "tests": tests,
    })
    os.makedirs(folder)
    with open(os.path.join(folder, "problem.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
        f.write("\n")
    write_code(slug, starter + "\n")
    return slug


def create_problem(data):
    return import_problem(data)
