"""Seed pack H7: SQL problems (percentages, pivots, islands, string clean-up, anti-joins, threshold filters)."""
import datetime
from fractions import Fraction

from sqllib import LEETCODE, NAMES, pick, sol, sql_spec


def day(base, n):
    return (datetime.date.fromisoformat(base) + datetime.timedelta(days=n)).isoformat()


def half_up(x, places=2):
    k = 10 ** places
    return float((Fraction(x) * k + Fraction(1, 2)).__floor__() / k)


# ------------------------------------------------------------------ 1148 Article Views I
def gen1148(rng):
    n = rng.randint(0, 14)
    rows = []
    for i in range(n):
        a = rng.randint(1, 4)
        v = a if rng.random() < 0.35 else rng.randint(1, 4)
        rows.append([rng.randint(1, 6), a, v, day("2024-03-01", rng.randint(0, 5))])
    return {"Views": rows}


def oracle1148(d):
    return [[a] for a in sorted({r[1] for r in d["Views"] if r[1] == r[2]})]


P1148 = sql_spec(
    slug="1148-article-views-i", number=1148, title="Article Views I", difficulty="Easy", tags=["sql", "distinct"],
    url=LEETCODE % "article-views-i", ordered=True,
    desc="<p>A blog platform logs every time a reader opens an article. The <code>Views</code> table has the article, the id of the article's author, the id of the reader and the date. Authors are also readers, so some rows are people reading their own writing. The table may contain duplicate rows.</p>"
         "<p>Find every author who has opened at least one of their own articles. Return one column named <code>id</code>, without duplicates, sorted ascending.</p>",
    schema="CREATE TABLE Views (article_id INTEGER, author_id INTEGER, viewer_id INTEGER, view_date TEXT);",
    starter="-- Return the ids of authors who viewed their own article, once each, ascending\nSELECT ",
    hints=["A row is interesting when author_id and viewer_id are equal.", "The same author can appear many times, so remove duplicates.", "SELECT DISTINCT author_id AS id ... WHERE author_id = viewer_id ORDER BY id."],
    examples=[{"Views": [[1, 3, 5, "2024-03-01"], [1, 3, 6, "2024-03-02"], [2, 7, 7, "2024-03-01"], [2, 7, 6, "2024-03-02"], [4, 7, 1, "2024-03-03"], [3, 4, 4, "2024-03-02"], [3, 4, 4, "2024-03-03"]]}],
    edge=[{"Views": []}, {"Views": [[1, 1, 2, "2024-01-01"], [1, 2, 1, "2024-01-01"]]}, {"Views": [[9, 5, 5, "2024-01-01"], [9, 5, 5, "2024-01-01"], [8, 2, 2, "2024-01-02"]]}],
    gen=gen1148, oracle=oracle1148,
    solutions=[sol("DISTINCT with a filter", "O(n log n)", "O(n)", "Keep rows where the author equals the viewer, remove repeats and sort.", "SELECT DISTINCT author_id AS id\nFROM Views\nWHERE author_id = viewer_id\nORDER BY id;"),
               sol("GROUP BY", "O(n log n)", "O(n)", "Group the matching rows by author.", "SELECT author_id AS id\nFROM Views\nWHERE author_id = viewer_id\nGROUP BY author_id\nORDER BY author_id;")],
)


# ------------------------------------------------------------------ 1211 Queries Quality and Percentage
def gen1211(rng):
    rows = []
    for q in rng.sample(["Dog", "Cat", "Fish", "Bird", "Cow"], rng.randint(0, 4)):
        for _ in range(rng.randint(1, 5)):
            rows.append([q, "res " + q + str(rng.randint(1, 9)), rng.randint(1, 20), rng.randint(1, 5)])
    return {"Queries": rows}


def oracle1211(d):
    by = {}
    for name, _, pos, rating in d["Queries"]:
        by.setdefault(name, []).append((pos, rating))
    out = []
    for name, v in sorted(by.items()):
        quality = sum(Fraction(r, p) for p, r in v) / len(v)
        poor = Fraction(100 * sum(1 for _, r in v if r < 3), len(v))
        out.append([name, half_up(quality), half_up(poor)])
    return out


P1211 = sql_spec(
    slug="1211-queries-quality-and-percentage", number=1211, title="Queries Quality and Percentage", difficulty="Easy", tags=["sql", "aggregation", "percentage"],
    url=LEETCODE % "queries-quality-and-percentage", ordered=False,
    desc="<p>A search engine stores, for each query text, the results it returned. Each row of <code>Queries</code> has the <code>query_name</code>, the <code>result</code> title, the <code>position</code> (1 is the top of the page) of that result and the user's <code>rating</code> from 1 to 5.</p>"
         "<p>The <b>quality</b> of a single row is <code>rating / position</code>. A row is <b>poor</b> when its rating is below 3. For every query name return the average quality and the <code>poor_query_percentage</code>, the percentage of its rows that are poor. Round both numbers to 2 decimals. Return <code>query_name</code>, <code>quality</code> and <code>poor_query_percentage</code> in any order.</p>",
    schema="CREATE TABLE Queries (query_name TEXT, result TEXT, position INTEGER, rating INTEGER);",
    starter="-- Per query_name: average rating/position and percentage of poor (rating < 3) rows, both rounded to 2 decimals\nSELECT ",
    hints=["Divide as decimals: multiply by 1.0 so SQLite does not use integer division.", "AVG(rating * 1.0 / position) is the quality.", "The poor percentage is 100 * the average of a 0/1 flag, or 100.0 * SUM(rating < 3) / COUNT(*)."],
    examples=[{"Queries": [["Dog", "Golden Retriever", 1, 5], ["Dog", "German Shepherd", 2, 5], ["Dog", "Mule", 200, 1], ["Cat", "Shirazi", 5, 2], ["Cat", "Siamese", 3, 3], ["Cat", "Sphynx", 7, 4]]}],
    edge=[{"Queries": []}, {"Queries": [["A", "x", 1, 1]]}, {"Queries": [["A", "x", 3, 3], ["A", "y", 3, 2]]}],
    gen=gen1211, oracle=oracle1211, random_tests=10,
    solutions=[sol("AVG of a flag", "O(n)", "O(q)", "Average the ratio and the 0/1 flag per query, scale the flag by 100.",
                   "SELECT query_name,\n       ROUND(AVG(rating * 1.0 / position), 2) AS quality,\n       ROUND(100.0 * AVG(rating < 3), 2) AS poor_query_percentage\nFROM Queries\nGROUP BY query_name;"),
               sol("SUM and COUNT", "O(n)", "O(q)", "Count the poor rows with a CASE and divide by the row count.",
                   "SELECT query_name,\n       ROUND(SUM(rating * 1.0 / position) / COUNT(*), 2) AS quality,\n       ROUND(100.0 * SUM(CASE WHEN rating < 3 THEN 1 ELSE 0 END) / COUNT(*), 2) AS poor_query_percentage\nFROM Queries\nGROUP BY query_name;")],
)


# ------------------------------------------------------------------ 1633 Percentage of Users Attended a Contest
def gen1633(rng):
    n = rng.randint(1, 8)
    users = [[i, NAMES[i]] for i in range(1, n + 1)]
    reg = []
    for c in rng.sample([208, 209, 210, 215, 207], rng.randint(0, 4)):
        for u in rng.sample(range(1, n + 1), rng.randint(1, n)):
            reg.append([c, u])
    return {"Users": users, "Register": reg}


