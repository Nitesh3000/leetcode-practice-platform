"""SQL pack 1: classic salary / join / filter interview problems."""
import datetime
import random
from sqllib import LEETCODE, NAMES, pick, sol, sql_spec


def uniq_names(n, rng):
    return rng.sample(NAMES, n)


# ------------------------------------------------------------------ 176 Second Highest Salary
def gen176(rng):
    n = rng.randint(3, 12)
    return {"Employee": [[i, pick(rng, [100, 200, 300, 400, 500][:rng.randint(1, 5)])] for i in range(1, n + 1)]}


def oracle176(d):
    s = sorted({r[1] for r in d["Employee"]}, reverse=True)
    return [[s[1] if len(s) > 1 else None]]


P176 = sql_spec(
    slug="0176-second-highest-salary", number=176, title="Second Highest Salary", difficulty="Medium", tags=["sql", "subquery", "aggregate"],
    url=LEETCODE % "second-highest-salary",
    desc="<p>Find the <b>second highest distinct salary</b> in <code>Employee</code>. Two people earning the same top salary count as one level, so with salaries 90, 90, 70 the answer is 70.</p><p>Return a single row with a single column named <code>SecondHighestSalary</code>. If there is no second distinct salary (including an empty table), that one row must contain <code>NULL</code>.</p>",
    schema="CREATE TABLE Employee (id INTEGER PRIMARY KEY, salary INTEGER NOT NULL);",
    starter="-- One row, column SecondHighestSalary (NULL if there is none)\nSELECT ",
    hints=["Duplicates must not count twice, so think about distinct salaries sorted from high to low.", "LIMIT 1 OFFSET 1 skips the top salary and takes the next one.", "Wrap that query in parentheses and select it as a scalar: SELECT (...) AS SecondHighestSalary. A scalar subquery with no rows yields NULL."],
    examples=[{"Employee": [[1, 90], [2, 90], [3, 70], [4, 50]]}, {"Employee": [[1, 40], [2, 40]]}],
    example_notes=["Distinct salaries are 90, 70, 50, so the second highest is 70.", "Only one distinct salary exists, so the result is NULL."],
    edge=[{"Employee": []}, {"Employee": [[1, 10]]}, {"Employee": [[1, 10], [2, 20]]}, {"Employee": [[1, 5], [2, 5], [3, 9], [4, 9]]}],
    gen=gen176, oracle=oracle176,
    solutions=[
        sol("Scalar subquery with OFFSET", "O(n log n)", "O(n)", "Sort the distinct salaries descending, skip one, take one. Wrapping it as a scalar subquery turns 'no row' into NULL.",
            "SELECT (\n  SELECT DISTINCT salary\n  FROM Employee\n  ORDER BY salary DESC\n  LIMIT 1 OFFSET 1\n) AS SecondHighestSalary;"),
        sol("Max below the max", "O(n)", "O(1)", "The second highest distinct salary is the largest salary strictly smaller than the overall maximum.",
            "SELECT MAX(salary) AS SecondHighestSalary\nFROM Employee\nWHERE salary < (SELECT MAX(salary) FROM Employee);"),
    ],
)


# ------------------------------------------------------------------ 177 Nth Highest Salary (N = 3)
def oracle177(d):
    s = sorted({r[1] for r in d["Employee"]}, reverse=True)
    return [[s[2] if len(s) > 2 else None]]


P177 = sql_spec(
    slug="0177-nth-highest-salary", number=177, title="Nth Highest Salary", difficulty="Medium", tags=["sql", "subquery", "window"],
    url=LEETCODE % "nth-highest-salary",
    desc="<p>Report the <b>third highest distinct salary</b> from <code>Employee</code> (here N is fixed at 3). Equal salaries form one level: for 80, 80, 60, 40 the third highest is 40.</p><p>Return one row with one column named <code>ThirdHighestSalary</code>. If fewer than three distinct salaries exist, return <code>NULL</code> in that column.</p>",
    schema="CREATE TABLE Employee (id INTEGER PRIMARY KEY, salary INTEGER NOT NULL);",
    starter="-- One row, column ThirdHighestSalary (NULL if fewer than 3 distinct salaries)\nSELECT ",
    hints=["First reduce the salaries to a distinct, descending list.", "Skip two entries with OFFSET 2 and keep one with LIMIT 1.", "Select that query as a scalar subquery so an empty result becomes a single NULL row. A DENSE_RANK() = 3 filter works too, but then wrap it in MAX or a scalar subquery."],
    examples=[{"Employee": [[1, 80], [2, 80], [3, 60], [4, 40], [5, 20]]}, {"Employee": [[1, 80], [2, 60]]}],
    example_notes=["Distinct salaries: 80, 60, 40, 20. The third highest is 40.", "Only two distinct salaries, so the answer is NULL."],
    edge=[{"Employee": []}, {"Employee": [[1, 3], [2, 3], [3, 3]]}, {"Employee": [[1, 1], [2, 2], [3, 3]]}, {"Employee": [[1, 7], [2, 7], [3, 5], [4, 5]]}],
    gen=gen176, oracle=oracle177,
    solutions=[
        sol("Scalar subquery with OFFSET", "O(n log n)", "O(n)", "Distinct salaries sorted descending; skip the first two and take the next. Wrapped in a scalar subquery so a missing row becomes NULL.",
            "SELECT (\n  SELECT DISTINCT salary\n  FROM Employee\n  ORDER BY salary DESC\n  LIMIT 1 OFFSET 2\n) AS ThirdHighestSalary;"),
        sol("DENSE_RANK", "O(n log n)", "O(n)", "Rank salaries without gaps; the salary whose dense rank is 3 is the answer. MAX over zero rows gives NULL.",
            "WITH ranked AS (\n  SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk\n  FROM Employee\n)\nSELECT MAX(salary) AS ThirdHighestSalary\nFROM ranked\nWHERE rnk = 3;"),
    ],
)


