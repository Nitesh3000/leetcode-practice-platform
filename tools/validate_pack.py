"""Validate the seed pack: schema sanity + every reference solution passes every test through the real runner.

    python3 tools/validate_pack.py [--seed-dir DIR] [slug-substring ...]

Exit code is non-zero if anything fails.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER = os.path.normpath(os.path.join(HERE, "..", "app", "runner.py"))
DEFAULT_SEED = os.path.normpath(os.path.join(HERE, "..", "seed"))

DIFFICULTIES = {"Easy", "Medium", "Hard"}
STYLES = {"solution", "function", "design", "stdin"}
PLATFORMS = {"LeetCode", "HackerRank", "Codeforces", "GeeksforGeeks", "Codewars", "AtCoder", "Custom"}
SOLUTION_KEYS = ("name", "time", "space", "explanation", "code")


def schema_errors(slug, meta):
    errs = []
    for key in ("platform", "title", "difficulty", "tags", "url", "style", "statement", "hints", "starter", "tests", "solutions"):
        if key not in meta:
            errs.append("missing key %r" % key)
    if errs:
        return errs
    style = meta["style"]
    if meta["platform"] not in PLATFORMS:
        errs.append("bad platform %r" % meta["platform"])
    if meta["difficulty"] not in DIFFICULTIES:
        errs.append("bad difficulty %r" % meta["difficulty"])
    if style not in STYLES:
        errs.append("bad style %r" % style)
    if not meta["tags"]:
        errs.append("no tags")
    if len(meta["hints"]) < 3:
        errs.append("needs >= 3 hints")
    if style != "stdin" and len(meta["solutions"]) < 2:
        errs.append("needs >= 2 solutions")
    if style in ("solution", "function") and not meta.get("function"):
        errs.append("missing function name")
    if "<p>" not in meta["statement"] or "Constraints" not in meta["statement"]:
        errs.append("statement lacks paragraphs or constraints")
    if not any(t.get("example") for t in meta["tests"]):
        errs.append("no example tests")
    if len(meta["tests"]) < 18:
        errs.append("only %d tests" % len(meta["tests"]))
    for i, s in enumerate(meta["solutions"]):
        for k in SOLUTION_KEYS:
            if not s.get(k):
                errs.append("solution %d missing %r" % (i, k))
    for i, t in enumerate(meta["tests"]):
        if style in ("solution", "function") and not isinstance(t.get("args"), list):
            errs.append("test %d: args must be a list" % i)
        if style == "design" and not (isinstance(t.get("ops"), list) and isinstance(t.get("args"), list)):
            errs.append("test %d: design tests need ops and args" % i)
        if style == "stdin" and not isinstance(t.get("input"), str):
            errs.append("test %d: stdin tests need input text" % i)
        if "expected" not in t and not t.get("check"):
            errs.append("test %d: needs expected or check" % i)
    try:
        compile(meta["starter"], "<starter>", "exec")
    except SyntaxError as e:
        errs.append("starter does not compile: %s" % e)
    return errs


def cases_of(meta):
    style, cases = meta["style"], []
    for t in meta["tests"]:
        if style in ("solution", "function"):
            c = {"args": t["args"]}
        elif style == "design":
            c = {"ops": t["ops"], "args": t["args"]}
        else:
            c = {"input": t["input"]}
        for k in ("expected", "check"):
            if k in t:
                c[k] = t[k]
        cases.append(c)
    return cases


def run_runner(meta, code, cases, timeout=180):
    payload = {"mode": "test", "style": meta["style"], "code": code, "function": meta.get("function", ""),
               "cases": cases, "arg_types": meta.get("arg_types") or [], "return_type": meta.get("return_type"),
               "compare": meta.get("compare") or "exact", "case_seconds": 5, "max_steps": 3000}
    p = subprocess.run([sys.executable, "-X", "utf8", RUNNER], input=json.dumps(payload).encode(),
                       capture_output=True, timeout=timeout)
    events = [json.loads(ln) for ln in p.stdout.decode("utf-8", "replace").splitlines() if ln.startswith("{")]
    return events, p.stderr.decode("utf-8", "replace")


def check_solution(meta, code, label):
    """Returns (ok, message)."""
    cases = cases_of(meta)
    events, stderr = run_runner(meta, code, cases)
    fatal = [e for e in events if e["type"] == "fatal"]
    if fatal:
        return False, "%s: fatal: %s" % (label, fatal[0]["error"])
    done = [e for e in events if e["type"] == "done"]
    results = [e for e in events if e["type"] == "case"]
    if not done or len(results) != len(cases):
        return False, "%s: runner ended early (%d/%d cases) %s" % (label, len(results), len(cases), stderr[-300:])
    bad = [e for e in results if e["status"] != "pass"]
    if bad:
        e = bad[0]
        return False, "%s: case %d %s (got %s, expected %s) %s" % (
            label, e["i"], e["status"], e.get("got"), e.get("expected"), (e.get("error") or "")[-200:])
    return True, "%s ok (%d ms)" % (label, sum(e["ms"] for e in results))


def check_starter(meta):
    """The starter must load and be callable without a fatal runner error (failing tests is expected)."""
    cases = cases_of(meta)[:1]
    events, stderr = run_runner(meta, meta["starter"], cases, timeout=30)
    fatal = [e for e in events if e["type"] == "fatal"]
    if fatal:
        return False, "starter: fatal: %s" % fatal[0]["error"]
    return True, "starter loads"


def main():
    args = sys.argv[1:]
    seed_dir = DEFAULT_SEED
    if args[:1] == ["--seed-dir"]:
        seed_dir, args = args[1], args[2:]
    slugs = sorted(d for d in os.listdir(seed_dir) if os.path.isfile(os.path.join(seed_dir, d, "problem.json")))
    if args:
        slugs = [s for s in slugs if any(a in s for a in args)]
    failures = 0
    print("%-50s %-9s %5s %4s  %s" % ("problem", "style", "tests", "sols", "result"))
    for slug in slugs:
        with open(os.path.join(seed_dir, slug, "problem.json"), encoding="utf-8") as f:
            meta = json.load(f)
        problems = schema_errors(slug, meta)
        notes = []
        if not problems:
            ok, msg = check_starter(meta)
            if not ok:
                problems.append(msg)
            for i, s in enumerate(meta["solutions"]):
                ok, msg = check_solution(meta, s["code"], "sol%d(%s)" % (i + 1, s["name"][:22]))
                (notes if ok else problems).append(msg)
        status = "PASS" if not problems else "FAIL"
        failures += bool(problems)
        print("%-50s %-9s %5d %4d  %s" % (slug, meta.get("style", "?"), len(meta.get("tests", [])),
                                          len(meta.get("solutions", [])), status))
        for m in problems:
            print("      !!", m)
    print("\n%d problems, %d failed" % (len(slugs), failures))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