def oracle1633(d):
    total = len(d["Users"])
    by = {}
    for c, u in d["Register"]:
        by.setdefault(c, set()).add(u)
    rows = [[c, half_up(Fraction(100 * len(s), total))] for c, s in by.items()]
    return sorted(rows, key=lambda r: (-r[1], r[0]))


P1633 = sql_spec(
    slug="1633-percentage-of-users-attended-a-contest", number=1633, title="Percentage of Users Attended a Contest", difficulty="Easy", tags=["sql", "aggregation", "percentage"],
    url=LEETCODE % "percentage-of-users-attended-a-contest", ordered=True,
    desc="<p>A coding site has a table <code>Users</code> of all its members and a table <code>Register</code> that records which user signed up for which contest. A user registers for a given contest at most once.</p>"
         "<p>For each contest that has at least one registration, return its <code>contest_id</code> and the percentage of <b>all</b> users that registered for it, as <code>percentage</code> rounded to 2 decimals. Sort by percentage descending; break ties by contest_id ascending.</p>",
    schema="CREATE TABLE Users (user_id INTEGER PRIMARY KEY, user_name TEXT);\nCREATE TABLE Register (contest_id INTEGER, user_id INTEGER, PRIMARY KEY (contest_id, user_id));",
    starter="-- contest_id and percentage of all users registered, best first\nSELECT ",
    hints=["The denominator is the number of rows in Users, not the number of registrations.", "Group Register by contest_id and count the users.", "Use a scalar subquery (SELECT COUNT(*) FROM Users) and multiply by 100.0 before dividing."],
    examples=[{"Users": [[6, "Alice"], [2, "Bob"], [7, "Alex"]], "Register": [[215, 6], [209, 2], [208, 2], [210, 6], [208, 6], [209, 7], [209, 6], [215, 7], [208, 7], [210, 2], [207, 2], [210, 7]]}],
    edge=[{"Users": [[1, "A"]], "Register": []}, {"Users": [[1, "A"], [2, "B"], [3, "C"]], "Register": [[5, 1]]}, {"Users": [[1, "A"], [2, "B"]], "Register": [[4, 1], [3, 2], [3, 1], [4, 2]]}],
    gen=gen1633, oracle=oracle1633,
    solutions=[sol("Scalar subquery denominator", "O(n log n)", "O(c)", "Count users per contest, divide by the total number of users.",
                   "SELECT contest_id,\n       ROUND(100.0 * COUNT(user_id) / (SELECT COUNT(*) FROM Users), 2) AS percentage\nFROM Register\nGROUP BY contest_id\nORDER BY percentage DESC, contest_id;"),
               sol("Cross join with a CTE", "O(n log n)", "O(c)", "Compute the total once in a CTE and join it to the grouped counts.",
                   "WITH t AS (SELECT COUNT(*) AS n FROM Users)\nSELECT r.contest_id, ROUND(100.0 * COUNT(*) / t.n, 2) AS percentage\nFROM Register r, t\nGROUP BY r.contest_id\nORDER BY percentage DESC, r.contest_id;")],
)


# ------------------------------------------------------------------ 1731 The Number of Employees Which Report to Each Employee
def gen1731(rng):
    n = rng.randint(1, 9)
    rows = []
    for i in range(1, n + 1):
        boss = rng.choice([None] + list(range(1, i))) if i > 1 else None
        rows.append([i, NAMES[i], boss, rng.randint(20, 60)])
    return {"Employees": rows}


def oracle1731(d):
    by = {}
    for e, n, m, a in d["Employees"]:
        if m is not None:
            by.setdefault(m, []).append(a)
    name = {e: n for e, n, _, _ in d["Employees"]}
    return [[m, name[m], len(v), half_up(Fraction(sum(v), len(v)), 0)] for m, v in sorted(by.items())]


P1731 = sql_spec(
    slug="1731-the-number-of-employees-which-report-to-each-employee", number=1731, title="The Number of Employees Which Report to Each Employee", difficulty="Easy", tags=["sql", "self-join", "aggregation"],
    url=LEETCODE % "the-number-of-employees-which-report-to-each-employee", ordered=True,
    desc="<p>The <code>Employees</code> table lists staff members with the id of their direct manager (<code>reports_to</code>, NULL for the top person) and their age.</p>"
         "<p>A <b>manager</b> is an employee with at least one direct report. For every manager return <code>employee_id</code>, <code>name</code>, <code>reports_count</code> (how many people report directly to them) and <code>average_age</code> of those direct reports, rounded to the nearest integer (halves round up). Sort by <code>employee_id</code>.</p>",
    schema="CREATE TABLE Employees (employee_id INTEGER PRIMARY KEY, name TEXT, reports_to INTEGER, age INTEGER);",
    starter="-- Managers with the count and (rounded) average age of their direct reports\nSELECT ",
    hints=["Join the table to itself: the manager row on one side, the report row on the other.", "Group by the manager and use COUNT and AVG over the report rows.", "ROUND(AVG(age), 0) rounds halves away from zero; cast the result to INTEGER if you want whole numbers."],
    examples=[{"Employees": [[9, "Hercy", None, 43], [6, "Alice", 9, 41], [4, "Bob", 9, 36], [2, "Winston", None, 37]]}],
    edge=[{"Employees": []}, {"Employees": [[1, "Solo", None, 30]]}, {"Employees": [[1, "Boss", None, 50], [2, "A", 1, 31], [3, "B", 1, 30]]}],
    gen=gen1731, oracle=oracle1731,
    solutions=[sol("Self-join and group", "O(n)", "O(m)", "Join each employee to the manager row and aggregate per manager.",
                   "SELECT m.employee_id, m.name, COUNT(*) AS reports_count, CAST(ROUND(AVG(e.age), 0) AS INTEGER) AS average_age\nFROM Employees e\nJOIN Employees m ON m.employee_id = e.reports_to\nGROUP BY m.employee_id, m.name\nORDER BY m.employee_id;"),
               sol("Aggregate first, join the name later", "O(n)", "O(m)", "Group the reports by reports_to in a subquery, then fetch the manager's name.",
                   "SELECT m.employee_id, m.name, g.c AS reports_count, CAST(ROUND(g.a, 0) AS INTEGER) AS average_age\nFROM (SELECT reports_to, COUNT(*) AS c, AVG(age) AS a FROM Employees WHERE reports_to IS NOT NULL GROUP BY reports_to) g\nJOIN Employees m ON m.employee_id = g.reports_to\nORDER BY m.employee_id;")],
)


# ------------------------------------------------------------------ 1741 Find Total Time Spent by Each Employee
def gen1741(rng):
    rows = []
    for _ in range(rng.randint(0, 12)):
        a = rng.randint(0, 200)
        rows.append([rng.randint(1, 4), day("2024-05-01", rng.randint(0, 3)), a, a + rng.randint(1, 100)])
    seen, out = set(), []
    for r in rows:
        if (r[0], r[1], r[2]) not in seen:
            seen.add((r[0], r[1], r[2]))
            out.append(r)
    return {"Employees": out}


def oracle1741(d):
    by = {}
    for e, dd, i, o in d["Employees"]:
        by[(dd, e)] = by.get((dd, e), 0) + o - i
    return [[k[0], k[1], v] for k, v in by.items()]


