"""SQL pack 4: ranking, islands, medians, pivots, recursive CTEs."""
import datetime
import random
from fractions import Fraction
from sqllib import LEETCODE, NAMES, pick, sol, sql_spec


# ------------------------------------------------------------------ 178 Rank Scores
def gen178(rng):
    n = rng.randint(1, 10)
    return {"Scores": [[i, pick(rng, [2.5, 3.0, 3.5, 4.0, 4.5])] for i in range(1, n + 1)]}


def oracle178(d):
    ds = sorted({r[1] for r in d["Scores"]}, reverse=True)
    return [[s, ds.index(s) + 1] for s in sorted((r[1] for r in d["Scores"]), reverse=True)]


P178 = sql_spec(
    slug="0178-rank-scores", number=178, title="Rank Scores", difficulty="Medium", tags=["sql", "window"],
    url=LEETCODE % "rank-scores", ordered=True,
    desc="<p>A quiz table stores one score per attempt. Rank the scores from highest to lowest using <b>dense ranking</b>: the best score gets rank 1, equal scores share a rank, and the next lower score gets the next integer with no gaps (so after two attempts tied at rank 1 comes rank 2, not 3).</p>"
         "<p>Return two columns, <code>score</code> and <code>ranking</code>, one row per attempt, sorted by score from highest to lowest. Tied attempts produce identical rows, so the order is fully determined.</p>",
    schema="CREATE TABLE Scores (id INTEGER PRIMARY KEY, score REAL);",
    starter="-- Return score and its dense rank (ranking), highest score first\nSELECT ",
    hints=["Equal scores must get the same rank, and ranks must not skip numbers. Which window function behaves like that?",
           "DENSE_RANK() OVER (ORDER BY score DESC) does the ranking for you.",
           "Select score, DENSE_RANK() OVER (ORDER BY score DESC) AS ranking FROM Scores, then ORDER BY score DESC."],
    examples=[{"Scores": [[1, 3.5], [2, 3.65], [3, 4.0], [4, 3.85], [5, 4.0], [6, 3.65]]}, {"Scores": [[1, 90.0], [2, 90.0], [3, 75.5]]}],
    edge=[{"Scores": []}, {"Scores": [[1, 5.0]]}, {"Scores": [[1, 2.0], [2, 2.0], [3, 2.0]]}, {"Scores": [[1, 1.0], [2, 2.0], [3, 3.0], [4, 4.0]]}],
    gen=gen178, oracle=oracle178,
    solutions=[
        sol("DENSE_RANK window", "O(n log n)", "O(n)", "DENSE_RANK numbers the distinct score levels from the top without gaps; equal scores share a level.",
            "SELECT score,\n       DENSE_RANK() OVER (ORDER BY score DESC) AS ranking\nFROM Scores\nORDER BY score DESC;"),
        sol("Count distinct higher scores", "O(n^2)", "O(1)", "The rank of a score is 1 plus the number of distinct scores strictly above it.",
            "SELECT s.score,\n       (SELECT COUNT(DISTINCT t.score) FROM Scores t WHERE t.score > s.score) + 1 AS ranking\nFROM Scores s\nORDER BY s.score DESC;"),
    ],
)


# ------------------------------------------------------------------ 180 Consecutive Numbers
def gen180(rng):
    n = rng.randint(3, 12)
    ids = sorted(rng.sample(range(1, 30), n))
    pool = [1, 2, 3]
    out, cur = [], pick(rng, pool)
    for i in ids:
        if rng.random() < 0.35:
            cur = pick(rng, pool)
        out.append([i, cur])
    return {"Logs": out}


def oracle180(d):
    rows = sorted(d["Logs"])
    res = set()
    for i in range(len(rows) - 2):
        if rows[i][1] == rows[i + 1][1] == rows[i + 2][1]:
            res.add(rows[i][1])
    return [[x] for x in sorted(res)]


P180 = sql_spec(
    slug="0180-consecutive-numbers", number=180, title="Consecutive Numbers", difficulty="Medium", tags=["sql", "window", "self-join"],
    url=LEETCODE % "consecutive-numbers",
    desc="<p>The <code>Logs</code> table records a number for each log id. Sort the rows by <code>id</code>. Find every value of <code>num</code> that occupies <b>at least three adjacent rows</b> in that order (adjacent means neighbours in the sorted list, even if the ids themselves skip values).</p>"
         "<p>Return a single column <code>num</code> with each qualifying value listed once. Row order does not matter.</p>",
    schema="CREATE TABLE Logs (id INTEGER PRIMARY KEY, num INTEGER);",
    starter="-- Return each num that appears in 3 or more adjacent rows (by id order)\nSELECT ",
    hints=["Compare each row with the rows just before and after it in id order.",
           "LAG(num, 1) and LAG(num, 2) OVER (ORDER BY id) give the two previous values.",
           "Wrap the LAG columns in a CTE, keep rows where num equals both, and SELECT DISTINCT num."],
    examples=[{"Logs": [[1, 5], [2, 5], [3, 5], [4, 7], [5, 7], [6, 5], [7, 5]]}, {"Logs": [[1, 2], [2, 2], [3, 4], [4, 4], [5, 4], [6, 4], [7, 2]]}],
    edge=[{"Logs": []}, {"Logs": [[1, 1], [2, 1]]}, {"Logs": [[1, 1], [2, 1], [3, 1]]}, {"Logs": [[1, 1], [2, 1], [5, 1], [9, 2], [10, 2], [11, 2]]}, {"Logs": [[1, 3], [2, 4], [3, 3], [4, 4]]}],
    gen=gen180, oracle=oracle180,
    solutions=[
        sol("LAG window", "O(n log n)", "O(n)", "Pull the two previous values into each row; a row whose value equals both closes a run of three.",
            "WITH w AS (\n  SELECT num,\n         LAG(num, 1) OVER (ORDER BY id) AS p1,\n         LAG(num, 2) OVER (ORDER BY id) AS p2\n  FROM Logs\n)\nSELECT DISTINCT num\nFROM w\nWHERE num = p1 AND num = p2;"),
        sol("Row-number islands", "O(n log n)", "O(n)", "Subtracting the per-value row number from the global row number is constant inside one run; count run lengths.",
            "WITH r AS (\n  SELECT num,\n         ROW_NUMBER() OVER (ORDER BY id)\n         - ROW_NUMBER() OVER (PARTITION BY num ORDER BY id) AS grp\n  FROM Logs\n)\nSELECT DISTINCT num\nFROM r\nGROUP BY num, grp\nHAVING COUNT(*) >= 3;"),
    ],
)


