"""SQL pack 2: game play, employees, customers, activity and rate problems."""
import datetime
import math
import random
from fractions import Fraction
from sqllib import LEETCODE, NAMES, pick, sol, sql_spec


def r2(num, den):
    """Round num/den to 2 decimals, halves away from zero (what SQLite ROUND does)."""
    if den == 0:
        return 0.0
    x = Fraction(num, den) * 100
    return math.floor(x + Fraction(1, 2)) / 100


DAYS = ["2024-03-01", "2024-03-02", "2024-03-03", "2024-03-04", "2024-03-05", "2024-03-06"]


def next_day(s):
    return (datetime.date.fromisoformat(s) + datetime.timedelta(days=1)).isoformat()


def gen_activity(rng):
    n = rng.randint(1, 6)
    rows, used = [], set()
    for _ in range(rng.randint(2, 14)):
        p, d = rng.randint(1, n), pick(rng, DAYS)
        if (p, d) in used:
            continue
        used.add((p, d))
        rows.append([p, pick(rng, [1, 2, 3, 4]), d, rng.randint(0, 9)])
    return {"Activity": rows}


GAME_SCHEMA = "CREATE TABLE Activity (player_id INTEGER, device_id INTEGER, event_date TEXT, games_played INTEGER, PRIMARY KEY (player_id, event_date));"
GAME_EX = [{"Activity": [[1, 2, "2024-03-01", 5], [1, 2, "2024-03-02", 6], [2, 3, "2024-03-02", 1], [2, 4, "2024-03-01", 0], [3, 1, "2024-03-04", 5]]}]


def first_rows(d):
    first = {}
    for p, dev, ev, g in d["Activity"]:
        if p not in first or ev < first[p][0]:
            first[p] = (ev, dev)
    return first


# ------------------------------------------------------------------ 511
def oracle511(d):
    return sorted([p, v[0]] for p, v in first_rows(d).items())


P511 = sql_spec(
    slug="0511-game-play-analysis-i", number=511, title="Game Play Analysis I", difficulty="Easy", tags=["sql", "group-by", "aggregate"],
    url=LEETCODE % "game-play-analysis-i",
    desc="<p>The <code>Activity</code> table records every day on which a player logged in, with the device used and the number of games played that day. For each player, find the date of their <b>first</b> login.</p><p>Return two columns: <code>player_id</code> and <code>first_login</code>. One row per player, any order.</p>",
    schema=GAME_SCHEMA,
    starter="-- player_id and the earliest event_date, as first_login\nSELECT ",
    hints=["You need one answer per player, so think about grouping.", "The earliest of a set of dates is its minimum.", "SELECT player_id, MIN(event_date) AS first_login ... GROUP BY player_id."],
    examples=GAME_EX,
    edge=[{"Activity": []}, {"Activity": [[7, 1, "2024-03-05", 3]]}, {"Activity": [[1, 1, "2024-03-03", 0], [1, 1, "2024-03-01", 2], [1, 2, "2024-03-02", 2]]}, {"Activity": [[1, 1, "2024-03-01", 1], [2, 1, "2024-03-01", 1]]}],
    gen=gen_activity, oracle=oracle511,
    solutions=[sol("GROUP BY with MIN", "O(n)", "O(p)", "Group the rows by player and take the smallest date in each group.",
                   "SELECT player_id,\n       MIN(event_date) AS first_login\nFROM Activity\nGROUP BY player_id;"),
               sol("Window function", "O(n log n)", "O(n)", "Rank each player's days from the earliest and keep rank 1.",
                   "WITH ranked AS (\n  SELECT player_id, event_date,\n         ROW_NUMBER() OVER (PARTITION BY player_id ORDER BY event_date) AS rn\n  FROM Activity\n)\nSELECT player_id, event_date AS first_login\nFROM ranked\nWHERE rn = 1;")],
)


# ------------------------------------------------------------------ 512
def oracle512(d):
    return sorted([p, v[1]] for p, v in first_rows(d).items())


P512 = sql_spec(
    slug="0512-game-play-analysis-ii", number=512, title="Game Play Analysis II", difficulty="Easy", tags=["sql", "window", "subquery"],
    url=LEETCODE % "game-play-analysis-ii",
    desc="<p>Using the same <code>Activity</code> table, report for every player which device they used on their <b>first</b> login day.</p><p>Return <code>player_id</code> and <code>device_id</code>, one row per player, any order.</p>",
    schema=GAME_SCHEMA,
    starter="-- player_id and the device used on the first login day\nSELECT ",
    hints=["Finding the first date is easy; the device lives on that same row.", "Either rank the days per player, or match each row against the player's minimum date.", "Keep rows where (player_id, event_date) equals (player_id, MIN(event_date))."],
    examples=GAME_EX,
    edge=[{"Activity": []}, {"Activity": [[1, 9, "2024-03-02", 1]]}, {"Activity": [[1, 3, "2024-03-05", 1], [1, 4, "2024-03-01", 1], [1, 5, "2024-03-03", 1]]}, {"Activity": [[1, 1, "2024-03-01", 1], [2, 1, "2024-03-02", 1], [2, 2, "2024-03-01", 1]]}],
    gen=gen_activity, oracle=oracle512,
    solutions=[sol("ROW_NUMBER", "O(n log n)", "O(n)", "Number each player's login days in date order; the row numbered 1 is the first login and carries the device.",
                   "WITH ranked AS (\n  SELECT player_id, device_id,\n         ROW_NUMBER() OVER (PARTITION BY player_id ORDER BY event_date) AS rn\n  FROM Activity\n)\nSELECT player_id, device_id\nFROM ranked\nWHERE rn = 1;"),
               sol("Match the minimum date", "O(n)", "O(p)", "Compute each player's first date, then join back to pick that row.",
                   "SELECT a.player_id, a.device_id\nFROM Activity a\nJOIN (\n  SELECT player_id, MIN(event_date) AS d\n  FROM Activity\n  GROUP BY player_id\n) f ON f.player_id = a.player_id AND f.d = a.event_date;")],
)