P1741 = sql_spec(
    slug="1741-find-total-time-spent-by-each-employee", number=1741, title="Find Total Time Spent by Each Employee", difficulty="Easy", tags=["sql", "aggregation"],
    url=LEETCODE % "find-total-time-spent-by-each-employee", ordered=False,
    desc="<p>An office door logs each visit of an employee: the <code>emp_id</code>, the day, the minute they came in (<code>in_time</code>) and the minute they left (<code>out_time</code>, always greater than <code>in_time</code>). An employee can come and go several times a day, and the time spent in a visit is <code>out_time - in_time</code>.</p>"
         "<p>Return, for every day and employee that appears, the total minutes spent in the office that day as <code>total_time</code>. Columns: <code>day</code>, <code>emp_id</code>, <code>total_time</code>. Any order.</p>",
    schema="CREATE TABLE Employees (emp_id INTEGER, event_day TEXT, in_time INTEGER, out_time INTEGER, PRIMARY KEY (emp_id, event_day, in_time));",
    starter="-- day, emp_id and the total minutes spent that day\nSELECT ",
    hints=["One visit lasts out_time - in_time.", "An employee may have several visits on the same day.", "Group by the day and the employee and sum the durations."],
    examples=[{"Employees": [[1, "2024-05-01", 8, 15], [1, "2024-05-01", 20, 30], [2, "2024-05-01", 5, 12], [3, "2024-05-02", 4, 9], [1, "2024-05-02", 2, 30]]}],
    edge=[{"Employees": []}, {"Employees": [[1, "2024-01-01", 0, 1]]}, {"Employees": [[1, "2024-01-01", 1, 2], [1, "2024-01-02", 1, 2], [2, "2024-01-01", 1, 2]]}],
    gen=gen1741, oracle=oracle1741,
    solutions=[sol("GROUP BY day and employee", "O(n)", "O(g)", "Sum the visit lengths for each day/employee pair.", "SELECT event_day AS day, emp_id, SUM(out_time - in_time) AS total_time\nFROM Employees\nGROUP BY event_day, emp_id;"),
               sol("Window sum with DISTINCT", "O(n log n)", "O(n)", "Compute the same totals with a window function and keep one row per group.",
                   "SELECT DISTINCT event_day AS day, emp_id, SUM(out_time - in_time) OVER (PARTITION BY event_day, emp_id) AS total_time\nFROM Employees;")],
)


# ------------------------------------------------------------------ 1777 Product's Price for Each Store
def gen1777(rng):
    rows = []
    for p in range(1, rng.randint(1, 5) + 1):
        for s in rng.sample(["store1", "store2", "store3"], rng.randint(1, 3)):
            rows.append([p, s, rng.randint(10, 99)])
    return {"Products": rows}


def oracle1777(d):
    by = {}
    for p, s, pr in d["Products"]:
        by.setdefault(p, {})[s] = pr
    return [[p, v.get("store1"), v.get("store2"), v.get("store3")] for p, v in sorted(by.items())]


P1777 = sql_spec(
    slug="1777-products-price-for-each-store", number=1777, title="Product's Price for Each Store", difficulty="Easy", tags=["sql", "pivot", "conditional-aggregation"],
    url=LEETCODE % "products-price-for-each-store", ordered=False,
    desc="<p>The table <code>Products</code> stores one row per product and store where the product is sold; <code>store</code> is one of <code>store1</code>, <code>store2</code>, <code>store3</code>. A product that is not sold in a store has no row for it.</p>"
         "<p>Turn the table so that each product has one row with its price in each store: columns <code>product_id</code>, <code>store1</code>, <code>store2</code>, <code>store3</code>. Use <code>NULL</code> where the product is not sold in the store. Any order.</p>",
    schema="CREATE TABLE Products (product_id INTEGER, store TEXT, price INTEGER, PRIMARY KEY (product_id, store));",
    starter="-- One row per product with a price column for each store (NULL if not sold there)\nSELECT ",
    hints=["You need three columns built from one column's values: a pivot.", "MAX(CASE WHEN store = 'store1' THEN price END) gives the store1 price or NULL.", "Group by product_id and repeat the expression for each store."],
    examples=[{"Products": [[0, "store1", 95], [0, "store3", 105], [0, "store2", 100], [1, "store1", 70], [1, "store3", 80]]}],
    edge=[{"Products": []}, {"Products": [[1, "store2", 5]]}, {"Products": [[1, "store3", 1], [2, "store1", 2]]}],
    gen=gen1777, oracle=oracle1777,
    solutions=[sol("Conditional aggregation", "O(n)", "O(p)", "One MAX(CASE ...) per store column.",
                   "SELECT product_id,\n       MAX(CASE WHEN store = 'store1' THEN price END) AS store1,\n       MAX(CASE WHEN store = 'store2' THEN price END) AS store2,\n       MAX(CASE WHEN store = 'store3' THEN price END) AS store3\nFROM Products\nGROUP BY product_id;"),
               sol("Left joins", "O(n)", "O(p)", "Start from the distinct products and left-join the rows of each store.",
                   "SELECT p.product_id, a.price AS store1, b.price AS store2, c.price AS store3\nFROM (SELECT DISTINCT product_id FROM Products) p\nLEFT JOIN Products a ON a.product_id = p.product_id AND a.store = 'store1'\nLEFT JOIN Products b ON b.product_id = p.product_id AND b.store = 'store2'\nLEFT JOIN Products c ON c.product_id = p.product_id AND c.store = 'store3';")],
)


# ------------------------------------------------------------------ 1350 Students With Invalid Departments
def gen1350(rng):
    deps = [[i, "Dept" + str(i)] for i in rng.sample(range(1, 8), rng.randint(0, 4))]
    ids = {d[0] for d in deps}
    studs = [[i, NAMES[i], rng.choice(list(ids) + [20, 30, 40]) if ids else rng.choice([20, 30])] for i in range(1, rng.randint(1, 9) + 1)]
    return {"Departments": deps, "Students": studs}


def oracle1350(d):
    ids = {r[0] for r in d["Departments"]}
    return [[i, n] for i, n, dep in d["Students"] if dep not in ids]


P1350 = sql_spec(
    slug="1350-students-with-invalid-departments", number=1350, title="Students With Invalid Departments", difficulty="Easy", tags=["sql", "anti-join"],
    url=LEETCODE % "students-with-invalid-departments", ordered=False,
    desc="<p>A university keeps its departments in <code>Departments</code> and its students in <code>Students</code>. Each student row names the id of the department the student belongs to, but some departments were closed and removed from <code>Departments</code> afterwards, so the reference is now dangling.</p>"
         "<p>Return the <code>id</code> and <code>name</code> of every student whose <code>department_id</code> no longer exists in <code>Departments</code>. Any order.</p>",
    schema="CREATE TABLE Departments (id INTEGER PRIMARY KEY, name TEXT);\nCREATE TABLE Students (id INTEGER PRIMARY KEY, name TEXT, department_id INTEGER);",
    starter="-- Students whose department no longer exists\nSELECT ",
    hints=["You are looking for rows with no match in the other table.", "A LEFT JOIN leaves NULLs on the department side when nothing matches.", "WHERE NOT EXISTS (SELECT 1 FROM Departments ...) also works."],
    examples=[{"Departments": [[1, "Electrical Engineering"], [7, "Computer Engineering"], [13, "Bussiness Administration"]], "Students": [[23, "Alice", 1], [1, "Bob", 7], [5, "Jennifer", 13], [2, "John", 14], [4, "Jasmine", 77], [3, "Steve", 74], [6, "Luis", 1], [8, "Jonathan", 7], [7, "Daiana", 33], [11, "Madelynn", 1]]}],
    edge=[{"Departments": [], "Students": []}, {"Departments": [], "Students": [[1, "A", 5]]}, {"Departments": [[1, "X"]], "Students": [[1, "A", 1], [2, "B", 1]]}],
    gen=gen1350, oracle=oracle1350,
    solutions=[sol("LEFT JOIN and IS NULL", "O(n)", "O(n)", "Keep students for which the join finds no department.", "SELECT s.id, s.name\nFROM Students s\nLEFT JOIN Departments d ON d.id = s.department_id\nWHERE d.id IS NULL;"),
               sol("NOT EXISTS", "O(n)", "O(1)", "Correlated anti-join.", "SELECT id, name\nFROM Students s\nWHERE NOT EXISTS (SELECT 1 FROM Departments d WHERE d.id = s.department_id);")],
)