# ------------------------------------------------------------------ 181 Employees Earning More Than Their Managers
def gen181(rng):
    n = rng.randint(3, 10)
    names = uniq_names(n, rng)
    rows = []
    for i in range(1, n + 1):
        m = None if rng.random() < 0.3 else pick(rng, [j for j in range(1, n + 1) if j != i])
        rows.append([i, names[i - 1], pick(rng, [50, 60, 70, 80, 90]), m])
    return {"Employee": rows}


def oracle181(d):
    sal = {r[0]: r[2] for r in d["Employee"]}
    return [[r[1]] for r in d["Employee"] if r[3] is not None and r[3] in sal and r[2] > sal[r[3]]]


P181 = sql_spec(
    slug="0181-employees-earning-more-than-their-managers", number=181, title="Employees Earning More Than Their Managers", difficulty="Easy",
    tags=["sql", "join", "self-join"], url=LEETCODE % "employees-earning-more-than-their-managers",
    desc="<p>Each row of <code>Employee</code> may point to the employee's boss through <code>managerId</code> (which is <code>NULL</code> for people with no boss). List the <code>name</code> of every employee whose salary is <b>strictly greater</b> than their manager's salary.</p><p>Return one column called <code>Employee</code>. People without a manager are never in the result. Row order does not matter.</p>",
    schema="CREATE TABLE Employee (id INTEGER PRIMARY KEY, name TEXT, salary INTEGER, managerId INTEGER);",
    starter="-- Names (column Employee) of people who earn more than their manager\nSELECT ",
    hints=["The manager is just another row of the same table.", "Join Employee to itself: one copy for the worker, one for the boss, linked by managerId = id.", "Keep the pairs where the worker's salary is greater than the boss's salary and select the worker's name AS Employee."],
    examples=[{"Employee": [[1, "Mira", 90, None], [2, "Noel", 100, 1], [3, "Olga", 70, 1], [4, "Pavel", 70, 2]]}],
    example_notes=["Noel (100) earns more than Mira (90). Olga and Pavel earn the same as or less than their managers."],
    edge=[{"Employee": [[1, "A", 10, None]]}, {"Employee": [[1, "A", 10, None], [2, "B", 10, 1], [3, "C", 9, 1]]}, {"Employee": [[1, "A", 5, None], [2, "B", 50, 1], [3, "C", 60, 2], [4, "D", 70, 3]]}],
    gen=gen181, oracle=oracle181,
    solutions=[
        sol("Self join", "O(n)", "O(1)", "Match each employee with the row of their manager and compare the two salaries.",
            "SELECT e.name AS Employee\nFROM Employee e\nJOIN Employee m ON m.id = e.managerId\nWHERE e.salary > m.salary;"),
        sol("Correlated subquery", "O(n log n)", "O(1)", "For each employee look up the manager's salary with a scalar subquery; NULL comparisons drop people without managers.",
            "SELECT name AS Employee\nFROM Employee e\nWHERE salary > (SELECT salary FROM Employee m WHERE m.id = e.managerId);"),
    ],
)


# ------------------------------------------------------------------ 182 Duplicate Emails
def gen182(rng):
    n = rng.randint(3, 10)
    pool = ["a@mail.com", "b@mail.com", "c@mail.com", "d@mail.com", "e@mail.com"][:rng.randint(2, 5)]
    return {"Person": [[i, pick(rng, pool)] for i in range(1, n + 1)]}


def oracle182(d):
    cnt = {}
    for _, e in d["Person"]:
        cnt[e] = cnt.get(e, 0) + 1
    return [[e] for e, c in cnt.items() if c > 1]


P182 = sql_spec(
    slug="0182-duplicate-emails", number=182, title="Duplicate Emails", difficulty="Easy", tags=["sql", "group-by", "having"],
    url=LEETCODE % "duplicate-emails",
    desc="<p>Some email addresses were registered more than once in <code>Person</code>. Report every email that appears in <b>two or more</b> rows. Each such email must be listed once, in a column named <code>Email</code>. Row order does not matter.</p>",
    schema="CREATE TABLE Person (id INTEGER PRIMARY KEY, email TEXT NOT NULL);",
    starter="-- Emails (column Email) that occur at least twice, each listed once\nSELECT ",
    hints=["You need to count rows per email.", "GROUP BY email gives one line per address; COUNT(*) is the group size.", "Filter groups, not rows, with HAVING COUNT(*) > 1."],
    examples=[{"Person": [[1, "kim@site.org"], [2, "lee@site.org"], [3, "kim@site.org"], [4, "kim@site.org"]]}],
    example_notes=["kim@site.org appears three times but is reported once."],
    edge=[{"Person": []}, {"Person": [[1, "x@y.z"]]}, {"Person": [[1, "x@y.z"], [2, "x@y.z"]]}, {"Person": [[1, "a@b.c"], [2, "d@e.f"], [3, "g@h.i"]]}],
    gen=gen182, oracle=oracle182,
    solutions=[
        sol("GROUP BY / HAVING", "O(n)", "O(n)", "Group by email and keep the groups with more than one row.",
            "SELECT email AS Email\nFROM Person\nGROUP BY email\nHAVING COUNT(*) > 1;"),
        sol("Self join", "O(n^2)", "O(n)", "Pair a row with a different row holding the same email; DISTINCT collapses repeats.",
            "SELECT DISTINCT a.email AS Email\nFROM Person a\nJOIN Person b ON a.email = b.email AND a.id <> b.id;"),
    ],
)


