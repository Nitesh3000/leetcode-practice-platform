"""Lessons: file validation, API, progress, and that the page scripts agree with the validator."""
import copy
import json
import os
import re
import subprocess
import sys

import pytest

from conftest import REPO, load_server, post

sys.path.insert(0, os.path.join(REPO, "app"))  # the lesson folder learn/ would otherwise shadow app/learn.py

LESSON = {
    "title": "Sample lesson", "track": "Design fundamentals", "kind": "concept", "level": "Starter", "summary": "A test lesson.",
    "blocks": [
        {"type": "text", "heading": "Idea", "body": "One **bold** idea with `code`."},
        {"type": "diagram", "nodes": [{"id": "a", "kind": "client", "label": "Client", "x": 100, "y": 100}, {"id": "b", "kind": "service", "label": "Service", "x": 300, "y": 100}],
         "edges": [{"id": "e", "from": "a", "to": "b"}],
         "steps": [{"title": "One", "text": "First.", "nodes": ["a"]}, {"title": "Two", "text": "Second.", "nodes": ["b"], "edges": ["e"], "flow": ["e"]}]},
        {"type": "calc", "inputs": [{"id": "n", "label": "N", "value": 3}], "outputs": [{"label": "Double", "formula": "n * 2"}]},
    ],
}


def lessons_on_disk():
    d = os.path.join(REPO, "learn")
    return sorted(f for f in os.listdir(d) if f.endswith(".json")) if os.path.isdir(d) else []


@pytest.fixture
def lrn(tmp_path):
    srv = load_server(tmp_path, auth=False)
    import learn
    os.makedirs(os.path.join(srv.problems.ROOT, "learn"), exist_ok=True)
    return srv, learn, srv.app.test_client()


def put(srv, slug, data):
    with open(os.path.join(srv.problems.ROOT, "learn", slug + ".json"), "w", encoding="utf-8") as f:
        json.dump(data, f)


def test_every_shipped_lesson_is_valid():
    import learn
    bad = []
    for f in lessons_on_disk():
        with open(os.path.join(REPO, "learn", f), encoding="utf-8") as fh:
            err = learn.validate(f[:-5], json.load(fh))
        if err:
            bad.append(err)
    assert not bad, "\n".join(bad)


def test_widget_names_match_the_page_script():
    import learn
    js = "".join(open(os.path.join(REPO, "app", "static", n), encoding="utf-8").read() for n in ("widgets.js", "widgets_ai.js", "widgets_more.js"))
    registered = set(re.findall(r'Widgets\.register\("([a-z-]+)"', js))
    assert registered == set(learn.WIDGETS)


def test_calculator_script():
    r = subprocess.run(["node", os.path.join(REPO, "tests", "sd_calc.js")], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stdout + r.stderr


def test_list_get_and_unknown(lrn):
    srv, learn, c = lrn
    put(srv, "sample", LESSON)
    assert learn.init() == (1, 0, [])
    rows = c.get("/api/learn").get_json()
    assert [r["slug"] for r in rows] == ["sample"] and rows[0]["status"] == "todo"
    d = c.get("/api/learn/sample").get_json()
    assert d["title"] == "Sample lesson" and d["progress"]["status"] == "todo" and len(d["blocks"]) == 3
    assert c.get("/api/learn/nope").status_code == 404
    assert c.get("/api/learn/..%2Fetc").status_code == 404


def test_edited_file_is_picked_up(lrn):
    srv, learn, c = lrn
    put(srv, "sample", LESSON)
    learn.init()
    d = copy.deepcopy(LESSON); d["title"] = "Renamed"
    put(srv, "sample", d)
    assert learn.init()[:2] == (0, 1)
    assert c.get("/api/learn/sample").get_json()["title"] == "Renamed"


def test_progress_and_notes_round_trip(lrn):
    srv, learn, c = lrn
    put(srv, "sample", LESSON); learn.init()
    assert post(c, "/api/learn/sample/progress", {"status": "studying"}, "put").status_code == 200
    assert post(c, "/api/learn/sample/progress", {"notes": "remember <b>this</b>"}, "put").status_code == 200
    d = c.get("/api/learn/sample").get_json()
    assert d["progress"] == {"status": "studying", "notes": "remember <b>this</b>"} or (d["progress"]["status"] == "studying" and d["progress"]["notes"].startswith("remember"))
    assert c.get("/api/learn").get_json()[0]["status"] == "studying"
    assert post(c, "/api/learn/sample/progress", {"status": "bogus"}, "put").status_code == 400
    assert post(c, "/api/learn/sample/progress", {"notes": "x" * 20001}, "put").status_code in (400, 413)
    assert post(c, "/api/learn/missing/progress", {"status": "todo"}, "put").status_code == 404


def test_progress_is_in_the_export(lrn):
    srv, learn, c = lrn
    put(srv, "sample", LESSON); learn.init()
    post(c, "/api/learn/sample/progress", {"status": "confident"}, "put")
    assert "learn_progress" in json.dumps(c.get("/api/export").get_json())


def test_learn_needs_login_in_auth_mode(tmp_path):
    c = load_server(tmp_path, auth=True).app.test_client()
    assert c.get("/api/learn").status_code == 401
    assert c.get("/api/learn/x").status_code == 401
    assert post(c, "/api/learn/x/progress", {"status": "todo"}, "put").status_code == 401


def mutate(fn):
    d = copy.deepcopy(LESSON); fn(d); return d


@pytest.mark.parametrize("name,fn", [
    ("unknown track", lambda d: d.update(track="Nope")),
    ("no visual", lambda d: d.update(blocks=[d["blocks"][0]])),
    ("bad block type", lambda d: d["blocks"].append({"type": "script", "body": "x"})),
    ("node never shown", lambda d: d["blocks"][1]["steps"][1].update(nodes=[])),
    ("edge never shown", lambda d: d["blocks"][1]["steps"][1].update(edges=[], flow=[])),
    ("edge to unknown node", lambda d: d["blocks"][1]["edges"][0].update(to="zz")),
    ("overlapping nodes", lambda d: d["blocks"][1]["nodes"][1].update(x=120)),
    ("label too long", lambda d: d["blocks"][1]["nodes"][0].update(label="x" * 16)),
    ("formula with code", lambda d: d["blocks"][2]["outputs"][0].update(formula="n; alert(1)")),
    ("formula with unknown name", lambda d: d["blocks"][2]["outputs"][0].update(formula="m * 2")),
    ("unknown widget", lambda d: d["blocks"].append({"type": "widget", "name": "nope"})),
    ("table row width", lambda d: d["blocks"].append({"type": "table", "columns": ["a", "b"], "rows": [["x"]]})),
])
def test_invalid_lessons_are_rejected(name, fn):
    import learn
    assert learn.validate("sample", mutate(fn)), name


def test_bad_file_does_not_stop_the_good_ones(lrn):
    srv, learn, c = lrn
    put(srv, "good", LESSON)
    with open(os.path.join(srv.problems.ROOT, "learn", "broken.json"), "w") as f:
        f.write("{not json")
    a, u, errs = learn.init()
    assert a == 1 and len(errs) == 1
    assert [r["slug"] for r in c.get("/api/learn").get_json()] == ["good"]
