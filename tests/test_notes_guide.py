"""Study notes that appear on the Notes tab once a problem is solved."""
import os
import sys

from conftest import GOOD_TWO_SUM, REPO, post

sys.path.insert(0, os.path.join(REPO, "app"))
import notes_guide  # noqa: E402


def test_guide_is_locked_until_solved_then_complete(local):
    r = local.get("/api/problems/0001-two-sum/guide")
    assert r.status_code == 403
    run = post(local, "/api/problems/0001-two-sum/run", {"code": GOOD_TWO_SUM}).get_json()
    assert run["newly_solved"] is True
    g = local.get("/api/problems/0001-two-sum/guide").get_json()
    assert "seen" in g["yours"]["code"] or "d[x]" in g["yours"]["code"]  # the accepted code, not a reference solution
    assert g["yours"]["time"] == "O(n)"
    assert g["approaches"] and g["optimize"] and g["interview"] and g["followups"]
    assert all(f["q"] and f["a"] for f in g["followups"])


def test_guide_for_sql_problem(local):
    sols = local.get("/api/problems/0175-combine-two-tables/solutions").get_json()
    run = post(local, "/api/problems/0175-combine-two-tables/run", {"code": sols[-1]["code"]})
    # SQL runs in the browser on a local server, so the guide stays locked here; the builder itself must still work
    assert run.status_code in (200, 400, 403, 404)
    meta = {"solutions": sols, "function": None, "style": "sql"}
    out = notes_guide.build(meta, sols[-1]["code"], ["join"], "sql")
    assert out["yours"]["sql"] and out["interview"] and out["followups"] and out["optimize"]


def test_estimates():
    nested = "class S:\n    def f(self, a):\n        for i in range(len(a)):\n            for j in range(i):\n                pass\n        return 0\n"
    assert notes_guide.estimate(nested, "f")[0] == "O(n^2)"
    srt = "class S:\n    def f(self, a):\n        a.sort()\n        return a[0]\n"
    assert notes_guide.estimate(srt, "f")[0] == "O(n log n)"
    rec = "class S:\n    def f(self, n):\n        return self.f(n - 1) + self.f(n - 2) if n > 1 else n\n"
    assert notes_guide.estimate(rec, "f")[0].startswith("O(?")
    assert notes_guide.estimate("def f(:", "f") is None


def test_rank_orders_complexities():
    r = notes_guide.rank
    assert r("O(1)") < r("O(log n)") < r("O(n)") < r("O(n log n)") < r("O(n^2)") < r("O(n^3)") < r("O(2^n)")
    assert r("O(V+E)") == r("O(n)")
