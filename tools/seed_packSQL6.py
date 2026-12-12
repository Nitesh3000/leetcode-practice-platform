"""SQL pack 6: top-per-group with ties, hierarchies, overlapping intervals, recursive series, unpivot, pair normalisation."""
from fractions import Fraction
from sqllib import LEETCODE, NAMES, pick, sol, sql_spec


# ------------------------------------------------------------------ 1112 Highest Grade For Each Student
def gen1112(rng):
    rows = []
    for s in range(1, rng.randint(1, 5) + 1):
        for c in rng.sample(range(1, 7), rng.randint(1, 4)):
            rows.append([s, c, pick(rng, [60, 70, 80, 90])])
    rng.shuffle(rows)
    return {"Enrollments": rows}


def oracle1112(d):
    best = {}
    for s, c, g in d["Enrollments"]:
        if s not in best or (g, -c) > (best[s][1], -best[s][0]):
            best[s] = (c, g)
    return [[s, c, g] for s, (c, g) in sorted(best.items())]


P1112 = sql_spec(
    slug="1112-highest-grade-for-each-student", number=1112, title="Highest Grade For Each Student", difficulty="Medium",
    tags=["sql", "window", "group-by", "subquery"], url=LEETCODE % "highest-grade-for-each-student", ordered=True,
    desc="<p>The <code>Enrollments</code> table holds one grade per student per course. For every student, find the course where they scored their <b>highest grade</b>. If the best grade was reached in several courses, report the one with the <b>smallest</b> <code>course_id</code>.</p>"
         "<p>Return <code>student_id</code>, <code>course_id</code> and <code>grade</code>, one row per student, sorted by <code>student_id</code>.</p>",
    schema="CREATE TABLE Enrollments (student_id INTEGER, course_id INTEGER, grade INTEGER, PRIMARY KEY (student_id, course_id));",
    starter="-- One row per student: the course with their top grade (smallest course_id on ties), sorted by student_id\nSELECT ",
    hints=["For each student you need the maximum grade first, then to choose among the courses that reached it.",
           "Ordering each student's rows by grade DESC, course_id ASC puts the wanted row first.",
           "ROW_NUMBER() OVER (PARTITION BY student_id ORDER BY grade DESC, course_id) and keep row number 1."],
    examples=[{"Enrollments": [[2, 2, 95], [2, 3, 95], [1, 1, 90], [1, 2, 99], [3, 1, 80], [3, 2, 75], [3, 3, 82]]}],
    edge=[{"Enrollments": []}, {"Enrollments": [[1, 5, 10]]}, {"Enrollments": [[1, 4, 70], [1, 2, 70], [1, 3, 70]]}, {"Enrollments": [[1, 1, 60], [2, 1, 60], [2, 2, 90]]}],
    gen=gen1112, oracle=oracle1112,
    solutions=[
        sol("ROW_NUMBER per student", "O(n log n)", "O(n)", "Number each student's rows from best grade (smallest course first on ties) and keep number 1.",
            "SELECT student_id, course_id, grade\nFROM (\n  SELECT student_id, course_id, grade,\n         ROW_NUMBER() OVER (PARTITION BY student_id ORDER BY grade DESC, course_id) AS rn\n  FROM Enrollments\n)\nWHERE rn = 1\nORDER BY student_id;"),
        sol("Max grade, then min course", "O(n^2)", "O(1)", "Find the student's top grade, then the smallest course that reached it.",
            "SELECT e.student_id, MIN(e.course_id) AS course_id, e.grade\nFROM Enrollments e\nWHERE e.grade = (SELECT MAX(grade) FROM Enrollments WHERE student_id = e.student_id)\nGROUP BY e.student_id, e.grade\nORDER BY e.student_id;"),
    ],
)


# ------------------------------------------------------------------ 1126 Active Businesses
def gen1126(rng):
    rows = []
    for b in range(1, rng.randint(1, 6) + 1):
        for t in ("reviews", "ads", "page views"):
            if rng.random() < 0.75:
                rows.append([b, t, rng.randint(1, 12)])
    return {"Events": rows}


def oracle1126(d):
    tot, cnt = {}, {}
    for b, t, o in d["Events"]:
        tot[t] = tot.get(t, 0) + o
        cnt[t] = cnt.get(t, 0) + 1
    hits = {}
    for b, t, o in d["Events"]:
        if Fraction(o) > Fraction(tot[t], cnt[t]):
            hits[b] = hits.get(b, 0) + 1
    return [[b] for b, n in sorted(hits.items()) if n > 1]