# ------------------------------------------------------------------ 1083 Sales Analysis II
def gen1083(rng):
    prods = [[1, "S8", 1000], [2, "G4", 800], [3, "iPhone", 1400], [4, "Pixel", 900]]
    sales = []
    for i in range(rng.randint(0, 12)):
        sales.append([rng.randint(1, 4), rng.choice([1, 1, 2, 2, 4, 3]), rng.randint(1, 7), day("2024-02-01", i), rng.randint(1, 3), rng.randint(500, 1500)])
    return {"Product": prods, "Sales": sales}


def oracle1083(d):
    name = {p[0]: p[1] for p in d["Product"]}
    s8, ip = set(), set()
    for _, p, b, *_ in d["Sales"]:
        if name[p] == "S8":
            s8.add(b)
        if name[p] == "iPhone":
            ip.add(b)
    return [[b] for b in sorted(s8 - ip)]


P1083 = sql_spec(
    slug="1083-sales-analysis-ii", number=1083, title="Sales Analysis II", difficulty="Easy", tags=["sql", "set-difference", "join"],
    url=LEETCODE % "sales-analysis-ii", ordered=True,
    desc="<p>A phone shop records products in <code>Product</code> and each purchase in <code>Sales</code> (seller, product, buyer, date, quantity, price). Buyers may purchase many products and the same product several times.</p>"
         "<p>Find the buyers who bought the product named <code>S8</code> but never bought the product named <code>iPhone</code>. Return one column <code>buyer_id</code> without duplicates, sorted ascending.</p>",
    schema="CREATE TABLE Product (product_id INTEGER PRIMARY KEY, product_name TEXT, unit_price INTEGER);\nCREATE TABLE Sales (seller_id INTEGER, product_id INTEGER, buyer_id INTEGER, sale_date TEXT, quantity INTEGER, price INTEGER);",
    starter="-- Buyers of S8 who never bought an iPhone\nSELECT ",
    hints=["Join Sales to Product to see names.", "Compute the set of S8 buyers and subtract the set of iPhone buyers (EXCEPT, NOT IN, or NOT EXISTS).", "Remember DISTINCT and the ordering."],
    examples=[{"Product": [[1, "S8", 1000], [2, "G4", 800], [3, "iPhone", 1400]], "Sales": [[1, 1, 1, "2024-01-21", 2, 2000], [1, 2, 2, "2024-02-17", 1, 800], [2, 2, 3, "2024-06-02", 1, 800], [3, 3, 3, "2024-05-13", 2, 2800]]}],
    edge=[{"Product": [[1, "S8", 1], [3, "iPhone", 2]], "Sales": []}, {"Product": [[1, "S8", 1], [3, "iPhone", 2]], "Sales": [[1, 1, 7, "2024-01-01", 1, 1], [1, 1, 7, "2024-01-02", 1, 1], [1, 3, 8, "2024-01-01", 1, 1], [1, 1, 8, "2024-01-03", 1, 1]]}],
    gen=gen1083, oracle=oracle1083,
    solutions=[sol("EXCEPT", "O(n log n)", "O(n)", "S8 buyers minus iPhone buyers.", "SELECT s.buyer_id FROM Sales s JOIN Product p ON p.product_id = s.product_id WHERE p.product_name = 'S8'\nEXCEPT\nSELECT s.buyer_id FROM Sales s JOIN Product p ON p.product_id = s.product_id WHERE p.product_name = 'iPhone'\nORDER BY buyer_id;"),
               sol("Conditional aggregation per buyer", "O(n)", "O(b)", "Per buyer, count S8 and iPhone purchases and keep those with S8 only.",
                   "SELECT s.buyer_id\nFROM Sales s JOIN Product p ON p.product_id = s.product_id\nGROUP BY s.buyer_id\nHAVING SUM(p.product_name = 'S8') > 0 AND SUM(p.product_name = 'iPhone') = 0\nORDER BY s.buyer_id;")],
)


# ------------------------------------------------------------------ 1501 Countries You Can Safely Invest In
def gen1501(rng):
    countries = [["Peru", "051"], ["Israel", "972"], ["Morocco", "212"], ["Germany", "049"]]
    people = []
    for i in range(1, rng.randint(2, 8) + 1):
        code = rng.choice(countries)[1]
        people.append([i, NAMES[i], code + "-" + str(rng.randint(1000000, 9999999))])
    calls = []
    for _ in range(rng.randint(0, 9)):
        a, b = rng.sample(range(1, len(people) + 1), 2) if len(people) > 1 else (1, 1)
        if a != b:
            calls.append([min(a, b), max(a, b), rng.randint(1, 60)])
    return {"Person": people, "Country": countries, "Calls": calls}


def oracle1501(d):
    code = {p[0]: p[2][:3] for p in d["Person"]}
    cname = {c[1]: c[0] for c in d["Country"]}
    if not d["Calls"]:
        return []
    glob = Fraction(sum(c[2] for c in d["Calls"]), len(d["Calls"]))
    by = {}
    for a, b, dur in d["Calls"]:
        for x in (a, b):
            by.setdefault(code[x], []).append(dur)
    return [[cname[c]] for c, v in by.items() if c in cname and Fraction(sum(v), len(v)) > glob]