# ------------------------------------------------------------------ 183 Customers Who Never Order
def gen183(rng):
    n = rng.randint(3, 8)
    names = uniq_names(n, rng)
    cust = [[i, names[i - 1]] for i in range(1, n + 1)]
    orders = [[100 + k, pick(rng, [c[0] for c in cust])] for k in range(rng.randint(0, 8))]
    return {"Customers": cust, "Orders": orders}


def oracle183(d):
    has = {o[1] for o in d["Orders"]}
    return [[c[1]] for c in d["Customers"] if c[0] not in has]


P183 = sql_spec(
    slug="0183-customers-who-never-order", number=183, title="Customers Who Never Order", difficulty="Easy", tags=["sql", "join", "subquery"],
    url=LEETCODE % "customers-who-never-order",
    desc="<p>List the <code>name</code> of every customer in <code>Customers</code> who has <b>no row at all</b> in <code>Orders</code> (the column <code>Orders.customerId</code> refers to <code>Customers.id</code>). Name the output column <code>Customers</code>. Row order does not matter.</p>",
    schema="CREATE TABLE Customers (id INTEGER PRIMARY KEY, name TEXT);\nCREATE TABLE Orders (id INTEGER PRIMARY KEY, customerId INTEGER);",
    starter="-- Names (column Customers) of customers with no orders\nSELECT ",
    hints=["You are looking for customers with nothing on the other side of the relationship.", "Either LEFT JOIN Orders and keep rows where the order side is NULL, or use NOT EXISTS.", "LEFT JOIN Orders o ON o.customerId = c.id WHERE o.id IS NULL, then select c.name AS Customers."],
    examples=[{"Customers": [[1, "Rhea"], [2, "Sam"], [3, "Tara"]], "Orders": [[1, 2], [2, 2]]}],
    example_notes=["Only Sam has orders, so Rhea and Tara are returned."],
    edge=[{"Customers": [[1, "A"]], "Orders": []}, {"Customers": [[1, "A"], [2, "B"]], "Orders": [[1, 1], [2, 2]]}, {"Customers": [], "Orders": []}, {"Customers": [[1, "A"], [2, "B"], [3, "C"]], "Orders": [[1, 1], [2, 1], [3, 3]]}],
    gen=gen183, oracle=oracle183,
    solutions=[
        sol("LEFT JOIN anti-join", "O(n+m)", "O(1)", "Attach orders to customers and keep those where no order was found.",
            "SELECT c.name AS Customers\nFROM Customers c\nLEFT JOIN Orders o ON o.customerId = c.id\nWHERE o.id IS NULL;"),
        sol("NOT EXISTS", "O(n+m)", "O(1)", "Keep customers for which no matching order row exists.",
            "SELECT name AS Customers\nFROM Customers c\nWHERE NOT EXISTS (SELECT 1 FROM Orders o WHERE o.customerId = c.id);"),
    ],
)


# ------------------------------------------------------------------ 184 Department Highest Salary
def gen_dept(rng):
    nd = rng.randint(2, 4)
    dn = rng.sample(["Sales", "IT", "HR", "Ops"], nd)
    depts = [[i + 1, dn[i]] for i in range(nd)]
    n = rng.randint(4, 14)
    names = uniq_names(n, rng)
    emps = [[i + 1, names[i], pick(rng, [10, 20, 30, 40, 50, 60]), pick(rng, [d[0] for d in depts])] for i in range(n)]
    return {"Employee": emps, "Department": depts}


def oracle184(d):
    dn = {x[0]: x[1] for x in d["Department"]}
    best = {}
    for e in d["Employee"]:
        best[e[3]] = max(best.get(e[3], e[2]), e[2])
    return [[dn[e[3]], e[1], e[2]] for e in d["Employee"] if e[2] == best[e[3]]]


DEPT_SCHEMA = "CREATE TABLE Employee (id INTEGER PRIMARY KEY, name TEXT, salary INTEGER, departmentId INTEGER);\nCREATE TABLE Department (id INTEGER PRIMARY KEY, name TEXT);"

P184 = sql_spec(
    slug="0184-department-highest-salary", number=184, title="Department Highest Salary", difficulty="Medium", tags=["sql", "join", "cte", "window"],
    url=LEETCODE % "department-highest-salary",
    desc="<p>For every department find the employee(s) with the <b>highest salary in that department</b>. If several employees share the top salary of a department, report all of them.</p><p>Return three columns: <code>Department</code> (the department name), <code>Employee</code> (the employee name) and <code>Salary</code>. Row order does not matter. Departments with no employees do not appear.</p>",
    schema=DEPT_SCHEMA,
    starter="-- Department, Employee, Salary of the top earner(s) in each department\nSELECT ",
    hints=["First work out the maximum salary of each department.", "Either compute it with MAX(salary) per departmentId and join back, or rank salaries inside each department.", "RANK() OVER (PARTITION BY departmentId ORDER BY salary DESC) = 1 keeps all ties; then join Department to get the name."],
    examples=[{"Employee": [[1, "Uma", 80, 1], [2, "Vik", 60, 1], [3, "Wen", 80, 1], [4, "Xia", 95, 2]], "Department": [[1, "Sales"], [2, "IT"]]}],
    example_notes=["Uma and Wen tie for the top of Sales, so both are returned."],
    edge=[{"Employee": [], "Department": [[1, "Sales"]]}, {"Employee": [[1, "A", 10, 1]], "Department": [[1, "HR"]]}, {"Employee": [[1, "A", 10, 1], [2, "B", 10, 1], [3, "C", 10, 1]], "Department": [[1, "HR"]]}, {"Employee": [[1, "A", 5, 1], [2, "B", 9, 2], [3, "C", 7, 2]], "Department": [[1, "X"], [2, "Y"], [3, "Z"]]}],
    gen=gen_dept, oracle=oracle184,
    solutions=[
        sol("RANK per department", "O(n log n)", "O(n)", "Rank employees by salary inside each department; RANK gives tied top earners rank 1.",
            "WITH ranked AS (\n  SELECT name, salary, departmentId,\n         RANK() OVER (PARTITION BY departmentId ORDER BY salary DESC) AS rnk\n  FROM Employee\n)\nSELECT d.name AS Department, r.name AS Employee, r.salary AS Salary\nFROM ranked r\nJOIN Department d ON d.id = r.departmentId\nWHERE r.rnk = 1;"),
        sol("Join to per-department MAX", "O(n)", "O(d)", "Compute each department's maximum salary, then keep employees who match it.",
            "SELECT d.name AS Department, e.name AS Employee, e.salary AS Salary\nFROM Employee e\nJOIN Department d ON d.id = e.departmentId\nJOIN (\n  SELECT departmentId, MAX(salary) AS top\n  FROM Employee\n  GROUP BY departmentId\n) m ON m.departmentId = e.departmentId AND m.top = e.salary;"),
    ],
)