# ------------------------------------------------------------------ 550
def oracle550(d):
    first = first_rows(d)
    have = {(p, ev) for p, _, ev, _ in d["Activity"]}
    back = sum(1 for p, v in first.items() if (p, next_day(v[0])) in have)
    return [[r2(back, len(first))]]


def gen550(rng):
    d = gen_activity(rng)
    # make consecutive days likely
    return d


P550 = sql_spec(
    slug="0550-game-play-analysis-iv", number=550, title="Game Play Analysis IV", difficulty="Medium", tags=["sql", "join", "cte", "date"],
    url=LEETCODE % "game-play-analysis-iv",
    desc="<p>A player is <b>retained</b> if they logged in again on the day right after their first login day. Compute the fraction of all players (counted once each) who are retained, rounded to <b>2 decimal places</b>.</p><p>Return a single row with one column named <code>fraction</code>. If the table is empty, return <code>0.0</code>.</p>",
    schema=GAME_SCHEMA,
    starter="-- fraction of players who came back the day after their first login\nSELECT ",
    hints=["Find each player's first login date first, then ask whether a row exists for that date plus one day.", "In SQLite, date(first_login, '+1 day') gives the next calendar day as text.", "LEFT JOIN the first-login table to Activity on that next day; the share of non-NULL matches among players is the answer. Wrap in ROUND(..., 2)."],
    examples=[{"Activity": [[1, 2, "2024-03-01", 5], [1, 2, "2024-03-02", 6], [2, 3, "2024-03-01", 1], [2, 3, "2024-03-03", 4], [3, 1, "2024-03-04", 5]]}],
    example_notes=["Player 1 returned on day 2; players 2 and 3 did not (player 2 skipped a day). That is 1 of 3, so 0.33."],
    edge=[{"Activity": []}, {"Activity": [[1, 1, "2024-03-01", 1]]}, {"Activity": [[1, 1, "2024-03-01", 1], [1, 1, "2024-03-02", 1], [2, 1, "2024-03-05", 1], [2, 1, "2024-03-06", 1]]}, {"Activity": [[1, 1, "2024-03-02", 1], [1, 1, "2024-03-03", 1], [1, 1, "2024-03-01", 1]]}, {"Activity": [[i, 1, "2024-03-01", 1] for i in range(1, 9)] + [[1, 1, "2024-03-02", 1]]}],
    gen=gen550, oracle=oracle550,
    solutions=[sol("First login + next-day join", "O(n)", "O(p)", "Build each player's first login, left join the row for the following day, and average a 1/0 flag over players.",
                   "WITH first_login AS (\n  SELECT player_id, MIN(event_date) AS d\n  FROM Activity\n  GROUP BY player_id\n)\nSELECT ROUND(IFNULL(AVG(a.player_id IS NOT NULL), 0), 2) AS fraction\nFROM first_login f\nLEFT JOIN Activity a\n  ON a.player_id = f.player_id AND a.event_date = date(f.d, '+1 day');"),
               sol("Count with EXISTS", "O(n)", "O(p)", "Count players whose first date has a next-day row, divide by the number of players.",
                   "WITH first_login AS (\n  SELECT player_id, MIN(event_date) AS d\n  FROM Activity\n  GROUP BY player_id\n)\nSELECT ROUND(IFNULL(1.0 * SUM(EXISTS (\n  SELECT 1 FROM Activity a\n  WHERE a.player_id = f.player_id AND a.event_date = date(f.d, '+1 day')\n)) / COUNT(*), 0), 2) AS fraction\nFROM first_login f;")],
)


# ------------------------------------------------------------------ 570
def gen570(rng):
    n = rng.randint(4, 14)
    names = NAMES[:]
    rng.shuffle(names)
    rows = []
    for i in range(1, n + 1):
        m = None if rng.random() < 0.25 else rng.randint(1, min(3, n))
        if m == i:
            m = None
        rows.append([i, names[i - 1], pick(rng, ["Ops", "Dev"]), m])
    return {"Employee": rows}


def oracle570(d):
    cnt = {}
    for i, n, dep, m in d["Employee"]:
        if m is not None:
            cnt[m] = cnt.get(m, 0) + 1
    return sorted([n] for i, n, dep, m in d["Employee"] if cnt.get(i, 0) >= 5)


def team(boss_count):
    rows = [[1, "Mira", "Dev", None]]
    for k in range(boss_count):
        rows.append([k + 2, "Emp%d" % k, "Dev", 1])
    return {"Employee": rows}