P1501 = sql_spec(
    slug="1501-countries-you-can-safely-invest-in", number=1501, title="Countries You Can Safely Invest In", difficulty="Medium", tags=["sql", "join", "aggregation", "subquery"],
    url=LEETCODE % "countries-you-can-safely-invest-in", ordered=False,
    desc="<p>A phone company stores <code>Person</code> (id, name and a phone number written as a 3-digit country code, a dash and 7 digits), <code>Country</code> (name and the 3-character code) and <code>Calls</code> (caller, callee, duration in minutes, with caller_id &lt; callee_id). Every call involves two different people.</p>"
         "<p>A call counts for <b>both</b> of its participants' countries. A country's <i>average call length</i> is the mean duration of all calls that involve at least one of its people, with each call counted once per participant (so a call between two people of the same country counts twice for it). The <i>global average</i> is the plain mean duration over all rows of <code>Calls</code>.</p>"
         "<p>Return the names of the countries whose average call length is strictly greater than the global average, in the column <code>country</code>. Any order.</p>",
    schema="CREATE TABLE Person (id INTEGER PRIMARY KEY, name TEXT, phone_number TEXT);\nCREATE TABLE Country (name TEXT, country_code TEXT PRIMARY KEY);\nCREATE TABLE Calls (caller_id INTEGER, callee_id INTEGER, duration INTEGER);",
    starter="-- Countries whose average call length beats the global average\nSELECT ",
    hints=["The country code is the first three characters of the phone number: SUBSTR(phone_number, 1, 3).", "Put every call twice (once for the caller, once for the callee) with UNION ALL, then join to Person and Country.",
           "Compare each country's AVG(duration) with (SELECT AVG(duration) FROM Calls)."],
    examples=[{"Person": [[3, "Jonathan", "051-1234567"], [12, "Elvis", "051-7654321"], [1, "Moncef", "212-1234567"], [2, "Maroua", "212-6523651"], [7, "Meir", "972-1234567"], [9, "Rachel", "972-0011100"]],
               "Country": [["Peru", "051"], ["Israel", "972"], ["Morocco", "212"], ["Germany", "049"], ["Ethiopia", "251"]],
               "Calls": [[1, 9, 33], [2, 9, 4], [1, 2, 59], [3, 12, 102], [3, 12, 330], [12, 3, 5], [7, 9, 13], [7, 1, 3], [9, 7, 1], [1, 7, 7]]}],
    edge=[{"Person": [[1, "A", "051-1111111"]], "Country": [["Peru", "051"]], "Calls": []},
          {"Person": [[1, "A", "051-1111111"], [2, "B", "212-2222222"]], "Country": [["Peru", "051"], ["Morocco", "212"]], "Calls": [[1, 2, 10]]},
          {"Person": [[1, "A", "051-1111111"], [2, "B", "051-2222222"], [3, "C", "212-3333333"]], "Country": [["Peru", "051"], ["Morocco", "212"]], "Calls": [[1, 2, 100], [1, 3, 1], [2, 3, 1]]}],
    gen=gen1501, oracle=oracle1501, random_tests=12,
    solutions=[sol("UNION ALL of both sides", "O(n log n)", "O(n)", "Expand every call into two (person, duration) rows, map to countries and compare each average with the global one.",
                   "WITH legs AS (\n  SELECT caller_id AS pid, duration FROM Calls\n  UNION ALL\n  SELECT callee_id, duration FROM Calls\n)\nSELECT c.name AS country\nFROM legs l\nJOIN Person p ON p.id = l.pid\nJOIN Country c ON c.country_code = SUBSTR(p.phone_number, 1, 3)\nGROUP BY c.name\nHAVING AVG(l.duration) > (SELECT AVG(duration) FROM Calls);"),
               sol("Join calls to people with OR", "O(n * p)", "O(n)", "Join Calls to Person whenever the person is the caller or the callee; a join row per participant results.",
                   "SELECT c.name AS country\nFROM Calls k\nJOIN Person p ON p.id = k.caller_id OR p.id = k.callee_id\nJOIN Country c ON c.country_code = SUBSTR(p.phone_number, 1, 3)\nGROUP BY c.name\nHAVING AVG(k.duration) > (SELECT AVG(duration) FROM Calls);")],
)


# ------------------------------------------------------------------ 1571 Warehouse Manager
def gen1571(rng):
    prods = [[i, "P" + str(i), rng.randint(1, 5), rng.randint(1, 5), rng.randint(1, 5)] for i in range(1, rng.randint(1, 5) + 1)]
    wh, seen = [], set()
    for _ in range(rng.randint(0, 9)):
        n, p = rng.choice(["LCHouse1", "LCHouse2", "LCHouse3"]), rng.randint(1, len(prods))
        if (n, p) not in seen:
            seen.add((n, p))
            wh.append([n, p, rng.randint(1, 20)])
    return {"Warehouse": wh, "Products": prods}


def oracle1571(d):
    dims = {p[0]: p[2] * p[3] * p[4] for p in d["Products"]}
    by = {}
    for n, p, u in d["Warehouse"]:
        by[n] = by.get(n, 0) + u * dims[p]
    return [[k, v] for k, v in by.items()]


P1571 = sql_spec(
    slug="1571-warehouse-manager", number=1571, title="Warehouse Manager", difficulty="Easy", tags=["sql", "join", "aggregation"],
    url=LEETCODE % "warehouse-manager", ordered=False,
    desc="<p><code>Warehouse</code> shows how many units of each product are stored in each warehouse (a product can be in several warehouses). <code>Products</code> gives each product's box dimensions: <code>Width</code>, <code>Length</code> and <code>Height</code>, in feet. One unit occupies <code>Width * Length * Height</code> cubic feet.</p>"
         "<p>For every warehouse that stores anything, report its <code>warehouse_name</code> and the total <code>volume</code> in cubic feet occupied by its stock. Any order.</p>",
    schema="CREATE TABLE Warehouse (name TEXT, product_id INTEGER, units INTEGER, PRIMARY KEY (name, product_id));\nCREATE TABLE Products (product_id INTEGER PRIMARY KEY, product_name TEXT, Width INTEGER, Length INTEGER, Height INTEGER);",
    starter="-- warehouse_name and total occupied volume\nSELECT ",
    hints=["Join the two tables on product_id.", "Volume of a row is units * Width * Length * Height.", "Sum that per warehouse name."],
    examples=[{"Warehouse": [["LCHouse1", 1, 1], ["LCHouse1", 2, 10], ["LCHouse1", 3, 5], ["LCHouse2", 1, 2], ["LCHouse2", 2, 2], ["LCHouse3", 4, 1]], "Products": [[1, "LC-TV", 5, 50, 40], [2, "LC-KeyChain", 5, 5, 5], [3, "LC-Phone", 2, 10, 10], [4, "LC-T-Shirt", 4, 10, 20]]}],
    edge=[{"Warehouse": [], "Products": [[1, "A", 1, 1, 1]]}, {"Warehouse": [["W", 1, 1]], "Products": [[1, "A", 1, 1, 1]]}],
    gen=gen1571, oracle=oracle1571,
    solutions=[sol("Join and SUM", "O(n)", "O(w)", "Multiply units by the three dimensions and sum per warehouse.", "SELECT w.name AS warehouse_name, SUM(w.units * p.Width * p.Length * p.Height) AS volume\nFROM Warehouse w\nJOIN Products p ON p.product_id = w.product_id\nGROUP BY w.name;"),
               sol("Pre-computed volumes in a CTE", "O(n)", "O(p)", "Compute each product's unit volume once, then join.",
                   "WITH vol AS (SELECT product_id, Width * Length * Height AS v FROM Products)\nSELECT w.name AS warehouse_name, SUM(w.units * vol.v) AS volume\nFROM Warehouse w JOIN vol ON vol.product_id = w.product_id\nGROUP BY w.name;")],
)


# ------------------------------------------------------------------ 1075 Project Employees I
def gen1075(rng):
    emps = [[i, NAMES[i], rng.randint(1, 12)] for i in range(1, rng.randint(2, 7) + 1)]
    proj, seen = [], set()
    for _ in range(rng.randint(1, 10)):
        r = (rng.randint(1, 3), rng.randint(1, len(emps)))
        if r not in seen:
            seen.add(r)
            proj.append(list(r))
    return {"Project": proj, "Employee": emps}


def oracle1075(d):
    ex = {e[0]: e[2] for e in d["Employee"]}
    by = {}
    for p, e in d["Project"]:
        by.setdefault(p, []).append(ex[e])
    return [[p, half_up(Fraction(sum(v), len(v)))] for p, v in sorted(by.items())]


