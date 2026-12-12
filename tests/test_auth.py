"""Login mode: registration, login, logout, per-user data isolation, throttling."""
import pytest
from conftest import post


def test_me_before_login(authed):
    d = authed.get("/api/me").get_json()
    assert d["auth"] is True and d["user"] is None


def test_api_requires_login(authed):
    assert authed.get("/api/problems").status_code == 401
    assert authed.get("/api/stats").status_code == 401
    assert authed.get("/").status_code == 200  # the page itself is public


def test_register_logs_in(authed, make_user):
    make_user(authed)
    assert authed.get("/api/me").get_json()["user"]["name"] == "alice"
    assert authed.get("/api/problems").status_code == 200


@pytest.mark.parametrize("name,pw", [("ab", "longenough1"), ("has space", "longenough1"), ("ok_name", "short"),
                                     ("x" * 40, "longenough1"), ("ok_name", "p" * 201)])
def test_register_validation(authed, name, pw):
    assert post(authed, "/api/register", {"username": name, "password": pw}).status_code == 400


def test_register_bad_types_never_500(authed):
    for bad in ({}, {"username": 5, "password": 5}, {"username": None}, {"username": ["a"], "password": {}}):
        assert post(authed, "/api/register", bad).status_code in (400, 429)


def test_duplicate_username_case_insensitive(authed, make_user):
    make_user(authed, "Alice")
    post(authed, "/api/logout")
    r = post(authed, "/api/register", {"username": "alice", "password": "another-pass-1"})
    assert r.status_code == 400 and "taken" in r.get_json()["error"]


def test_login_logout_cycle(authed, make_user):
    pw = make_user(authed)
    post(authed, "/api/logout")
    assert authed.get("/api/problems").status_code == 401
    assert post(authed, "/api/login", {"username": "alice", "password": "wrong-password"}).status_code == 400
    assert post(authed, "/api/login", {"username": "alice", "password": pw}).status_code == 200
    assert authed.get("/api/problems").status_code == 200


def test_login_error_does_not_reveal_whether_user_exists(authed, make_user):
    make_user(authed)
    post(authed, "/api/logout")
    a = post(authed, "/api/login", {"username": "alice", "password": "nope-nope-1"}).get_json()
    b = post(authed, "/api/login", {"username": "nobody", "password": "nope-nope-1"}).get_json()
    assert a == b


def test_login_throttled_after_repeated_failures(authed, make_user):
    make_user(authed)
    post(authed, "/api/logout")
    codes = [post(authed, "/api/login", {"username": "alice", "password": "bad-pass-%d" % i}).status_code for i in range(8)]
    assert 429 in codes


def test_session_cookie_flags(authed):
    r = post(authed, "/api/register", {"username": "carol", "password": "correct-horse-1"})
    cookie = r.headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie


def test_users_do_not_share_data(authed, make_user):
    make_user(authed, "alice")
    u = "/api/problems/0001-two-sum"
    post(authed, u + "/status", {"status": "solved"}, "put")
    post(authed, u + "/notes", {"notes": "ALICE PRIVATE"}, "put")
    post(authed, u + "/custom-tests", {"args_text": "[1, 2]\n3", "expected_text": "[0, 1]"})
    assert authed.get("/api/stats").get_json()["totals"]["solved"] == 1
    post(authed, "/api/logout")

    make_user(authed, "bob")
    assert authed.get("/api/stats").get_json()["totals"]["solved"] == 0
    assert "ALICE PRIVATE" not in authed.get(u).get_data(as_text=True)
    assert not authed.get(u).get_json().get("custom_tests")
    post(authed, "/api/logout")

    post(authed, "/api/login", {"username": "alice", "password": "correct-horse-1"})
    assert authed.get("/api/stats").get_json()["totals"]["solved"] == 1
    assert "ALICE PRIVATE" in authed.get(u).get_data(as_text=True)


def test_saved_code_is_per_user(authed, make_user):
    make_user(authed, "alice")
    post(authed, "/api/problems/0001-two-sum/code", {"code": "# alice code"}, "put")
    post(authed, "/api/logout")
    make_user(authed, "bob")
    assert "alice code" not in authed.get("/api/problems/0001-two-sum").get_data(as_text=True)


# ---------------------------------------------------------------- password rules
@pytest.mark.parametrize("pw", ["password", "Password123", "12345678", "aaaaaaaa", "ababababab".replace("b", "a")])
def test_weak_passwords_rejected_at_signup(authed, pw):
    r = post(authed, "/api/register", {"username": "dave", "password": pw})
    assert r.status_code == 400


def test_password_equal_to_username_rejected(authed):
    assert post(authed, "/api/register", {"username": "samename1", "password": "SameName1"}).status_code == 400