P570 = sql_spec(
    slug="0570-managers-with-at-least-5-direct-reports", number=570, title="Managers with at Least 5 Direct Reports", difficulty="Medium", tags=["sql", "group-by", "having", "self-join"],
    url=LEETCODE % "managers-with-at-least-5-direct-reports",
    desc="<p>Each row of <code>Employee</code> may point to a manager through <code>managerId</code> (which is the <code>id</code> of another employee, or <code>NULL</code> for someone with no manager). Find the managers that have <b>five or more</b> employees reporting directly to them.</p><p>Return only the manager's <code>name</code>. Any order.</p>",
    schema="CREATE TABLE Employee (id INTEGER PRIMARY KEY, name TEXT, department TEXT, managerId INTEGER);",
    starter="-- names of employees with at least 5 direct reports\nSELECT ",
    hints=["Count how many rows point at each managerId.", "Keep only the groups whose count is at least 5 (HAVING), ignoring NULL managers.", "Join the surviving manager ids back to Employee to get the names."],
    examples=[{"Employee": [[1, "Ola", "A", None], [2, "Pat", "A", 1], [3, "Quy", "A", 1], [4, "Rue", "A", 1], [5, "Sam", "B", 1], [6, "Tia", "B", 1], [7, "Uma", "B", 5]]}],
    edge=[{"Employee": []}, team(4), team(5), {"Employee": [[1, "A", "x", None], [2, "B", "x", 1]]}, {"Employee": team(5)["Employee"] + [[10 + k, "Z%d" % k, "x", 2] for k in range(5)]}],
    gen=gen570, oracle=oracle570,
    solutions=[sol("GROUP BY + HAVING + JOIN", "O(n)", "O(n)", "Count reports per manager id, keep counts of 5 or more, then look up the manager's name.",
                   "WITH counts AS (\n  SELECT managerId, COUNT(*) AS reports\n  FROM Employee\n  WHERE managerId IS NOT NULL\n  GROUP BY managerId\n  HAVING COUNT(*) >= 5\n)\nSELECT e.name\nFROM counts c\nJOIN Employee e ON e.id = c.managerId;"),
               sol("Correlated subquery", "O(n^2)", "O(1)", "For every employee, count the rows that name them as manager.",
                   "SELECT name\nFROM Employee e\nWHERE (SELECT COUNT(*) FROM Employee r WHERE r.managerId = e.id) >= 5;")],
)


# ------------------------------------------------------------------ 577
def gen577(rng):
    n = rng.randint(1, 8)
    names = NAMES[:]
    rng.shuffle(names)
    emp = [[i, names[i - 1], rng.choice([None, 1, 2]), rng.choice([500, 900, 1000, 2000])] for i in range(1, n + 1)]
    bon = [[e[0], pick(rng, [0, 300, 999, 1000, 1500, 4000])] for e in emp if rng.random() < 0.6]
    return {"Employee": emp, "Bonus": bon}


def oracle577(d):
    b = {e: v for e, v in d["Bonus"]}
    return [[n, b.get(i)] for i, n, s, sal in d["Employee"] if i not in b or b[i] < 1000]


P577 = sql_spec(
    slug="0577-employee-bonus", number=577, title="Employee Bonus", difficulty="Easy", tags=["sql", "join"],
    url=LEETCODE % "employee-bonus",
    desc="<p>Not every employee has a row in <code>Bonus</code>. List the <code>name</code> and <code>bonus</code> of every employee whose bonus is <b>less than 1000</b>, including employees who have <b>no</b> bonus row at all (their bonus shows as <code>NULL</code>). Exactly 1000 does not qualify.</p><p>Return columns <code>name</code>, <code>bonus</code>. Any order.</p>",
    schema="CREATE TABLE Employee (empId INTEGER PRIMARY KEY, name TEXT, supervisor INTEGER, salary INTEGER);\nCREATE TABLE Bonus (empId INTEGER PRIMARY KEY, bonus INTEGER);",
    starter="-- name and bonus of employees with bonus < 1000 or no bonus\nSELECT ",
    hints=["Employees without a bonus row must still be listed, so an inner join is not enough.", "LEFT JOIN Bonus from Employee.", "A missing bonus is NULL and NULL < 1000 is not true, so test IS NULL explicitly with OR."],
    examples=[{"Employee": [[1, "Dara", None, 5000], [2, "Eko", 1, 4000], [3, "Fen", 1, 3000], [4, "Gil", 2, 2000]], "Bonus": [[2, 2000], [4, 400]]}],
    edge=[{"Employee": [], "Bonus": []}, {"Employee": [[1, "A", None, 1]], "Bonus": []}, {"Employee": [[1, "A", None, 1], [2, "B", 1, 1]], "Bonus": [[1, 1000], [2, 5000]]}, {"Employee": [[1, "A", None, 1], [2, "B", 1, 1]], "Bonus": [[1, 0], [2, 999]]}],
    gen=gen577, oracle=oracle577,
    solutions=[sol("LEFT JOIN", "O(n+m)", "O(1)", "Keep all employees, attach their bonus if any, and filter on a small or missing bonus.",
                   "SELECT e.name, b.bonus\nFROM Employee e\nLEFT JOIN Bonus b ON b.empId = e.empId\nWHERE b.bonus < 1000 OR b.bonus IS NULL;"),
               sol("COALESCE", "O(n+m)", "O(1)", "Treat a missing bonus as 0 in the filter but still report NULL.",
                   "SELECT e.name, b.bonus\nFROM Employee e\nLEFT JOIN Bonus b ON b.empId = e.empId\nWHERE COALESCE(b.bonus, 0) < 1000;")],
)