# ------------------------------------------------------------------ 185 Department Top Three Salaries
def oracle185(d):
    dn = {x[0]: x[1] for x in d["Department"]}
    levels = {}
    for e in d["Employee"]:
        levels.setdefault(e[3], set()).add(e[2])
    top3 = {k: set(sorted(v, reverse=True)[:3]) for k, v in levels.items()}
    return [[dn[e[3]], e[1], e[2]] for e in d["Employee"] if e[2] in top3[e[3]]]


def gen185(rng):
    nd = rng.randint(2, 3)
    dn = rng.sample(["Sales", "IT", "HR", "Ops"], nd)
    depts = [[i + 1, dn[i]] for i in range(nd)]
    n = rng.randint(6, 15)
    names = uniq_names(n, rng)
    emps = [[i + 1, names[i], pick(rng, [10, 20, 30, 40, 50, 60]), pick(rng, [d[0] for d in depts])] for i in range(n)]
    return {"Employee": emps, "Department": depts}


P185 = sql_spec(
    slug="0185-department-top-three-salaries", number=185, title="Department Top Three Salaries", difficulty="Hard", tags=["sql", "window", "cte", "join", "subquery"],
    url=LEETCODE % "department-top-three-salaries",
    desc="<p>A salary is a <b>high earner</b> in its department if it is one of the three largest <i>distinct</i> salary values in that department. Report every employee who holds such a salary. Because equal salaries count as one level, a department can yield more than three people (for salaries 90, 90, 80, 70, 60 the high earners are the 90, 90, 80 and 70 people).</p><p>Return <code>Department</code> (name), <code>Employee</code> (name) and <code>Salary</code>. A department with fewer than three distinct salaries contributes all its employees. Row order does not matter.</p>",
    schema=DEPT_SCHEMA,
    starter="-- Department, Employee, Salary for people in the top 3 distinct salaries of their department\nSELECT ",
    hints=["Think in salary levels, not in rows: ties share a level.", "A ranking function that does not leave gaps after ties is what you need.", "DENSE_RANK() OVER (PARTITION BY departmentId ORDER BY salary DESC) <= 3, computed in a CTE, then join Department."],
    examples=[{"Employee": [[1, "Yann", 90, 1], [2, "Zed", 90, 1], [3, "Abe", 80, 1], [4, "Bea", 70, 1], [5, "Cy", 60, 1], [6, "Dot", 55, 2]], "Department": [[1, "Eng"], [2, "Ops"]]}],
    example_notes=["Eng: levels 90, 80, 70 qualify, so Yann, Zed, Abe, Bea. Cy (60) is the fourth level. Ops has one level, so Dot is included."],
    edge=[{"Employee": [], "Department": [[1, "A"]]}, {"Employee": [[1, "A", 5, 1]], "Department": [[1, "D"]]}, {"Employee": [[1, "A", 5, 1], [2, "B", 5, 1], [3, "C", 5, 1], [4, "D", 5, 1]], "Department": [[1, "D"]]}, {"Employee": [[1, "A", 1, 1], [2, "B", 2, 1], [3, "C", 3, 1], [4, "D", 4, 1], [5, "E", 9, 2]], "Department": [[1, "P"], [2, "Q"]]}],
    gen=gen185, oracle=oracle185,
    solutions=[
        sol("DENSE_RANK per department", "O(n log n)", "O(n)", "DENSE_RANK numbers distinct salary levels inside each department; keep levels 1 to 3.",
            "WITH ranked AS (\n  SELECT name, salary, departmentId,\n         DENSE_RANK() OVER (PARTITION BY departmentId ORDER BY salary DESC) AS lvl\n  FROM Employee\n)\nSELECT d.name AS Department, r.name AS Employee, r.salary AS Salary\nFROM ranked r\nJOIN Department d ON d.id = r.departmentId\nWHERE r.lvl <= 3;"),
        sol("Correlated count of higher salaries", "O(n^2)", "O(1)", "A salary is in the top three levels when fewer than three distinct larger salaries exist in the same department.",
            "SELECT d.name AS Department, e.name AS Employee, e.salary AS Salary\nFROM Employee e\nJOIN Department d ON d.id = e.departmentId\nWHERE (\n  SELECT COUNT(DISTINCT x.salary)\n  FROM Employee x\n  WHERE x.departmentId = e.departmentId AND x.salary > e.salary\n) < 3;"),
    ],
)


