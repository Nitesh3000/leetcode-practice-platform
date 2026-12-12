"""Problems live in the database (problems.db); folders are only the authoring source."""
import json
import os
import shutil

from conftest import GOOD_TWO_SUM, SEED, load_server, post


def test_problems_are_rows_in_the_catalog(tmp_path):
    srv = load_server(tmp_path, auth=False)
    import sqlite3
    con = sqlite3.connect(srv.problems.CATALOG_DB)
    n = con.execute("SELECT COUNT(*) FROM problems").fetchone()[0]
    assert n == 2
    row = con.execute("SELECT title, style, tests FROM problems WHERE slug='0001-two-sum'").fetchone()
    assert row[0] == "Two Sum" and row[1] == "solution" and len(json.loads(row[2])) > 10


def test_app_reads_from_database_not_folders(tmp_path):
    srv = load_server(tmp_path, auth=False)
    c = srv.app.test_client()
    shutil.rmtree(tmp_path / "root" / "0001-two-sum")  # folders are not needed once loaded
    r = c.get("/api/problems/0001-two-sum")
    assert r.status_code == 200 and r.get_json()["title"] == "Two Sum"
    assert post(c, "/api/problems/0001-two-sum/run", {"code": GOOD_TWO_SUM}).get_json()["verdict"] == "Accepted"


def test_created_problem_is_a_row_and_writes_no_folder(tmp_path):
    srv = load_server(tmp_path, auth=False)
    c = srv.app.test_client()
    before = set(os.listdir(tmp_path / "root"))
    r = post(c, "/api/problems", {"title": "Db Only", "function": "f"})
    assert r.status_code == 200
    slug = r.get_json()["slug"]
    assert set(os.listdir(tmp_path / "root")) == before
    assert c.get("/api/problems/" + slug).status_code == 200
    assert slug in [p["slug"] for p in c.get("/api/problems").get_json()]


def test_saved_code_is_in_the_database_not_solution_py(tmp_path):
    srv = load_server(tmp_path, auth=False)
    c = srv.app.test_client()
    post(c, "/api/problems/0001-two-sum/code", {"code": "# mine\n" + GOOD_TWO_SUM}, "put")
    assert not (tmp_path / "root" / "0001-two-sum" / "solution.py").exists()
    assert c.get("/api/problems/0001-two-sum").get_json()["code"].startswith("# mine")


def test_old_solution_py_is_still_read(tmp_path):
    srv = load_server(tmp_path, auth=False)
    (tmp_path / "root" / "0001-two-sum" / "solution.py").write_text("# from an older version\n", encoding="utf-8")
    assert srv.app.test_client().get("/api/problems/0001-two-sum").get_json()["code"].startswith("# from an older")


def test_sync_adds_edits_and_respects_user_problems(tmp_path):
    srv = load_server(tmp_path, auth=False)
    c = srv.app.test_client()
    P = srv.problems
    # a new folder appears
    shutil.copytree(os.path.join(SEED, "0001-two-sum"), tmp_path / "root" / "0002-copy-of-two-sum")
    assert P.init() == (1, 0)
    assert c.get("/api/problems/0002-copy-of-two-sum").status_code == 200
    assert P.init() == (0, 0)  # nothing changed
    # an edited file is picked up
    f = tmp_path / "root" / "0002-copy-of-two-sum" / "problem.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    d["title"] = "Edited Title"
    f.write_text(json.dumps(d), encoding="utf-8")
    assert P.init() == (0, 1)
    assert c.get("/api/problems/0002-copy-of-two-sum").get_json()["title"] == "Edited Title"
    # a problem created in the app is never overwritten by a folder of the same name
    slug = post(c, "/api/problems", {"title": "Mine Only", "function": "f"}).get_json()["slug"]
    os.makedirs(tmp_path / "root" / slug)
    (tmp_path / "root" / slug / "problem.json").write_text(json.dumps({"title": "Intruder"}), encoding="utf-8")
    P.init(force=True)
    assert c.get("/api/problems/" + slug).get_json()["title"] == "Mine Only"


def test_second_process_sees_changes(tmp_path):
    """Another worker adds a problem; this one notices through the catalog revision."""
    srv = load_server(tmp_path, auth=False)
    c = srv.app.test_client()
    assert c.get("/api/problems/cu-late").status_code == 404
    srv.problems._TTL = 0  # look at the shared revision on every read
    other = srv.problems._catalog
    with other() as con:  # simulate a write made by a different process
        srv.problems._save(con, srv.problems._row_values("cu-late", {"title": "Late", "style": "solution", "function": "f"}, "user"))
        srv.problems._bump(con)
    assert c.get("/api/problems/cu-late").status_code == 200


def test_reading_every_problem_is_fast(tmp_path):
    """Pages read every problem; that must come from memory, not a database round trip per problem."""
    import time
    srv = load_server(tmp_path, auth=False)
    P = srv.problems
    P.load_meta("0001-two-sum")
    t = time.perf_counter()
    for _ in range(300):
        for slug in P.list_slugs():
            P.load_meta(slug)
    assert time.perf_counter() - t < 3.0