# ------------------------------------------------------------------ 584
def gen584(rng):
    n = rng.randint(1, 10)
    names = NAMES[:]
    rng.shuffle(names)
    return {"Customer": [[i, names[i - 1], rng.choice([None, 1, 2, 3])] for i in range(1, n + 1)]}


def oracle584(d):
    return [[n] for i, n, r in d["Customer"] if r is None or r != 2]


P584 = sql_spec(
    slug="0584-find-customer-referee", number=584, title="Find Customer Referee", difficulty="Easy", tags=["sql", "null"],
    url=LEETCODE % "find-customer-referee",
    desc="<p>Each customer may have been referred by another customer (<code>referee_id</code>), or by nobody (<code>NULL</code>). Return the <code>name</code> of every customer who was <b>not referred by customer 2</b>. Customers with no referee count as not referred by 2.</p><p>Any order.</p>",
    schema="CREATE TABLE Customer (id INTEGER PRIMARY KEY, name TEXT, referee_id INTEGER);",
    starter="-- names of customers whose referee_id is not 2 (NULL counts too)\nSELECT ",
    hints=["Try WHERE referee_id <> 2 and look at which rows disappear.", "Comparing NULL to anything gives unknown, so those rows are dropped.", "Add OR referee_id IS NULL, or use the NULL-safe operator IS NOT 2."],
    examples=[{"Customer": [[1, "Will", None], [2, "Jane", None], [3, "Alex", 2], [4, "Bill", None], [5, "Zack", 1], [6, "Mark", 2]]}],
    edge=[{"Customer": []}, {"Customer": [[1, "A", 2], [2, "B", 2]]}, {"Customer": [[1, "A", None]]}, {"Customer": [[1, "A", 1], [2, "B", 3], [3, "C", 2]]}],
    gen=gen584, oracle=oracle584,
    solutions=[sol("Explicit NULL check", "O(n)", "O(1)", "Combine the inequality with an IS NULL test, because NULL rows fail the inequality.",
                   "SELECT name\nFROM Customer\nWHERE referee_id <> 2 OR referee_id IS NULL;"),
               sol("IS NOT", "O(n)", "O(1)", "SQLite's IS NOT compares NULL-safely, so it keeps NULL rows by itself.",
                   "SELECT name\nFROM Customer\nWHERE referee_id IS NOT 2;")],
)


# ------------------------------------------------------------------ 586
def gen586(rng):
    while True:
        n = rng.randint(2, 12)
        rows = [[i, rng.randint(1, 4)] for i in range(1, n + 1)]
        c = {}
        for _, cu in rows:
            c[cu] = c.get(cu, 0) + 1
        top = max(c.values())
        if list(c.values()).count(top) == 1:
            return {"Orders": rows}


def oracle586(d):
    c = {}
    for _, cu in d["Orders"]:
        c[cu] = c.get(cu, 0) + 1
    top = max(c.values())
    return [[cu] for cu, v in c.items() if v == top]


P586 = sql_spec(
    slug="0586-customer-placing-the-largest-number-of-orders", number=586, title="Customer Placing the Largest Number of Orders", difficulty="Easy", tags=["sql", "group-by", "aggregate"],
    url=LEETCODE % "customer-placing-the-largest-number-of-orders",
    desc="<p>Find the customer who placed the most orders. You may assume that in every test exactly one customer has the highest count, so there are no ties and the table is never empty.</p><p>Return one row with one column, <code>customer_number</code>.</p>",
    schema="CREATE TABLE Orders (order_number INTEGER PRIMARY KEY, customer_number INTEGER);",
    starter="-- the customer_number with the most orders\nSELECT ",
    hints=["Count orders per customer.", "Sort the groups by that count, biggest first.", "Because there is no tie, LIMIT 1 is enough."],
    examples=[{"Orders": [[1, 5], [2, 7], [3, 7], [4, 9]]}],
    edge=[{"Orders": [[1, 3]]}, {"Orders": [[1, 1], [2, 2], [3, 2]]}, {"Orders": [[1, 4], [2, 4], [3, 4], [4, 1], [5, 1]]}, {"Orders": [[1, 8], [2, 3], [3, 3], [4, 8], [5, 8]]}],
    gen=gen586, oracle=oracle586,
    solutions=[sol("GROUP BY, ORDER BY, LIMIT", "O(n log n)", "O(c)", "Group by customer, order groups by size descending and take the first.",
                   "SELECT customer_number\nFROM Orders\nGROUP BY customer_number\nORDER BY COUNT(*) DESC\nLIMIT 1;"),
               sol("HAVING against the maximum", "O(n)", "O(c)", "Keep the group whose count equals the largest count of any group.",
                   "WITH per AS (\n  SELECT customer_number, COUNT(*) AS cnt\n  FROM Orders\n  GROUP BY customer_number\n)\nSELECT customer_number\nFROM per\nWHERE cnt = (SELECT MAX(cnt) FROM per);")],
)