# ------------------------------------------------------------------ 595 Big Countries
def gen595(rng):
    n = rng.randint(3, 10)
    return {"World": [["Country%d" % i, pick(rng, ["Asia", "Europe", "Africa"]), pick(rng, [100, 2999999, 3000000, 5000000]), pick(rng, [1000, 24999999, 25000000, 90000000])] for i in range(1, n + 1)]}


def oracle595(d):
    return [[r[0], r[3], r[2]] for r in d["World"] if r[2] >= 3000000 or r[3] >= 25000000]


P595 = sql_spec(
    slug="0595-big-countries", number=595, title="Big Countries", difficulty="Easy", tags=["sql", "filter"],
    url=LEETCODE % "big-countries",
    desc="<p>A country is <b>big</b> if its <code>area</code> is at least 3,000,000 square km, <b>or</b> its <code>population</code> is at least 25,000,000 (either condition is enough, and the limits themselves count). Return the <code>name</code>, <code>population</code> and <code>area</code> of every big country, in that column order. Row order does not matter.</p>",
    schema="CREATE TABLE World (name TEXT PRIMARY KEY, continent TEXT, area INTEGER, population INTEGER);",
    starter="-- name, population, area of the big countries\nSELECT ",
    hints=["Two conditions, and only one of them has to hold.", "Combine them with OR; the thresholds are inclusive, so use >=.", "SELECT name, population, area FROM World WHERE area >= 3000000 OR population >= 25000000. A UNION of two queries also works."],
    examples=[{"World": [["Aland", "Europe", 1500, 30000], ["Borel", "Asia", 4000000, 1200000], ["Cinta", "Africa", 900000, 26000000], ["Doru", "Asia", 20000, 500]]}],
    example_notes=["Borel qualifies by area, Cinta by population, the others by neither."],
    edge=[{"World": []}, {"World": [["X", "A", 3000000, 1]]}, {"World": [["X", "A", 1, 25000000]]}, {"World": [["X", "A", 2999999, 24999999]]}],
    gen=gen595, oracle=oracle595,
    solutions=[
        sol("OR filter", "O(n)", "O(1)", "Filter rows where either threshold is reached.", "SELECT name, population, area\nFROM World\nWHERE area >= 3000000 OR population >= 25000000;"),
        sol("UNION", "O(n)", "O(n)", "Two separate filters whose results are merged; UNION removes the overlap.", "SELECT name, population, area FROM World WHERE area >= 3000000\nUNION\nSELECT name, population, area FROM World WHERE population >= 25000000;"),
    ],
)


# ------------------------------------------------------------------ 620 Not Boring Movies
def gen620(rng):
    n = rng.randint(3, 10)
    return {"Cinema": [[i, "Movie%d" % i, pick(rng, ["boring", "action", "comedy", "drama"]), pick(rng, [1.5, 2.5, 3.0, 4.2, 4.8])] for i in range(1, n + 1)]}


def oracle620(d):
    rows = [[r[0], r[1], r[2], r[3]] for r in d["Cinema"] if r[0] % 2 == 1 and r[2] != "boring"]
    rows.sort(key=lambda r: (-r[3], r[0]))
    return rows


P620 = sql_spec(
    slug="0620-not-boring-movies", number=620, title="Not Boring Movies", difficulty="Easy", tags=["sql", "filter", "sorting"],
    url=LEETCODE % "not-boring-movies",
    desc="<p>Pick the movies from <code>Cinema</code> that have an <b>odd id</b> and whose <code>description</code> is <b>not</b> the word <code>boring</code>. Return all four columns (<code>id</code>, <code>movie</code>, <code>description</code>, <code>rating</code>).</p><p>Sort by <code>rating</code> from highest to lowest; movies with equal rating are ordered by <code>id</code> ascending. The order of rows matters.</p>",
    schema="CREATE TABLE Cinema (id INTEGER PRIMARY KEY, movie TEXT, description TEXT NOT NULL, rating REAL);",
    starter="-- Odd ids, description <> 'boring', best rating first\nSELECT ",
    hints=["Odd numbers leave remainder 1 when divided by 2.", "Use id % 2 = 1 and description <> 'boring' in the WHERE clause.", "Finish with ORDER BY rating DESC, id ASC so ties have a fixed order."],
    examples=[{"Cinema": [[1, "Dune Run", "action", 8.5], [2, "Sky Tale", "drama", 9.1], [3, "Slow Day", "boring", 9.5], [4, "Laugh Out", "comedy", 6.0], [5, "Night Ride", "thriller", 8.5]]}],
    example_notes=["Ids 1, 3, 5 are odd. Id 3 is boring and is dropped. Ratings tie at 8.5, so id 1 comes first."],
    edge=[{"Cinema": []}, {"Cinema": [[1, "A", "boring", 5.0]]}, {"Cinema": [[2, "A", "x", 5.0], [4, "B", "y", 6.0]]}, {"Cinema": [[1, "A", "x", 5.0], [3, "B", "y", 5.0], [5, "C", "z", 5.0]]}],
    gen=gen620, oracle=oracle620, ordered=True,
    solutions=[sol("Filter and sort", "O(n log n)", "O(n)", "Apply both conditions, then sort by rating descending with id as the tiebreaker.", "SELECT id, movie, description, rating\nFROM Cinema\nWHERE id % 2 = 1\n  AND description <> 'boring'\nORDER BY rating DESC, id ASC;")],
)


# ------------------------------------------------------------------ 197 Rising Temperature
def gen197(rng):
    n = rng.randint(3, 10)
    offs = sorted(rng.sample(range(0, 14), n))
    ids = list(range(1, n + 1))
    rng.shuffle(ids)
    base = datetime.date(2024, 3, 1)
    return {"Weather": [[ids[i], (base + datetime.timedelta(days=offs[i])).isoformat(), rng.randint(8, 14)] for i in range(n)]}


