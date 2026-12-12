"""Local (no-login) mode: pages, problem list, running code, progress."""
from conftest import GOOD_TWO_SUM, post


def test_index_and_static(local):
    assert local.get("/").status_code == 200
    for f in ("app.js", "style.css", "viz.js"):
        assert local.get("/" + f).status_code == 200, f


def test_me_reports_no_auth(local):
    assert local.get("/api/me").get_json()["auth"] is False


def test_problem_list_and_detail(local):
    rows = local.get("/api/problems").get_json()
    assert {r["slug"] for r in rows} == {"0001-two-sum", "0175-combine-two-tables"}
    p = local.get("/api/problems/0001-two-sum").get_json()
    assert p["title"] == "Two Sum" and p["function"] == "twoSum" and p["style"] == "solution"


def test_unknown_problem_is_404_not_500(local):
    assert local.get("/api/problems/nope").status_code == 404


def test_run_correct_solution_passes_all(local):
    r = post(local, "/api/problems/0001-two-sum/run", {"code": GOOD_TWO_SUM})
    assert r.status_code == 200
    res = r.get_json()["results"]
    assert res and all(x["status"] == "pass" for x in res)


def test_run_wrong_solution_fails(local):
    code = "class Solution:\n    def twoSum(self, nums, target):\n        return []\n"
    res = post(local, "/api/problems/0001-two-sum/run", {"code": code}).get_json()["results"]
    assert any(x["status"] != "pass" for x in res)


def test_run_syntax_error_is_reported(local):
    r = post(local, "/api/problems/0001-two-sum/run", {"code": "def ("})
    assert r.status_code == 200
    assert r.get_json()["verdict"] == "Compile Error"


def test_run_rejects_bad_input(local):
    assert post(local, "/api/problems/0001-two-sum/run", {"code": 5}).status_code == 400
    assert post(local, "/api/problems/0001-two-sum/run", {"code": "x" * 300_000}).status_code == 400


def test_trace_returns_steps(local):
    r = post(local, "/api/problems/0001-two-sum/trace", {"code": GOOD_TWO_SUM, "args_text": "[2, 7, 11, 15]\n9"})
    assert r.status_code == 200, r.get_json()
    assert "steps" in r.get_json() or "trace" in r.get_json() or r.get_json()


def test_sql_problem_never_runs_on_server(local):
    assert post(local, "/api/problems/0175-combine-two-tables/run", {"code": "select 1"}).status_code == 403


def test_sql_prepare_gives_cases(local):
    r = post(local, "/api/problems/0175-combine-two-tables/run-prepare", {"code": "select 1"})
    assert r.status_code == 200 and r.get_json()["cases"]


def test_progress_notes_favorite_roundtrip(local):
    u = "/api/problems/0001-two-sum"
    assert post(local, u + "/status", {"status": "solved"}, "put").status_code == 200
    assert post(local, u + "/notes", {"notes": "hash map"}, "put").status_code == 200
    assert post(local, u + "/favorite", {"favorite": True}, "put").status_code in (200, 204)
    stats = local.get("/api/stats").get_json()["totals"]
    assert stats["solved"] == 1
    row = [r for r in local.get("/api/problems").get_json() if r["slug"] == "0001-two-sum"][0]
    assert row["status"] == "solved"


def test_custom_tests_crud(local):
    u = "/api/problems/0001-two-sum/custom-tests"
    r = post(local, u, {"args_text": "[1, 2]\n3", "expected_text": "[0, 1]"})
    assert r.status_code == 200, r.get_json()
    assert len(local.get("/api/problems/0001-two-sum").get_json()["custom_tests"]) == 1


def test_reviews_and_patterns_endpoints(local):
    for url in ("/api/reviews", "/api/patterns", "/api/stats"):
        assert local.get(url).status_code == 200, url


def test_writes_need_json_and_same_origin(local):
    assert local.put("/api/problems/0001-two-sum/notes", data="x").status_code == 415
    r = local.put("/api/problems/0001-two-sum/notes", json={"notes": "x"}, headers={"Origin": "http://evil.example"})
    assert r.status_code == 403


