"""Helpers for building seed problems: statement HTML, deterministic tests from independent oracles."""
import copy
import html
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "app")))
import runner  # noqa: E402  (only used for its `same` comparison, so oracle checks match the judge)

SEED_DIR = os.path.normpath(os.path.join(HERE, "..", "seed"))
LEETCODE = "https://leetcode.com/problems/%s/"


def fmt(v):
    return json.dumps(v, separators=(",", ":"), ensure_ascii=False)


def esc(s):
    return html.escape(str(s), quote=False)


def E(**kw):
    """One statement example: args/expected/why/out (solution, function), ops/args/expected (design), input/expected (stdin)."""
    return kw


def example_text(spec, ex):
    style = spec["style"]
    if style in ("solution", "function"):
        inp = ", ".join("%s = %s" % (n, fmt(a)) for n, a in zip(spec["params"], ex["args"]))
        text = "Input: %s\nOutput: %s" % (inp, ex.get("out") or fmt(ex["expected"]))
    elif style == "design":
        text = "Input\n%s\n%s\nOutput\n%s" % (fmt(ex["ops"]), fmt(ex["args"]), fmt(ex["expected"]))
    else:
        text = "Input:\n%s\nOutput:\n%s" % (ex["input"].rstrip("\n"), ex["expected"].rstrip("\n"))
    if ex.get("why"):
        text += "\nExplanation: " + ex["why"]
    return esc(text)


def make_statement(spec):
    out = ["<p>%s</p>" % d for d in spec["desc"]]
    for k, ex in enumerate(spec["examples"], 1):
        out.append("<p><b>Example %d:</b></p>" % k)
        out.append("<pre>%s</pre>" % example_text(spec, ex))
    for note in spec.get("notes", []):
        out.append("<p>%s</p>" % note)
    out.append("<p><b>Constraints:</b></p>")
    out.append("<pre>%s</pre>" % esc("\n".join(spec["constraints"])))
    return "\n".join(out)


def _key(t):
    return json.dumps({k: t[k] for k in ("args", "ops", "input") if k in t}, sort_keys=True)


def _expected(spec, raw):
    style = spec["style"]
    if style in ("solution", "function"):
        return spec["oracle"](*copy.deepcopy(raw))
    if style == "design":
        return spec["oracle"](copy.deepcopy(raw["ops"]), copy.deepcopy(raw["args"]))
    return spec["oracle"](raw)


def _mk(spec, raw, expected, example=False):
    style = spec["style"]
    if style in ("solution", "function"):
        t = {"args": raw, "expected": expected}
        if spec.get("check_fn"):
            t["check"] = spec["check_fn"](raw, expected)
        if spec.get("no_expected"):  # any valid answer accepted: judge by `check` only
            del t["expected"]
    elif style == "design":
        t = {"ops": raw["ops"], "args": raw["args"], "expected": expected}
    else:
        t = {"input": raw, "expected": expected}
    if example:
        t["example"] = True
    return json.loads(json.dumps(t))  # normalise tuples etc.


def _raw_of_example(spec, ex):
    style = spec["style"]
    if style in ("solution", "function"):
        return ex["args"]
    if style == "design":
        return {"ops": ex["ops"], "args": ex["args"]}
    return ex["input"]


def build_tests(spec):
    mode = spec.get("compare") or ("lines" if spec["style"] == "stdin" else "exact")
    tests, seen = [], set()

    def add(raw, expected, example=False):
        t = _mk(spec, raw, expected, example)
        k = _key(t)
        if k in seen:
            return False
        seen.add(k)
        tests.append(t)
        return True

    for ex in spec["examples"]:
        raw = _raw_of_example(spec, ex)
        got = _expected(spec, raw)
        ok = runner.same_text(got, ex["expected"], mode) if spec["style"] == "stdin" else runner.same(got, ex["expected"], mode)
        assert ok, "%s: oracle disagrees with statement example %r: oracle=%r example=%r" % (
            spec["slug"], raw, got, ex["expected"])
        add(raw, ex["expected"], example=True)
    for raw in spec.get("edges", []):
        add(raw, _expected(spec, raw))
    rng = random.Random(spec["slug"])
    want = spec.get("n_random", 18)
    made, attempts = 0, 0
    while made < want and attempts < 5000:
        attempts += 1
        raw = spec["gen"](rng)
        if add(raw, _expected(spec, raw)):
            made += 1
    assert made >= min(want, 15), "%s: only generated %d random tests" % (spec["slug"], made)
    return tests


def write_problem(spec):
    tests = build_tests(spec)
    meta = {
        "platform": spec.get("platform", "LeetCode"),
    }
    if spec.get("number") is not None:
        meta["number"] = spec["number"]
    meta.update({
        "code": str(spec.get("code") or spec.get("number") or ""),
        "title": spec["title"],
        "difficulty": spec["difficulty"],
        "tags": spec["tags"],
        "url": spec["url"],
        "style": spec["style"],
    })
    if spec["style"] in ("solution", "function"):
        meta["function"] = spec["function"]
    meta["statement"] = make_statement(spec)
    meta["hints"] = spec["hints"]
    meta["starter"] = spec["starter"]
    if spec.get("arg_types"):
        meta["arg_types"] = spec["arg_types"]
    if spec.get("return_type"):
        meta["return_type"] = spec["return_type"]
    if spec.get("compare"):
        meta["compare"] = spec["compare"]
    meta["tests"] = tests
    meta["solutions"] = spec["solutions"]
    folder = os.path.join(SEED_DIR, spec["slug"])
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "problem.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return len(tests)


def sol(name, time, space, explanation, code):
    return {"name": name, "time": time, "space": space, "explanation": explanation, "code": code.strip("\n") + "\n"}