def oracle197(d):
    t = {r[1]: r[2] for r in d["Weather"]}
    out = []
    for r in d["Weather"]:
        prev = (datetime.date.fromisoformat(r[1]) - datetime.timedelta(days=1)).isoformat()
        if prev in t and r[2] > t[prev]:
            out.append([r[0]])
    return out


P197 = sql_spec(
    slug="0197-rising-temperature", number=197, title="Rising Temperature", difficulty="Easy", tags=["sql", "self-join", "date", "window", "cte"],
    url=LEETCODE % "rising-temperature",
    desc="<p><code>Weather</code> holds one reading per calendar date (<code>recordDate</code> as <code>YYYY-MM-DD</code>). Some dates may be missing. Return the <code>id</code> of every row whose temperature is <b>strictly higher than on the day immediately before</b> it. If the previous calendar day has no reading, the row does not qualify.</p><p>Return a single column <code>id</code>. Row order does not matter.</p>",
    schema="CREATE TABLE Weather (id INTEGER PRIMARY KEY, recordDate TEXT, temperature INTEGER);",
    starter="-- ids of days warmer than the previous calendar day\nSELECT ",
    hints=["Compare each row with another row of the same table: the one dated exactly one day earlier.", "date(recordDate, '-1 day') gives yesterday's date in SQLite; join on it.", "Join Weather today to Weather yest ON yest.recordDate = date(today.recordDate, '-1 day') and keep today.temperature > yest.temperature."],
    examples=[{"Weather": [[1, "2024-03-01", 10], [2, "2024-03-02", 14], [3, "2024-03-03", 12], [4, "2024-03-05", 20], [5, "2024-03-06", 21]]}],
    example_notes=["Id 2 is warmer than Mar 1; id 3 is cooler; id 4 follows a missing day (Mar 4) so it does not count; id 5 is warmer than Mar 5."],
    edge=[{"Weather": []}, {"Weather": [[1, "2024-01-01", 5]]}, {"Weather": [[1, "2024-02-28", 1], [2, "2024-02-29", 2], [3, "2024-03-01", 3]]}, {"Weather": [[3, "2024-01-03", 9], [1, "2024-01-01", 5], [2, "2024-01-02", 5]]}],
    gen=gen197, oracle=oracle197,
    solutions=[
        sol("Self join on previous date", "O(n)", "O(1)", "Join each day to the row dated one day before and compare temperatures.",
            "SELECT t.id\nFROM Weather t\nJOIN Weather y ON y.recordDate = date(t.recordDate, '-1 day')\nWHERE t.temperature > y.temperature;"),
        sol("LAG with a date-gap check", "O(n log n)", "O(n)", "LAG fetches the previous row in date order; only count it when exactly one day separates the two rows.",
            "WITH w AS (\n  SELECT id, recordDate, temperature,\n         LAG(recordDate) OVER (ORDER BY recordDate) AS prevDate,\n         LAG(temperature) OVER (ORDER BY recordDate) AS prevTemp\n  FROM Weather\n)\nSELECT id\nFROM w\nWHERE julianday(recordDate) - julianday(prevDate) = 1\n  AND temperature > prevTemp;"),
    ],
)


# ------------------------------------------------------------------ 1757 Recyclable and Low Fat Products
def gen1757(rng):
    n = rng.randint(3, 10)
    return {"Products": [[i, pick(rng, ["Y", "N"]), pick(rng, ["Y", "N"])] for i in range(1, n + 1)]}


def oracle1757(d):
    return [[r[0]] for r in d["Products"] if r[1] == "Y" and r[2] == "Y"]


P1757 = sql_spec(
    slug="1757-recyclable-and-low-fat-products", number=1757, title="Recyclable and Low Fat Products", difficulty="Easy", tags=["sql", "filter"],
    url=LEETCODE % "recyclable-and-low-fat-products",
    desc="<p>In <code>Products</code>, the flags <code>low_fats</code> and <code>recyclable</code> hold <code>'Y'</code> or <code>'N'</code>. Return the <code>product_id</code> of every product that is <b>both</b> low fat and recyclable. Row order does not matter.</p>",
    schema="CREATE TABLE Products (product_id INTEGER PRIMARY KEY, low_fats TEXT CHECK (low_fats IN ('Y','N')), recyclable TEXT CHECK (recyclable IN ('Y','N')));",
    starter="-- product_id of products that are low fat AND recyclable\nSELECT ",
    hints=["Both flags have to be 'Y' at once.", "Join the two tests with AND.", "SELECT product_id FROM Products WHERE low_fats = 'Y' AND recyclable = 'Y'."],
    examples=[{"Products": [[0, "Y", "N"], [1, "Y", "Y"], [2, "N", "Y"], [3, "Y", "Y"], [4, "N", "N"]]}],
    example_notes=["Only products 1 and 3 have both flags set to Y."],
    edge=[{"Products": []}, {"Products": [[1, "N", "N"]]}, {"Products": [[1, "Y", "Y"], [2, "Y", "Y"]]}, {"Products": [[1, "Y", "N"], [2, "N", "Y"]]}],
    gen=gen1757, oracle=oracle1757,
    solutions=[sol("AND filter", "O(n)", "O(1)", "Keep rows where both flags equal 'Y'.", "SELECT product_id\nFROM Products\nWHERE low_fats = 'Y'\n  AND recyclable = 'Y';")],
)


# ------------------------------------------------------------------ 1683 Invalid Tweets
def gen1683(rng):
    n = rng.randint(3, 10)
    pool = ["hi", "good morning all", "x" * 15, "y" * 16, "short one", "this tweet is clearly too long", "a" * 14, "b" * 30]
    return {"Tweets": [[i, pick(rng, pool)] for i in range(1, n + 1)]}