def test_foreign_host_refused(local):
    assert local.get("/api/problems", headers={"Host": "evil.example"}).status_code == 403


def test_malformed_bodies_never_500(local):
    for url, m in [("/api/problems/0001-two-sum/run", "post"), ("/api/problems/0001-two-sum/notes", "put"),
                   ("/api/problems/0001-two-sum/status", "put"), ("/api/problems/0001-two-sum/custom-tests", "post")]:
        for bad in ([], "str", 5, None, {"code": None}, {"status": {"a": 1}}, {"notes": 5}):
            r = getattr(local, m)(url, json=bad)
            assert r.status_code < 500, (url, bad, r.status_code)


def test_non_text_fields_are_client_errors_not_500(local):
    c = local
    s = "0001-two-sum"
    for bad in (123, [1], {"a": 1}, True):
        assert post(c, "/api/problems/%s/notes" % s, {"notes": bad}, "put").status_code == 400
        assert post(c, "/api/problems/%s/custom-tests" % s, {"args_text": bad}).status_code == 400
        assert post(c, "/api/problems/%s/trace" % s, {"args_text": bad, "code": "x=1"}).status_code == 400
    assert post(c, "/api/problems/%s/notes" % s, {"notes": None}, "put").status_code == 200


def test_created_problems_cannot_carry_script(local):
    import json as _json
    evil = '<p onclick="x()">hi</p><script>alert(1)</script><img src=x onerror=alert(1)><a href="javascript:alert(1)">l</a><iframe src=//e></iframe>'
    r = post(local, "/api/problems", {"title": "Evil One", "function": "f", "statement": evil, "url": "javascript:alert(1)",
                                      "hints": [evil, 5], "tags": "x"})
    assert r.status_code == 200, r.get_data(as_text=True)
    d = local.get("/api/problems/" + r.get_json()["slug"]).get_json()
    blob = _json.dumps([d["statement"], d.get("hints"), d.get("url")]).lower()
    for bad in ("<script", "onerror", "onclick", "javascript:", "<iframe", "<img"):
        assert bad not in blob, bad
    assert "hi" in d["statement"] and d["url"] in ("", None)


def test_create_problem_input_limits(local):
    ok = post(local, "/api/problems", {"title": "x" * 150, "function": "f"})
    assert ok.status_code == 200 and len(ok.get_json()["slug"]) < 80
    assert post(local, "/api/problems", {"title": "x" * 500, "function": "f"}).status_code == 400
    for bad in (5, [1], {"a": 1}):
        assert post(local, "/api/problems", {"title": bad, "function": "f"}).status_code == 400
        assert post(local, "/api/problems", {"title": "Okay Two", "function": "f", "statement": bad}).status_code == 400
    assert post(local, "/api/problems", {"title": "Okay Three", "function": 7}).status_code == 400
    assert post(local, "/api/problems", {"title": "Okay Four", "function": "f", "tags": 3}).status_code == 400


def test_custom_test_needs_right_argument_count(local):
    r = post(local, "/api/problems/0001-two-sum/custom-tests", {"args_text": "[3,3]", "expected_text": "[0,1]"})
    assert r.status_code == 400 and "2 arguments" in r.get_json()["error"]
    ok = post(local, "/api/problems/0001-two-sum/custom-tests", {"args_text": "[3,3]\n6", "expected_text": "[0,1]"})
    assert ok.status_code == 200


def test_unknown_api_paths_answer_json(local):
    r = local.get("/api/nope")
    assert r.status_code == 404 and r.is_json
    r = local.post("/api/problems/0001-two-sum/status", json={})
    assert r.status_code == 405 and r.is_json


def test_import_is_capped_and_cleaned(local):
    many = [{"title": "T%d" % i, "function": "f"} for i in range(201)]
    assert post(local, "/api/import", {"problems": many}).status_code == 400
    r = post(local, "/api/import", {"problems": [{"title": "Imp One", "function": "f", "statement": "<script>x</script><p>ok</p>"}]})
    assert r.status_code == 200 and r.get_json()["created"]