P1075 = sql_spec(
    slug="1075-project-employees-i", number=1075, title="Project Employees I", difficulty="Easy", tags=["sql", "join", "aggregation"],
    url=LEETCODE % "project-employees-i", ordered=True,
    desc="<p>Projects and the employees who work on them are linked by the <code>Project</code> table; each employee's years of experience are in <code>Employee</code>. Every project row refers to an existing employee.</p>"
         "<p>For every project report the <b>average experience</b> of its employees, rounded to 2 decimals, as <code>average_years</code>. Return <code>project_id</code> and <code>average_years</code>, sorted by project_id.</p>",
    schema="CREATE TABLE Employee (employee_id INTEGER PRIMARY KEY, name TEXT, experience_years INTEGER);\nCREATE TABLE Project (project_id INTEGER, employee_id INTEGER, PRIMARY KEY (project_id, employee_id));",
    starter="-- project_id and average experience of its employees (2 decimals)\nSELECT ",
    hints=["Join Project to Employee on employee_id.", "Group by project_id and take the average of experience_years.", "ROUND(AVG(...), 2) and order by project_id."],
    examples=[{"Project": [[1, 1], [1, 2], [1, 3], [2, 1], [2, 4]], "Employee": [[1, "Khaled", 3], [2, "Ali", 2], [3, "John", 1], [4, "Doe", 2]]}],
    edge=[{"Project": [], "Employee": []}, {"Project": [[1, 1]], "Employee": [[1, "A", 5]]}, {"Project": [[1, 1], [1, 2]], "Employee": [[1, "A", 1], [2, "B", 2]]}],
    gen=gen1075, oracle=oracle1075,
    solutions=[sol("JOIN and AVG", "O(n)", "O(p)", "Average over the joined rows per project.", "SELECT p.project_id, ROUND(AVG(e.experience_years), 2) AS average_years\nFROM Project p JOIN Employee e ON e.employee_id = p.employee_id\nGROUP BY p.project_id\nORDER BY p.project_id;"),
               sol("SUM divided by COUNT", "O(n)", "O(p)", "Same average built from SUM and COUNT.", "SELECT p.project_id, ROUND(SUM(e.experience_years) * 1.0 / COUNT(*), 2) AS average_years\nFROM Project p JOIN Employee e ON e.employee_id = p.employee_id\nGROUP BY p.project_id\nORDER BY p.project_id;")],
)


# ------------------------------------------------------------------ 1587 Bank Account Summary II
def gen1587(rng):
    users = [[100 + i, NAMES[i]] for i in range(1, rng.randint(1, 6) + 1)]
    tr = []
    for i in range(rng.randint(0, 14)):
        tr.append([i + 1, rng.choice(users)[0], rng.randint(-3000, 7000), day("2024-04-01", i)])
    return {"Users": users, "Transactions": tr}


def oracle1587(d):
    bal = {}
    for _, a, amt, _ in d["Transactions"]:
        bal[a] = bal.get(a, 0) + amt
    name = {u[0]: u[1] for u in d["Users"]}
    return [[name[a], b] for a, b in bal.items() if b > 10000]


P1587 = sql_spec(
    slug="1587-bank-account-summary-ii", number=1587, title="Bank Account Summary II", difficulty="Easy", tags=["sql", "join", "having"],
    url=LEETCODE % "bank-account-summary-ii", ordered=False,
    desc="<p>A bank has account holders in <code>Users</code> and money movements in <code>Transactions</code> (positive amounts are deposits, negative amounts are withdrawals). An account's <b>balance</b> is the sum of all its amounts; accounts with no transactions have balance 0.</p>"
         "<p>Return the <code>name</code> and <code>balance</code> of every account whose balance is <b>strictly greater than 10000</b>. Any order.</p>",
    schema="CREATE TABLE Users (account INTEGER PRIMARY KEY, name TEXT);\nCREATE TABLE Transactions (trans_id INTEGER PRIMARY KEY, account INTEGER, amount INTEGER, transacted_on TEXT);",
    starter="-- Holders whose balance is above 10000\nSELECT ",
    hints=["Group the transactions by account and sum the amounts.", "Filter the groups with HAVING.", "Join to Users for the name."],
    examples=[{"Users": [[900001, "Alice"], [900002, "Bob"], [900003, "Charlie"]], "Transactions": [[1, 900001, 7000, "2024-08-01"], [2, 900001, 7000, "2024-09-01"], [3, 900001, -3000, "2024-09-02"], [4, 900002, 1000, "2024-09-12"], [5, 900003, 6000, "2024-08-07"], [6, 900003, 6000, "2024-09-07"], [7, 900003, -4000, "2024-09-11"]]}],
    edge=[{"Users": [], "Transactions": []}, {"Users": [[1, "A"]], "Transactions": [[1, 1, 10000, "2024-01-01"]]}, {"Users": [[1, "A"]], "Transactions": [[1, 1, 10001, "2024-01-01"]]}],
    gen=gen1587, oracle=oracle1587,
    solutions=[sol("GROUP BY with HAVING", "O(n)", "O(u)", "Sum per account, filter, join the name.", "SELECT u.name, SUM(t.amount) AS balance\nFROM Users u JOIN Transactions t ON t.account = u.account\nGROUP BY u.account, u.name\nHAVING SUM(t.amount) > 10000;"),
               sol("Filter in a subquery", "O(n)", "O(u)", "Aggregate in a derived table, then join and filter.", "SELECT u.name, b.balance\nFROM (SELECT account, SUM(amount) AS balance FROM Transactions GROUP BY account) b\nJOIN Users u ON u.account = b.account\nWHERE b.balance > 10000;")],
)


# ------------------------------------------------------------------ 1294 Weather Type in Each Country
def gen1294(rng):
    countries = [[i, "C" + str(i)] for i in range(1, rng.randint(1, 4) + 1)]
    rows, seen = [], set()
    for _ in range(rng.randint(0, 14)):
        c = rng.choice(countries)[0]
        dd = rng.choice(["2019-10-31", "2019-11-01", "2019-11-02", "2019-11-15", "2019-11-30", "2019-12-01"])
        if (c, dd) not in seen:
            seen.add((c, dd))
            rows.append([c, rng.choice([-5, 5, 14, 15, 16, 20, 24, 25, 26, 40]), dd])
    return {"Countries": countries, "Weather": rows}


def oracle1294(d):
    name = {c[0]: c[1] for c in d["Countries"]}
    by = {}
    for c, w, dd in d["Weather"]:
        if dd.startswith("2019-11"):
            by.setdefault(c, []).append(w)
    out = []
    for c, v in by.items():
        avg = Fraction(sum(v), len(v))
        out.append([name[c], "Cold" if avg <= 15 else "Hot" if avg >= 25 else "Warm"])
    return out


