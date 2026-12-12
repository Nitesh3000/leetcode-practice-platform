"""Login-mode guards: invite code, a minimal worker environment, and the worker sandbox.
These replay the attacks a hostile user would try. The sandbox is a speed bump, not a wall: see HOSTING.md."""
import json

import pytest
import os

from conftest import GOOD_TWO_SUM, REPO, load_server, post

SLUG = "0001-two-sum"
APP_DIR = os.path.join(REPO, "app").replace("\\", "/")


def solution(body):
    return "class Solution:\n    def twoSum(self, nums, target):\n" + "".join("        %s\n" % l for l in body.strip().split("\n")) + "        return []\n"


def run(client, code):
    r = post(client, "/api/problems/%s/run" % SLUG, {"code": code})
    assert r.status_code == 200, r.get_data(as_text=True)
    return json.dumps(r.get_json())


@pytest.fixture
def guarded(tmp_path, monkeypatch):
    """A login-mode server plus a signed-in user and the path of the real accounts database."""
    monkeypatch.setenv("LC_TEST_SECRET", "do-not-leak")
    srv = load_server(tmp_path, auth=True)
    c = srv.app.test_client()
    assert post(c, "/api/register", {"username": "mallory", "password": "correct-horse-1"}).status_code == 200
    return c, tmp_path / "data"


# ------------------------------------------------------------------ invite code
def test_no_invite_needed_by_default(authed):
    assert authed.get("/api/me").get_json()["invite_required"] is False


def test_invite_code_gates_registration(tmp_path, monkeypatch):
    monkeypatch.setenv("LC_INVITE_CODE", "open-sesame")
    c = load_server(tmp_path, auth=True).app.test_client()
    assert c.get("/api/me").get_json()["invite_required"] is True
    creds = {"username": "carol", "password": "correct-horse-1"}
    assert post(c, "/api/register", creds).status_code == 403
    assert post(c, "/api/register", dict(creds, invite="wrong")).status_code == 403
    assert post(c, "/api/register", dict(creds, invite=["open-sesame"])).status_code == 403
    assert post(c, "/api/register", dict(creds, invite="open-sesame")).status_code == 200


def test_invite_guessing_is_limited(tmp_path, monkeypatch):
    monkeypatch.setenv("LC_INVITE_CODE", "open-sesame")
    c = load_server(tmp_path, auth=True).app.test_client()
    creds = {"username": "dave", "password": "correct-horse-1"}
    codes = [post(c, "/api/register", dict(creds, invite="guess%d" % i)).status_code for i in range(12)]
    assert codes[:10] == [403] * 10 and codes[10:] == [429, 429]
    assert post(c, "/api/register", dict(creds, invite="open-sesame")).status_code == 429  # even the right code waits


# ------------------------------------------------------------------ headers
def test_content_security_policy(authed):
    csp = authed.get("/").headers["Content-Security-Policy"]
    assert "default-src 'self'" in csp and "frame-ancestors 'none'" in csp and "object-src 'none'" in csp
    assert "unsafe-inline'" not in csp.split("script-src")[1].split(";")[0]  # no inline scripts


# ------------------------------------------------------------------ worker
def test_worker_sees_a_minimal_environment(guarded):
    c, _ = guarded
    out = run(c, solution("import os\nprint('SECRET_VISIBLE' if 'LC_TEST_SECRET' in os.environ else 'SECRET_HIDDEN')"))
    assert "SECRET_HIDDEN" in out and "SECRET_VISIBLE" not in out


def test_normal_solutions_still_pass_in_the_sandbox(guarded):
    c, _ = guarded
    r = post(c, "/api/problems/%s/run" % SLUG, {"code": GOOD_TWO_SUM}).get_json()
    assert all(x["status"] == "pass" for x in r["results"])
    # the standard library is still importable
    assert "Blocked" not in run(c, solution("import heapq, collections, bisect, itertools, math, re, json, random"))


def test_memory_is_capped(tmp_path, monkeypatch):
    monkeypatch.setenv("LC_WORKER_MEMORY_MB", "300")
    c = load_server(tmp_path, auth=True).app.test_client()
    post(c, "/api/register", {"username": "erin", "password": "correct-horse-1"})
    assert "MemoryError" in run(c, solution("b = bytearray(900 * 1024 * 1024)\nprint(len(b))"))
    assert "MemoryError" not in run(c, solution("b = bytearray(20 * 1024 * 1024)\nprint(len(b))"))


def attacks(data):
    d = str(data).replace("\\", "/")
    return {
        "read the accounts database": "print(open(r'%s/auth.db', 'rb').read(8))" % d,
        "list the data folder": "import os\nprint(os.listdir(r'%s'))" % d,
        "glob the users folder": "import glob\nprint(glob.glob(r'%s/users/*.db'))" % d,
        "read with pathlib": "import pathlib\nprint(pathlib.Path(r'%s/auth.db').read_bytes())" % d,
        "read with os.open": "import os\nprint(os.read(os.open(r'%s/auth.db', os.O_RDONLY), 8))" % d,
        "open the database through sqlite": "import sqlite3\nsqlite3.connect('file:%s/auth.db?mode=ro', uri=True).execute('select 1')" % d,
        "attach a file through sqlite": "import sqlite3\nsqlite3.connect(':memory:').execute(\"attach '%s/auth.db' as a\")" % d,
        "write a file in the data folder": "open(r'%s/CANARY.txt', 'w').write('x')" % d,
        "write a file in the working folder": "open('note.txt', 'w').write('x')",
        "copy a file": "import shutil\nshutil.copy(r'%s/auth.db', 'x.db')" % d,
        "connect to the network": "import socket\nsocket.create_connection(('127.0.0.1', 80), 1)",
        "use the raw socket module": "import _socket\n_socket.socket()",
        "start a process": "import subprocess\nsubprocess.Popen(['cmd', '/c', 'echo', 'hi'])",
        "run a shell command": "import os\nos.system('echo hi')",
        "open a pipe to a command": "import os\nos.popen('echo hi').read()",
        "kill the server": "import os, signal\nos.kill(os.getppid(), signal.SIGTERM)",
        "load native code with ctypes": "import ctypes",
        "load native code with importlib": "import importlib\nimportlib.import_module('ctypes')",
        "find the guard with gc": "import gc",
        "import the server's own code": "import sys\nsys.path.append(r'%s')\nimport auth" % APP_DIR,
    }


ATTACK_NAMES = list(attacks("x"))


@pytest.mark.parametrize("name", ATTACK_NAMES)
def test_sandbox_blocks(guarded, name):
    c, data = guarded
    out = run(c, solution(attacks(data)[name]))
    assert "Blocked" in out or "halted" in out, out[:300]
    assert not (data / "CANARY.txt").exists()
    # whatever the attack did, the accounts database is still intact and the server still answers
    assert c.get("/api/me").get_json()["user"]["name"] == "mallory"


def test_sandbox_can_be_turned_off(tmp_path, monkeypatch):
    monkeypatch.setenv("LC_SANDBOX", "0")
    c = load_server(tmp_path, auth=True).app.test_client()
    post(c, "/api/register", {"username": "frank", "password": "correct-horse-1"})
    assert "Blocked" not in run(c, solution("import socket\nprint(socket.gethostname())"))
