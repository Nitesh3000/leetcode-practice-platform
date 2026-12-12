"""Download-my-data export."""
from conftest import GOOD_TWO_SUM, post


def test_export_contains_my_data(local):
    post(local, "/api/problems/0001-two-sum/notes", {"notes": "export-me"}, "put")
    post(local, "/api/problems/0001-two-sum/run", {"code": GOOD_TWO_SUM})
    r = local.get("/api/export")
    assert r.status_code == 200 and "attachment" in r.headers["Content-Disposition"]
    d = r.get_json()
    assert any(p["notes"] == "export-me" for p in d["progress"])
    assert d["attempts"] and "code" in d["attempts"][0]


def test_export_needs_login_and_is_per_user(authed, make_user):
    assert authed.get("/api/export").status_code == 401
    make_user(authed, "exporter1")
    post(authed, "/api/problems/0001-two-sum/notes", {"notes": "mine-only"}, "put")
    d = authed.get("/api/export").get_json()
    assert d["user"] == "exporter1" and any(p["notes"] == "mine-only" for p in d["progress"])


def test_stdin_exit_status(local):
    r = post(local, "/api/problems", {"title": "Echo One", "style": "stdin", "tests": [{"input": "1\n", "expected": "1\n"}]})
    assert r.status_code == 200, r.get_data(as_text=True)
    slug = r.get_json()["slug"]
    ok = post(local, "/api/problems/%s/run" % slug, {"code": "import sys\nprint(input())\nsys.exit(0)\n"}).get_json()
    assert ok["verdict"] == "Accepted", ok
    bad = post(local, "/api/problems/%s/run" % slug, {"code": "import sys\nprint(input())\nsys.exit(3)\n"}).get_json()
    assert bad["verdict"] == "Runtime Error", bad


def test_pattern_matching_refinements():
    import importlib
    import sys
    sys.modules.pop("server", None)
    srv = importlib.import_module("server")
    tree = {"id": "tree-dfs", "tags": ["tree", "binary-tree", "binary-search-tree", "depth-first-search"]}
    graph = {"id": "graph", "tags": ["graph", "union-find", "topological-sort", "matrix"]}
    assert srv._fits_pattern(tree, {"tree", "binary-tree"})
    assert not srv._fits_pattern(tree, {"depth-first-search", "graph"})  # provinces-style graph problem
    assert srv._fits_pattern(graph, {"depth-first-search", "graph"})
    assert not srv._fits_pattern(graph, {"matrix", "array"})  # spiral matrix
    assert srv._fits_pattern(graph, {"matrix", "breadth-first-search"})  # islands / shortest path in a grid
