"""SQLite storage: progress, notes, attempts, custom tests, spaced-repetition reviews."""
import contextvars
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DB_PATH = os.environ.get("LC_DB") or os.path.join(DATA_DIR, "lcapp.db")

_DB = contextvars.ContextVar("lc_db", default=None)


def use_db(path):
    """Point this request's storage at one user's own database file (None = the default local one)."""
    _DB.set(path)


SCHEMA = """
CREATE TABLE IF NOT EXISTS progress (
    slug TEXT PRIMARY KEY,
    status TEXT NOT NULL DEFAULT 'todo',
    notes TEXT NOT NULL DEFAULT '',
    favorite INTEGER NOT NULL DEFAULT 0,
    time_spent_s INTEGER NOT NULL DEFAULT 0,
    first_solved_at TEXT,
    last_attempt_at TEXT
);
CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL,
    ts TEXT NOT NULL,
    passed INTEGER NOT NULL,
    total INTEGER NOT NULL,
    all_passed INTEGER NOT NULL,
    session_s INTEGER NOT NULL DEFAULT 0,
    code TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS attempts_slug ON attempts(slug, ts);
CREATE TABLE IF NOT EXISTS custom_tests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL,
    args_text TEXT NOT NULL,
    expected_text TEXT NOT NULL DEFAULT '',
    check_text TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS reviews (
    slug TEXT PRIMARY KEY,
    due TEXT NOT NULL,
    interval_days REAL NOT NULL DEFAULT 0,
    ease REAL NOT NULL DEFAULT 2.5,
    reps INTEGER NOT NULL DEFAULT 0,
    lapses INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS created (
    slug TEXT PRIMARY KEY
);
CREATE TABLE IF NOT EXISTS learn_progress (
    slug TEXT PRIMARY KEY,
    status TEXT NOT NULL DEFAULT 'todo',
    notes TEXT NOT NULL DEFAULT '',
    updated TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS drafts (
    slug TEXT PRIMARY KEY,
    code TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS review_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL,
    ts TEXT NOT NULL,
    rating TEXT NOT NULL
);
"""


def now():
    return datetime.now().isoformat(timespec="seconds")


def today():
    return date.today()


@contextmanager
def db():
    path = _DB.get() or DB_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    con = sqlite3.connect(path, timeout=10)
    con.row_factory = sqlite3.Row
    try:
        con.executescript(SCHEMA)
        yield con
        con.commit()
    finally:
        con.close()


def rows(cur):
    return [dict(r) for r in cur.fetchall()]


# --------------------------------------------------------------- progress
def get_progress(slug):
    with db() as con:
        r = con.execute("SELECT * FROM progress WHERE slug=?", (slug,)).fetchone()
        return dict(r) if r else {"slug": slug, "status": "todo", "notes": "", "favorite": 0,
                                   "time_spent_s": 0, "first_solved_at": None, "last_attempt_at": None}


def all_progress():
    with db() as con:
        return {r["slug"]: dict(r) for r in con.execute("SELECT * FROM progress")}


def _ensure(con, slug):
    con.execute("INSERT OR IGNORE INTO progress(slug) VALUES (?)", (slug,))


def set_status(slug, status):
    if status not in ("todo", "attempted", "solved"):
        raise ValueError("bad status")
    with db() as con:
        _ensure(con, slug)
        con.execute("UPDATE progress SET status=? WHERE slug=?", (status, slug))
        if status == "solved":
            con.execute("UPDATE progress SET first_solved_at=COALESCE(first_solved_at, ?) WHERE slug=?", (now(), slug))
            _start_review(con, slug)


def export_all():
    """Everything this user has stored, as plain data, so it can be downloaded."""
    out = {}
    with db() as con:
        for table, order in (("progress", "slug"), ("attempts", "id"), ("custom_tests", "id"), ("reviews", "slug"),
                             ("review_log", "id"), ("drafts", "slug"), ("learn_progress", "slug")):
            out[table] = rows(con.execute("SELECT * FROM %s ORDER BY %s" % (table, order)))
    return out


def all_learn_progress():
    with db() as con:
        return {r["slug"]: dict(r) for r in con.execute("SELECT * FROM learn_progress")}


def set_learn_progress(slug, status=None, notes=None):
    with db() as con:
        con.execute("INSERT OR IGNORE INTO learn_progress(slug) VALUES(?)", (slug,))
        if status is not None:
            con.execute("UPDATE learn_progress SET status=? WHERE slug=?", (status, slug))
        if notes is not None:
            con.execute("UPDATE learn_progress SET notes=? WHERE slug=?", (notes, slug))
        con.execute("UPDATE learn_progress SET updated=? WHERE slug=?", (datetime.now().isoformat(timespec="seconds"), slug))
        return dict(con.execute("SELECT * FROM learn_progress WHERE slug=?", (slug,)).fetchone())