P1126 = sql_spec(
    slug="1126-active-businesses", number=1126, title="Active Businesses", difficulty="Medium", tags=["sql", "group-by", "having", "window", "join"],
    url=LEETCODE % "active-businesses",
    desc="<p>The <code>Events</code> table counts how many times each business had each type of event. For one event type, the <b>average occurrences</b> is taken over all rows of that type (all businesses together).</p>"
         "<p>A business is <b>active</b> if, for <b>more than one</b> of its event types, its occurrences are strictly greater than the average for that event type. Return the <code>business_id</code> of every active business. Row order does not matter.</p>",
    schema="CREATE TABLE Events (business_id INTEGER, event_type TEXT, occurrences INTEGER, PRIMARY KEY (business_id, event_type));",
    starter="-- Return business_id of businesses that beat the event-type average in more than one event type\nSELECT ",
    hints=["Work out the average occurrences of each event type first.",
           "Compare every row with the average of its own event type, then count how many comparisons each business wins.",
           "AVG(occurrences) OVER (PARTITION BY event_type) gives the average on every row; then GROUP BY business_id HAVING COUNT(*) > 1 on the winning rows."],
    examples=[{"Events": [[1, "reviews", 7], [3, "reviews", 3], [1, "ads", 11], [2, "ads", 7], [3, "ads", 6], [1, "page views", 3], [2, "page views", 12]]}],
    edge=[{"Events": []}, {"Events": [[1, "ads", 5]]}, {"Events": [[1, "ads", 4], [2, "ads", 4], [1, "reviews", 9], [2, "reviews", 9]]},
          {"Events": [[1, "ads", 10], [2, "ads", 2], [1, "reviews", 10], [2, "reviews", 2], [3, "ads", 3], [3, "reviews", 1]]}],
    gen=gen1126, oracle=oracle1126,
    solutions=[
        sol("AVG window per event type", "O(n log n)", "O(n)", "Attach the per-type average to every row, keep the rows above it, and count them per business.",
            "WITH x AS (\n  SELECT business_id, occurrences,\n         AVG(occurrences) OVER (PARTITION BY event_type) AS avg_occ\n  FROM Events\n)\nSELECT business_id\nFROM x\nWHERE occurrences > avg_occ\nGROUP BY business_id\nHAVING COUNT(*) > 1;"),
        sol("Join to grouped averages", "O(n)", "O(t)", "Compute the averages in a grouped subquery and join them back by event type.",
            "SELECT e.business_id\nFROM Events e\nJOIN (SELECT event_type, AVG(occurrences) AS a FROM Events GROUP BY event_type) t\n  ON t.event_type = e.event_type\nWHERE e.occurrences > t.a\nGROUP BY e.business_id\nHAVING COUNT(*) > 1;"),
    ],
)


# ------------------------------------------------------------------ 1270 All People Report to the Given Manager
def gen1270(rng):
    n = rng.randint(1, 10)
    rows = [[1, "Boss", 1]]
    for i in range(2, n + 1):
        rows.append([i, pick(rng, NAMES), rng.randint(max(1, i - 4), i - 1)])
    return {"Employees": rows}


def oracle1270(d):
    mgr = {e: m for e, n, m in d["Employees"]}
    out = []
    for e in sorted(mgr):
        if e == 1:
            continue
        x, steps = e, 0
        while x != 1 and steps < 10:
            x, steps = mgr[x], steps + 1
        if x == 1 and steps <= 3:
            out.append([e])
    return out


P1270 = sql_spec(
    slug="1270-all-people-report-to-the-given-manager", number=1270, title="All People Report to the Given Manager", difficulty="Medium",
    tags=["sql", "self-join", "recursive", "cte"], url=LEETCODE % "all-people-report-to-the-given-manager",
    desc="<p>The <code>Employees</code> table stores each employee's direct manager. Employee <b>1</b> is the head of the company: their own <code>manager_id</code> is <code>1</code>, and everyone else's chain of managers eventually reaches employee 1. The chain from anyone to the head is at most 3 managers long in the real data, but the table can contain longer chains.</p>"
         "<p>Find every employee (other than the head) who reports to employee 1 <b>directly or through at most two other managers</b>, that is, whose chain reaches employee 1 in 1, 2 or 3 steps. Return the column <code>employee_id</code>. Row order does not matter.</p>",
    schema="CREATE TABLE Employees (employee_id INTEGER PRIMARY KEY, employee_name TEXT, manager_id INTEGER);",
    starter="-- Return employee_id of everyone reaching employee 1 within 3 manager steps (not employee 1 itself)\nSELECT ",
    hints=["Each step up the chain is one more join of the table to itself.",
           "Three self-joins cover 1, 2 or 3 steps if you require the last manager to have manager_id = 1 (the head points at itself, so shorter chains still match).",
           "Or use WITH RECURSIVE: start with the direct reports of 1 at level 1 and add reports of reports while the level is below 3. Remember to exclude employee 1 so the self-reference doesn't loop."],
    examples=[{"Employees": [[1, "Boss", 1], [3, "Alice", 3], [2, "Bob", 1], [4, "Daniel", 2], [7, "Luis", 4], [8, "John", 3], [9, "Angela", 8], [77, "Robert", 1]]}],
    edge=[{"Employees": [[1, "Boss", 1]]}, {"Employees": [[1, "Boss", 1], [2, "A", 1], [3, "B", 2], [4, "C", 3], [5, "D", 4]]},
          {"Employees": [[1, "Boss", 1], [2, "A", 1], [3, "B", 1]]}],
    gen=gen1270, oracle=oracle1270,
    solutions=[
        sol("Three self-joins", "O(n)", "O(n)", "Walk up at most three managers; the head's self-reference lets shorter chains match the same pattern.",
            "SELECT e1.employee_id\nFROM Employees e1\nJOIN Employees e2 ON e1.manager_id = e2.employee_id\nJOIN Employees e3 ON e2.manager_id = e3.employee_id\nWHERE e3.manager_id = 1 AND e1.employee_id <> 1;"),
        sol("Recursive CTE limited to 3 levels", "O(n)", "O(n)", "Start from the direct reports of the head and descend one level at a time while the level is below 3.",
            "WITH RECURSIVE r(id, lvl) AS (\n  SELECT employee_id, 1 FROM Employees WHERE manager_id = 1 AND employee_id <> 1\n  UNION ALL\n  SELECT e.employee_id, r.lvl + 1\n  FROM Employees e JOIN r ON e.manager_id = r.id\n  WHERE e.employee_id <> 1 AND r.lvl < 3\n)\nSELECT id AS employee_id FROM r;"),
    ],
)


