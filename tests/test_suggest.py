"""'Practice next' suggestions: engine rules and the API endpoint."""
import os
import sys

from conftest import GOOD_TWO_SUM, REPO, post

sys.path.insert(0, os.path.join(REPO, "app"))
import suggest as S  # noqa: E402


def P(n, tags, diff="Easy", status="todo", lab=None):
    return {"slug": "p%d" % n, "title": "P%d" % n, "pid": str(n), "number": n, "difficulty": diff, "tags": tags,
            "status": status, "has_tests": True, "lab": lab}


def test_new_learner_gets_easy_starters():
    items = [P(1, ["array"], "Hard"), P(2, ["array"], "Easy"), P(3, ["dp"], "Medium"), P(4, ["dp"], "Easy")]
    out = S.suggest(items, {})
    assert [s["slug"] for s in out][:2] == ["p2", "p4"]
    assert all(s["kind"] == "starter" for s in out)


def test_continue_comes_first_with_fail_count():
    items = [P(1, ["a"], status="attempted"), P(2, ["a"]), P(3, ["b"], "Easy")]
    out = S.suggest(items, {"p1": {"n": 3, "fails": 2, "last": "2026-01-01T00:00:00"}})
    assert out[0]["slug"] == "p1" and out[0]["kind"] == "continue" and "2 failed" in out[0]["reason"]


def test_weak_topic_gets_a_fresh_easier_problem():
    items = [P(1, ["graph"], "Medium", "attempted"), P(2, ["graph"], "Hard"), P(3, ["graph"], "Easy"),
             P(4, ["dp"], "Easy", "solved"), P(5, ["dp"], "Easy")]
    out = S.suggest(items, {"p1": {"n": 2, "fails": 2, "last": "x"}})
    weak = [s for s in out if s["kind"] == "topic"]
    assert weak and weak[0]["slug"] == "p3" and weak[0]["tag"] == "graph"


def test_level_up_after_two_easy_solved():
    items = [P(1, ["tree"], status="solved"), P(2, ["tree"], status="solved"), P(3, ["tree"], "Medium"),
             P(4, ["tree"], "Hard")]
    out = S.suggest(items, {})
    up = [s for s in out if s["kind"] == "level-up"]
    assert up and up[0]["slug"] == "p3" and "Medium" in up[0]["reason"]


def test_solved_and_untested_problems_never_suggested():
    items = [P(1, ["a"], status="solved"), dict(P(2, ["a"]), has_tests=False), P(3, ["a"])]
    assert [s["slug"] for s in S.suggest(items, {})] == ["p3"]


def test_roadmap_order_and_no_duplicates_and_limit():
    items = [P(i, ["t%d" % (i % 3)], lab={"week": 1 + i % 4, "star": i % 2 == 0}) for i in range(1, 40)]
    out = S.suggest(items, {}, limit=5)
    slugs = [s["slug"] for s in out]
    assert len(slugs) == len(set(slugs)) <= 5
    assert out[0]["kind"] == "roadmap" and "week 1" in out[0]["reason"]


def test_nothing_left_returns_empty():
    assert S.suggest([P(1, ["a"], status="solved")], {}) == []
    assert S.suggest([], {}) == []


def test_endpoint_reacts_to_failed_attempt(local):
    first = local.get("/api/suggestions").get_json()
    assert first and first[0]["slug"] in ("0001-two-sum", "0175-combine-two-tables")
    wrong = "class Solution:\n    def twoSum(self, nums, target):\n        return []\n"
    post(local, "/api/problems/0001-two-sum/run", {"code": wrong})
    out = local.get("/api/suggestions").get_json()
    assert out[0]["slug"] == "0001-two-sum" and out[0]["kind"] == "continue"
    post(local, "/api/problems/0001-two-sum/run", {"code": GOOD_TWO_SUM})
    assert all(s["slug"] != "0001-two-sum" for s in local.get("/api/suggestions").get_json())


def test_endpoint_requires_login(authed):
    assert authed.get("/api/suggestions").status_code == 401


def test_bonus_week_zero_comes_last():
    items = [P(1, ["a"], "Hard", lab={"week": 0, "star": True}), P(2, ["a"], "Easy", lab={"week": 1, "star": False}),
             P(3, ["a"], "Easy", lab={"week": 2, "star": False})]
    out = S.suggest(items, {})
    assert [s["slug"] for s in out] == ["p2", "p3", "p1"]
    assert "bonus" in out[-1]["reason"].lower()