def oracle1683(d):
    return [[r[0]] for r in d["Tweets"] if len(r[1]) > 15]


P1683 = sql_spec(
    slug="1683-invalid-tweets", number=1683, title="Invalid Tweets", difficulty="Easy", tags=["sql", "string", "filter"],
    url=LEETCODE % "invalid-tweets",
    desc="<p>A tweet in <code>Tweets</code> is <b>invalid</b> when its <code>content</code> is longer than 15 characters (spaces and punctuation count; exactly 15 characters is still valid). Return the <code>tweet_id</code> of every invalid tweet. Row order does not matter.</p>",
    schema="CREATE TABLE Tweets (tweet_id INTEGER PRIMARY KEY, content TEXT NOT NULL);",
    starter="-- tweet_id of tweets whose content has more than 15 characters\nSELECT ",
    hints=["You need the number of characters in the text.", "SQLite's LENGTH(text) returns it.", "WHERE LENGTH(content) > 15 (strictly greater, so 15 characters is allowed)."],
    examples=[{"Tweets": [[1, "Hello there"], [2, "A very long message indeed"], [3, "fifteen chars!!!"], [4, "exactly 15 char"]]}],
    example_notes=["Tweet 2 and tweet 3 (16 characters) are too long; tweet 4 has exactly 15 characters, which is allowed."],
    edge=[{"Tweets": []}, {"Tweets": [[1, ""]]}, {"Tweets": [[1, "123456789012345"], [2, "1234567890123456"]]}, {"Tweets": [[1, "a b c d e f g h i j"]]}],
    gen=gen1683, oracle=oracle1683,
    solutions=[sol("LENGTH filter", "O(n)", "O(1)", "Count the characters of every tweet and keep those above 15.", "SELECT tweet_id\nFROM Tweets\nWHERE LENGTH(content) > 15;")],
)


# ------------------------------------------------------------------ 1378 Replace Employee ID With The Unique Identifier
def gen1378(rng):
    n = rng.randint(3, 8)
    names = [pick(rng, NAMES[:8]) for _ in range(n)]
    emps = [[i, names[i - 1]] for i in range(1, n + 1)]
    uids = rng.sample(range(1, 100), n)
    uni = [[i, uids[i - 1]] for i in range(1, n + 1) if rng.random() < 0.6]
    return {"Employees": emps, "EmployeeUNI": uni}


def oracle1378(d):
    u = {r[0]: r[1] for r in d["EmployeeUNI"]}
    return [[u.get(e[0]), e[1]] for e in d["Employees"]]


P1378 = sql_spec(
    slug="1378-replace-employee-id-with-the-unique-identifier", number=1378, title="Replace Employee ID With The Unique Identifier", difficulty="Easy", tags=["sql", "join"],
    url=LEETCODE % "replace-employee-id-with-the-unique-identifier",
    desc="<p>Show every employee's <code>unique_id</code> next to their <code>name</code>. Some employees have no row in <code>EmployeeUNI</code>; they must still be listed, with <code>NULL</code> as the unique id. Return the columns <code>unique_id</code> and <code>name</code>, in that order. Row order does not matter.</p>",
    schema="CREATE TABLE Employees (id INTEGER PRIMARY KEY, name TEXT);\nCREATE TABLE EmployeeUNI (id INTEGER PRIMARY KEY, unique_id INTEGER);",
    starter="-- unique_id, name for every employee (NULL unique_id if none)\nSELECT ",
    hints=["No employee may disappear from the result.", "Use the join type that keeps every row of Employees.", "SELECT u.unique_id, e.name FROM Employees e LEFT JOIN EmployeeUNI u ON u.id = e.id."],
    examples=[{"Employees": [[1, "Alice"], [7, "Bob"], [11, "Meir"]], "EmployeeUNI": [[3, 101], [11, 102], [90, 103]]}],
    example_notes=["Meir has unique id 102. Alice and Bob have none, so they get NULL."],
    edge=[{"Employees": [], "EmployeeUNI": []}, {"Employees": [[1, "A"]], "EmployeeUNI": []}, {"Employees": [[1, "A"], [2, "A"]], "EmployeeUNI": [[1, 5], [2, 6]]}, {"Employees": [[1, "A"], [2, "B"]], "EmployeeUNI": [[2, 8]]}],
    gen=gen1378, oracle=oracle1378,
    solutions=[sol("LEFT JOIN", "O(n+m)", "O(1)", "Start from Employees and attach the unique id where one exists.", "SELECT u.unique_id, e.name\nFROM Employees e\nLEFT JOIN EmployeeUNI u ON u.id = e.id;")],
)


# ------------------------------------------------------------------ 1068 Product Sales Analysis I
def gen1068(rng):
    np_ = rng.randint(2, 5)
    prods = [[i, pick(rng, ["Pen", "Ink", "Pad", "Cap", "Mug", "Bag"]) + str(i)] for i in range(1, np_ + 1)]
    sales = [[i, pick(rng, [p[0] for p in prods]), pick(rng, [2019, 2020, 2021]), rng.randint(1, 9), pick(rng, [100, 250, 400, 999])] for i in range(1, rng.randint(3, 10) + 1)]
    return {"Sales": sales, "Product": prods}


def oracle1068(d):
    pn = {p[0]: p[1] for p in d["Product"]}
    return [[pn[s[1]], s[2], s[4]] for s in d["Sales"]]


