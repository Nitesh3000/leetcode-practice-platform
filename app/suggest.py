"""'Practice next' suggestions from a learner's progress. Pure functions: no database or Flask in here."""

LEVEL = {"Easy": 0, "Medium": 1, "Hard": 2}
LEVEL_NAME = ["Easy", "Medium", "Hard"]


def _lvl(p):
    return LEVEL.get(p["difficulty"], 1)


def _pick(c, why, tag=None, kind="topic"):
    return {"slug": c["slug"], "title": c["title"], "pid": c.get("pid"), "difficulty": c["difficulty"],
            "reason": why, "tag": tag, "kind": kind}


def suggest(items, attempts, limit=6):
    """items: problem summaries (slug, title, difficulty, tags, status, has_tests, lab).
    attempts: {slug: {"n": runs, "fails": failed runs, "last": timestamp}}.  Returns up to `limit` suggestions."""
    items = [p for p in items if p.get("has_tests")]
    unsolved = [p for p in items if p["status"] != "solved"]
    started = [p for p in unsolved if p["status"] == "attempted" or attempts.get(p["slug"], {}).get("n")]
    fresh = [p for p in unsolved if p not in started]
    out, seen = [], set()

    def add(c, why, tag=None, kind="topic"):
        if c and c["slug"] not in seen and len(out) < limit:
            seen.add(c["slug"])
            out.append(_pick(c, why, tag, kind))
            return True
        return False

    # 1. finish what you started (most recent first)
    for p in sorted(started, key=lambda p: attempts.get(p["slug"], {}).get("last") or "", reverse=True)[:2]:
        a = attempts.get(p["slug"], {})
        fails = a.get("fails", 0)
        add(p, "You started this" + (" (%d failed run%s)" % (fails, "" if fails == 1 else "s") if fails else ""), kind="continue")

    # 2. per-topic picture
    tags = {}
    for p in items:
        for t in p["tags"]:
            g = tags.setdefault(t, {"solved": 0, "stuck": 0, "top": -1, "total": 0})
            g["total"] += 1
            if p["status"] == "solved":
                g["solved"] += 1
                g["top"] = max(g["top"], _lvl(p))
            elif p in started:
                g["stuck"] += 1

    # 2a. weakest topics: unfinished attempts relative to what was solved
    weak = sorted((t for t, g in tags.items() if g["stuck"]),
                  key=lambda t: (-tags[t]["stuck"] / (tags[t]["solved"] + tags[t]["stuck"]), -tags[t]["stuck"], t))
    for t in weak[:2]:
        g = tags[t]
        cand = sorted((p for p in fresh if t in p["tags"]), key=lambda p: (_lvl(p), p.get("number") or 0))
        if cand:
            add(cand[0], "Strengthen %s: %d solved, %d unfinished" % (t, g["solved"], g["stuck"]), t)

    # 2b. topics you are ready to step up in: solved at one level, nothing yet at the next
    ready = sorted((t for t, g in tags.items() if 0 <= g["top"] < 2 and g["solved"] >= 2),
                   key=lambda t: (-tags[t]["solved"], t))
    for t in ready[:2]:
        nxt = tags[t]["top"] + 1
        cand = sorted((p for p in fresh if t in p["tags"] and _lvl(p) == nxt), key=lambda p: p.get("number") or 0)
        if cand:
            add(cand[0], "Ready for %s in %s (%d solved so far)" % (LEVEL_NAME[nxt], t, tags[t]["solved"]), t, "level-up")

    # 3. fill from the lab roadmap, then the easiest unsolved problems
    lab = sorted((p for p in fresh if p.get("lab")),
                 key=lambda p: (p["lab"]["week"] or 99, not p["lab"].get("star"), _lvl(p), p.get("number") or 0))
    for p in lab:
        if len(out) >= max(4, limit - 2):
            break
        add(p, "Next in your lab roadmap, week %d" % p["lab"]["week"] if p["lab"]["week"] else "Lab bonus problem (hard)", kind="roadmap")
    for p in sorted(fresh, key=lambda p: (_lvl(p), p.get("number") or 0)):
        if len(out) >= max(4, limit - 2):
            break
        add(p, "A good problem to start with" if not any(i["status"] == "solved" for i in items) else "Easiest one left",
            kind="starter")
    return out