# ------------------------------------------------------------------ 596
def gen596(rng):
    n = rng.randint(3, 15)
    used, rows = set(), []
    for _ in range(n * 2):
        r = (rng.randint(1, 8), pick(rng, ["Math", "Art", "Bio"]))
        if r not in used:
            used.add(r)
            rows.append([r[0] and "S%d" % r[0], r[1]])
    return {"Courses": rows}


def oracle596(d):
    s = {}
    for st, c in d["Courses"]:
        s.setdefault(c, set()).add(st)
    return [[c] for c, v in s.items() if len(v) >= 5]


def course(c, k):
    return [["S%d" % i, c] for i in range(k)]


P596 = sql_spec(
    slug="0596-classes-more-than-5-students", number=596, title="Classes With At Least 5 Students", difficulty="Easy", tags=["sql", "group-by", "having"],
    url=LEETCODE % "classes-more-than-5-students",
    desc="<p>The <code>Courses</code> table lists which student takes which class. List every class that has <b>at least 5 distinct students</b>. Count each student once per class.</p><p>Return one column, <code>class</code>. Any order.</p>",
    schema="CREATE TABLE Courses (student TEXT, class TEXT, PRIMARY KEY (student, class));",
    starter="-- classes with 5 or more distinct students\nSELECT ",
    hints=["Group the rows by class.", "Count students per group; HAVING filters groups after counting.", "Use COUNT(DISTINCT student) >= 5."],
    examples=[{"Courses": [["Ann", "Math"], ["Bo", "Math"], ["Cy", "Math"], ["Di", "Math"], ["Ed", "Math"], ["Ann", "Art"], ["Bo", "Art"], ["Cy", "Bio"]]}],
    edge=[{"Courses": []}, {"Courses": course("Math", 4)}, {"Courses": course("Math", 5)}, {"Courses": course("Math", 5) + course("Art", 6) + course("Bio", 2)}],
    gen=gen596, oracle=oracle596,
    solutions=[sol("GROUP BY + HAVING", "O(n)", "O(c)", "Group by class and keep groups with at least five distinct students.",
                   "SELECT class\nFROM Courses\nGROUP BY class\nHAVING COUNT(DISTINCT student) >= 5;")],
)


# ------------------------------------------------------------------ 607
def gen607(rng):
    ns = rng.randint(2, 6)
    names = NAMES[:]
    rng.shuffle(names)
    sp = [[i, names[i - 1], rng.choice([50000, 70000])] for i in range(1, ns + 1)]
    nc = rng.randint(1, 3)
    comps = [[j, pick(rng, ["RED", "BLUE", "GREEN"]), pick(rng, ["Oslo", "Pune"])] for j in range(1, nc + 1)]
    orders = [[k, "2024-01-%02d" % (k + 1), rng.randint(1, nc), rng.randint(1, ns), rng.randint(1, 9) * 100] for k in range(1, rng.randint(1, 9))]
    return {"SalesPerson": sp, "Company": comps, "Orders": orders}


def oracle607(d):
    red = {c[0] for c in d["Company"] if c[1] == "RED"}
    bad = {o[3] for o in d["Orders"] if o[2] in red}
    return [[s[1]] for s in d["SalesPerson"] if s[0] not in bad]


P607 = sql_spec(
    slug="0607-sales-person", number=607, title="Sales Person", difficulty="Easy", tags=["sql", "join", "subquery"],
    url=LEETCODE % "sales-person",
    desc="<p>Find the <code>name</code> of every salesperson who has <b>never</b> made a sale to the company named <code>'RED'</code>. A salesperson with no orders at all qualifies. If no company is called RED, everybody qualifies.</p><p>Return one column, <code>name</code>. Any order.</p>",
    schema="CREATE TABLE SalesPerson (sales_id INTEGER PRIMARY KEY, name TEXT, salary INTEGER);\nCREATE TABLE Company (com_id INTEGER PRIMARY KEY, name TEXT, city TEXT);\nCREATE TABLE Orders (order_id INTEGER PRIMARY KEY, order_date TEXT, com_id INTEGER, sales_id INTEGER, amount INTEGER);",
    starter="-- salespeople with no order for company 'RED'\nSELECT ",
    hints=["First find the salespeople who DID sell to RED.", "Join Orders to Company and filter Company.name = 'RED' to get their sales_id values.", "Select salespeople whose sales_id is NOT in that set (NOT IN or NOT EXISTS)."],
    examples=[{"SalesPerson": [[1, "Joy", 90000], [2, "Kit", 60000], [3, "Lou", 70000]], "Company": [[1, "RED", "Boston"], [2, "ORANGE", "NYC"]], "Orders": [[1, "2024-01-01", 2, 1, 100], [2, "2024-01-02", 1, 2, 300], [3, "2024-01-03", 2, 3, 50]]}],
    edge=[{"SalesPerson": [], "Company": [], "Orders": []}, {"SalesPerson": [[1, "A", 1]], "Company": [], "Orders": []}, {"SalesPerson": [[1, "A", 1], [2, "B", 1]], "Company": [[1, "RED", "x"]], "Orders": [[1, "2024-01-01", 1, 1, 5], [2, "2024-01-02", 1, 2, 5]]}, {"SalesPerson": [[1, "A", 1], [2, "B", 1]], "Company": [[1, "RED", "x"], [2, "BLUE", "y"]], "Orders": [[1, "2024-01-01", 1, 1, 5], [2, "2024-01-02", 2, 1, 5], [3, "2024-01-03", 2, 2, 5]]}],
    gen=gen607, oracle=oracle607,
    solutions=[sol("NOT IN a RED-sellers CTE", "O(n)", "O(n)", "Collect the sales_id of everybody who sold to RED, then exclude them.",
                   "WITH red_sellers AS (\n  SELECT o.sales_id\n  FROM Orders o\n  JOIN Company c ON c.com_id = o.com_id\n  WHERE c.name = 'RED'\n)\nSELECT name\nFROM SalesPerson\nWHERE sales_id NOT IN (SELECT sales_id FROM red_sellers);"),
               sol("LEFT JOIN anti-join", "O(n)", "O(n)", "Left join each salesperson to their RED orders and keep those with no match.",
                   "SELECT s.name\nFROM SalesPerson s\nLEFT JOIN (\n  SELECT o.sales_id\n  FROM Orders o JOIN Company c ON c.com_id = o.com_id\n  WHERE c.name = 'RED'\n) r ON r.sales_id = s.sales_id\nGROUP BY s.sales_id, s.name\nHAVING COUNT(r.sales_id) = 0;")],
)