# ------------------------------------------------------------------ 1355 Activity Participants
def gen1355(rng):
    acts = rng.sample(["Eating", "Singing", "Horse Riding", "Dancing", "Chess"], rng.randint(2, 5))
    rows = [[i + 1, NAMES[i], pick(rng, acts)] for i in range(rng.randint(0, 12))]
    return {"Friends": rows}


def oracle1355(d):
    cnt = {}
    for _id, _n, a in d["Friends"]:
        cnt[a] = cnt.get(a, 0) + 1
    if not cnt:
        return []
    hi, lo = max(cnt.values()), min(cnt.values())
    return [[a] for a, c in sorted(cnt.items()) if c != hi and c != lo]


P1355 = sql_spec(
    slug="1355-activity-participants", number=1355, title="Activity Participants", difficulty="Medium", tags=["sql", "group-by", "subquery", "window"],
    url=LEETCODE % "activity-participants",
    desc="<p>Each row of <code>Friends</code> is a person and the one activity they signed up for. Count the participants of every activity that has at least one person.</p>"
         "<p>Return the <code>activity</code> names whose participant count is <b>neither the highest nor the lowest</b> of all those counts. If several activities share the highest or lowest count, none of them qualifies. Row order does not matter.</p>",
    schema="CREATE TABLE Friends (id INTEGER PRIMARY KEY, name TEXT, activity TEXT);",
    starter="-- Return activities whose participant count is neither the max nor the min\nSELECT ",
    hints=["Start by computing one participant count per activity.",
           "You need the largest and the smallest of those counts to compare against, ideally without recomputing them for every row.",
           "Put the counts in a CTE, then keep rows where the count is different from (SELECT MAX(n) FROM c) and from (SELECT MIN(n) FROM c)."],
    examples=[{"Friends": [[1, "Jonathan D.", "Eating"], [2, "Jade W.", "Singing"], [3, "Victor J.", "Singing"], [4, "Elvis Q.", "Eating"], [5, "Daniel A.", "Eating"],
                           [6, "Bob B.", "Horse Riding"]]}],
    edge=[{"Friends": []}, {"Friends": [[1, "A", "Chess"]]}, {"Friends": [[1, "A", "X"], [2, "B", "Y"]]}, {"Friends": [[1, "A", "X"], [2, "B", "Y"], [3, "C", "Z"]]},
          {"Friends": [[1, "A", "X"], [2, "B", "X"], [3, "C", "X"], [4, "D", "Y"], [5, "E", "Y"], [6, "F", "Z"]]}],
    gen=gen1355, oracle=oracle1355,
    solutions=[
        sol("Counts compared to MAX and MIN", "O(n)", "O(a)", "Count per activity once, then exclude the rows equal to the overall maximum or minimum count.",
            "WITH c AS (\n  SELECT activity, COUNT(*) AS n FROM Friends GROUP BY activity\n)\nSELECT activity\nFROM c\nWHERE n <> (SELECT MAX(n) FROM c) AND n <> (SELECT MIN(n) FROM c);"),
        sol("Window MIN/MAX", "O(n)", "O(a)", "Attach the global minimum and maximum to every grouped row with window functions.",
            "SELECT activity\nFROM (\n  SELECT activity, COUNT(*) AS n,\n         MAX(COUNT(*)) OVER () AS hi,\n         MIN(COUNT(*)) OVER () AS lo\n  FROM Friends\n  GROUP BY activity\n)\nWHERE n <> hi AND n <> lo;"),
    ],
)


# ------------------------------------------------------------------ 1468 Calculate Salaries
def gen1468(rng):
    rows, eid = [], 1
    for c in range(1, rng.randint(1, 3) + 1):
        for _ in range(rng.randint(1, 4)):
            rows.append([c, eid, pick(rng, NAMES), pick(rng, [300, 500, 900, 1000, 1500, 8000, 10000, 10100, 20000])])
            eid += 1
    return {"Salaries": rows}