def count_created():
    with db() as con:
        return con.execute("SELECT COUNT(*) FROM created").fetchone()[0]


def add_created(slug):
    with db() as con:
        con.execute("INSERT OR IGNORE INTO created(slug) VALUES(?)", (slug,))


def set_notes(slug, notes):
    with db() as con:
        _ensure(con, slug)
        con.execute("UPDATE progress SET notes=? WHERE slug=?", (notes, slug))


def set_favorite(slug, fav):
    with db() as con:
        _ensure(con, slug)
        con.execute("UPDATE progress SET favorite=? WHERE slug=?", (1 if fav else 0, slug))


def add_time(slug, seconds):
    seconds = max(0, min(int(seconds), 600))
    with db() as con:
        _ensure(con, slug)
        con.execute("UPDATE progress SET time_spent_s = time_spent_s + ? WHERE slug=?", (seconds, slug))


# --------------------------------------------------------------- attempts
def record_attempt(slug, passed, total, all_passed, session_s, code):
    """Store an attempt; advance status (todo -> attempted -> solved)."""
    with db() as con:
        _ensure(con, slug)
        con.execute(
            "INSERT INTO attempts(slug, ts, passed, total, all_passed, session_s, code) VALUES (?,?,?,?,?,?,?)",
            (slug, now(), passed, total, 1 if all_passed else 0, int(session_s or 0), code),
        )
        con.execute("UPDATE progress SET last_attempt_at=? WHERE slug=?", (now(), slug))
        status = con.execute("SELECT status FROM progress WHERE slug=?", (slug,)).fetchone()["status"]
        newly_solved = False
        if all_passed and total > 0:
            if status != "solved":
                newly_solved = True
            con.execute("UPDATE progress SET status='solved', first_solved_at=COALESCE(first_solved_at, ?) WHERE slug=?",
                        (now(), slug))
            _start_review(con, slug)
        elif status == "todo":
            con.execute("UPDATE progress SET status='attempted' WHERE slug=?", (slug,))
        return newly_solved


def list_attempts(slug, limit=50):
    with db() as con:
        return rows(con.execute(
            "SELECT id, ts, passed, total, all_passed, session_s FROM attempts WHERE slug=? ORDER BY id DESC LIMIT ?",
            (slug, limit)))


def get_attempt(attempt_id):
    with db() as con:
        r = con.execute("SELECT * FROM attempts WHERE id=?", (attempt_id,)).fetchone()
        return dict(r) if r else None


# ----------------------------------------------------------- custom tests
def list_custom_tests(slug):
    with db() as con:
        return rows(con.execute("SELECT * FROM custom_tests WHERE slug=? ORDER BY id", (slug,)))


def add_custom_test(slug, args_text, expected_text, check_text):
    with db() as con:
        cur = con.execute(
            "INSERT INTO custom_tests(slug, args_text, expected_text, check_text) VALUES (?,?,?,?)",
            (slug, args_text, expected_text, check_text))
        return cur.lastrowid


def delete_custom_test(test_id):
    with db() as con:
        con.execute("DELETE FROM custom_tests WHERE id=?", (test_id,))


# --------------------------------------------------------------- reviews
def _start_review(con, slug):
    if con.execute("SELECT 1 FROM reviews WHERE slug=?", (slug,)).fetchone() is None:
        due = (today() + timedelta(days=1)).isoformat()
        con.execute("INSERT INTO reviews(slug, due) VALUES (?,?)", (slug, due))


def get_review(slug):
    with db() as con:
        r = con.execute("SELECT * FROM reviews WHERE slug=?", (slug,)).fetchone()
        return dict(r) if r else None


def all_reviews():
    with db() as con:
        return {r["slug"]: dict(r) for r in con.execute("SELECT * FROM reviews")}


def next_schedule(review, rating):
    """Spaced repetition (simplified SM-2). Returns the updated review dict."""
    if rating not in ("again", "hard", "good", "easy"):
        raise ValueError("bad rating")
    r = dict(review)
    ease, reps, interval = r["ease"], r["reps"], r["interval_days"]
    if rating == "again":
        r["reps"], r["interval_days"] = 0, 1
        r["ease"] = max(1.3, ease - 0.2)
        r["lapses"] = r["lapses"] + 1
    else:
        if reps == 0:
            interval = {"hard": 1, "good": 3, "easy": 5}[rating]
        else:
            factor = {"hard": 1.2, "good": ease, "easy": ease * 1.3}[rating]
            interval = max(interval + 1, round(interval * factor)) if rating != "hard" else max(1, round(interval * factor))
        r["ease"] = max(1.3, ease + {"hard": -0.15, "good": 0.0, "easy": 0.15}[rating])
        r["reps"] = reps + 1
        r["interval_days"] = interval
    r["due"] = (today() + timedelta(days=int(r["interval_days"]))).isoformat()
    return r