# ------------------------------------------------------------------ 1141
def gen1141(rng):
    pool = ["2019-06-27", "2019-06-28", "2019-07-10", "2019-07-26", "2019-07-27", "2019-07-28"]
    rows = []
    for k in range(rng.randint(2, 15)):
        rows.append([rng.randint(1, 4), rng.randint(1, 3), pick(rng, pool), pick(rng, ["open_session", "scroll_down", "end_session", "send_message"])])
    return {"Activity": rows}


def oracle1141(d):
    s = {}
    for u, ses, day, t in d["Activity"]:
        if "2019-06-28" <= day <= "2019-07-27":
            s.setdefault(day, set()).add(u)
    return sorted([day, len(v)] for day, v in s.items())


P1141 = sql_spec(
    slug="1141-user-activity-for-the-past-30-days-i", number=1141, title="User Activity for the Past 30 Days I", difficulty="Easy", tags=["sql", "group-by", "date"],
    url=LEETCODE % "user-activity-for-the-past-30-days-i",
    desc="<p>The <code>Activity</code> table logs what users do in sessions. Treat <code>2019-07-27</code> as today. Consider the 30 days ending on that date, <b>inclusive at both ends</b> (so <code>2019-06-28</code> through <code>2019-07-27</code>). For each day in that window with any activity, report the number of <b>distinct</b> active users.</p><p>Return <code>day</code> and <code>active_users</code>. Days with no activity are left out. Any order.</p>",
    schema="CREATE TABLE Activity (user_id INTEGER, session_id INTEGER, activity_date TEXT, activity_type TEXT);",
    starter="-- day, active_users for 2019-06-28 .. 2019-07-27\nSELECT ",
    hints=["First restrict activity_date to the 30-day window.", "BETWEEN '2019-06-28' AND '2019-07-27' works on ISO text dates.", "GROUP BY the date and count distinct user_id; alias the date as day."],
    examples=[{"Activity": [[1, 1, "2019-07-20", "open_session"], [1, 1, "2019-07-20", "scroll_down"], [2, 4, "2019-07-20", "open_session"], [2, 4, "2019-07-21", "send_message"], [3, 2, "2019-06-20", "open_session"], [4, 3, "2019-07-21", "open_session"]]}],
    edge=[{"Activity": []}, {"Activity": [[1, 1, "2019-06-27", "open_session"], [1, 1, "2019-07-28", "open_session"]]}, {"Activity": [[1, 1, "2019-06-28", "open_session"], [2, 1, "2019-07-27", "open_session"]]}, {"Activity": [[5, 1, "2019-07-01", "a"], [5, 2, "2019-07-01", "b"], [5, 3, "2019-07-01", "c"]]}],
    gen=gen1141, oracle=oracle1141,
    solutions=[sol("Filter then GROUP BY", "O(n)", "O(d)", "Keep rows inside the window, group by date and count distinct users.",
                   "SELECT activity_date AS day,\n       COUNT(DISTINCT user_id) AS active_users\nFROM Activity\nWHERE activity_date BETWEEN '2019-06-28' AND '2019-07-27'\nGROUP BY activity_date;"),
               sol("Distinct pairs first", "O(n)", "O(n)", "Reduce to distinct (day, user) pairs, then count pairs per day.",
                   "WITH pairs AS (\n  SELECT DISTINCT activity_date, user_id\n  FROM Activity\n  WHERE activity_date >= date('2019-07-27', '-29 day') AND activity_date <= '2019-07-27'\n)\nSELECT activity_date AS day, COUNT(*) AS active_users\nFROM pairs\nGROUP BY activity_date;")],
)


# ------------------------------------------------------------------ 1661
def gen1661(rng):
    rows = []
    for m in range(rng.randint(1, 3)):
        for p in range(rng.randint(1, 3)):
            s = rng.randint(0, 500) / 100
            e = round(s + rng.randint(1, 400) / 100, 2)
            rows += [[m, p, "start", round(s, 2)], [m, p, "end", e]]
    rng.shuffle(rows)
    return {"Activity": rows}