# ------------------------------------------------------------------ 262 Trips and Users
def gen262(rng):
    users = []
    for i in range(1, 5):
        users.append([i, "Yes" if rng.random() < 0.25 else "No", "client"])
    for i in range(11, 15):
        users.append([i, "Yes" if rng.random() < 0.25 else "No", "driver"])
    days = ["2013-09-30", "2013-10-01", "2013-10-02", "2013-10-03", "2013-10-04"]
    trips = []
    for i in range(1, rng.randint(3, 12) + 1):
        trips.append([i, rng.randint(1, 4), rng.randint(11, 14), rng.randint(1, 3),
                      pick(rng, ["completed", "completed", "cancelled_by_driver", "cancelled_by_client"]), pick(rng, days)])
    return {"Users": users, "Trips": trips}


def oracle262(d):
    banned = {u[0] for u in d["Users"] if u[1] == "Yes"}
    agg = {}
    for _id, c, dr, _city, st, day in d["Trips"]:
        if not ("2013-10-01" <= day <= "2013-10-03") or c in banned or dr in banned:
            continue
        t, x = agg.get(day, (0, 0))
        agg[day] = (t + 1, x + (1 if st != "completed" else 0))
    return [[day, ((200 * x + t) // (2 * t)) / 100.0] for day, (t, x) in sorted(agg.items())]


P262 = sql_spec(
    slug="0262-trips-and-users", number=262, title="Trips and Users", difficulty="Hard", tags=["sql", "join", "group-by", "aggregate"],
    url=LEETCODE % "trips-and-users",
    desc="<p>A ride-hailing service keeps a <code>Trips</code> table and a <code>Users</code> table. Each trip has a client and a driver (both are user ids), a status of <code>completed</code>, <code>cancelled_by_driver</code> or <code>cancelled_by_client</code>, and a request date. A user is either banned (<code>banned = 'Yes'</code>) or not.</p>"
         "<p>For each day from <code>2013-10-01</code> to <code>2013-10-03</code> inclusive, compute the <b>cancellation rate</b>: the number of trips whose status is not <code>completed</code> divided by the total number of trips, counting <b>only trips where both the client and the driver are not banned</b>. Round to 2 decimals.</p>"
         "<p>Return <code>day</code> and <code>cancellation_rate</code>. Days with no qualifying trip are left out. Row order does not matter.</p>",
    schema="CREATE TABLE Users (users_id INTEGER PRIMARY KEY, banned TEXT, role TEXT);\nCREATE TABLE Trips (id INTEGER PRIMARY KEY, client_id INTEGER, driver_id INTEGER, city_id INTEGER, status TEXT, request_at TEXT);",
    starter="-- Return day and cancellation_rate for 2013-10-01..2013-10-03, unbanned client and driver only\nSELECT ",
    hints=["First decide which trips count: both the client and the driver must be unbanned, and the date must be in range.",
           "Join Users twice (once as client, once as driver) with banned = 'No', then GROUP BY request_at.",
           "The rate is ROUND(1.0 * SUM(status <> 'completed') / COUNT(*), 2); the comparison yields 1 or 0 in SQLite."],
    examples=[{"Users": [[1, "No", "client"], [2, "Yes", "client"], [3, "No", "client"], [10, "No", "driver"], [11, "No", "driver"], [12, "Yes", "driver"]],
               "Trips": [[1, 1, 10, 1, "completed", "2013-10-01"], [2, 2, 11, 1, "cancelled_by_driver", "2013-10-01"], [3, 3, 11, 1, "completed", "2013-10-01"],
                         [4, 3, 10, 1, "cancelled_by_client", "2013-10-02"], [5, 1, 12, 1, "completed", "2013-10-02"], [6, 1, 11, 1, "completed", "2013-10-03"],
                         [7, 3, 10, 1, "completed", "2013-10-04"]]}],
    edge=[{"Users": [[1, "No", "client"], [10, "No", "driver"]], "Trips": []},
          {"Users": [[1, "Yes", "client"], [10, "No", "driver"]], "Trips": [[1, 1, 10, 1, "completed", "2013-10-01"]]},
          {"Users": [[1, "No", "client"], [10, "No", "driver"]], "Trips": [[1, 1, 10, 1, "cancelled_by_client", "2013-10-02"], [2, 1, 10, 1, "cancelled_by_driver", "2013-10-02"]]},
          {"Users": [[1, "No", "client"], [10, "No", "driver"]], "Trips": [[1, 1, 10, 1, "completed", "2013-09-30"], [2, 1, 10, 1, "completed", "2013-10-03"], [3, 1, 10, 1, "cancelled_by_driver", "2013-10-03"], [4, 1, 10, 1, "completed", "2013-10-03"], [5, 1, 10, 1, "completed", "2013-10-03"], [6, 1, 10, 1, "completed", "2013-10-03"], [7, 1, 10, 1, "completed", "2013-10-03"], [8, 1, 10, 1, "completed", "2013-10-03"]]}],
    gen=gen262, oracle=oracle262,
    solutions=[
        sol("Join unbanned users", "O(n)", "O(n)", "Join the client and the driver to Users rows with banned = 'No', filter the dates, and average the cancelled flag per day.",
            "SELECT t.request_at AS day,\n       ROUND(1.0 * SUM(t.status <> 'completed') / COUNT(*), 2) AS cancellation_rate\nFROM Trips t\nJOIN Users c ON c.users_id = t.client_id AND c.banned = 'No'\nJOIN Users d ON d.users_id = t.driver_id AND d.banned = 'No'\nWHERE t.request_at BETWEEN '2013-10-01' AND '2013-10-03'\nGROUP BY t.request_at;"),
        sol("Filter with NOT IN banned", "O(n)", "O(n)", "Exclude trips whose client or driver is in the set of banned ids.",
            "WITH ok AS (\n  SELECT request_at, status\n  FROM Trips\n  WHERE request_at BETWEEN '2013-10-01' AND '2013-10-03'\n    AND client_id NOT IN (SELECT users_id FROM Users WHERE banned = 'Yes')\n    AND driver_id NOT IN (SELECT users_id FROM Users WHERE banned = 'Yes')\n)\nSELECT request_at AS day,\n       ROUND(1.0 * SUM(CASE WHEN status = 'completed' THEN 0 ELSE 1 END) / COUNT(*), 2) AS cancellation_rate\nFROM ok\nGROUP BY request_at;"),
    ],
)


# ------------------------------------------------------------------ 569 Median Employee Salary
def gen569(rng):
    n = rng.randint(3, 14)
    return {"Employee": [[i, pick(rng, ["Acme", "Bolt", "Core"]), pick(rng, [100, 200, 300, 400])] for i in range(1, n + 1)]}


def oracle569(d):
    by = {}
    for i, c, s in d["Employee"]:
        by.setdefault(c, []).append((s, i))
    out = []
    for c, lst in by.items():
        lst.sort()
        n = len(lst)
        for pos in sorted({(n + 1) // 2, (n + 2) // 2}):
            s, i = lst[pos - 1]
            out.append([i, c, s])
    return out


P569 = sql_spec(
    slug="0569-median-employee-salary", number=569, title="Median Employee Salary", difficulty="Hard", tags=["sql", "window", "aggregate"],
    url=LEETCODE % "median-employee-salary",
    desc="<p>Each employee belongs to one company and has a salary. For every company, return the row or rows that sit in the <b>middle</b> of that company's employees when sorted by salary. If the company has an odd number of employees, return the single middle row; if even, return the two middle rows.</p>"
         "<p>Several employees of a company may share the same salary, so break ties by <code>id</code> (smaller id first) when ordering. Return <code>id</code>, <code>company</code> and <code>salary</code> for each chosen row. Row order does not matter.</p>",
    schema="CREATE TABLE Employee (id INTEGER PRIMARY KEY, company TEXT, salary INTEGER);",
    starter="-- Return id, company, salary of the middle row(s) of each company (order by salary, then id)\nSELECT ",
    hints=["Number the employees inside each company in salary order, and also count how many each company has.",
           "ROW_NUMBER() OVER (PARTITION BY company ORDER BY salary, id) and COUNT(*) OVER (PARTITION BY company).",
           "With n employees the middle positions are (n+1)/2 and (n+2)/2 using integer division."],
    examples=[{"Employee": [[1, "Acme", 500], [2, "Acme", 300], [3, "Acme", 400], [4, "Bolt", 700], [5, "Bolt", 100], [6, "Bolt", 900], [7, "Bolt", 100]]}],
    edge=[{"Employee": [[1, "A", 10]]}, {"Employee": [[1, "A", 10], [2, "A", 10]]}, {"Employee": [[1, "A", 5], [2, "A", 5], [3, "A", 5], [4, "A", 5]]},
          {"Employee": [[1, "A", 1], [2, "B", 2], [3, "A", 3], [4, "B", 4], [5, "A", 5]]}],
    gen=gen569, oracle=oracle569,
    solutions=[
        sol("ROW_NUMBER with integer middle", "O(n log n)", "O(n)", "Rank rows per company by (salary, id) and keep positions (n+1)/2 and (n+2)/2, which are the same row for odd n.",
            "WITH r AS (\n  SELECT id, company, salary,\n         ROW_NUMBER() OVER (PARTITION BY company ORDER BY salary, id) AS rn,\n         COUNT(*) OVER (PARTITION BY company) AS cnt\n  FROM Employee\n)\nSELECT id, company, salary\nFROM r\nWHERE rn IN ((cnt + 1) / 2, (cnt + 2) / 2);"),
        sol("Range around n/2", "O(n log n)", "O(n)", "A position is a median when it lies between n/2 and n/2 + 1.",
            "WITH r AS (\n  SELECT id, company, salary,\n         ROW_NUMBER() OVER (PARTITION BY company ORDER BY salary, id) AS rn,\n         COUNT(*) OVER (PARTITION BY company) AS cnt\n  FROM Employee\n)\nSELECT id, company, salary\nFROM r\nWHERE rn BETWEEN cnt * 1.0 / 2 AND cnt / 2 + 1;"),
    ],
)


# ------------------------------------------------------------------ 571 Median from frequencies
def gen571(rng):
    k = rng.randint(1, 6)
    nums = sorted(rng.sample(range(0, 12), k))
    return {"Numbers": [[n, rng.randint(1, 4)] for n in nums]}


def oracle571(d):
    lst = []
    for n, f in sorted(d["Numbers"]):
        lst += [n] * f
    m = len(lst)
    return [[round((lst[(m + 1) // 2 - 1] + lst[(m + 2) // 2 - 1]) / 2.0, 1)]]


P571 = sql_spec(
    slug="0571-find-median-given-frequency-of-numbers", number=571, title="Find Median Given Frequency of Numbers", difficulty="Hard",
    tags=["sql", "window", "aggregate"], url=LEETCODE % "find-median-given-frequency-of-numbers",
    desc="<p>The <code>Numbers</code> table is a compressed list: each row says that value <code>num</code> occurs <code>frequency</code> times (frequency is at least 1, and every <code>num</code> is listed once). Imagine writing the numbers out in full and sorting them. Return the <b>median</b> of that expanded list, rounded to 1 decimal place.</p>"
         "<p>The median of an even-sized list is the average of its two middle values. Return one row with one column <code>median</code>. You may assume the table is not empty.</p>",
    schema="CREATE TABLE Numbers (num INTEGER PRIMARY KEY, frequency INTEGER);",
    starter="-- Return one row: the median (rounded to 1 decimal) of the expanded list\nSELECT ",
    hints=["You never need to expand the list. Work out the running total of frequencies in order of num.",
           "With total T, the middle positions are (T+1)/2 and (T+2)/2 (integer division). A value covers positions (running - frequency, running].",
           "Keep the values whose interval contains either middle position and take ROUND(AVG(num), 1)."],
    examples=[{"Numbers": [[0, 7], [1, 1], [2, 3], [3, 1]]}, {"Numbers": [[5, 2], [8, 2]]}],
    edge=[{"Numbers": [[4, 1]]}, {"Numbers": [[1, 1], [2, 1]]}, {"Numbers": [[3, 5], [9, 1]]}, {"Numbers": [[1, 2], [2, 1], [3, 2]]}],
    gen=gen571, oracle=oracle571,
    solutions=[
        sol("Running total window", "O(n log n)", "O(n)", "Give each value the interval of positions it occupies; the median is the average of values covering the two middle positions.",
            "WITH c AS (\n  SELECT num,\n         SUM(frequency) OVER (ORDER BY num) AS hi,\n         SUM(frequency) OVER (ORDER BY num) - frequency AS lo,\n         SUM(frequency) OVER () AS total\n  FROM Numbers\n)\nSELECT ROUND(AVG(num), 1) AS median\nFROM c\nWHERE lo < (total + 2) / 2\n  AND hi >= (total + 1) / 2;"),
        sol("Correlated subqueries", "O(n^2)", "O(1)", "Compute the cumulative count below and up to each value with subqueries instead of a window.",
            "SELECT ROUND(AVG(n.num), 1) AS median\nFROM Numbers n\nWHERE IFNULL((SELECT SUM(frequency) FROM Numbers WHERE num < n.num), 0)\n        < ((SELECT SUM(frequency) FROM Numbers) + 2) / 2\n  AND (SELECT SUM(frequency) FROM Numbers WHERE num <= n.num)\n        >= ((SELECT SUM(frequency) FROM Numbers) + 1) / 2;"),
    ],
)


# ------------------------------------------------------------------ 579 Cumulative Salary
def gen579(rng):
    rows = []
    for e in range(1, rng.randint(2, 4) + 1):
        for m in sorted(rng.sample(range(1, 9), rng.randint(1, 6))):
            rows.append([e, m, pick(rng, [10, 20, 30, 40])])
    return {"Employee": rows}


def oracle579(d):
    by = {}
    for e, m, s in d["Employee"]:
        by.setdefault(e, {})[m] = s
    out = []
    for e in sorted(by):
        mx = max(by[e])
        for m in sorted(by[e], reverse=True):
            if m < mx:
                out.append([e, m, sum(by[e].get(k, 0) for k in (m - 2, m - 1, m))])
    return out


P579 = sql_spec(
    slug="0579-find-cumulative-salary-of-an-employee", number=579, title="Find Cumulative Salary of an Employee", difficulty="Hard",
    tags=["sql", "window", "self-join", "subquery"], url=LEETCODE % "find-cumulative-salary-of-an-employee", ordered=True,
    desc="<p>The <code>Employee</code> table holds one salary per employee per month; <code>month</code> is a number from 1 to 12 and the pair (id, month) is unique. Some employees skip months.</p>"
         "<p>For every employee, <b>ignore their most recent month</b> (the row with their largest month number). For each remaining row, compute the total salary over that month and the two months before it (months <code>m-2</code>, <code>m-1</code>, <code>m</code>); months with no row count as 0.</p>"
         "<p>Return <code>id</code>, <code>month</code> and <code>total_salary</code>, ordered by <code>id</code> ascending and then <code>month</code> descending.</p>",
    schema="CREATE TABLE Employee (id INTEGER, month INTEGER, salary INTEGER, PRIMARY KEY (id, month));",
    starter="-- Return id, month, total_salary (3-month sum), skipping each employee's latest month\nSELECT ",
    hints=["First work out which row to drop: for each employee it is the row whose month equals that employee's MAX(month).",
           "For the sum, add up the same employee's salaries whose month is between month-2 and month.",
           "Use a correlated subquery SELECT SUM(salary) ... WHERE x.id = e.id AND x.month BETWEEN e.month-2 AND e.month, and filter e.month < the employee's max month."],
    examples=[{"Employee": [[1, 1, 20], [1, 2, 30], [1, 3, 40], [1, 4, 60], [2, 1, 50], [2, 3, 10], [3, 2, 99]]}],
    edge=[{"Employee": []}, {"Employee": [[1, 5, 10]]}, {"Employee": [[1, 1, 5], [1, 2, 6]]}, {"Employee": [[1, 1, 5], [1, 4, 6], [1, 5, 7], [2, 2, 1], [2, 3, 2], [2, 4, 3], [2, 6, 4]]}],
    gen=gen579, oracle=oracle579,
    solutions=[
        sol("Correlated sum", "O(n^2)", "O(1)", "For each non-latest row, sum the same employee's rows in the three-month window with a subquery.",
            "SELECT e.id, e.month,\n       (SELECT SUM(x.salary)\n        FROM Employee x\n        WHERE x.id = e.id AND x.month BETWEEN e.month - 2 AND e.month) AS total_salary\nFROM Employee e\nWHERE e.month < (SELECT MAX(m.month) FROM Employee m WHERE m.id = e.id)\nORDER BY e.id, e.month DESC;"),
        sol("Self join and group", "O(n^2)", "O(n)", "Join each row to its own and the two preceding months, then sum per row.",
            "SELECT e.id, e.month, SUM(x.salary) AS total_salary\nFROM Employee e\nJOIN Employee x ON x.id = e.id AND x.month BETWEEN e.month - 2 AND e.month\nWHERE e.month < (SELECT MAX(m.month) FROM Employee m WHERE m.id = e.id)\nGROUP BY e.id, e.month\nORDER BY e.id, e.month DESC;"),
    ],
)


# ------------------------------------------------------------------ 615 Average Salary: Departments VS Company
def gen615(rng):
    n = rng.randint(2, 7)
    emp = [[i, rng.randint(1, 3)] for i in range(1, n + 1)]
    sal, sid = [], 1
    for m in ("2024-01", "2024-02"):
        for e in emp:
            if rng.random() < 0.8:
                sal.append([sid, e[0], pick(rng, [3000, 4000, 5000]), m + "-28"])
                sid += 1
    if not sal:
        sal.append([1, 1, 3000, "2024-01-28"])
    return {"Salary": sal, "Employee": emp}


def oracle615(d):
    dept = {e: dp for e, dp in d["Employee"]}
    comp, dd = {}, {}
    for _i, e, a, dt in d["Salary"]:
        m = dt[:7]
        comp.setdefault(m, []).append(a)
        dd.setdefault((m, dept[e]), []).append(a)
    out = []
    for (m, dp), v in dd.items():
        da, ca = Fraction(sum(v), len(v)), Fraction(sum(comp[m]), len(comp[m]))
        out.append([m, dp, "higher" if da > ca else "lower" if da < ca else "same"])
    return out


P615 = sql_spec(
    slug="0615-average-salary-departments-vs-company", number=615, title="Average Salary: Departments VS Company", difficulty="Hard",
    tags=["sql", "join", "group-by", "window", "date"], url=LEETCODE % "average-salary-departments-vs-company",
    desc="<p><code>Salary</code> lists payments (an employee, an amount and a pay date); <code>Employee</code> maps each employee to a department. For every pay month (<code>YYYY-MM</code>, taken from the pay date) and every department that was paid in that month, compare the department's <b>average payment</b> with the <b>company-wide average payment</b> for the same month (all employees together).</p>"
         "<p>Return <code>pay_month</code>, <code>department_id</code> and <code>comparison</code>, where comparison is <code>'higher'</code> if the department average is above the company average, <code>'lower'</code> if below, and <code>'same'</code> if they are equal. Row order does not matter.</p>",
    schema="CREATE TABLE Employee (employee_id INTEGER PRIMARY KEY, department_id INTEGER);\nCREATE TABLE Salary (id INTEGER PRIMARY KEY, employee_id INTEGER, amount INTEGER, pay_date TEXT);",
    starter="-- Return pay_month, department_id, comparison ('higher' / 'lower' / 'same')\nSELECT ",
    hints=["You need two averages per month: one per department and one for everybody. Build them separately.",
           "Month text: strftime('%Y-%m', pay_date). Join Salary to Employee to learn each payment's department.",
           "CTE 1: department averages by (month, department). CTE 2: company averages by month. Join on month and use CASE to compare."],
    examples=[{"Employee": [[1, 1], [2, 2], [3, 2]], "Salary": [[1, 1, 9000, "2024-03-31"], [2, 2, 6000, "2024-03-31"], [3, 3, 10000, "2024-03-31"], [4, 1, 7000, "2024-04-30"], [5, 2, 7000, "2024-04-30"], [6, 3, 7000, "2024-04-30"]]}],
    edge=[{"Employee": [[1, 1]], "Salary": [[1, 1, 100, "2024-01-10"]]}, {"Employee": [[1, 1], [2, 2]], "Salary": [[1, 1, 100, "2024-01-10"], [2, 2, 300, "2024-01-20"]]},
          {"Employee": [[1, 1], [2, 1], [3, 2]], "Salary": [[1, 1, 100, "2024-01-10"], [2, 2, 200, "2024-01-20"], [3, 3, 150, "2024-01-25"], [4, 1, 50, "2024-02-01"]]}],
    gen=gen615, oracle=oracle615,
    solutions=[
        sol("Two aggregate CTEs", "O(n)", "O(n)", "Average per month and department, average per month, then compare the two joined on month.",
            "WITH pay AS (\n  SELECT strftime('%Y-%m', s.pay_date) AS pay_month, e.department_id, s.amount\n  FROM Salary s\n  JOIN Employee e ON e.employee_id = s.employee_id\n),\ndept AS (\n  SELECT pay_month, department_id, AVG(amount) AS dept_avg\n  FROM pay\n  GROUP BY pay_month, department_id\n),\ncomp AS (\n  SELECT pay_month, AVG(amount) AS comp_avg\n  FROM pay\n  GROUP BY pay_month\n)\nSELECT d.pay_month, d.department_id,\n       CASE WHEN d.dept_avg > c.comp_avg THEN 'higher'\n            WHEN d.dept_avg < c.comp_avg THEN 'lower'\n            ELSE 'same' END AS comparison\nFROM dept d\nJOIN comp c ON c.pay_month = d.pay_month;"),
        sol("Window averages", "O(n log n)", "O(n)", "Compute both averages as window functions on each payment, then collapse duplicate rows.",
            "WITH pay AS (\n  SELECT strftime('%Y-%m', s.pay_date) AS pay_month, e.department_id, s.amount\n  FROM Salary s\n  JOIN Employee e ON e.employee_id = s.employee_id\n),\nw AS (\n  SELECT pay_month, department_id,\n         AVG(amount) OVER (PARTITION BY pay_month, department_id) AS dept_avg,\n         AVG(amount) OVER (PARTITION BY pay_month) AS comp_avg\n  FROM pay\n)\nSELECT DISTINCT pay_month, department_id,\n       CASE WHEN dept_avg > comp_avg THEN 'higher'\n            WHEN dept_avg < comp_avg THEN 'lower'\n            ELSE 'same' END AS comparison\nFROM w;"),
    ],
)


# ------------------------------------------------------------------ 618 Students Report By Geography
def gen618(rng):
    names = rng.sample(NAMES, rng.randint(0, 9))
    return {"Student": [[n, pick(rng, ["America", "Asia", "Europe"])] for n in names]}


def oracle618(d):
    cols = {"America": [], "Asia": [], "Europe": []}
    for n, c in d["Student"]:
        cols[c].append(n)
    for c in cols:
        cols[c].sort()
    h = max(len(v) for v in cols.values())
    return [[cols[c][i] if i < len(cols[c]) else None for c in ("America", "Asia", "Europe")] for i in range(h)]


P618 = sql_spec(
    slug="0618-students-report-by-geography", number=618, title="Students Report By Geography", difficulty="Hard",
    tags=["sql", "pivot", "window", "group-by"], url=LEETCODE % "students-report-by-geography", ordered=True,
    desc="<p>The <code>Student</code> table lists each student (names are unique) and the continent they come from: <code>America</code>, <code>Asia</code> or <code>Europe</code>. Turn it into a report with three columns <code>america</code>, <code>asia</code>, <code>europe</code>.</p>"
         "<p>Inside each column the names are sorted alphabetically, and row <i>k</i> of the report holds the <i>k</i>-th name of every continent. A continent that has fewer students than the tallest column gets <code>NULL</code> in the missing rows. The report has as many rows as the largest continent has students, in rank order (first names first). The row order matters.</p>",
    schema="CREATE TABLE Student (name TEXT PRIMARY KEY, continent TEXT);",
    starter="-- Return america, asia, europe: names aligned by alphabetical rank, NULL if missing\nSELECT ",
    hints=["Give each student a rank inside their continent, ordered by name.",
           "ROW_NUMBER() OVER (PARTITION BY continent ORDER BY name). Students with the same rank belong on the same output row.",
           "GROUP BY the rank and use MAX(CASE WHEN continent = 'America' THEN name END) for each column; ORDER BY the rank."],
    examples=[{"Student": [["Jane", "America"], ["Pascal", "Europe"], ["Xi", "Asia"], ["Jack", "America"]]}, {"Student": [["Mo", "Asia"], ["Ana", "Asia"], ["Zed", "Asia"], ["Lea", "Europe"]]}],
    edge=[{"Student": []}, {"Student": [["Solo", "Europe"]]}, {"Student": [["A", "America"], ["B", "Asia"], ["C", "Europe"]]}, {"Student": [["B", "America"], ["A", "America"], ["C", "America"]]}],
    gen=gen618, oracle=oracle618,
    solutions=[
        sol("Rank then pivot with CASE", "O(n log n)", "O(n)", "A per-continent row number is the output row index; conditional MAX picks the right name for each column.",
            "WITH r AS (\n  SELECT name, continent,\n         ROW_NUMBER() OVER (PARTITION BY continent ORDER BY name) AS rn\n  FROM Student\n)\nSELECT MAX(CASE WHEN continent = 'America' THEN name END) AS america,\n       MAX(CASE WHEN continent = 'Asia' THEN name END) AS asia,\n       MAX(CASE WHEN continent = 'Europe' THEN name END) AS europe\nFROM r\nGROUP BY rn\nORDER BY rn;"),
        sol("Left joins on rank", "O(n log n)", "O(n)", "Take the distinct ranks as the spine and left join each continent's name for that rank.",
            "WITH r AS (\n  SELECT name, continent,\n         ROW_NUMBER() OVER (PARTITION BY continent ORDER BY name) AS rn\n  FROM Student\n),\nspine AS (SELECT DISTINCT rn FROM r)\nSELECT a.name AS america, s.name AS asia, e.name AS europe\nFROM spine p\nLEFT JOIN r a ON a.rn = p.rn AND a.continent = 'America'\nLEFT JOIN r s ON s.rn = p.rn AND s.continent = 'Asia'\nLEFT JOIN r e ON e.rn = p.rn AND e.continent = 'Europe'\nORDER BY p.rn;"),
    ],
)


# ------------------------------------------------------------------ 1225 Report Contiguous Dates
def gen1225(rng):
    start = datetime.date.fromisoformat(pick(rng, ["2018-12-28", "2019-06-10", "2019-12-27"]))
    fail, ok = [], []
    d = start
    for _ in range(rng.randint(3, 12)):
        if rng.random() < 0.15:
            d += datetime.timedelta(days=1)
            continue
        (fail if rng.random() < 0.5 else ok).append([d.isoformat()])
        d += datetime.timedelta(days=1)
    return {"Failed": fail, "Succeeded": ok}


def oracle1225(d):
    ev = {}
    for (x,) in d["Failed"]:
        ev[x] = "failed"
    for (x,) in d["Succeeded"]:
        ev[x] = "succeeded"
    out, cur = [], None
    for x in sorted(k for k in ev if "2019-01-01" <= k <= "2019-12-31"):
        dt = datetime.date.fromisoformat(x)
        if cur and cur[0] == ev[x] and cur[3] + datetime.timedelta(days=1) == dt:
            cur[2], cur[3] = x, dt
        else:
            if cur:
                out.append(cur[:3])
            cur = [ev[x], x, x, dt]
    if cur:
        out.append(cur[:3])
    return [[s, a, b] for s, a, b in out]


_EV1225 = ("SELECT 'failed' AS state, fail_date AS d FROM Failed WHERE fail_date BETWEEN '2019-01-01' AND '2019-12-31'\n"
           "  UNION ALL\n  SELECT 'succeeded', success_date FROM Succeeded WHERE success_date BETWEEN '2019-01-01' AND '2019-12-31'")
P1225 = sql_spec(
    slug="1225-report-contiguous-dates", number=1225, title="Report Contiguous Dates", difficulty="Hard",
    tags=["sql", "window", "set-ops", "date", "cte"], url=LEETCODE % "report-contiguous-dates", ordered=True,
    desc="<p>A system logs one outcome per day. <code>Failed</code> holds the dates on which it failed and <code>Succeeded</code> the dates on which it succeeded; a date never appears in both tables, and some dates are in neither.</p>"
         "<p>Only look at dates from <code>2019-01-01</code> to <code>2019-12-31</code> inclusive. Merge the two tables and report each <b>period</b>: a maximal run of consecutive calendar days with the same outcome (a missing day or a different outcome ends the run). Return <code>period_state</code> (<code>'failed'</code> or <code>'succeeded'</code>), <code>start_date</code> and <code>end_date</code> of the run, ordered by <code>start_date</code>.</p>",
    schema="CREATE TABLE Failed (fail_date TEXT PRIMARY KEY);\nCREATE TABLE Succeeded (success_date TEXT PRIMARY KEY);",
    starter="-- Return period_state, start_date, end_date for runs of consecutive same-state days in 2019\nSELECT ",
    hints=["Stack the two tables into one list of (state, date) rows, keeping only 2019 dates.",
           "Within one state, date minus its row number is constant for consecutive days: julianday(d) - ROW_NUMBER() OVER (PARTITION BY state ORDER BY d).",
           "Group by state and that constant, take MIN(d) and MAX(d), and ORDER BY start_date."],
    examples=[{"Failed": [["2019-01-03"], ["2019-01-04"], ["2019-01-07"]], "Succeeded": [["2019-01-01"], ["2019-01-02"], ["2019-01-05"], ["2019-01-06"], ["2018-12-31"]]}],
    edge=[{"Failed": [], "Succeeded": []}, {"Failed": [["2018-12-31"], ["2020-01-01"]], "Succeeded": []}, {"Failed": [["2019-03-01"]], "Succeeded": []},
          {"Failed": [["2019-05-01"], ["2019-05-03"]], "Succeeded": [["2019-05-02"]]}, {"Failed": [["2019-12-30"], ["2019-12-31"], ["2020-01-01"]], "Succeeded": [["2019-12-29"]]}],
    gen=gen1225, oracle=oracle1225,
    solutions=[
        sol("Date minus row number", "O(n log n)", "O(n)", "For consecutive days of one state, julianday minus the per-state row number stays constant; each constant is one island.",
            "WITH ev AS (\n  " + _EV1225 + "\n),\ng AS (\n  SELECT state, d,\n         julianday(d) - ROW_NUMBER() OVER (PARTITION BY state ORDER BY d) AS grp\n  FROM ev\n)\nSELECT state AS period_state, MIN(d) AS start_date, MAX(d) AS end_date\nFROM g\nGROUP BY state, grp\nORDER BY start_date;"),
        sol("LAG flags and running sum", "O(n log n)", "O(n)", "Mark a row as the start of a new run when the previous row has another state or is not the day before; a running sum of the flags labels runs.",
            "WITH ev AS (\n  " + _EV1225 + "\n),\nf AS (\n  SELECT state, d,\n         CASE WHEN LAG(state) OVER (ORDER BY d) = state\n               AND julianday(d) - julianday(LAG(d) OVER (ORDER BY d)) = 1\n              THEN 0 ELSE 1 END AS is_start\n  FROM ev\n),\ng AS (\n  SELECT state, d, SUM(is_start) OVER (ORDER BY d) AS grp\n  FROM f\n)\nSELECT state AS period_state, MIN(d) AS start_date, MAX(d) AS end_date\nFROM g\nGROUP BY grp, state\nORDER BY start_date;"),
    ],
)


# ------------------------------------------------------------------ 1285 Start and End of Continuous Ranges
def gen1285(rng):
    ids = sorted(rng.sample(range(1, 15), rng.randint(1, 10)))
    return {"Logs": [[i] for i in ids]}


def oracle1285(d):
    ids = sorted(r[0] for r in d["Logs"])
    out = []
    for i in ids:
        if out and out[-1][1] == i - 1:
            out[-1][1] = i
        else:
            out.append([i, i])
    return out


P1285 = sql_spec(
    slug="1285-find-the-start-and-end-number-of-continuous-ranges", number=1285, title="Find the Start and End Number of Continuous Ranges",
    difficulty="Medium", tags=["sql", "window", "group-by"], url=LEETCODE % "find-the-start-and-end-number-of-continuous-ranges", ordered=True,
    desc="<p><code>Logs</code> holds distinct integer log ids, with gaps. Group them into maximal <b>ranges of consecutive integers</b> (each id belongs to exactly one range; a lone id is a range of length one).</p>"
         "<p>Return <code>start_id</code> and <code>end_id</code> of every range, ordered by <code>start_id</code>.</p>",
    schema="CREATE TABLE Logs (log_id INTEGER PRIMARY KEY);",
    starter="-- Return start_id, end_id of every run of consecutive log_ids\nSELECT ",
    hints=["Ids in the same run keep a constant difference between log_id and their position in sorted order.",
           "log_id - ROW_NUMBER() OVER (ORDER BY log_id) is the same for every id of one run.",
           "GROUP BY that difference and take MIN(log_id) and MAX(log_id); ORDER BY start_id."],
    examples=[{"Logs": [[1], [2], [3], [7], [8], [10]]}, {"Logs": [[4], [6], [9]]}],
    edge=[{"Logs": []}, {"Logs": [[5]]}, {"Logs": [[1], [2], [3], [4]]}, {"Logs": [[1], [3], [5], [7]]}],
    gen=gen1285, oracle=oracle1285,
    solutions=[
        sol("Id minus row number", "O(n log n)", "O(n)", "Consecutive ids share the same value of log_id - row_number; group by it.",
            "WITH g AS (\n  SELECT log_id,\n         log_id - ROW_NUMBER() OVER (ORDER BY log_id) AS grp\n  FROM Logs\n)\nSELECT MIN(log_id) AS start_id, MAX(log_id) AS end_id\nFROM g\nGROUP BY grp\nORDER BY start_id;"),
        sol("Starts and their ends", "O(n^2)", "O(1)", "A range starts where id-1 is absent; its end is the first id at or after the start whose successor is absent.",
            "SELECT s.log_id AS start_id,\n       (SELECT MIN(e.log_id)\n        FROM Logs e\n        WHERE e.log_id >= s.log_id\n          AND e.log_id + 1 NOT IN (SELECT log_id FROM Logs)) AS end_id\nFROM Logs s\nWHERE s.log_id - 1 NOT IN (SELECT log_id FROM Logs)\nORDER BY start_id;"),
    ],
)


# ------------------------------------------------------------------ 1412 Quiet Students
def gen1412(rng):
    n = rng.randint(3, 6)
    st = [[i, NAMES[i]] for i in range(1, n + 1)]
    ex = []
    for e in range(1, rng.randint(1, 3) + 1):
        for s in rng.sample(range(1, n + 1), rng.randint(1, n)):
            ex.append([e, s, pick(rng, [30, 50, 70, 90])])
    return {"Student": st, "Exam": ex}


def oracle1412(d):
    mx, mn = {}, {}
    for e, s, sc in d["Exam"]:
        mx[e] = max(mx.get(e, sc), sc)
        mn[e] = min(mn.get(e, sc), sc)
    took, loud = set(), set()
    for e, s, sc in d["Exam"]:
        took.add(s)
        if sc == mx[e] or sc == mn[e]:
            loud.add(s)
    return [[i, nm] for i, nm in d["Student"] if i in took and i not in loud]


P1412 = sql_spec(
    slug="1412-find-the-quiet-students-in-all-exams", number=1412, title="Find the Quiet Students in All Exams", difficulty="Hard",
    tags=["sql", "window", "subquery", "join"], url=LEETCODE % "find-the-quiet-students-in-all-exams",
    desc="<p><code>Student</code> lists students; <code>Exam</code> has one row per student per exam they sat, with the score. Within one exam the participants have a highest score and a lowest score (ties for either extreme all count).</p>"
         "<p>A student is <b>quiet</b> if they took at least one exam and, in every exam they took, they were neither among the highest scorers nor among the lowest scorers. Return <code>student_id</code> and <code>student_name</code> for every quiet student. Row order does not matter.</p>",
    schema="CREATE TABLE Student (student_id INTEGER PRIMARY KEY, student_name TEXT);\nCREATE TABLE Exam (exam_id INTEGER, student_id INTEGER, score INTEGER, PRIMARY KEY (exam_id, student_id));",
    starter="-- Return student_id, student_name of students never highest or lowest in any exam they took\nSELECT ",
    hints=["It is easier to find the loud students (highest or lowest at least once) and exclude them.",
           "MAX(score) OVER (PARTITION BY exam_id) and MIN(...) give each exam's extremes on every row.",
           "Students with at least one Exam row and no row where score equals that exam's max or min are the answer."],
    examples=[{"Student": [[1, "Ana"], [2, "Ben"], [3, "Cara"], [4, "Dev"]], "Exam": [[10, 1, 70], [10, 2, 50], [10, 3, 90], [20, 1, 30], [20, 3, 60], [20, 4, 80], [30, 1, 40], [30, 2, 40]]}],
    edge=[{"Student": [[1, "A"]], "Exam": []}, {"Student": [[1, "A"]], "Exam": [[1, 1, 50]]}, {"Student": [[1, "A"], [2, "B"], [3, "C"]], "Exam": [[1, 1, 10], [1, 2, 50], [1, 3, 90]]},
          {"Student": [[1, "A"], [2, "B"], [3, "C"], [4, "D"]], "Exam": [[1, 1, 10], [1, 2, 50], [1, 3, 50], [1, 4, 90]]}],
    gen=gen1412, oracle=oracle1412,
    solutions=[
        sol("Window max/min then exclude", "O(n log n)", "O(n)", "Flag each score that equals its exam's max or min, then keep students who took an exam and have no flagged row.",
            "WITH s AS (\n  SELECT student_id,\n         CASE WHEN score = MAX(score) OVER (PARTITION BY exam_id)\n                OR score = MIN(score) OVER (PARTITION BY exam_id)\n              THEN 1 ELSE 0 END AS loud\n  FROM Exam\n),\nq AS (\n  SELECT student_id\n  FROM s\n  GROUP BY student_id\n  HAVING SUM(loud) = 0\n)\nSELECT st.student_id, st.student_name\nFROM Student st\nJOIN q ON q.student_id = st.student_id;"),
        sol("NOT EXISTS extremes", "O(n^2)", "O(1)", "Require some exam row and forbid any row that matches its exam's max or min.",
            "SELECT st.student_id, st.student_name\nFROM Student st\nWHERE EXISTS (SELECT 1 FROM Exam e WHERE e.student_id = st.student_id)\n  AND NOT EXISTS (\n    SELECT 1 FROM Exam e\n    WHERE e.student_id = st.student_id\n      AND (e.score = (SELECT MAX(score) FROM Exam x WHERE x.exam_id = e.exam_id)\n        OR e.score = (SELECT MIN(score) FROM Exam x WHERE x.exam_id = e.exam_id))\n  );"),
    ],
)


# ------------------------------------------------------------------ 1613 Find the Missing IDs
def gen1613(rng):
    ids = rng.sample(range(1, 12), rng.randint(1, 8))
    return {"Customers": [[i, NAMES[i]] for i in ids]}


def oracle1613(d):
    have = {r[0] for r in d["Customers"]}
    return [[i] for i in range(1, (max(have) if have else 0) + 1) if i not in have]


P1613 = sql_spec(
    slug="1613-find-the-missing-ids", number=1613, title="Find the Missing IDs", difficulty="Medium",
    tags=["sql", "recursive", "cte"], url=LEETCODE % "find-the-missing-ids", ordered=True,
    desc="<p><code>Customers</code> has positive integer ids that are not necessarily contiguous. Consider every integer from 1 up to the largest <code>customer_id</code> present. Return the ones that are <b>not</b> used by any customer, as a single column <code>ids</code>, in ascending order. If the table is empty or nothing is missing, return no rows.</p>"
         "<p>Tip: SQLite has no built-in number series, so generate 1..max with a recursive CTE.</p>",
    schema="CREATE TABLE Customers (customer_id INTEGER PRIMARY KEY, customer_name TEXT);",
    starter="-- Return the missing ids (column ids) between 1 and the maximum customer_id, ascending\nSELECT ",
    hints=["Build the full list 1, 2, 3, ... up to MAX(customer_id) first.",
           "WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM seq WHERE n < (SELECT MAX(customer_id) FROM Customers)).",
           "Then keep the n values that have no matching customer_id, and ORDER BY n. Guard the empty-table case in the anchor row."],
    examples=[{"Customers": [[1, "Ana"], [4, "Dev"], [5, "Eli"], [8, "Hana"]]}, {"Customers": [[2, "Ben"], [3, "Cara"]]}],
    edge=[{"Customers": []}, {"Customers": [[1, "A"]]}, {"Customers": [[1, "A"], [2, "B"], [3, "C"]]}, {"Customers": [[7, "G"]]}],
    gen=gen1613, oracle=oracle1613,
    solutions=[
        sol("Recursive series with NOT IN", "O(M)", "O(M)", "Generate 1..max inside a recursive CTE, then drop every number that exists in Customers.",
            "SELECT n AS ids\nFROM (\n  WITH RECURSIVE seq(n) AS (\n    SELECT 1 WHERE EXISTS (SELECT 1 FROM Customers)\n    UNION ALL\n    SELECT n + 1 FROM seq\n    WHERE n < (SELECT MAX(customer_id) FROM Customers)\n  )\n  SELECT n FROM seq\n)\nWHERE n NOT IN (SELECT customer_id FROM Customers)\nORDER BY n;"),
        sol("Recursive series with anti-join", "O(M)", "O(M)", "Same series, but find the gaps with a LEFT JOIN and an IS NULL test.",
            "WITH RECURSIVE seq(n) AS (\n  SELECT 1 WHERE EXISTS (SELECT 1 FROM Customers)\n  UNION ALL\n  SELECT n + 1 FROM seq\n  WHERE n < (SELECT MAX(customer_id) FROM Customers)\n)\nSELECT seq.n AS ids\nFROM seq\nLEFT JOIN Customers c ON c.customer_id = seq.n\nWHERE c.customer_id IS NULL\nORDER BY seq.n;"),
    ],
)


# ------------------------------------------------------------------ 1709 Biggest Window Between Visits
def gen1709(rng):
    pool = ["2020-10-01", "2020-10-15", "2020-11-02", "2020-11-20", "2020-12-05", "2020-12-25", "2021-01-01"]
    rows = []
    for u in range(1, rng.randint(1, 4) + 1):
        for dt in rng.sample(pool, rng.randint(1, 4)):
            rows.append([u, dt])
    return {"UserVisits": rows}


def oracle1709(d):
    by = {}
    for u, dt in d["UserVisits"]:
        by.setdefault(u, []).append(dt)
    out = []
    for u in sorted(by):
        ds = sorted(by[u]) + ["2021-01-01"]
        best = max((datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days for a, b in zip(ds, ds[1:]))
        out.append([u, best])
    return out


P1709 = sql_spec(
    slug="1709-biggest-window-between-visits", number=1709, title="Biggest Window Between Visits", difficulty="Medium",
    tags=["sql", "window", "date", "group-by"], url=LEETCODE % "biggest-window-between-visits", ordered=True,
    desc="<p><code>UserVisits</code> records the days on which each user visited a site (no visit is later than <code>2021-01-01</code>; the same day can be recorded twice). Treat <code>2021-01-01</code> as one more visit by every user, so the final wait from their last real visit is also a window.</p>"
         "<p>For each user find the <b>largest number of days</b> between two consecutive visits (visits sorted by date, with that extra <code>2021-01-01</code> at the end). Return <code>user_id</code> and <code>biggest_window</code> (an integer), ordered by <code>user_id</code>.</p>",
    schema="CREATE TABLE UserVisits (user_id INTEGER, visit_date TEXT);",
    starter="-- Return user_id and biggest_window (days) between consecutive visits, counting 2021-01-01 as a final visit\nSELECT ",
    hints=["For each visit you want the date of the next visit of the same user; the last visit should look ahead to 2021-01-01.",
           "LEAD(visit_date, 1, '2021-01-01') OVER (PARTITION BY user_id ORDER BY visit_date) supplies a default for the last row.",
           "Day difference: CAST(julianday(next_date) - julianday(visit_date) AS INTEGER); then MAX per user_id."],
    examples=[{"UserVisits": [[1, "2020-11-28"], [1, "2020-10-20"], [1, "2020-12-03"], [2, "2020-10-05"], [2, "2020-12-09"], [3, "2020-11-11"]]}],
    edge=[{"UserVisits": [[1, "2021-01-01"]]}, {"UserVisits": [[1, "2020-12-31"]]}, {"UserVisits": [[1, "2020-06-01"], [1, "2020-06-01"], [2, "2020-01-01"], [2, "2020-12-31"]]},
          {"UserVisits": [[5, "2020-10-01"], [5, "2020-10-02"], [5, "2020-10-03"], [6, "2020-05-05"]]}],
    gen=gen1709, oracle=oracle1709,
    solutions=[
        sol("LEAD with default", "O(n log n)", "O(n)", "Look ahead to the next visit, defaulting to the fixed end date, and keep the largest difference.",
            "WITH v AS (\n  SELECT user_id, visit_date,\n         LEAD(visit_date, 1, '2021-01-01') OVER (PARTITION BY user_id ORDER BY visit_date) AS next_date\n  FROM UserVisits\n)\nSELECT user_id,\n       MAX(CAST(julianday(next_date) - julianday(visit_date) AS INTEGER)) AS biggest_window\nFROM v\nGROUP BY user_id\nORDER BY user_id;"),
        sol("Append the end date, then LAG", "O(n log n)", "O(n)", "Add a fake visit on 2021-01-01 for each user, then subtract the previous visit.",
            "WITH allv AS (\n  SELECT user_id, visit_date FROM UserVisits\n  UNION ALL\n  SELECT DISTINCT user_id, '2021-01-01' FROM UserVisits\n),\nw AS (\n  SELECT user_id, visit_date,\n         LAG(visit_date) OVER (PARTITION BY user_id ORDER BY visit_date) AS prev_date\n  FROM allv\n)\nSELECT user_id,\n       MAX(CAST(julianday(visit_date) - julianday(prev_date) AS INTEGER)) AS biggest_window\nFROM w\nWHERE prev_date IS NOT NULL\nGROUP BY user_id\nORDER BY user_id;"),
    ],
)

PROBLEMS = [P178, P180, P262, P569, P571, P579, P615, P618, P1225, P1285, P1412, P1613, P1709]
