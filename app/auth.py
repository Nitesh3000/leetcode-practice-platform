"""Accounts for the hosted version: scrypt password hashes, random session tokens (only their hash is stored),
simple login rate limiting. Each user's progress lives in its own SQLite file under data/users/."""
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import threading
import time

DATA_DIR = os.environ.get("LC_DATA") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
AUTH_DB = os.path.join(DATA_DIR, "auth.db")
USER_DIR = os.path.join(DATA_DIR, "users")
SESSION_DAYS = 30
COOKIE = "lc_session"
NAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")
_SCRYPT = dict(n=2 ** 14, r=8, p=1, dklen=32)
_DUMMY = None
_fails = {}
_lock = threading.Lock()


def _con():
    os.makedirs(DATA_DIR, exist_ok=True)
    con = sqlite3.connect(AUTH_DB, timeout=10)
    con.row_factory = sqlite3.Row
    con.executescript("""
        CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL COLLATE NOCASE,
            salt BLOB NOT NULL, hash BLOB NOT NULL, created TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, uid INTEGER NOT NULL, expires REAL NOT NULL);
    """)
    return con


def _hash(password, salt):
    return hashlib.scrypt(password.encode("utf-8"), salt=salt, **_SCRYPT)


def _throttle(key):
    now = time.time()
    with _lock:
        recent = [t for t in _fails.get(key, []) if now - t < 300]
        _fails[key] = recent
        return len(recent) >= 6


def _fail(key):
    with _lock:
        _fails.setdefault(key, []).append(time.time())


def register(name, password, ip="?"):
    name = name.strip() if isinstance(name, str) else ""
    if not NAME_RE.match(name):
        raise ValueError("Username: 3 to 32 letters, digits, dot, dash or underscore.")
    if not isinstance(password, str) or not 8 <= len(password) <= 200:
        raise ValueError("Password must be 8 to 200 characters.")
    if _throttle("reg:" + ip):
        raise PermissionError("Too many attempts. Wait a few minutes.")
    _fail("reg:" + ip)  # counts every signup, so one address can't mass-create accounts
    salt = secrets.token_bytes(16)
    with _con() as con:
        try:
            cur = con.execute("INSERT INTO users(name, salt, hash, created) VALUES(?,?,?,datetime('now'))",
                              (name, salt, _hash(password, salt)))
        except sqlite3.IntegrityError:
            raise ValueError("That username is taken.")
        return cur.lastrowid


def login(name, password, ip="?"):
    global _DUMMY
    name = name if isinstance(name, str) else ""
    key = "login:%s:%s" % (ip, name.lower())
    if _throttle(key):
        raise PermissionError("Too many failed attempts. Wait a few minutes.")
    with _con() as con:
        row = con.execute("SELECT * FROM users WHERE name=?", (name.strip(),)).fetchone()
    if _DUMMY is None:
        _DUMMY = (b"0" * 16, _hash("dummy", b"0" * 16))
    salt, good = (row["salt"], row["hash"]) if row else _DUMMY
    ok = hmac.compare_digest(_hash(password if isinstance(password, str) else "", salt), good)
    if not (row and ok):
        _fail(key)
        raise ValueError("Wrong username or password.")
    return row["id"], row["name"]


def new_session(uid):
    token = secrets.token_urlsafe(32)
    with _con() as con:
        con.execute("DELETE FROM sessions WHERE expires < ?", (time.time(),))
        con.execute("INSERT INTO sessions VALUES(?,?,?)",
                    (hashlib.sha256(token.encode()).hexdigest(), uid, time.time() + SESSION_DAYS * 86400))
    return token


def user_for(token):
    """-> (uid, name) or None."""
    if not token:
        return None
    with _con() as con:
        r = con.execute("SELECT u.id, u.name FROM sessions s JOIN users u ON u.id=s.uid WHERE s.token_hash=? AND s.expires>?",
                        (hashlib.sha256(token.encode()).hexdigest(), time.time())).fetchone()
    return (r["id"], r["name"]) if r else None


def end_session(token):
    if token:
        with _con() as con:
            con.execute("DELETE FROM sessions WHERE token_hash=?", (hashlib.sha256(token.encode()).hexdigest(),))


def db_path(uid):
    os.makedirs(USER_DIR, exist_ok=True)
    return os.path.join(USER_DIR, "%d.db" % int(uid))