def oracle1468(d):
    mx = {}
    for c, e, n, s in d["Salaries"]:
        mx[c] = max(mx.get(c, 0), s)
    out = []
    for c, e, n, s in d["Salaries"]:
        rate = 0 if mx[c] < 1000 else 24 if mx[c] <= 10000 else 49
        out.append([c, e, n, (s * (100 - rate) + 50) // 100])  # round half up
    return out


P1468 = sql_spec(
    slug="1468-calculate-salaries", number=1468, title="Calculate Salaries", difficulty="Medium", tags=["sql", "window", "case", "join"],
    url=LEETCODE % "calculate-salaries",
    desc="<p>Salaries are taxed by company, using the <b>highest salary in the employee's company</b> to pick the rate for everyone there: if that highest salary is below 1000 the tax rate is 0%; if it is from 1000 to 10000 (both included) the rate is 24%; if it is above 10000 the rate is 49%.</p>"
         "<p>Return every row of <code>Salaries</code> with its salary replaced by the amount <b>after tax</b>, rounded to the nearest integer. Output columns: <code>company_id</code>, <code>employee_id</code>, <code>employee_name</code>, <code>salary</code>. Row order does not matter.</p>",
    schema="CREATE TABLE Salaries (company_id INTEGER, employee_id INTEGER, employee_name TEXT, salary INTEGER, PRIMARY KEY (company_id, employee_id));",
    starter="-- Return company_id, employee_id, employee_name and the after-tax salary (rounded)\nSELECT ",
    hints=["The tax rate depends on the company, not on the employee: first find each company's maximum salary.",
           "MAX(salary) OVER (PARTITION BY company_id) puts that maximum on every row without collapsing the rows.",
           "Then multiply salary by (1 - rate) chosen with CASE on the maximum, and ROUND the result."],
    examples=[{"Salaries": [[1, 1, "Tony", 2000], [1, 2, "Pronub", 21300], [1, 3, "Tyrrox", 10800], [2, 1, "Pam", 300], [2, 7, "Bassem", 450], [2, 9, "Hermione", 700],
                            [3, 7, "Bocaben", 100], [3, 2, "Ognjen", 2200], [3, 13, "Nyancat", 3300], [3, 15, "Morninngcat", 7777]]}],
    edge=[{"Salaries": []}, {"Salaries": [[1, 1, "A", 900]]}, {"Salaries": [[1, 1, "A", 1000], [1, 2, "B", 500]]}, {"Salaries": [[1, 1, "A", 10000], [1, 2, "B", 300]]},
          {"Salaries": [[1, 1, "A", 10100], [1, 2, "B", 300]]}],
    gen=gen1468, oracle=oracle1468,
    solutions=[
        sol("MAX window + CASE", "O(n log n)", "O(n)", "Put the company's top salary on every row, choose the tax from it, and apply it.",
            "WITH m AS (\n  SELECT *, MAX(salary) OVER (PARTITION BY company_id) AS top\n  FROM Salaries\n)\nSELECT company_id, employee_id, employee_name,\n       ROUND(salary * (CASE WHEN top < 1000 THEN 100 WHEN top <= 10000 THEN 76 ELSE 51 END) / 100.0) AS salary\nFROM m;"),
        sol("Join to per-company maximum", "O(n)", "O(c)", "Compute each company's maximum in a grouped subquery and join it back.",
            "SELECT s.company_id, s.employee_id, s.employee_name,\n       ROUND(CASE WHEN t.top < 1000 THEN s.salary\n                  WHEN t.top <= 10000 THEN s.salary * 0.76\n                  ELSE s.salary * 0.51 END) AS salary\nFROM Salaries s\nJOIN (SELECT company_id, MAX(salary) AS top FROM Salaries GROUP BY company_id) t\n  ON t.company_id = s.company_id;"),
    ],
)


# ------------------------------------------------------------------ 1596 The Most Frequently Ordered Products for Each Customer
def gen1596(rng):
    prods = [[1, "Tea", 10], [2, "Mug", 25], [3, "Cap", 15], [4, "Pen", 5]]
    orders = [[k, "2020-07-%02d" % rng.randint(1, 28), rng.randint(1, 4), rng.randint(1, 4)] for k in range(1, rng.randint(0, 14) + 1)]
    return {"Orders": orders, "Products": prods}


def oracle1596(d):
    name = {p[0]: p[1] for p in d["Products"]}
    cnt = {}
    for _o, _dt, c, p in d["Orders"]:
        cnt[(c, p)] = cnt.get((c, p), 0) + 1
    best = {}
    for (c, p), n in cnt.items():
        best[c] = max(best.get(c, 0), n)
    return [[c, p, name[p]] for (c, p), n in sorted(cnt.items()) if n == best[c]]


P1596 = sql_spec(
    slug="1596-the-most-frequently-ordered-products-for-each-customer", number=1596, title="The Most Frequently Ordered Products for Each Customer",
    difficulty="Medium", tags=["sql", "window", "group-by", "join"], url=LEETCODE % "the-most-frequently-ordered-products-for-each-customer",
    desc="<p><code>Orders</code> has one row per order line: which customer bought which product on which date. <code>Products</code> gives each product's name and price.</p>"
         "<p>For every customer who ordered something, report the product (or products, when there is a tie) they ordered <b>most often</b>, counting rows in <code>Orders</code>. Return <code>customer_id</code>, <code>product_id</code> and <code>product_name</code>. Row order does not matter.</p>",
    schema="CREATE TABLE Products (product_id INTEGER PRIMARY KEY, product_name TEXT, price INTEGER);\nCREATE TABLE Orders (order_id INTEGER PRIMARY KEY, order_date TEXT, customer_id INTEGER, product_id INTEGER);",
    starter="-- For each customer: the product(s) they ordered most often (all products on a tie)\nSELECT ",
    hints=["Count orders per (customer, product) first.",
           "Compare each count with the largest count of the same customer; ties must all stay.",
           "RANK() OVER (PARTITION BY customer_id ORDER BY COUNT(*) DESC) in a grouped query, keep rank 1, then join Products for the name."],
    examples=[{"Products": [[1, "keyboard", 120], [2, "mouse", 80], [3, "screen", 600], [4, "hard disk", 450]],
               "Orders": [[1, "2020-07-31", 1, 1], [2, "2020-07-30", 2, 2], [3, "2020-08-29", 3, 3], [4, "2020-07-29", 4, 1], [5, "2020-06-10", 1, 2], [6, "2020-08-01", 2, 1],
                          [7, "2020-08-01", 3, 3], [8, "2020-08-03", 1, 2], [9, "2020-08-07", 2, 3], [10, "2020-07-15", 1, 2]]}],
    edge=[{"Products": [[1, "A", 1]], "Orders": []}, {"Products": [[1, "A", 1], [2, "B", 2]], "Orders": [[1, "2020-01-01", 1, 1], [2, "2020-01-02", 1, 2]]},
          {"Products": [[1, "A", 1], [2, "B", 2]], "Orders": [[1, "2020-01-01", 7, 2], [2, "2020-01-02", 7, 2], [3, "2020-01-03", 7, 1]]}],
    gen=gen1596, oracle=oracle1596,
    solutions=[
        sol("RANK over grouped counts", "O(n log n)", "O(n)", "Rank each customer's products by how often they were ordered and keep every rank-1 row.",
            "WITH c AS (\n  SELECT customer_id, product_id, COUNT(*) AS n,\n         RANK() OVER (PARTITION BY customer_id ORDER BY COUNT(*) DESC) AS rk\n  FROM Orders\n  GROUP BY customer_id, product_id\n)\nSELECT c.customer_id, c.product_id, p.product_name\nFROM c JOIN Products p ON p.product_id = c.product_id\nWHERE c.rk = 1;"),
        sol("Compare with the customer's max count", "O(n)", "O(n)", "Group once into a CTE, then keep the rows whose count equals the maximum count of that customer.",
            "WITH c AS (\n  SELECT customer_id, product_id, COUNT(*) AS n FROM Orders GROUP BY customer_id, product_id\n)\nSELECT c.customer_id, c.product_id, p.product_name\nFROM c JOIN Products p ON p.product_id = c.product_id\nWHERE c.n = (SELECT MAX(n) FROM c c2 WHERE c2.customer_id = c.customer_id);"),
    ],
)


# ------------------------------------------------------------------ 1699 Number of Calls Between Two Persons
def gen1699(rng):
    rows = []
    for _ in range(rng.randint(0, 10)):
        a, b = rng.sample(range(1, 6), 2)
        rows.append([a, b, rng.randint(1, 20)])
    return {"Calls": rows}


def oracle1699(d):
    agg = {}
    for a, b, dur in d["Calls"]:
        k = (min(a, b), max(a, b))
        c, t = agg.get(k, (0, 0))
        agg[k] = (c + 1, t + dur)
    return [[a, b, c, t] for (a, b), (c, t) in sorted(agg.items())]


P1699 = sql_spec(
    slug="1699-number-of-calls-between-two-persons", number=1699, title="Number of Calls Between Two Persons", difficulty="Medium",
    tags=["sql", "group-by", "aggregate", "set-ops"], url=LEETCODE % "number-of-calls-between-two-persons",
    desc="<p>The <code>Calls</code> table logs phone calls: who called (<code>from_id</code>), who answered (<code>to_id</code>) and how many minutes it lasted. A person never calls themselves, and two people may call each other in either direction.</p>"
         "<p>For every <b>pair of people</b>, treating A to B and B to A as the same pair, report how many calls they had in total and the total duration. Return <code>person1</code>, <code>person2</code> (always with <code>person1 &lt; person2</code>), <code>call_count</code> and <code>total_duration</code>. Row order does not matter.</p>",
    schema="CREATE TABLE Calls (from_id INTEGER, to_id INTEGER, duration INTEGER);",
    starter="-- One row per pair (person1 < person2) with call_count and total_duration, both directions combined\nSELECT ",
    hints=["The two directions of a pair must end up in the same group, so first normalise each row so the smaller id comes first.",
           "SQLite's scalar MIN(a, b) and MAX(a, b) with two arguments return the smaller and larger value of a row.",
           "GROUP BY MIN(from_id, to_id), MAX(from_id, to_id) and use COUNT(*) and SUM(duration)."],
    examples=[{"Calls": [[1, 2, 59], [2, 1, 11], [1, 3, 20], [3, 4, 100], [3, 4, 200], [3, 4, 200], [4, 3, 499]]}],
    edge=[{"Calls": []}, {"Calls": [[5, 1, 3]]}, {"Calls": [[1, 2, 5], [2, 1, 5]]}],
    gen=gen1699, oracle=oracle1699,
    solutions=[
        sol("Normalise with MIN/MAX", "O(n)", "O(p)", "Order each pair with the two-argument MIN and MAX, then group on that normalised pair.",
            "SELECT MIN(from_id, to_id) AS person1,\n       MAX(from_id, to_id) AS person2,\n       COUNT(*) AS call_count,\n       SUM(duration) AS total_duration\nFROM Calls\nGROUP BY MIN(from_id, to_id), MAX(from_id, to_id);"),
        sol("CASE normalisation in a subquery", "O(n)", "O(p)", "Build the ordered pair with CASE in a subquery and aggregate over it.",
            "SELECT person1, person2, COUNT(*) AS call_count, SUM(duration) AS total_duration\nFROM (\n  SELECT CASE WHEN from_id < to_id THEN from_id ELSE to_id END AS person1,\n         CASE WHEN from_id < to_id THEN to_id ELSE from_id END AS person2,\n         duration\n  FROM Calls\n)\nGROUP BY person1, person2;"),
    ],
)


# ------------------------------------------------------------------ 1747 Leetflex Banned Accounts
def hh(h):
    return "2021-02-01 %02d:00:00" % h


def gen1747(rng):
    rows = []
    for acc in range(1, rng.randint(1, 4) + 1):
        for _ in range(rng.randint(1, 3)):
            a = rng.randint(0, 20)
            rows.append([acc, pick(rng, ["1.1.1.1", "2.2.2.2", "3.3.3.3"]), hh(a), hh(a + rng.randint(0, 4))])
    return {"LogInfo": rows}


def oracle1747(d):
    bad = set()
    rows = d["LogInfo"]
    for i, (a, ip1, l1, o1) in enumerate(rows):
        for j, (b, ip2, l2, o2) in enumerate(rows):
            if i != j and a == b and ip1 != ip2 and l1 <= o2 and l2 <= o1:
                bad.add(a)
    return [[a] for a in sorted(bad)]


P1747 = sql_spec(
    slug="1747-leetflex-banned-accounts", number=1747, title="Leetflex Banned Accounts", difficulty="Medium", tags=["sql", "self-join", "date"],
    url=LEETCODE % "leetflex-banned-accounts",
    desc="<p>A streaming service logs every session in <code>LogInfo</code>: the account, the IP address used, and the login and logout timestamps (text in <code>YYYY-MM-DD HH:MM:SS</code> form, so they sort correctly). An account is <b>banned</b> if it was logged in from <b>two different IP addresses at the same moment</b>.</p>"
         "<p>Two sessions overlap when one starts no later than the other ends, and the other starts no later than the first ends (touching at the boundary counts). Return the <code>account_id</code> of every banned account, each once. Row order does not matter. The table can contain duplicate rows.</p>",
    schema="CREATE TABLE LogInfo (account_id INTEGER, ip_address TEXT, login TEXT, logout TEXT);",
    starter="-- Return account_id of accounts with overlapping sessions from different IPs (each once)\nSELECT ",
    hints=["You are comparing pairs of sessions of the same account, so join the table to itself.",
           "Two sessions overlap when a.login <= b.logout AND b.login <= a.logout.",
           "Require a.account_id = b.account_id and a.ip_address <> b.ip_address, then SELECT DISTINCT the account."],
    examples=[{"LogInfo": [[1, "1.1.1.1", "2021-02-01 09:00:00", "2021-02-01 09:30:00"], [1, "2.2.2.2", "2021-02-01 08:00:00", "2021-02-01 11:30:00"],
                           [2, "3.3.3.3", "2021-02-01 20:30:00", "2021-02-01 22:00:00"], [2, "4.4.4.4", "2021-02-02 20:30:00", "2021-02-02 22:00:00"],
                           [3, "5.5.5.5", "2021-02-01 16:00:00", "2021-02-01 16:59:59"], [3, "6.6.6.6", "2021-02-01 17:00:00", "2021-02-01 17:59:59"],
                           [4, "7.7.7.7", "2021-02-01 16:00:00", "2021-02-01 17:00:00"], [4, "8.8.8.8", "2021-02-01 17:00:00", "2021-02-01 17:59:59"]]}],
    edge=[{"LogInfo": []}, {"LogInfo": [[1, "a", hh(1), hh(5)], [1, "a", hh(2), hh(6)]]}, {"LogInfo": [[1, "a", hh(1), hh(5)], [1, "b", hh(5), hh(7)]]},
          {"LogInfo": [[1, "a", hh(1), hh(5)], [1, "b", hh(6), hh(7)]]}],
    gen=gen1747, oracle=oracle1747,
    solutions=[
        sol("Self-join on overlap", "O(n^2)", "O(1)", "Pair sessions of one account that used different IPs and whose time ranges intersect.",
            "SELECT DISTINCT a.account_id\nFROM LogInfo a\nJOIN LogInfo b\n  ON a.account_id = b.account_id\n AND a.ip_address <> b.ip_address\n AND a.login <= b.logout\n AND b.login <= a.logout;"),
        sol("EXISTS subquery", "O(n^2)", "O(1)", "Keep each account that has some session overlapping a session from another IP.",
            "SELECT DISTINCT account_id\nFROM LogInfo a\nWHERE EXISTS (\n  SELECT 1 FROM LogInfo b\n  WHERE b.account_id = a.account_id AND b.ip_address <> a.ip_address\n    AND a.login <= b.logout AND b.login <= a.logout\n);"),
    ],
)


# ------------------------------------------------------------------ 1767 Find the Subtasks That Did Not Execute
def gen1767(rng):
    tasks = [[t, rng.randint(1, 6)] for t in range(1, rng.randint(1, 4) + 1)]
    ex = []
    for t, n in tasks:
        for s in range(1, n + 1):
            if rng.random() < 0.5:
                ex.append([t, s])
    return {"Tasks": tasks, "Executed": ex}


def oracle1767(d):
    done = {tuple(r) for r in d["Executed"]}
    return [[t, s] for t, n in d["Tasks"] for s in range(1, n + 1) if (t, s) not in done]


P1767 = sql_spec(
    slug="1767-find-the-subtasks-that-did-not-execute", number=1767, title="Find the Subtasks That Did Not Execute", difficulty="Hard",
    tags=["sql", "recursive", "cte", "join"], url=LEETCODE % "find-the-subtasks-that-did-not-execute",
    desc="<p>Each task in <code>Tasks</code> is split into subtasks numbered <b>1, 2, ... subtasks_count</b>. The <code>Executed</code> table lists the (task, subtask) pairs that actually ran; every executed subtask number is within its task's range.</p>"
         "<p>List every (task, subtask) pair that was <b>supposed to run but did not</b>. Return <code>task_id</code> and <code>subtask_id</code>. Row order does not matter.</p>"
         "<p>The list of subtask numbers is not stored anywhere, so you will have to <b>generate the numbers 1..N</b> yourself, for example with a recursive CTE.</p>",
    schema="CREATE TABLE Tasks (task_id INTEGER PRIMARY KEY, subtasks_count INTEGER);\nCREATE TABLE Executed (task_id INTEGER, subtask_id INTEGER, PRIMARY KEY (task_id, subtask_id));",
    starter="-- Return task_id and subtask_id of every subtask that exists but was not executed\nSELECT ",
    hints=["First produce one row for every (task, subtask number) that should exist. No table holds those numbers, so generate them.",
           "WITH RECURSIVE s(task_id, subtask_id) AS (SELECT task_id, 1 FROM Tasks UNION ALL SELECT s.task_id, s.subtask_id + 1 FROM s JOIN Tasks t ON t.task_id = s.task_id WHERE s.subtask_id < t.subtasks_count) lists them all.",
           "Then remove the executed ones: LEFT JOIN Executed and keep rows with no match, or use NOT EXISTS."],
    examples=[{"Tasks": [[1, 3], [2, 2], [3, 4]], "Executed": [[1, 2], [3, 1], [3, 2], [3, 3], [3, 4]]}],
    edge=[{"Tasks": [[1, 1]], "Executed": [[1, 1]]}, {"Tasks": [[1, 1]], "Executed": []}, {"Tasks": [[1, 4], [2, 1]], "Executed": []},
          {"Tasks": [], "Executed": []}],
    gen=gen1767, oracle=oracle1767,
    solutions=[
        sol("Recursive series per task + LEFT JOIN", "O(n)", "O(n)", "Generate 1..subtasks_count for each task recursively, then keep the pairs with no row in Executed.",
            "WITH RECURSIVE s(task_id, subtask_id) AS (\n  SELECT task_id, 1 FROM Tasks\n  UNION ALL\n  SELECT s.task_id, s.subtask_id + 1\n  FROM s JOIN Tasks t ON t.task_id = s.task_id\n  WHERE s.subtask_id < t.subtasks_count\n)\nSELECT s.task_id, s.subtask_id\nFROM s\nLEFT JOIN Executed e ON e.task_id = s.task_id AND e.subtask_id = s.subtask_id\nWHERE e.task_id IS NULL;"),
        sol("Global number list + NOT EXISTS", "O(n)", "O(n)", "Generate 1..max once, join each task to the numbers it owns, and drop those that appear in Executed.",
            "WITH RECURSIVE nums(n) AS (\n  SELECT 1\n  UNION ALL\n  SELECT n + 1 FROM nums WHERE n < (SELECT MAX(subtasks_count) FROM Tasks)\n)\nSELECT t.task_id, nums.n AS subtask_id\nFROM Tasks t\nJOIN nums ON nums.n <= t.subtasks_count\nWHERE NOT EXISTS (SELECT 1 FROM Executed e WHERE e.task_id = t.task_id AND e.subtask_id = nums.n);"),
    ],
)


# ------------------------------------------------------------------ 1783 Grand Slam Titles
def gen1783(rng):
    players = [[i + 1, NAMES[i]] for i in range(rng.randint(2, 5))]
    ids = [p[0] for p in players]
    champs = [[2000 + y] + [pick(rng, ids) for _ in range(4)] for y in range(rng.randint(0, 6))]
    return {"Players": players, "Championships": champs}


def oracle1783(d):
    name = {p[0]: p[1] for p in d["Players"]}
    cnt = {}
    for row in d["Championships"]:
        for w in row[1:]:
            cnt[w] = cnt.get(w, 0) + 1
    return [[p, name[p], c] for p, c in sorted(cnt.items())]


P1783 = sql_spec(
    slug="1783-grand-slam-titles", number=1783, title="Grand Slam Titles", difficulty="Medium", tags=["sql", "pivot", "set-ops", "join"],
    url=LEETCODE % "grand-slam-titles",
    desc="<p>The <code>Championships</code> table has one row per year, with four columns naming the <code>player_id</code> who won each of the four Grand Slam tournaments that year (<code>Wimbledon</code>, <code>Fr_open</code>, <code>US_open</code>, <code>Au_open</code>). <code>Players</code> maps ids to names.</p>"
         "<p>For every player who won <b>at least one</b> Grand Slam title, return <code>player_id</code>, <code>player_name</code> and <code>grand_slams_count</code>, the total number of titles across all years and tournaments. Row order does not matter.</p>",
    schema="CREATE TABLE Players (player_id INTEGER PRIMARY KEY, player_name TEXT);\nCREATE TABLE Championships (year INTEGER PRIMARY KEY, Wimbledon INTEGER, Fr_open INTEGER, US_open INTEGER, Au_open INTEGER);",
    starter="-- player_id, player_name, grand_slams_count for players with at least one title\nSELECT ",
    hints=["The tournaments are spread over four columns, but you want to count titles per player: turn the four columns into one column of winners.",
           "UNION ALL of the four columns (SELECT Wimbledon AS player_id FROM Championships UNION ALL SELECT Fr_open ...) stacks them.",
           "Join the stacked winners to Players and GROUP BY player; players that never win simply do not appear. Alternatively add four comparisons per player: (Wimbledon = player_id) + (Fr_open = player_id) + ..."],
    examples=[{"Players": [[1, "Nadal"], [2, "Federer"], [3, "Novak"]], "Championships": [[2018, 1, 1, 1, 1], [2019, 1, 1, 2, 2], [2020, 2, 1, 2, 2]]}],
    edge=[{"Players": [[1, "A"], [2, "B"]], "Championships": []}, {"Players": [[1, "A"], [2, "B"]], "Championships": [[2001, 1, 1, 1, 1]]},
          {"Players": [[1, "A"], [2, "B"], [3, "C"]], "Championships": [[2001, 1, 2, 3, 3]]}],
    gen=gen1783, oracle=oracle1783,
    solutions=[
        sol("UNION ALL unpivot", "O(n)", "O(n)", "Stack the four winner columns into one, join the names and count per player.",
            "WITH w AS (\n  SELECT Wimbledon AS player_id FROM Championships\n  UNION ALL SELECT Fr_open FROM Championships\n  UNION ALL SELECT US_open FROM Championships\n  UNION ALL SELECT Au_open FROM Championships\n)\nSELECT p.player_id, p.player_name, COUNT(*) AS grand_slams_count\nFROM w JOIN Players p ON p.player_id = w.player_id\nGROUP BY p.player_id, p.player_name;"),
        sol("Count matches per player", "O(p*n)", "O(1)", "For each player add the number of tournaments they won in every year row with boolean sums, and keep players with a positive total.",
            "SELECT p.player_id, p.player_name,\n       SUM((c.Wimbledon = p.player_id) + (c.Fr_open = p.player_id) + (c.US_open = p.player_id) + (c.Au_open = p.player_id)) AS grand_slams_count\nFROM Players p\nJOIN Championships c\nGROUP BY p.player_id, p.player_name\nHAVING grand_slams_count > 0;"),
    ],
)


# ------------------------------------------------------------------ 1831 Maximum Transaction Each Day
def gen1831(rng):
    rows = []
    for k in range(1, rng.randint(1, 10) + 1):
        rows.append([k, "2021-05-%02d %02d:%02d:00" % (rng.randint(1, 3), rng.randint(0, 23), rng.randint(0, 59)), rng.randint(1, 6) * 10])
    return {"Transactions": rows}


def oracle1831(d):
    best = {}
    for _t, dt, amt in d["Transactions"]:
        best[dt[:10]] = max(best.get(dt[:10], 0), amt)
    return [[t] for t, dt, amt in sorted(d["Transactions"]) if amt == best[dt[:10]]]


P1831 = sql_spec(
    slug="1831-maximum-transaction-each-day", number=1831, title="Maximum Transaction Each Day", difficulty="Medium", tags=["sql", "window", "date", "subquery"],
    url=LEETCODE % "maximum-transaction-each-day", ordered=True,
    desc="<p>Each row of <code>Transactions</code> is a payment with a timestamp (text, <code>YYYY-MM-DD HH:MM:SS</code>) and an amount. Group the payments by <b>calendar day</b> (the date part of the timestamp).</p>"
         "<p>For every day, return the <code>transaction_id</code> of the payment(s) with the <b>largest amount that day</b>; if several payments tie, return all of them. The result must be a single column <code>transaction_id</code>, sorted by id from smallest to largest.</p>",
    schema="CREATE TABLE Transactions (transaction_id INTEGER PRIMARY KEY, day TEXT, amount INTEGER);",
    starter="-- transaction_id of the largest payment(s) of each calendar day, sorted by transaction_id\nSELECT ",
    hints=["The day is the first 10 characters of the timestamp; SQLite's date(day) extracts it.",
           "For each day you need the maximum amount, and then every row equal to it.",
           "RANK() OVER (PARTITION BY date(day) ORDER BY amount DESC) = 1 keeps ties, then ORDER BY transaction_id."],
    examples=[{"Transactions": [[8, "2021-04-03 15:57:28", 57], [9, "2021-04-28 08:47:25", 21], [1, "2021-04-29 13:28:30", 58], [5, "2021-04-28 16:39:59", 40],
                                [6, "2021-04-29 23:39:28", 58]]}],
    edge=[{"Transactions": []}, {"Transactions": [[1, "2021-01-01 00:00:00", 5]]}, {"Transactions": [[1, "2021-01-01 00:00:00", 5], [2, "2021-01-01 23:59:59", 5], [3, "2021-01-02 00:00:00", 1]]}],
    gen=gen1831, oracle=oracle1831,
    solutions=[
        sol("RANK per calendar day", "O(n log n)", "O(n)", "Rank amounts within each date, highest first; rank 1 includes all ties.",
            "SELECT transaction_id\nFROM (\n  SELECT transaction_id,\n         RANK() OVER (PARTITION BY date(day) ORDER BY amount DESC) AS rk\n  FROM Transactions\n)\nWHERE rk = 1\nORDER BY transaction_id;"),
        sol("Compare with the day's maximum", "O(n^2)", "O(1)", "Keep the payments whose amount equals the maximum of the same date.",
            "SELECT t.transaction_id\nFROM Transactions t\nWHERE t.amount = (SELECT MAX(amount) FROM Transactions WHERE date(day) = date(t.day))\nORDER BY t.transaction_id;"),
    ],
)


PROBLEMS = [P1112, P1126, P1270, P1355, P1468, P1596, P1699, P1747, P1767, P1783, P1831]