# ---------------------------------------------------------------- change password
def test_change_password_requires_login(authed):
    assert post(authed, "/api/account/password", {"current": "x", "new": "y"}).status_code == 401


def test_change_password_flow(authed, make_user):
    pw = make_user(authed)
    new = "brand-new-pass-2"
    assert post(authed, "/api/account/password", {"current": "wrong-one-123", "new": new}).status_code == 400
    assert post(authed, "/api/account/password", {"current": pw, "new": "short"}).status_code == 400
    assert post(authed, "/api/account/password", {"current": pw, "new": pw}).status_code == 400
    assert post(authed, "/api/account/password", {"current": pw, "new": new}).status_code == 200
    assert authed.get("/api/problems").status_code == 200  # this session stays signed in
    post(authed, "/api/logout")
    assert post(authed, "/api/login", {"username": "alice", "password": pw}).status_code == 400
    assert post(authed, "/api/login", {"username": "alice", "password": new}).status_code == 200


def test_change_password_signs_out_other_sessions(authed, make_user):
    pw = make_user(authed)
    other = authed.application.test_client()
    assert post(other, "/api/login", {"username": "alice", "password": pw}).status_code == 200
    assert other.get("/api/problems").status_code == 200
    assert post(authed, "/api/account/password", {"current": pw, "new": "brand-new-pass-2"}).status_code == 200
    assert other.get("/api/problems").status_code == 401
    assert authed.get("/api/problems").status_code == 200


def test_change_password_bad_types_never_500(authed, make_user):
    make_user(authed)
    for bad in ({}, {"current": 5, "new": 6}, {"current": None, "new": None}, {"current": [], "new": {}}):
        assert post(authed, "/api/account/password", bad).status_code in (400, 429)


def test_change_password_is_throttled(authed, make_user):
    make_user(authed)
    codes = [post(authed, "/api/account/password", {"current": "nope-%d-xxxx" % i, "new": "brand-new-pass-2"}).status_code
             for i in range(8)]
    assert codes[0] == 400 and 429 in codes


# ---------------------------------------------------------------- delete account
def test_delete_account(authed, make_user):
    import os
    pw = make_user(authed)
    post(authed, "/api/problems/0001-two-sum/status", {"status": "solved"}, "put")
    dbdir = os.path.join(os.environ["LC_DATA"], "users")
    assert os.listdir(dbdir)
    assert post(authed, "/api/account/delete", {"password": "wrong-pass-123"}).status_code == 400
    assert authed.get("/api/problems").status_code == 200  # a failed delete changes nothing
    assert post(authed, "/api/account/delete", {"password": pw}).status_code == 200
    assert authed.get("/api/problems").status_code == 401
    assert post(authed, "/api/login", {"username": "alice", "password": pw}).status_code == 400
    assert os.listdir(dbdir) == []
    # the name is free again and the new account starts empty
    make_user(authed, "alice")
    assert authed.get("/api/stats").get_json()["totals"]["solved"] == 0


def test_delete_one_account_leaves_others(authed, make_user):
    make_user(authed, "alice")
    post(authed, "/api/problems/0001-two-sum/status", {"status": "solved"}, "put")
    post(authed, "/api/logout")
    pw = make_user(authed, "bob")
    post(authed, "/api/account/delete", {"password": pw})
    post(authed, "/api/login", {"username": "alice", "password": "correct-horse-1"})
    assert authed.get("/api/stats").get_json()["totals"]["solved"] == 1


def test_account_routes_absent_without_auth(local):
    assert post(local, "/api/account/password", {}).status_code == 404
    assert post(local, "/api/account/delete", {}).status_code == 404


def test_login_throttle_ignores_spoofed_forwarded_header(tmp_path):
    from conftest import load_server
    srv = load_server(tmp_path, auth=True)
    c = srv.app.test_client()
    post(c, "/api/register", {"username": "victim1", "password": "Zq7!longpass"})
    t = srv.app.test_client()
    codes = [t.post("/api/login", json={"username": "victim1", "password": "nope%d" % i},
                    headers={"X-Forwarded-For": "10.1.1.%d" % i}).status_code for i in range(20)]
    assert 429 in codes, codes


def test_reserved_usernames_refused(authed):
    r = post(authed, "/api/register", {"username": "Admin", "password": "Zq7!longpass"})
    assert r.status_code == 400 and "reserved" in r.get_json()["error"]


def test_created_problem_cap(authed, make_user, monkeypatch):
    make_user(authed, "capper1")
    monkeypatch.setenv("LC_MAX_CREATED", "2")
    codes = [post(authed, "/api/problems", {"title": "Cap %d" % i, "function": "f"}).status_code for i in range(4)]
    assert codes == [200, 200, 400, 400], codes