def rate_review(slug, rating):
    with db() as con:
        _start_review(con, slug)
        cur = dict(con.execute("SELECT * FROM reviews WHERE slug=?", (slug,)).fetchone())
        new = next_schedule(cur, rating)
        con.execute("UPDATE reviews SET due=?, interval_days=?, ease=?, reps=?, lapses=? WHERE slug=?",
                    (new["due"], new["interval_days"], new["ease"], new["reps"], new["lapses"], slug))
        con.execute("INSERT INTO review_log(slug, ts, rating) VALUES (?,?,?)", (slug, now(), rating))
        return new


# ------------------------------------------------------------------ stats
def activity(days=84):
    start = (today() - timedelta(days=days - 1)).isoformat()
    with db() as con:
        r = rows(con.execute(
            "SELECT substr(ts,1,10) AS d, COUNT(*) AS n FROM attempts WHERE substr(ts,1,10) >= ? GROUP BY d", (start,)))
    counts = {x["d"]: x["n"] for x in r}
    return [{"date": (today() - timedelta(days=days - 1 - i)).isoformat(),
             "count": counts.get((today() - timedelta(days=days - 1 - i)).isoformat(), 0)} for i in range(days)]


def streaks():
    with db() as con:
        days = sorted({r["d"] for r in con.execute("SELECT DISTINCT substr(ts,1,10) AS d FROM attempts")})
    if not days:
        return {"current": 0, "longest": 0}
    ds = [date.fromisoformat(d) for d in days]
    # One missed day is forgiven, but no more than once in any 7 days. The missed day itself does not count.
    longest = run = 1
    bridged = None  # the missed day that was forgiven most recently
    for a, b in zip(ds, ds[1:]):
        gap = (b - a).days
        missed = a + timedelta(days=1)
        if gap == 1:
            run += 1
        elif gap == 2 and (bridged is None or (missed - bridged).days >= 7):
            run += 1
            bridged = missed
        else:
            run, bridged = 1, None
        longest = max(longest, run)
    cur = 0
    since = (today() - ds[-1]).days
    if since <= 1:
        cur = run
    elif since == 2 and (bridged is None or (ds[-1] + timedelta(days=1) - bridged).days >= 7):
        cur = run  # yesterday was missed; practising today keeps the streak
    return {"current": cur, "longest": longest}


def today_counts():
    """-> {"practised": problems attempted today, "solved": problems whose tests all passed today}"""
    d = today().isoformat()
    with db() as con:
        r = con.execute(
            "SELECT COUNT(DISTINCT slug) AS p, COUNT(DISTINCT CASE WHEN all_passed = 1 THEN slug END) AS s "
            "FROM attempts WHERE substr(ts,1,10) = ?", (d,)).fetchone()
    return {"practised": r["p"], "solved": r["s"]}


def recent_attempts(limit=10):
    with db() as con:
        return rows(con.execute(
            "SELECT id, slug, ts, passed, total, all_passed FROM attempts ORDER BY id DESC LIMIT ?", (limit,)))


def attempt_summary():
    """-> {slug: {"n": runs, "fails": runs that did not pass everything, "last": latest timestamp}}"""
    with db() as con:
        return {r["slug"]: {"n": r["n"], "fails": r["fails"], "last": r["last"]} for r in con.execute(
            "SELECT slug, COUNT(*) n, SUM(1-all_passed) fails, MAX(ts) last FROM attempts GROUP BY slug")}


def total_time():
    with db() as con:
        return con.execute("SELECT COALESCE(SUM(time_spent_s),0) AS t FROM progress").fetchone()["t"]


# ----------------------------------------------------------------- drafts (code kept in the database, for hosted use)
def get_draft(slug):
    with db() as con:
        r = con.execute("SELECT code FROM drafts WHERE slug=?", (slug,)).fetchone()
        return r["code"] if r else None


def set_draft(slug, code):
    with db() as con:
        con.execute("INSERT INTO drafts(slug, code) VALUES(?, ?) ON CONFLICT(slug) DO UPDATE SET code=excluded.code",
                    (slug, code))