def oracle1661(d):
    st, en = {}, {}
    for m, p, t, ts in d["Activity"]:
        (st if t == "start" else en)[(m, p)] = ts
    per = {}
    for k in st:
        per.setdefault(k[0], []).append(en[k] - st[k])
    return sorted([m, round(sum(v) / len(v), 3)] for m, v in per.items())


P1661 = sql_spec(
    slug="1661-average-time-of-process-per-machine", number=1661, title="Average Time of Process per Machine", difficulty="Easy", tags=["sql", "join", "group-by", "aggregate"],
    url=LEETCODE % "average-time-of-process-per-machine",
    desc="<p>Each machine runs several processes. For every (machine, process) pair there is exactly one <code>'start'</code> row and one <code>'end'</code> row in <code>Activity</code>, with a numeric <code>timestamp</code> in seconds. A process's duration is end minus start.</p><p>For each machine, return the <b>average duration</b> of its processes, rounded to <b>3 decimal places</b>. Columns: <code>machine_id</code>, <code>processing_time</code>. Any order.</p>",
    schema="CREATE TABLE Activity (machine_id INTEGER, process_id INTEGER, activity_type TEXT, timestamp REAL, PRIMARY KEY (machine_id, process_id, activity_type));",
    starter="-- machine_id and average process duration rounded to 3 decimals\nSELECT ",
    hints=["Put the start row and the end row of the same process side by side.", "Self-join Activity on machine_id and process_id, with one side 'start' and the other 'end'.", "Then GROUP BY machine_id and take ROUND(AVG(e.timestamp - s.timestamp), 3)."],
    examples=[{"Activity": [[0, 0, "start", 0.5], [0, 0, "end", 2.0], [0, 1, "start", 3.0], [0, 1, "end", 4.5], [1, 0, "start", 1.0], [1, 0, "end", 1.25]]}],
    edge=[{"Activity": []}, {"Activity": [[7, 3, "start", 1.0], [7, 3, "end", 9.5]]}, {"Activity": [[1, 1, "end", 5.0], [1, 1, "start", 2.0], [1, 2, "start", 0.0], [1, 2, "end", 1.0]]}, {"Activity": [[1, 1, "start", 0.0], [1, 1, "end", 0.01], [1, 2, "start", 0.0], [1, 2, "end", 0.02]]}],
    gen=gen1661, oracle=oracle1661,
    solutions=[sol("Self join start/end", "O(n)", "O(m)", "Pair each start row with its end row, subtract, and average per machine.",
                   "SELECT s.machine_id,\n       ROUND(AVG(e.timestamp - s.timestamp), 3) AS processing_time\nFROM Activity s\nJOIN Activity e\n  ON e.machine_id = s.machine_id\n AND e.process_id = s.process_id\n AND e.activity_type = 'end'\nWHERE s.activity_type = 'start'\nGROUP BY s.machine_id;"),
               sol("Signed sum", "O(n)", "O(m)", "Add end timestamps and subtract start timestamps; divide by the number of processes (half the rows).",
                   "SELECT machine_id,\n       ROUND(SUM(CASE WHEN activity_type = 'end' THEN timestamp ELSE -timestamp END) / (COUNT(*) / 2.0), 3) AS processing_time\nFROM Activity\nGROUP BY machine_id;")],
)


# ------------------------------------------------------------------ 1934
def gen1934(rng):
    n = rng.randint(2, 6)
    signups = [[i, "2024-01-01 00:00:00"] for i in range(1, n + 1)]
    conf, used = [], set()
    for i in range(1, n + 1):
        if rng.random() < 0.25:
            continue
        for h in rng.sample(range(10, 20), rng.randint(1, 5)):
            conf.append([i, "2024-02-01 %02d:00:00" % h, pick(rng, ["confirmed", "timeout"])])
    return {"Signups": signups, "Confirmations": conf}


def oracle1934(d):
    tot, ok = {}, {}
    for u, t, a in d["Confirmations"]:
        tot[u] = tot.get(u, 0) + 1
        ok[u] = ok.get(u, 0) + (a == "confirmed")
    return [[u, r2(ok.get(u, 0), tot.get(u, 0))] for u, _ in d["Signups"]]