P1068 = sql_spec(
    slug="1068-product-sales-analysis-i", number=1068, title="Product Sales Analysis I", difficulty="Easy", tags=["sql", "join"],
    url=LEETCODE % "product-sales-analysis-i",
    desc="<p>Every row of <code>Sales</code> describes one sale of a product in a given year at some unit price. Replace the product id with its name: for <b>each sale row</b> return <code>product_name</code>, <code>year</code> and <code>price</code>, in that column order. Do not merge or drop rows; two sales that look identical both appear. Row order does not matter.</p>",
    schema="CREATE TABLE Product (product_id INTEGER PRIMARY KEY, product_name TEXT);\nCREATE TABLE Sales (sale_id INTEGER PRIMARY KEY, product_id INTEGER, year INTEGER, quantity INTEGER, price INTEGER);",
    starter="-- product_name, year, price for every sale\nSELECT ",
    hints=["The name lives in Product, the year and price in Sales.", "Join the two tables on product_id.", "SELECT p.product_name, s.year, s.price FROM Sales s JOIN Product p ON p.product_id = s.product_id."],
    examples=[{"Product": [[10, "Notebook"], [20, "Marker"]], "Sales": [[1, 10, 2022, 5, 300], [2, 20, 2022, 2, 150], [3, 10, 2023, 1, 320]]}],
    example_notes=["Each sale row is returned once, with the product name instead of the id."],
    edge=[{"Product": [[1, "A"]], "Sales": []}, {"Product": [[1, "A"], [2, "B"]], "Sales": [[1, 1, 2020, 1, 5], [2, 1, 2020, 1, 5]]}, {"Product": [[1, "A"], [2, "B"]], "Sales": [[1, 2, 2021, 3, 7]]}],
    gen=gen1068, oracle=oracle1068,
    solutions=[sol("JOIN", "O(n+m)", "O(1)", "Every sale has a matching product, so an inner join gives name, year and price.", "SELECT p.product_name, s.year, s.price\nFROM Sales s\nJOIN Product p ON p.product_id = s.product_id;")],
)


# ------------------------------------------------------------------ 1581 Customer Who Visited but Did Not Make Any Transactions
def gen1581(rng):
    nv = rng.randint(3, 10)
    visits = [[i, pick(rng, [1, 2, 3, 4])] for i in range(1, nv + 1)]
    trans = []
    tid = 100
    for v in visits:
        for _ in range(pick(rng, [0, 0, 1, 2])):
            tid += 1
            trans.append([tid, v[0], pick(rng, [50, 100, 200])])
    return {"Visits": visits, "Transactions": trans}


def oracle1581(d):
    paid = {t[1] for t in d["Transactions"]}
    cnt = {}
    for v in d["Visits"]:
        if v[0] not in paid:
            cnt[v[1]] = cnt.get(v[1], 0) + 1
    return [[c, n] for c, n in cnt.items()]


P1581 = sql_spec(
    slug="1581-customer-who-visited-but-did-not-make-any-transactions", number=1581, title="Customer Who Visited but Did Not Make Any Transactions", difficulty="Easy",
    tags=["sql", "join", "group-by"], url=LEETCODE % "customer-who-visited-but-did-not-make-any-transactions",
    desc="<p>A visit is <b>empty</b> if no row in <code>Transactions</code> refers to it (a visit with several transactions is not empty). For every customer who has at least one empty visit, report how many empty visits they had.</p><p>Return <code>customer_id</code> and <code>count_no_trans</code>. Customers with no empty visits are not listed. Row order does not matter.</p>",
    schema="CREATE TABLE Visits (visit_id INTEGER PRIMARY KEY, customer_id INTEGER);\nCREATE TABLE Transactions (transaction_id INTEGER PRIMARY KEY, visit_id INTEGER, amount INTEGER);",
    starter="-- customer_id, count_no_trans (number of visits without any transaction)\nSELECT ",
    hints=["First find the visits that have no transaction at all.", "LEFT JOIN Transactions to Visits and keep rows where the transaction side is NULL (or use NOT EXISTS).", "Then GROUP BY customer_id and COUNT(*) AS count_no_trans over those empty visits."],
    examples=[{"Visits": [[1, 23], [2, 9], [4, 30], [5, 54], [6, 96], [7, 54], [8, 54]], "Transactions": [[2, 5, 310], [3, 5, 300], [9, 5, 200], [12, 1, 910], [13, 2, 970]]}],
    example_notes=["Customer 54 has visits 5, 7 and 8; visit 5 has transactions, so 2 are empty. Customers 30 and 96 have one empty visit each. Customers 23 and 9 have no empty visits."],
    edge=[{"Visits": [], "Transactions": []}, {"Visits": [[1, 1]], "Transactions": []}, {"Visits": [[1, 1], [2, 1]], "Transactions": [[1, 1, 10], [2, 2, 20]]}, {"Visits": [[1, 7], [2, 7], [3, 8]], "Transactions": [[1, 2, 5], [2, 2, 6]]}],
    gen=gen1581, oracle=oracle1581,
    solutions=[
        sol("LEFT JOIN anti-join + GROUP BY", "O(n+m)", "O(n)", "Attach transactions to visits, keep visits with none, then count per customer.",
            "SELECT v.customer_id, COUNT(*) AS count_no_trans\nFROM Visits v\nLEFT JOIN Transactions t ON t.visit_id = v.visit_id\nWHERE t.transaction_id IS NULL\nGROUP BY v.customer_id;"),
        sol("NOT EXISTS", "O(n+m)", "O(n)", "Count visits for which no transaction row exists.",
            "SELECT customer_id, COUNT(*) AS count_no_trans\nFROM Visits v\nWHERE NOT EXISTS (SELECT 1 FROM Transactions t WHERE t.visit_id = v.visit_id)\nGROUP BY customer_id;"),
    ],
)

PROBLEMS = [P176, P177, P181, P182, P183, P184, P185, P595, P620, P197, P1757, P1683, P1378, P1068, P1581]