P1294 = sql_spec(
    slug="1294-weather-type-in-each-country", number=1294, title="Weather Type in Each Country", difficulty="Easy", tags=["sql", "case-when", "date"],
    url=LEETCODE % "weather-type-in-each-country", ordered=False,
    desc="<p><code>Countries</code> lists country ids and names; <code>Weather</code> has one row per country and day with a daily <code>weather_state</code> number (degrees). Dates are written as <code>YYYY-MM-DD</code>.</p>"
         "<p>Look only at <b>November 2019</b>. For each country with at least one reading in that month, compute the average <code>weather_state</code> and classify the country: <code>Cold</code> if the average is at most 15, <code>Hot</code> if it is at least 25, otherwise <code>Warm</code>. Return <code>country_name</code> and <code>weather_type</code>. Any order.</p>",
    schema="CREATE TABLE Countries (country_id INTEGER PRIMARY KEY, country_name TEXT);\nCREATE TABLE Weather (country_id INTEGER, weather_state INTEGER, day TEXT, PRIMARY KEY (country_id, day));",
    starter="-- country_name and weather_type for November 2019\nSELECT ",
    hints=["Restrict the rows to November 2019 first (day >= '2019-11-01' AND day < '2019-12-01', or a LIKE pattern).", "Group by country and take AVG(weather_state).", "A CASE expression turns the average into a label; remember the boundaries are inclusive."],
    examples=[{"Countries": [[2, "USA"], [3, "Australia"], [7, "Peru"], [5, "China"], [8, "Morocco"], [9, "Spain"]], "Weather": [[2, 15, "2019-11-01"], [2, 12, "2019-10-28"], [2, 12, "2019-10-27"], [3, -2, "2019-11-10"], [3, 0, "2019-11-11"], [3, 3, "2019-11-12"], [5, 16, "2019-11-07"], [5, 18, "2019-11-09"], [5, 21, "2019-11-23"], [7, 25, "2019-11-28"], [7, 22, "2019-12-01"], [7, 20, "2019-12-02"], [8, 25, "2019-11-05"], [8, 27, "2019-11-15"], [8, 31, "2019-11-25"], [9, 7, "2019-10-23"], [9, 3, "2019-12-23"]]}],
    edge=[{"Countries": [[1, "A"]], "Weather": []}, {"Countries": [[1, "A"]], "Weather": [[1, 15, "2019-11-01"]]}, {"Countries": [[1, "A"], [2, "B"]], "Weather": [[1, 25, "2019-11-30"], [2, 16, "2019-11-30"], [2, 24, "2019-11-29"]]}],
    gen=gen1294, oracle=oracle1294,
    solutions=[sol("Filter, group, CASE", "O(n)", "O(c)", "Average the November rows per country and label the average.",
                   "SELECT c.country_name,\n       CASE WHEN AVG(w.weather_state) <= 15 THEN 'Cold' WHEN AVG(w.weather_state) >= 25 THEN 'Hot' ELSE 'Warm' END AS weather_type\nFROM Weather w JOIN Countries c ON c.country_id = w.country_id\nWHERE w.day >= '2019-11-01' AND w.day < '2019-12-01'\nGROUP BY c.country_id, c.country_name;"),
               sol("Average in a CTE", "O(n)", "O(c)", "Compute averages in a CTE with a LIKE on the month, then label them.",
                   "WITH a AS (SELECT country_id, AVG(weather_state) AS v FROM Weather WHERE day LIKE '2019-11-%' GROUP BY country_id)\nSELECT c.country_name, CASE WHEN a.v <= 15 THEN 'Cold' WHEN a.v >= 25 THEN 'Hot' ELSE 'Warm' END AS weather_type\nFROM a JOIN Countries c ON c.country_id = a.country_id;")],
)


# ------------------------------------------------------------------ 1454 Active Users
def gen1454(rng):
    accounts = [[i, NAMES[i]] for i in range(1, rng.randint(2, 5) + 1)]
    logins = set()
    for a in accounts:
        if rng.random() < 0.5:
            s = rng.randint(0, 10)
            for k in range(rng.randint(3, 7)):
                logins.add((a[0], day("2024-06-01", s + k)))
        for _ in range(rng.randint(0, 4)):
            logins.add((a[0], day("2024-06-01", rng.randint(0, 18))))
        if rng.random() < 0.3:
            logins.add((a[0], day("2024-06-01", 3)))
    rows = [[i, dd] for i, dd in sorted(logins)]
    if rng.random() < 0.3 and rows:
        rows.append(list(rows[0]))
    return {"Accounts": accounts, "Logins": rows}


def oracle1454(d):
    days = {}
    for i, dd in d["Logins"]:
        days.setdefault(i, set()).add(datetime.date.fromisoformat(dd).toordinal())
    name = {a[0]: a[1] for a in d["Accounts"]}
    out = []
    for i, s in days.items():
        if any(all(x + k in s for k in range(5)) for x in s):
            out.append([i, name[i]])
    return sorted(out)


P1454 = sql_spec(
    slug="1454-active-users", number=1454, title="Active Users", difficulty="Medium", tags=["sql", "window-function", "gaps-and-islands"],
    url=LEETCODE % "active-users", ordered=True,
    desc="<p><code>Accounts</code> lists users; <code>Logins</code> records the days on which a user logged in (a user may log in several times on the same day, so rows can repeat).</p>"
         "<p>An <b>active</b> user is one who logged in on at least <b>five consecutive calendar days</b> at some point. Return the <code>id</code> and <code>name</code> of every active user, sorted by id ascending.</p>",
    schema="CREATE TABLE Accounts (id INTEGER PRIMARY KEY, name TEXT);\nCREATE TABLE Logins (id INTEGER, login_date TEXT);",
    starter="-- Users with a streak of at least five consecutive login days\nSELECT ",
    hints=["Duplicate rows must not inflate a streak, so work with DISTINCT (id, login_date) pairs.", "Number each user's distinct days in order. The difference between the date and its row number is constant inside a run of consecutive days.",
           "Group by user and that constant (julianday(login_date) - row_number) and keep groups with COUNT(*) >= 5."],
    examples=[{"Accounts": [[1, "Winston"], [7, "Jonathan"]], "Logins": [[7, "2020-05-30"], [1, "2020-05-30"], [7, "2020-05-31"], [7, "2020-06-01"], [7, "2020-06-02"], [7, "2020-06-02"], [7, "2020-06-03"], [1, "2020-06-07"], [7, "2020-06-10"]]}],
    edge=[{"Accounts": [], "Logins": []}, {"Accounts": [[1, "A"]], "Logins": [[1, "2024-01-01"], [1, "2024-01-02"], [1, "2024-01-03"], [1, "2024-01-04"]]},
          {"Accounts": [[1, "A"]], "Logins": [[1, "2024-02-26"], [1, "2024-02-27"], [1, "2024-02-28"], [1, "2024-02-29"], [1, "2024-03-01"]]},
          {"Accounts": [[1, "A"]], "Logins": [[1, "2024-01-01"], [1, "2024-01-02"], [1, "2024-01-04"], [1, "2024-01-05"], [1, "2024-01-06"]]}],
    gen=gen1454, oracle=oracle1454, random_tests=12,
    solutions=[sol("Date minus row number", "O(n log n)", "O(n)", "Deduplicate, number each user's days and group by the constant gap; groups of five or more days are streaks.",
                   "WITH d AS (SELECT DISTINCT id, login_date FROM Logins),\nr AS (SELECT id, login_date, julianday(login_date) - ROW_NUMBER() OVER (PARTITION BY id ORDER BY login_date) AS grp FROM d)\nSELECT DISTINCT a.id, a.name\nFROM r JOIN Accounts a ON a.id = r.id\nGROUP BY a.id, a.name, r.grp\nHAVING COUNT(*) >= 5\nORDER BY a.id;"),
               sol("LEAD five days ahead", "O(n log n)", "O(n)", "On distinct days, a streak of five starts at a day whose 4th next login is exactly 4 days later.",
                   "WITH d AS (SELECT DISTINCT id, login_date FROM Logins),\nx AS (SELECT id, login_date, LEAD(login_date, 4) OVER (PARTITION BY id ORDER BY login_date) AS l4 FROM d)\nSELECT DISTINCT a.id, a.name\nFROM x JOIN Accounts a ON a.id = x.id\nWHERE julianday(x.l4) - julianday(x.login_date) = 4\nORDER BY a.id;")],
)


# ------------------------------------------------------------------ 1543 Fix Product Name Format
def gen1543(rng):
    rows = []
    for i in range(rng.randint(0, 12)):
        nm = rng.choice(["LCPHONE", "LCphone", "lcphone", "LcPhOnE", "LCKeyCHAiN", "lckeychain", "LCSlipper", "Matryoshka", "matryoshka"])
        nm = " " * rng.randint(0, 2) + nm + " " * rng.randint(0, 2)
        rows.append([i + 1, nm, "2024-%02d-%02d %02d:%02d:00" % (rng.randint(1, 4), rng.randint(1, 28), rng.randint(0, 23), rng.randint(0, 59))])
    return {"Sales": rows}