P1934 = sql_spec(
    slug="1934-confirmation-rate", number=1934, title="Confirmation Rate", difficulty="Medium", tags=["sql", "join", "group-by", "aggregate"],
    url=LEETCODE % "confirmation-rate",
    desc="<p>Every user in <code>Signups</code> may have requested confirmation messages; each request is a row in <code>Confirmations</code> whose <code>action</code> is <code>'confirmed'</code> or <code>'timeout'</code>. A user's <b>confirmation rate</b> is the number of <code>'confirmed'</code> requests divided by their total requests, rounded to <b>2 decimals</b>. A user with no requests has rate <code>0</code>.</p><p>Return <code>user_id</code> and <code>confirmation_rate</code> for every user in <code>Signups</code>. Any order.</p>",
    schema="CREATE TABLE Signups (user_id INTEGER PRIMARY KEY, time_stamp TEXT);\nCREATE TABLE Confirmations (user_id INTEGER, time_stamp TEXT, action TEXT, PRIMARY KEY (user_id, time_stamp));",
    starter="-- user_id and confirmation_rate (2 decimals, 0 if no requests)\nSELECT ",
    hints=["Users without any confirmation rows must still appear, so start from Signups with a LEFT JOIN.", "A 1/0 flag for action = 'confirmed' averages to the rate.", "AVG over a LEFT JOIN ignores nothing here, but it is NULL for no requests: wrap with IFNULL(..., 0) and ROUND(..., 2)."],
    examples=[{"Signups": [[1, "2024-01-01 00:00:00"], [2, "2024-01-01 00:00:00"], [3, "2024-01-01 00:00:00"]], "Confirmations": [[1, "2024-02-01 10:00:00", "confirmed"], [1, "2024-02-01 11:00:00", "timeout"], [1, "2024-02-01 12:00:00", "timeout"], [2, "2024-02-01 10:00:00", "confirmed"]]}],
    example_notes=["User 1 confirmed 1 of 3 (0.33), user 2 confirmed 1 of 1 (1.00), user 3 never asked (0.00)."],
    edge=[{"Signups": [], "Confirmations": []}, {"Signups": [[1, "x"]], "Confirmations": []}, {"Signups": [[1, "x"], [2, "x"]], "Confirmations": [[1, "t1", "timeout"], [2, "t1", "confirmed"], [2, "t2", "confirmed"]]}, {"Signups": [[1, "x"]], "Confirmations": [[1, "t1", "confirmed"], [1, "t2", "timeout"]]}],
    gen=gen1934, oracle=oracle1934,
    solutions=[sol("LEFT JOIN + AVG flag", "O(n+m)", "O(n)", "Join each user to their requests; the average of a confirmed flag is the rate, and NULL becomes 0.",
                   "SELECT s.user_id,\n       ROUND(IFNULL(AVG(c.action = 'confirmed'), 0), 2) AS confirmation_rate\nFROM Signups s\nLEFT JOIN Confirmations c ON c.user_id = s.user_id\nGROUP BY s.user_id;"),
               sol("Pre-aggregate then join", "O(n+m)", "O(n)", "Count confirmed and total requests per user in a CTE, then divide.",
                   "WITH per AS (\n  SELECT user_id,\n         SUM(action = 'confirmed') AS ok,\n         COUNT(*) AS total\n  FROM Confirmations\n  GROUP BY user_id\n)\nSELECT s.user_id,\n       CASE WHEN p.total IS NULL THEN 0.0 ELSE ROUND(1.0 * p.ok / p.total, 2) END AS confirmation_rate\nFROM Signups s\nLEFT JOIN per p ON p.user_id = s.user_id;")],
)


# ------------------------------------------------------------------ 2356
def gen2356(rng):
    rows, used = [], set()
    for _ in range(rng.randint(3, 14)):
        r = (rng.randint(1, 4), rng.randint(1, 5), rng.randint(1, 3))
        if (r[1], r[2]) in used:
            continue
        used.add((r[1], r[2]))
        rows.append(list(r))
    return {"Teacher": rows}


def oracle2356(d):
    s = {}
    for t, sub, dep in d["Teacher"]:
        s.setdefault(t, set()).add(sub)
    return sorted([t, len(v)] for t, v in s.items())


P2356 = sql_spec(
    slug="2356-number-of-unique-subjects-taught-by-each-teacher", number=2356, title="Number of Unique Subjects Taught by Each Teacher", difficulty="Easy", tags=["sql", "group-by", "aggregate"],
    url=LEETCODE % "number-of-unique-subjects-taught-by-each-teacher",
    desc="<p>A teacher can teach the same subject in several departments, so a subject may appear in more than one row for the same teacher. For every teacher in <code>Teacher</code>, count how many <b>different subjects</b> they teach.</p><p>Return <code>teacher_id</code> and <code>cnt</code>. Any order.</p>",
    schema="CREATE TABLE Teacher (teacher_id INTEGER, subject_id INTEGER, dept_id INTEGER, PRIMARY KEY (subject_id, dept_id));",
    starter="-- teacher_id and the number of distinct subjects they teach (as cnt)\nSELECT ",
    hints=["Group the rows by teacher.", "Counting rows would count a subject once per department.", "COUNT(DISTINCT subject_id) AS cnt."],
    examples=[{"Teacher": [[1, 2, 3], [1, 2, 4], [1, 3, 3], [2, 1, 1], [2, 2, 1], [2, 3, 1], [2, 4, 1]]}],
    edge=[{"Teacher": []}, {"Teacher": [[1, 1, 1]]}, {"Teacher": [[1, 5, 1], [1, 5, 2], [1, 5, 3]]}, {"Teacher": [[1, 1, 1], [2, 2, 1], [3, 3, 1]]}],
    gen=gen2356, oracle=oracle2356,
    solutions=[sol("COUNT DISTINCT", "O(n)", "O(t)", "Group by teacher and count distinct subject ids.",
                   "SELECT teacher_id,\n       COUNT(DISTINCT subject_id) AS cnt\nFROM Teacher\nGROUP BY teacher_id;"),
               sol("Distinct pairs then count", "O(n)", "O(n)", "Drop the department to get unique (teacher, subject) pairs and count them.",
                   "WITH pairs AS (\n  SELECT DISTINCT teacher_id, subject_id FROM Teacher\n)\nSELECT teacher_id, COUNT(*) AS cnt\nFROM pairs\nGROUP BY teacher_id;")],
)

PROBLEMS = [P511, P512, P550, P570, P577, P584, P586, P596, P607, P1141, P1661, P1934, P2356]
