"""Fixtures: a fresh copy of the server per test, pointed at temp data folders so the real data is never touched."""
import importlib
import os
import shutil
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = os.path.join(REPO, "seed")
SAMPLE = ["0001-two-sum", "0175-combine-two-tables"]  # one Python problem, one SQL problem
GOOD_TWO_SUM = ("class Solution:\n    def twoSum(self, nums, target):\n        d = {}\n"
                "        for i, x in enumerate(nums):\n            if target - x in d:\n"
                "                return [d[target - x], i]\n            d[x] = i\n")
JSON = {"Content-Type": "application/json"}


def load_server(tmp_path, auth):
    root = tmp_path / "root"
    for slug in SAMPLE:
        shutil.copytree(os.path.join(SEED, slug), root / slug)
    data = tmp_path / "data"
    env = {"LC_ROOT": str(root), "LC_DATA": str(data), "LC_DB": str(data / "lcapp.db")}
    if auth:
        env["LC_AUTH"] = "1"
    for k in ("LC_AUTH", "LC_HOSTED"):
        os.environ.pop(k, None)
    os.environ.update(env)
    app_dir = os.path.join(REPO, "app")
    if app_dir not in sys.path:
        sys.path.insert(0, app_dir)
    for m in ("server", "store", "auth", "problems", "learn"):
        sys.modules.pop(m, None)
    server = importlib.import_module("server")
    server.app.config["TESTING"] = False  # keep real error handlers so 500s show up as 500s
    return server


@pytest.fixture
def local(tmp_path):
    return load_server(tmp_path, auth=False).app.test_client()


@pytest.fixture
def authed(tmp_path):
    return load_server(tmp_path, auth=True).app.test_client()


def post(c, url, data=None, method="post"):
    return getattr(c, method)(url, json=data if data is not None else {}, headers=JSON)


@pytest.fixture
def make_user():
    """Register a user on a client (which also logs it in)."""
    def make(client, name="alice", password="correct-horse-1"):
        r = post(client, "/api/register", {"username": name, "password": password})
        assert r.status_code == 200, r.get_json()
        return password
    return make