def oracle1543(d):
    by = {}
    for _, p, t in d["Sales"]:
        k = (p.strip().lower(), t[:7])
        by[k] = by.get(k, 0) + 1
    return [[k[0], k[1], v] for k, v in sorted(by.items())]


P1543 = sql_spec(
    slug="1543-fix-product-name-format", number=1543, title="Fix Product Name Format", difficulty="Easy", tags=["sql", "string-functions", "group-by"],
    url=LEETCODE % "fix-product-name-format", ordered=True,
    desc="<p>The sales log <code>Sales</code> was filled by hand, so the <code>product_name</code> column has inconsistent capitals and stray spaces at the start or the end. The column <code>sale_date</code> holds a timestamp text such as <code>2024-03-17 14:05:00</code>.</p>"
         "<p>Clean the names (trim spaces on both sides and make them lowercase), reduce the date to its month <code>YYYY-MM</code>, and count how many sales each cleaned product has in each month. Return <code>product_name</code>, <code>sale_month</code> and <code>total</code>, sorted by product_name and then sale_month.</p>",
    schema="CREATE TABLE Sales (sale_id INTEGER PRIMARY KEY, product_name TEXT, sale_date TEXT);",
    starter="-- Cleaned product name, month and number of sales, sorted by name then month\nSELECT ",
    hints=["TRIM removes surrounding spaces and LOWER changes the case; apply both before grouping.", "The first 7 characters of the timestamp are the month: SUBSTR(sale_date, 1, 7) or strftime('%Y-%m', sale_date).",
           "Group by the two cleaned expressions (or their aliases)."],
    examples=[{"Sales": [[1, "LCPHONE", "2024-01-25 00:00:00"], [2, "LCPhone", "2024-01-05 05:00:00"], [3, " LcPhOnE ", "2024-02-06 23:00:00"], [4, "LCKeyCHAiN", "2024-01-30 00:00:00"], [5, "  lckeychain", "2024-02-15 00:00:00"], [6, "Matryoshka", "2024-01-23 00:00:00"]]}],
    edge=[{"Sales": []}, {"Sales": [[1, "  A  ", "2024-01-01 00:00:00"], [2, "a", "2024-01-31 23:59:59"], [3, "A", "2024-02-01 00:00:00"]]}],
    gen=gen1543, oracle=oracle1543,
    solutions=[sol("TRIM, LOWER and SUBSTR", "O(n log n)", "O(g)", "Group by the cleaned name and the month prefix.", "SELECT LOWER(TRIM(product_name)) AS product_name, SUBSTR(sale_date, 1, 7) AS sale_month, COUNT(*) AS total\nFROM Sales\nGROUP BY LOWER(TRIM(product_name)), SUBSTR(sale_date, 1, 7)\nORDER BY product_name, sale_month;"),
               sol("strftime in a subquery", "O(n log n)", "O(g)", "Clean the columns in a derived table first, then group.", "SELECT product_name, sale_month, COUNT(*) AS total\nFROM (SELECT LOWER(TRIM(product_name)) AS product_name, strftime('%Y-%m', sale_date) AS sale_month FROM Sales)\nGROUP BY product_name, sale_month\nORDER BY product_name, sale_month;")],
)


# ------------------------------------------------------------------ 1327 List the Products Ordered in a Period
def gen1327(rng):
    prods = [[i, "Prod" + str(i), rng.choice(["A", "B"])] for i in range(1, rng.randint(1, 5) + 1)]
    orders = []
    for _ in range(rng.randint(0, 14)):
        orders.append([rng.randint(1, len(prods)), day("2020-01-25", rng.randint(0, 40)), rng.randint(20, 80)])
    return {"Products": prods, "Orders": orders}


def oracle1327(d):
    name = {p[0]: p[1] for p in d["Products"]}
    by = {}
    for p, dd, u in d["Orders"]:
        if "2020-02-01" <= dd <= "2020-02-29":
            by[p] = by.get(p, 0) + u
    return [[name[p], t] for p, t in by.items() if t >= 100]


P1327 = sql_spec(
    slug="1327-list-the-products-ordered-in-a-period", number=1327, title="List the Products Ordered in a Period", difficulty="Easy", tags=["sql", "join", "having", "date"],
    url=LEETCODE % "list-the-products-ordered-in-a-period", ordered=False,
    desc="<p><code>Products</code> describes the catalogue and <code>Orders</code> records, per product and date, how many <code>unit</code>s were ordered (dates are <code>YYYY-MM-DD</code>; a product may be ordered on many dates).</p>"
         "<p>Report the products that had <b>at least 100 units</b> ordered in total during <b>February 2020</b>. Return <code>product_name</code> and the February total as <code>unit</code>. Any order.</p>",
    schema="CREATE TABLE Products (product_id INTEGER PRIMARY KEY, product_name TEXT, product_category TEXT);\nCREATE TABLE Orders (product_id INTEGER, order_date TEXT, unit INTEGER);",
    starter="-- Products with at least 100 units ordered in February 2020\nSELECT ",
    hints=["Keep only the orders dated 2020-02-01 .. 2020-02-29 (2020 is a leap year).", "Group by product and add up the units.", "Filter the groups with HAVING SUM(unit) >= 100 and join Products for the name."],
    examples=[{"Products": [[1, "Leetcode Solutions", "Book"], [2, "Jewels of Stringology", "Book"], [3, "HP", "Laptop"], [4, "Lenovo", "Laptop"], [5, "Leetcode Kit", "T-shirt"]],
               "Orders": [[1, "2020-02-05", 60], [1, "2020-02-10", 70], [2, "2020-01-18", 30], [2, "2020-02-11", 80], [3, "2020-02-17", 2], [3, "2020-02-24", 3], [4, "2020-03-01", 20], [4, "2020-03-04", 30], [4, "2020-03-04", 60], [5, "2020-02-25", 50], [5, "2020-02-27", 50], [5, "2020-03-01", 50]]}],
    edge=[{"Products": [[1, "A", "x"]], "Orders": []}, {"Products": [[1, "A", "x"]], "Orders": [[1, "2020-02-29", 100]]}, {"Products": [[1, "A", "x"]], "Orders": [[1, "2020-01-31", 100], [1, "2020-03-01", 100], [1, "2020-02-01", 99]]}],
    gen=gen1327, oracle=oracle1327, random_tests=10,
    solutions=[sol("Filter by date range, then HAVING", "O(n)", "O(p)", "Sum the February units per product and keep totals of at least 100.", "SELECT p.product_name, SUM(o.unit) AS unit\nFROM Orders o JOIN Products p ON p.product_id = o.product_id\nWHERE o.order_date >= '2020-02-01' AND o.order_date < '2020-03-01'\nGROUP BY p.product_id, p.product_name\nHAVING SUM(o.unit) >= 100;"),
               sol("Aggregate then join", "O(n)", "O(p)", "Aggregate February orders in a derived table, then attach names.", "SELECT p.product_name, t.u AS unit\nFROM (SELECT product_id, SUM(unit) AS u FROM Orders WHERE strftime('%Y-%m', order_date) = '2020-02' GROUP BY product_id) t\nJOIN Products p ON p.product_id = t.product_id\nWHERE t.u >= 100;")],
)


PROBLEMS = [v for k, v in list(globals().items()) if k.isupper() and isinstance(v, dict) and "slug" in v]
