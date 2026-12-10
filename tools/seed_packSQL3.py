"""SQL pack 3: stadium runs, seats, running totals, moving windows, pivots and misc classics."""
import datetime
import random
from sqllib import LEETCODE, NAMES, pick, sol, sql_spec


def day(offset, base="2024-01-01"):
    return (datetime.date.fromisoformat(base) + datetime.timedelta(days=offset)).isoformat()


def gapped_ids(rng, n, gap_p=0.2):
    ids, cur = [], rng.randint(1, 3)
    for _ in range(n):
        ids.append(cur)
        cur += 2 if rng.random() < gap_p else 1
    return ids


# ------------------------------------------------------------------ 601 Human Traffic of Stadium
def gen601(rng):
    ids = gapped_ids(rng, rng.randint(4, 12))
    return {"Stadium": [[i, day(i), pick(rng, [40, 100, 120, 99, 150, 100, 250, 180])] for i in ids]}


def oracle601(d):
    rows = sorted(d["Stadium"])
    big = {r[0] for r in rows if r[2] >= 100}
    out = []
    for r in rows:
        i = r[0]
        if i in big and any(all((k + j) in big for j in range(3)) for k in (i - 2, i - 1, i)):
            out.append(list(r))
    return sorted(out, key=lambda r: r[1])


P601 = sql_spec(
    slug="0601-human-traffic-of-stadium", number=601, title="Human Traffic of Stadium", difficulty="Hard", tags=["sql", "window", "cte"],
    url=LEETCODE % "human-traffic-of-stadium", ordered=True,
    desc="<p>The <code>Stadium</code> table has one row per day with the number of visitors. Ids grow with the date, but some ids may be missing.</p>"
         "<p>A <i>busy streak</i> is a run of <b>three or more rows whose ids are consecutive integers</b> and whose <code>people</code> value is at least <b>100</b> on every one of those days. Return <code>id</code>, <code>visit_date</code> and <code>people</code> for every row that belongs to a busy streak, ordered by <code>visit_date</code> ascending.</p>",
    schema="CREATE TABLE Stadium (id INTEGER PRIMARY KEY, visit_date TEXT, people INTEGER);",
    starter="-- Rows inside a streak of 3+ consecutive ids with people >= 100\nSELECT ",
    hints=["First keep only the rows with people >= 100. A streak can only be made of those rows.",
           "Among the kept rows, id minus the row's position (ROW_NUMBER ordered by id) stays constant inside a streak of consecutive ids.",
           "Group by that difference, count the rows per group with COUNT(*) OVER (PARTITION BY ...), keep groups of size 3 or more."],
    examples=[{"Stadium": [[1, "2024-03-01", 10], [2, "2024-03-02", 109], [3, "2024-03-03", 150], [5, "2024-03-05", 99], [6, "2024-03-06", 200], [7, "2024-03-07", 130], [8, "2024-03-08", 105], [9, "2024-03-09", 80]]}],
    example_notes=["Ids 2 and 3 are busy but id 4 is missing, so they are only a streak of two. Ids 6, 7, 8 form a streak of three."],
    edge=[{"Stadium": []},
          {"Stadium": [[1, "2024-01-01", 100], [2, "2024-01-02", 100], [3, "2024-01-03", 99]]},
          {"Stadium": [[1, "2024-01-01", 100], [2, "2024-01-02", 150], [3, "2024-01-03", 100]]},
          {"Stadium": [[1, "2024-01-01", 120], [2, "2024-01-02", 120], [3, "2024-01-03", 120], [4, "2024-01-04", 120], [5, "2024-01-05", 50], [7, "2024-01-07", 300], [8, "2024-01-08", 300], [10, "2024-01-10", 300]]}],
    gen=gen601, oracle=oracle601,
    solutions=[
        sol("Gaps and islands", "O(n log n)", "O(n)", "Rows with people >= 100 that sit in a consecutive-id run share the same (id - row number) value. Count each group and keep those with at least 3 members.",
            "WITH big AS (\n  SELECT id, visit_date, people,\n         id - ROW_NUMBER() OVER (ORDER BY id) AS grp\n  FROM Stadium\n  WHERE people >= 100\n),\nsized AS (\n  SELECT id, visit_date, people,\n         COUNT(*) OVER (PARTITION BY grp) AS run_len\n  FROM big\n)\nSELECT id, visit_date, people\nFROM sized\nWHERE run_len >= 3\nORDER BY visit_date;"),
        sol("Self join on neighbours", "O(n)", "O(n)", "A busy row is in a streak if it is the first, middle or last of some window of three consecutive busy ids. Check each of the three positions with EXISTS.",
            "SELECT s.id, s.visit_date, s.people\nFROM Stadium s\nWHERE s.people >= 100 AND (\n  (SELECT COUNT(*) FROM Stadium t WHERE t.people >= 100 AND t.id BETWEEN s.id AND s.id + 2) = 3\n  OR (SELECT COUNT(*) FROM Stadium t WHERE t.people >= 100 AND t.id BETWEEN s.id - 1 AND s.id + 1) = 3\n  OR (SELECT COUNT(*) FROM Stadium t WHERE t.people >= 100 AND t.id BETWEEN s.id - 2 AND s.id) = 3\n)\nORDER BY s.visit_date;"),
    ],
)


# ------------------------------------------------------------------ 603 Consecutive Available Seats
def gen603(rng):
    ids = gapped_ids(rng, rng.randint(3, 12), 0.15)
    return {"Cinema": [[i, 1 if rng.random() < 0.6 else 0] for i in ids]}


def oracle603(d):
    free = {r[0] for r in d["Cinema"] if r[1] == 1}
    return [[s] for s in sorted(free) if (s - 1) in free or (s + 1) in free]


P603 = sql_spec(
    slug="0603-consecutive-available-seats", number=603, title="Consecutive Available Seats", difficulty="Easy", tags=["sql", "self-join", "window"],
    url=LEETCODE % "consecutive-available-seats", ordered=True,
    desc="<p>The <code>Cinema</code> table lists seats in one row. <code>free</code> is <code>1</code> when the seat is available and <code>0</code> when it is taken. Seat numbers may have gaps.</p>"
         "<p>Return the <code>seat_id</code> of every <b>free seat that has at least one free seat directly next to it</b> (seat number one lower or one higher). Order the result by <code>seat_id</code> ascending.</p>",
    schema="CREATE TABLE Cinema (seat_id INTEGER PRIMARY KEY, free INTEGER);",
    starter="-- Free seats next to another free seat\nSELECT ",
    hints=["Compare each seat with the seat whose number is one lower or one higher.",
           "Join Cinema to itself on ABS(a.seat_id - b.seat_id) = 1 and require both seats to be free.",
           "A seat could match both neighbours, so use SELECT DISTINCT (or EXISTS) to list it once."],
    examples=[{"Cinema": [[1, 1], [2, 0], [3, 1], [4, 1], [5, 1]]}],
    example_notes=["Seats 3, 4 and 5 are free and touch each other. Seat 1 is free but its neighbour seat 2 is taken."],
    edge=[{"Cinema": []}, {"Cinema": [[1, 1]]}, {"Cinema": [[1, 1], [3, 1], [5, 1]]}, {"Cinema": [[1, 1], [2, 1], [3, 1], [4, 1]]}],
    gen=gen603, oracle=oracle603,
    solutions=[
        sol("Self join", "O(n)", "O(n)", "Pair every free seat with a free seat exactly one position away; DISTINCT removes duplicates when both sides are free.",
            "SELECT DISTINCT a.seat_id\nFROM Cinema a\nJOIN Cinema b ON ABS(a.seat_id - b.seat_id) = 1\nWHERE a.free = 1 AND b.free = 1\nORDER BY a.seat_id;"),
        sol("LAG and LEAD", "O(n log n)", "O(n)", "Look at the previous and next row by seat number, but only trust it when the seat number really differs by one.",
            "WITH look AS (\n  SELECT seat_id, free,\n         LAG(seat_id) OVER (ORDER BY seat_id) AS prev_id,\n         LAG(free) OVER (ORDER BY seat_id) AS prev_free,\n         LEAD(seat_id) OVER (ORDER BY seat_id) AS next_id,\n         LEAD(free) OVER (ORDER BY seat_id) AS next_free\n  FROM Cinema\n)\nSELECT seat_id\nFROM look\nWHERE free = 1\n  AND ((prev_free = 1 AND prev_id = seat_id - 1) OR (next_free = 1 AND next_id = seat_id + 1))\nORDER BY seat_id;"),
    ],
)


# ------------------------------------------------------------------ 1204 Last Person to Fit in the Bus
def gen1204(rng):
    n = rng.randint(2, 8)
    names = rng.sample(NAMES, n)
    turns = list(range(1, n + 1))
    rng.shuffle(turns)
    return {"Queue": [[i + 1, names[i], pick(rng, [100, 150, 200, 250, 300, 400, 500]), turns[i]] for i in range(n)]}


def oracle1204(d):
    total, last = 0, None
    for pid, name, w, t in sorted(d["Queue"], key=lambda r: r[3]):
        total += w
        if total <= 1000:
            last = name
        else:
            break
    return [[last]] if last is not None else []


P1204 = sql_spec(
    slug="1204-last-person-to-fit-in-the-bus", number=1204, title="Last Person to Fit in the Bus", difficulty="Medium", tags=["sql", "window", "cte", "aggregate"],
    url=LEETCODE % "last-person-to-fit-in-the-bus",
    desc="<p>People wait in a line and board a bus one at a time in increasing order of <code>turn</code>. The bus can carry at most <b>1000</b> kg in total (a total of exactly 1000 is allowed). Boarding stops as soon as the next person would push the total weight over the limit.</p>"
         "<p>Return a single column <code>person_name</code> with the name of the <b>last person who gets on</b>. If nobody fits, return no rows. Every <code>turn</code> is unique and every weight is positive.</p>",
    schema="CREATE TABLE Queue (person_id INTEGER PRIMARY KEY, person_name TEXT, weight INTEGER, turn INTEGER);",
    starter="-- Name of the last person who still fits under 1000 kg\nSELECT ",
    hints=["Order people by turn and compute how heavy the bus is after each of them boards.",
           "SUM(weight) OVER (ORDER BY turn) gives that running total in one pass.",
           "Keep rows with running total <= 1000; the one with the largest total (or turn) is the answer, so use ORDER BY ... DESC LIMIT 1."],
    examples=[{"Queue": [[5, "Alice", 250, 1], [4, "Bob", 175, 5], [3, "Alex", 350, 2], [6, "John", 400, 3], [1, "Winston", 500, 6], [2, "Marie", 200, 4]]}],
    example_notes=["Running totals by turn: 250, 600, 1000, 1200, ... John arrives third and brings the bus to exactly 1000."],
    edge=[{"Queue": [[1, "Ana", 1200, 1]]}, {"Queue": [[1, "Ana", 1000, 1], [2, "Ben", 100, 2]]}, {"Queue": [[1, "Ana", 400, 2], [2, "Ben", 500, 1], [3, "Cara", 50, 3]]},
          {"Queue": [[1, "Ana", 500, 1], [2, "Ben", 700, 2], [3, "Cara", 10, 3]]}],
    gen=gen1204, oracle=oracle1204,
    solutions=[
        sol("Running total window", "O(n log n)", "O(n)", "Compute the cumulative weight in turn order, drop rows over the limit, and take the one with the highest turn.",
            "WITH loaded AS (\n  SELECT person_name, turn,\n         SUM(weight) OVER (ORDER BY turn) AS total_weight\n  FROM Queue\n)\nSELECT person_name\nFROM loaded\nWHERE total_weight <= 1000\nORDER BY turn DESC\nLIMIT 1;"),
        sol("Self join running total", "O(n^2)", "O(n)", "For each person sum the weights of everyone with an equal or earlier turn using a self join.",
            "SELECT a.person_name\nFROM Queue a\nJOIN Queue b ON b.turn <= a.turn\nGROUP BY a.person_id, a.person_name, a.turn\nHAVING SUM(b.weight) <= 1000\nORDER BY a.turn DESC\nLIMIT 1;"),
    ],
)


# ------------------------------------------------------------------ 1321 Restaurant Growth
def gen1321(rng):
    offs = [0, rng.randint(6, 9)] + [rng.randint(0, 9) for _ in range(rng.randint(5, 12))]
    rows = []
    for k, o in enumerate(offs):
        rows.append([k + 1, pick(rng, NAMES), day(o, "2024-03-01"), pick(rng, [10, 20, 35, 50, 70, 120])])
    return {"Customer": rows}


def oracle1321(d):
    rows = d["Customer"]
    if not rows:
        return []
    dts = sorted({datetime.date.fromisoformat(r[2]) for r in rows})
    first = dts[0]
    out = []
    for D in dts:
        if (D - first).days < 6:
            continue
        s = sum(r[3] for r in rows if 0 <= (D - datetime.date.fromisoformat(r[2])).days <= 6)
        out.append([D.isoformat(), s, round(s / 7, 2)])
    return out


P1321 = sql_spec(
    slug="1321-restaurant-growth", number=1321, title="Restaurant Growth", difficulty="Medium", tags=["sql", "window", "cte", "self-join", "date"],
    url=LEETCODE % "restaurant-growth", ordered=True,
    desc="<p>A restaurant logs each customer payment in <code>Customer</code>. Several customers can pay on the same day.</p>"
         "<p>For every distinct <code>visited_on</code> date that is <b>at least 6 days after the earliest date</b> in the table, report the 7-day window ending on that date (that date and the 6 calendar days before it):</p>"
         "<ul><li><code>visited_on</code>: the date</li><li><code>amount</code>: total of all payments in the window</li><li><code>average_amount</code>: that total divided by 7, rounded to 2 decimals</li></ul>"
         "<p>Order the result by <code>visited_on</code> ascending. If the table has no such date, return no rows.</p>",
    schema="CREATE TABLE Customer (customer_id INTEGER PRIMARY KEY, name TEXT, visited_on TEXT, amount INTEGER);",
    starter="-- 7-day moving sum and average per date\nSELECT ",
    hints=["First collapse the table to one row per day with the day's total amount.",
           "For each day, sum the daily totals whose date is between date(day, '-6 day') and the day itself.",
           "Skip days earlier than date(MIN(visited_on), '+6 day'), divide the sum by 7.0 and ROUND to 2 places."],
    examples=[{"Customer": [[1, "Jhon", "2024-03-01", 100], [2, "Daniel", "2024-03-02", 110], [3, "Jade", "2024-03-03", 120], [4, "Khaled", "2024-03-04", 130], [5, "Winston", "2024-03-05", 110], [6, "Elvis", "2024-03-06", 140], [7, "Anna", "2024-03-07", 150], [8, "Maria", "2024-03-08", 80], [9, "Jaze", "2024-03-08", 110], [10, "Jhon", "2024-03-09", 130], [11, "Jade", "2024-03-10", 150]]}],
    example_notes=["The first report is for 2024-03-07: 100+110+120+130+110+140+150 = 860 and 860 / 7 = 122.86."],
    edge=[{"Customer": []}, {"Customer": [[1, "A", "2024-01-01", 10], [2, "B", "2024-01-06", 20]]},
          {"Customer": [[1, "A", "2024-01-01", 70], [2, "B", "2024-01-07", 70]]},
          {"Customer": [[1, "A", "2024-01-01", 5], [2, "B", "2024-01-01", 5], [3, "C", "2024-01-04", 10], [4, "D", "2024-01-08", 30], [5, "E", "2024-01-09", 1]]}],
    gen=gen1321, oracle=oracle1321,
    solutions=[
        sol("Daily totals + date-range self join", "O(d^2)", "O(d)", "Aggregate to one row per day, then join each day to the days inside its 7-day window and sum them.",
            "WITH daily AS (\n  SELECT visited_on, SUM(amount) AS amt\n  FROM Customer\n  GROUP BY visited_on\n)\nSELECT a.visited_on,\n       SUM(b.amt) AS amount,\n       ROUND(SUM(b.amt) / 7.0, 2) AS average_amount\nFROM daily a\nJOIN daily b ON b.visited_on BETWEEN date(a.visited_on, '-6 day') AND a.visited_on\nWHERE a.visited_on >= date((SELECT MIN(visited_on) FROM daily), '+6 day')\nGROUP BY a.visited_on\nORDER BY a.visited_on;"),
        sol("Correlated subquery", "O(d*n)", "O(d)", "For each distinct day compute the window sum directly from the raw table with a correlated subquery.",
            "WITH days AS (\n  SELECT DISTINCT visited_on FROM Customer\n),\nwin AS (\n  SELECT d.visited_on,\n         (SELECT SUM(c.amount) FROM Customer c\n          WHERE c.visited_on BETWEEN date(d.visited_on, '-6 day') AND d.visited_on) AS amount\n  FROM days d\n  WHERE d.visited_on >= date((SELECT MIN(visited_on) FROM Customer), '+6 day')\n)\nSELECT visited_on, amount, ROUND(amount / 7.0, 2) AS average_amount\nFROM win\nORDER BY visited_on;"),
    ],
)


# ------------------------------------------------------------------ 1193 Monthly Transactions I
def gen1193(rng):
    n = rng.randint(3, 14)
    rows = []
    for i in range(n):
        rows.append([i + 1, pick(rng, ["US", "DE", "US", None, "IN"]), pick(rng, ["approved", "declined"]),
                     pick(rng, [10, 25, 40, 100, 250]), pick(rng, ["2024-01-05", "2024-01-20", "2024-02-11", "2024-02-28", "2024-03-03"])])
    return {"Transactions": rows}


def oracle1193(d):
    g = {}
    for _, country, state, amount, dt in d["Transactions"]:
        k = (dt[:7], country)
        a = g.setdefault(k, [0, 0, 0, 0])
        a[0] += 1
        a[2] += amount
        if state == "approved":
            a[1] += 1
            a[3] += amount
    return [[k[0], k[1]] + v for k, v in g.items()]


P1193 = sql_spec(
    slug="1193-monthly-transactions-i", number=1193, title="Monthly Transactions I", difficulty="Medium", tags=["sql", "group-by", "aggregate", "date"],
    url=LEETCODE % "monthly-transactions-i",
    desc="<p>The <code>Transactions</code> table stores payments with a <code>state</code> of <code>'approved'</code> or <code>'declined'</code>. <code>country</code> may be <code>NULL</code>; rows with a missing country form their own group.</p>"
         "<p>For every combination of month (<code>YYYY-MM</code>, taken from <code>trans_date</code>) and country, return:</p>"
         "<ul><li><code>month</code>, <code>country</code></li><li><code>trans_count</code>: number of transactions</li><li><code>approved_count</code>: number of approved transactions</li>"
         "<li><code>trans_total_amount</code>: sum of all amounts</li><li><code>approved_total_amount</code>: sum of approved amounts (<b>0</b>, not NULL, when nothing was approved)</li></ul>"
         "<p>Row order does not matter.</p>",
    schema="CREATE TABLE Transactions (id INTEGER PRIMARY KEY, country TEXT, state TEXT, amount INTEGER, trans_date TEXT);",
    starter="-- One row per (month, country)\nSELECT ",
    hints=["Turn the date into a month label with strftime('%Y-%m', trans_date) and GROUP BY it together with country.",
           "COUNT(*) and SUM(amount) cover the totals. For the approved columns you need a condition inside the aggregate.",
           "SUM(CASE WHEN state = 'approved' THEN amount ELSE 0 END) never yields NULL; similarly count with SUM(state = 'approved')."],
    examples=[{"Transactions": [[121, "US", "approved", 1000, "2024-01-18"], [122, "US", "declined", 2000, "2024-01-19"], [123, "US", "approved", 2000, "2024-02-01"], [124, "DE", "approved", 2000, "2024-02-07"]]}],
    edge=[{"Transactions": []}, {"Transactions": [[1, "US", "declined", 50, "2024-01-01"]]},
          {"Transactions": [[1, None, "approved", 50, "2024-01-01"], [2, None, "declined", 70, "2024-01-09"], [3, "US", "approved", 5, "2024-01-09"]]},
          {"Transactions": [[1, "IN", "approved", 10, "2024-12-31"], [2, "IN", "approved", 20, "2025-01-01"]]}],
    gen=gen1193, oracle=oracle1193,
    solutions=[
        sol("Conditional aggregation", "O(n)", "O(g)", "Group by month and country; use CASE inside SUM to restrict the approved totals.",
            "SELECT strftime('%Y-%m', trans_date) AS month,\n       country,\n       COUNT(*) AS trans_count,\n       SUM(CASE WHEN state = 'approved' THEN 1 ELSE 0 END) AS approved_count,\n       SUM(amount) AS trans_total_amount,\n       SUM(CASE WHEN state = 'approved' THEN amount ELSE 0 END) AS approved_total_amount\nFROM Transactions\nGROUP BY strftime('%Y-%m', trans_date), country;"),
        sol("Boolean trick with substr", "O(n)", "O(g)", "SQLite comparisons give 0/1, so a comparison can be multiplied or summed directly; substr(trans_date,1,7) is the month label.",
            "SELECT substr(trans_date, 1, 7) AS month,\n       country,\n       COUNT(*) AS trans_count,\n       SUM(state = 'approved') AS approved_count,\n       SUM(amount) AS trans_total_amount,\n       SUM(amount * (state = 'approved')) AS approved_total_amount\nFROM Transactions\nGROUP BY 1, 2;"),
    ],
)


# ------------------------------------------------------------------ 1484 Group Sold Products By The Date
def gen1484(rng):
    n = rng.randint(3, 14)
    return {"DailySales": [[pick(rng, ["2024-05-01", "2024-05-02", "2024-05-03"]), pick(rng, ["Pen", "Ink", "Book", "Lamp", "Bag"])] for _ in range(n)]}


def oracle1484(d):
    g = {}
    for dt, p in d["DailySales"]:
        g.setdefault(dt, set()).add(p)
    return sorted([[dt, len(s), ",".join(sorted(s))] for dt, s in g.items()])


P1484 = sql_spec(
    slug="1484-group-sold-products-by-the-date", number=1484, title="Group Sold Products By The Date", difficulty="Easy", tags=["sql", "group-by", "string", "aggregate"],
    url=LEETCODE % "group-sold-products-by-the-date", ordered=True,
    desc="<p><code>DailySales</code> records which product was sold on which day. The same product can be sold several times on one day, so rows may repeat.</p>"
         "<p>For every <code>sale_date</code> return:</p>"
         "<ul><li><code>num_sold</code>: how many <b>different</b> products were sold that day</li>"
         "<li><code>products</code>: those distinct product names sorted alphabetically and joined into one string with commas and no spaces (for example <code>Book,Pen</code>)</li></ul>"
         "<p>Order the result by <code>sale_date</code> ascending.</p>",
    schema="CREATE TABLE DailySales (sale_date TEXT, product TEXT);",
    starter="-- Distinct product count and sorted list per day\nSELECT ",
    hints=["COUNT(DISTINCT product) handles the first output column.",
           "group_concat joins strings, but it joins them in whatever order rows arrive. Sort and de-duplicate first in a subquery.",
           "Use FROM (SELECT DISTINCT sale_date, product FROM DailySales ORDER BY sale_date, product) and then GROUP BY sale_date with group_concat(product, ',')."],
    examples=[{"DailySales": [["2024-05-01", "Pen"], ["2024-05-01", "Ink"], ["2024-05-01", "Pen"], ["2024-05-02", "Lamp"], ["2024-05-03", "Bag"], ["2024-05-03", "Book"]]}],
    edge=[{"DailySales": []}, {"DailySales": [["2024-05-01", "Pen"], ["2024-05-01", "Pen"], ["2024-05-01", "Pen"]]},
          {"DailySales": [["2024-05-02", "Zip"], ["2024-05-02", "Ant"], ["2024-05-01", "Mop"]]}],
    gen=gen1484, oracle=oracle1484,
    solutions=[
        sol("DISTINCT subquery + group_concat", "O(n log n)", "O(n)", "De-duplicate and sort the pairs in a subquery; the outer GROUP BY then concatenates them in that order and counts them.",
            "WITH uniq AS (\n  SELECT DISTINCT sale_date, product\n  FROM DailySales\n  ORDER BY sale_date, product\n)\nSELECT sale_date,\n       COUNT(*) AS num_sold,\n       group_concat(product, ',') AS products\nFROM uniq\nGROUP BY sale_date\nORDER BY sale_date;"),
        sol("GROUP BY pair first", "O(n log n)", "O(n)", "Group by (date, product) to remove duplicates in the inner query instead of DISTINCT.",
            "SELECT sale_date,\n       COUNT(*) AS num_sold,\n       group_concat(product, ',') AS products\nFROM (\n  SELECT sale_date, product\n  FROM DailySales\n  GROUP BY sale_date, product\n  ORDER BY sale_date, product\n)\nGROUP BY sale_date\nORDER BY sale_date;"),
    ],
)


# ------------------------------------------------------------------ 1527 Patients With a Condition
CODES = ["ACNE", "DIAB100", "DIAB200", "XDIAB1", "HYPE", "DIAB10", "FLU", "DIAB", "SDIAB100"]


def gen1527(rng):
    n = rng.randint(3, 10)
    rows = []
    for i in range(n):
        k = rng.randint(0, 3)
        cond = " ".join(pick(rng, CODES) for _ in range(k)) if rng.random() > 0.1 else None
        rows.append([i + 1, pick(rng, NAMES), cond])
    return {"Patients": rows}


def oracle1527(d):
    return [list(r) for r in d["Patients"] if r[2] is not None and any(t.startswith("DIAB1") for t in r[2].split(" "))]


P1527 = sql_spec(
    slug="1527-patients-with-a-condition", number=1527, title="Patients With a Condition", difficulty="Easy", tags=["sql", "string", "like"],
    url=LEETCODE % "patients-with-a-condition",
    desc="<p>Each row of <code>Patients</code> has a <code>conditions</code> text: zero or more condition codes separated by single spaces (it can also be empty or <code>NULL</code>). Codes are upper case.</p>"
         "<p>Return <code>patient_id</code>, <code>patient_name</code> and <code>conditions</code> for every patient who has <b>at least one code that starts with <code>DIAB1</code></b>. The prefix must be at the start of a code, so <code>XDIAB1</code> does not count while <code>DIAB100</code> does. Row order does not matter.</p>",
    schema="CREATE TABLE Patients (patient_id INTEGER PRIMARY KEY, patient_name TEXT, conditions TEXT);",
    starter="-- Patients with a condition code starting with DIAB1\nSELECT ",
    hints=["Use LIKE with the % wildcard. Where in the string can the DIAB1 code appear?",
           "It is either the very first code ('DIAB1%') or it follows a space ('% DIAB1%').",
           "Combine both patterns with OR. NULL conditions never match LIKE, so they drop out on their own."],
    examples=[{"Patients": [[1, "Daniel", "YFEV COUGH"], [2, "Alice", ""], [3, "Bob", "DIAB100 MYOP"], [4, "George", "ACNE DIAB100"], [5, "Alain", "DIAB201"]]}],
    edge=[{"Patients": []}, {"Patients": [[1, "A", None], [2, "B", ""]]}, {"Patients": [[1, "A", "XDIAB1"], [2, "B", "SDIAB100 DIAB"]]}, {"Patients": [[1, "A", "DIAB1"], [2, "B", "FLU DIAB10 ACNE"]]}],
    gen=gen1527, oracle=oracle1527,
    solutions=[
        sol("Two LIKE patterns", "O(n)", "O(1)", "A matching code is either at the start of the text or right after a space.",
            "SELECT patient_id, patient_name, conditions\nFROM Patients\nWHERE conditions LIKE 'DIAB1%'\n   OR conditions LIKE '% DIAB1%';"),
        sol("Pad with a space", "O(n)", "O(1)", "Put a space in front of the text so every code, including the first, is preceded by a space; then one pattern is enough.",
            "SELECT patient_id, patient_name, conditions\nFROM Patients\nWHERE (' ' || conditions) LIKE '% DIAB1%';"),
    ],
)


# ------------------------------------------------------------------ 1795 Rearrange Products Table
def gen1795(rng):
    n = rng.randint(1, 7)
    return {"Products": [[i + 1] + [pick(rng, [None, None, 5, 8, 12, 20, 40]) for _ in range(3)] for i in range(n)]}


def oracle1795(d):
    out = []
    for r in d["Products"]:
        for k in range(3):
            if r[1 + k] is not None:
                out.append([r[0], "store%d" % (k + 1), r[1 + k]])
    return out


P1795 = sql_spec(
    slug="1795-rearrange-products-table", number=1795, title="Rearrange Products Table", difficulty="Easy", tags=["sql", "set-ops", "pivot"],
    url=LEETCODE % "rearrange-products-table",
    desc="<p>The <code>Products</code> table has one row per product and one price column per store. A <code>NULL</code> price means the product is not sold in that store.</p>"
         "<p>Turn it into a long format: return <code>product_id</code>, <code>store</code> (the text <code>'store1'</code>, <code>'store2'</code> or <code>'store3'</code>) and <code>price</code>, one row for each product and store where the price is <b>not NULL</b>. Row order does not matter.</p>",
    schema="CREATE TABLE Products (product_id INTEGER PRIMARY KEY, store1 INTEGER, store2 INTEGER, store3 INTEGER);",
    starter="-- Unpivot the three store columns\nSELECT ",
    hints=["You need up to three output rows per input row, one per store column.",
           "Write one SELECT per store column, giving each a literal store name, and glue them together.",
           "UNION ALL keeps duplicates (UNION would merge equal rows). Filter each part with WHERE storeN IS NOT NULL."],
    examples=[{"Products": [[0, 95, 100, 105], [1, 70, None, 80]]}],
    edge=[{"Products": []}, {"Products": [[1, None, None, None]]}, {"Products": [[1, 7, 7, 7], [2, None, 3, None]]}],
    gen=gen1795, oracle=oracle1795,
    solutions=[
        sol("UNION ALL", "O(n)", "O(n)", "One SELECT per store column, each tagged with its store name and skipping NULL prices.",
            "SELECT product_id, 'store1' AS store, store1 AS price FROM Products WHERE store1 IS NOT NULL\nUNION ALL\nSELECT product_id, 'store2', store2 FROM Products WHERE store2 IS NOT NULL\nUNION ALL\nSELECT product_id, 'store3', store3 FROM Products WHERE store3 IS NOT NULL;"),
        sol("Join with a store list", "O(n)", "O(n)", "Cross join each product with a tiny table of store names and pick the matching column with CASE.",
            "WITH stores AS (\n  SELECT 1 AS k, 'store1' AS store\n  UNION ALL SELECT 2, 'store2'\n  UNION ALL SELECT 3, 'store3'\n),\nlong AS (\n  SELECT p.product_id, s.store,\n         CASE s.k WHEN 1 THEN p.store1 WHEN 2 THEN p.store2 ELSE p.store3 END AS price\n  FROM Products p\n  CROSS JOIN stores s\n)\nSELECT product_id, store, price\nFROM long\nWHERE price IS NOT NULL;"),
    ],
)


# ------------------------------------------------------------------ 1907 Count Salary Categories
def gen1907(rng):
    n = rng.randint(0, 10)
    return {"Accounts": [[i + 1, pick(rng, [5000, 19999, 20000, 35000, 50000, 50001, 80000, 12000])] for i in range(n)]}


def oracle1907(d):
    c = {"Low Salary": 0, "Average Salary": 0, "High Salary": 0}
    for _, inc in d["Accounts"]:
        c["Low Salary" if inc < 20000 else "Average Salary" if inc <= 50000 else "High Salary"] += 1
    return [[k, v] for k, v in c.items()]


P1907 = sql_spec(
    slug="1907-count-salary-categories", number=1907, title="Count Salary Categories", difficulty="Medium", tags=["sql", "group-by", "set-ops", "join"],
    url=LEETCODE % "count-salary-categories",
    desc="<p>Sort bank accounts into salary bands by <code>income</code>:</p>"
         "<ul><li><code>'Low Salary'</code>: income strictly below 20000</li><li><code>'Average Salary'</code>: income from 20000 to 50000 inclusive</li><li><code>'High Salary'</code>: income strictly above 50000</li></ul>"
         "<p>Return <code>category</code> and <code>accounts_count</code>. The result must <b>always contain all three categories</b>, with a count of 0 when no account falls in a band (even when the table is empty). Row order does not matter.</p>",
    schema="CREATE TABLE Accounts (account_id INTEGER PRIMARY KEY, income INTEGER);",
    starter="-- Three rows: Low / Average / High with counts\nSELECT ",
    hints=["A plain GROUP BY only produces categories that actually occur, so an empty band would vanish.",
           "Build the list of the three category names yourself (SELECT 'Low Salary' UNION ALL ...).",
           "Either LEFT JOIN accounts onto that list and COUNT the matched account ids, or write three counting SELECTs joined by UNION ALL."],
    examples=[{"Accounts": [[3, 108939], [2, 12747], [8, 87709], [6, 91796]]}],
    example_notes=["No account earns between 20000 and 50000, but 'Average Salary' still appears with a count of 0."],
    edge=[{"Accounts": []}, {"Accounts": [[1, 19999], [2, 20000], [3, 50000], [4, 50001]]}, {"Accounts": [[1, 30000], [2, 31000]]}],
    gen=gen1907, oracle=oracle1907,
    solutions=[
        sol("Category list LEFT JOIN", "O(n)", "O(1)", "Create the three categories as a tiny table, label each account with its band, and left join so empty bands survive with COUNT = 0.",
            "WITH cats AS (\n  SELECT 'Low Salary' AS category\n  UNION ALL SELECT 'Average Salary'\n  UNION ALL SELECT 'High Salary'\n),\nlabelled AS (\n  SELECT account_id,\n         CASE WHEN income < 20000 THEN 'Low Salary'\n              WHEN income <= 50000 THEN 'Average Salary'\n              ELSE 'High Salary' END AS category\n  FROM Accounts\n)\nSELECT c.category, COUNT(l.account_id) AS accounts_count\nFROM cats c\nLEFT JOIN labelled l ON l.category = c.category\nGROUP BY c.category;"),
        sol("Three counts with UNION ALL", "O(n)", "O(1)", "Each category is its own aggregate query; an aggregate without GROUP BY always returns exactly one row, so zeros come for free.",
            "SELECT 'Low Salary' AS category, COUNT(*) AS accounts_count FROM Accounts WHERE income < 20000\nUNION ALL\nSELECT 'Average Salary', COUNT(*) FROM Accounts WHERE income BETWEEN 20000 AND 50000\nUNION ALL\nSELECT 'High Salary', COUNT(*) FROM Accounts WHERE income > 50000;"),
    ],
)


# ------------------------------------------------------------------ 1280 Students and Examinations
SUBJECTS = ["Math", "Physics", "Art"]


def gen1280(rng):
    n = rng.randint(1, 5)
    names = rng.sample(NAMES, n)
    studs = [[i + 1, names[i]] for i in range(n)]
    subs = [[s] for s in SUBJECTS[:rng.randint(1, 3)]]
    ex = [[pick(rng, studs)[0], pick(rng, subs)[0]] for _ in range(rng.randint(0, 12))]
    return {"Students": studs, "Subjects": subs, "Examinations": ex}


def oracle1280(d):
    out = []
    for sid, sn in d["Students"]:
        for (sub,) in d["Subjects"]:
            out.append([sid, sn, sub, sum(1 for e in d["Examinations"] if e[0] == sid and e[1] == sub)])
    return sorted(out, key=lambda r: (r[0], r[2]))


P1280 = sql_spec(
    slug="1280-students-and-examinations", number=1280, title="Students and Examinations", difficulty="Easy", tags=["sql", "join", "group-by"],
    url=LEETCODE % "students-and-examinations", ordered=True,
    desc="<p>Every student is expected to be tracked against every subject. <code>Examinations</code> has one row each time a student sat the exam of a subject, so a student can appear many times for the same subject, or never.</p>"
         "<p>For <b>every (student, subject) pair</b>, including pairs with no exam, return <code>student_id</code>, <code>student_name</code>, <code>subject_name</code> and <code>attended_exams</code> (how many times that student sat that subject, 0 if never). Order by <code>student_id</code>, then <code>subject_name</code>.</p>",
    schema="CREATE TABLE Students (student_id INTEGER PRIMARY KEY, student_name TEXT);\nCREATE TABLE Subjects (subject_name TEXT PRIMARY KEY);\nCREATE TABLE Examinations (student_id INTEGER, subject_name TEXT);",
    starter="-- One row per (student, subject) with the number of exams attended\nSELECT ",
    hints=["You need every combination of student and subject first. Which kind of join produces that?",
           "CROSS JOIN Students and Subjects, then LEFT JOIN Examinations on both student_id and subject_name.",
           "Count a column coming from Examinations (COUNT(e.student_id)); COUNT(*) would count the empty pair as 1."],
    examples=[{"Students": [[1, "Alice"], [2, "Bob"]], "Subjects": [["Math"], ["Physics"]], "Examinations": [[1, "Math"], [1, "Math"], [2, "Physics"]]}],
    edge=[{"Students": [], "Subjects": [["Math"]], "Examinations": []}, {"Students": [[1, "Ana"]], "Subjects": [], "Examinations": []},
          {"Students": [[1, "Ana"], [2, "Ben"]], "Subjects": [["Art"], ["Math"]], "Examinations": []},
          {"Students": [[1, "Ana"]], "Subjects": [["Art"]], "Examinations": [[1, "Art"], [1, "Art"], [1, "Art"]]}],
    gen=gen1280, oracle=oracle1280,
    solutions=[
        sol("CROSS JOIN then LEFT JOIN", "O(s*k + e)", "O(s*k)", "Build the full grid of students and subjects, attach the exam rows that match both keys, and count only real exam rows.",
            "SELECT st.student_id, st.student_name, su.subject_name,\n       COUNT(e.student_id) AS attended_exams\nFROM Students st\nCROSS JOIN Subjects su\nLEFT JOIN Examinations e\n  ON e.student_id = st.student_id AND e.subject_name = su.subject_name\nGROUP BY st.student_id, st.student_name, su.subject_name\nORDER BY st.student_id, su.subject_name;"),
        sol("Correlated count", "O(s*k*e)", "O(s*k)", "Generate the grid and let a scalar subquery count the matching exam rows for each pair.",
            "SELECT st.student_id, st.student_name, su.subject_name,\n       (SELECT COUNT(*) FROM Examinations e\n        WHERE e.student_id = st.student_id AND e.subject_name = su.subject_name) AS attended_exams\nFROM Students st, Subjects su\nORDER BY st.student_id, su.subject_name;"),
    ],
)


# ------------------------------------------------------------------ 1407 Top Travellers
def gen1407(rng):
    n = rng.randint(1, 6)
    names = rng.sample(NAMES, n)
    users = [[i + 1, names[i]] for i in range(n)]
    rides = [[100 + i, pick(rng, users)[0], pick(rng, [10, 20, 50, 70, 100])] for i in range(rng.randint(0, 10))]
    return {"Users": users, "Rides": rides}


def oracle1407(d):
    tot = {u[0]: 0 for u in d["Users"]}
    for _, uid, dist in d["Rides"]:
        if uid in tot:
            tot[uid] += dist
    out = [[name, tot[uid]] for uid, name in d["Users"]]
    return sorted(out, key=lambda r: (-r[1], r[0]))


P1407 = sql_spec(
    slug="1407-top-travellers", number=1407, title="Top Travellers", difficulty="Easy", tags=["sql", "join", "group-by"],
    url=LEETCODE % "top-travellers", ordered=True,
    desc="<p>Rank all users by how far they have travelled in total. Return <code>name</code> and <code>travelled_distance</code> (the sum of <code>distance</code> over that user's rides, <b>0</b> for users with no rides).</p>"
         "<p>Order by <code>travelled_distance</code> descending; users with equal distance are ordered by <code>name</code> ascending. User names are unique. Rides that point to an unknown user are ignored.</p>",
    schema="CREATE TABLE Users (id INTEGER PRIMARY KEY, name TEXT);\nCREATE TABLE Rides (id INTEGER PRIMARY KEY, user_id INTEGER, distance INTEGER);",
    starter="-- name and total travelled distance, best first\nSELECT ",
    hints=["Users without rides must still appear, so start from Users and LEFT JOIN Rides.",
           "GROUP BY the user and SUM(distance); a user with no rides gets NULL from SUM, so wrap it in COALESCE or IFNULL.",
           "ORDER BY travelled_distance DESC, name ASC."],
    examples=[{"Users": [[1, "Alice"], [2, "Bob"], [3, "Alex"], [4, "Donald"]], "Rides": [[1, 1, 120], [2, 2, 317], [3, 3, 222], [4, 7, 100], [5, 3, 230], [6, 4, 150]]}],
    edge=[{"Users": [[1, "Ana"]], "Rides": []}, {"Users": [[1, "Zed"], [2, "Amy"]], "Rides": [[1, 1, 50], [2, 2, 50]]},
          {"Users": [[1, "Ana"], [2, "Ben"], [3, "Cy"]], "Rides": [[1, 3, 10], [2, 3, 5]]}],
    gen=gen1407, oracle=oracle1407,
    solutions=[
        sol("LEFT JOIN + SUM", "O(n log n)", "O(n)", "Keep all users, add up their rides, replace the NULL sum with 0, then sort by distance and name.",
            "SELECT u.name, IFNULL(SUM(r.distance), 0) AS travelled_distance\nFROM Users u\nLEFT JOIN Rides r ON r.user_id = u.id\nGROUP BY u.id, u.name\nORDER BY travelled_distance DESC, u.name ASC;"),
        sol("Correlated subquery", "O(n*m)", "O(n)", "Compute each user's total with a scalar subquery.",
            "SELECT u.name,\n       COALESCE((SELECT SUM(r.distance) FROM Rides r WHERE r.user_id = u.id), 0) AS travelled_distance\nFROM Users u\nORDER BY travelled_distance DESC, u.name ASC;"),
    ],
)


# ------------------------------------------------------------------ 1045 Customers Who Bought All Products
def gen1045(rng):
    k = rng.randint(1, 4)
    prods = [[p] for p in range(1, k + 1)]
    n = rng.randint(2, 14)
    cust = [[pick(rng, [1, 2, 3, 4]), pick(rng, prods)[0]] for _ in range(n)]
    return {"Customer": cust, "Product": prods}


def oracle1045(d):
    allp = {p[0] for p in d["Product"]}
    bought = {}
    for c, p in d["Customer"]:
        bought.setdefault(c, set()).add(p)
    return sorted([[c] for c, s in bought.items() if s >= allp])


P1045 = sql_spec(
    slug="1045-customers-who-bought-all-products", number=1045, title="Customers Who Bought All Products", difficulty="Medium", tags=["sql", "group-by", "having", "subquery"],
    url=LEETCODE % "customers-who-bought-all-products",
    desc="<p><code>Customer</code> lists purchases (a customer may buy the same product several times, so rows can repeat). <code>Product</code> lists every product the shop sells; it is never empty, and every <code>product_key</code> in <code>Customer</code> exists in <code>Product</code>.</p>"
         "<p>Return the <code>customer_id</code> of each customer who has bought <b>every</b> product in the catalogue at least once. Each customer id appears once. Row order does not matter.</p>",
    schema="CREATE TABLE Product (product_key INTEGER PRIMARY KEY);\nCREATE TABLE Customer (customer_id INTEGER, product_key INTEGER);",
    starter="-- Customers who bought every product\nSELECT ",
    hints=["How many products does the shop sell? That number is the target for each customer.",
           "Per customer, count how many distinct products they bought.",
           "GROUP BY customer_id HAVING COUNT(DISTINCT product_key) = (SELECT COUNT(*) FROM Product)."],
    examples=[{"Product": [[5], [6]], "Customer": [[1, 5], [2, 6], [3, 5], [3, 6], [1, 6]]}],
    edge=[{"Product": [[1]], "Customer": []}, {"Product": [[1]], "Customer": [[7, 1], [7, 1], [8, 1]]},
          {"Product": [[1], [2], [3]], "Customer": [[1, 1], [1, 1], [1, 2], [2, 1], [2, 2], [2, 3]]},
          {"Product": [[1], [2]], "Customer": [[1, 1], [2, 2], [3, 1]]}],
    gen=gen1045, oracle=oracle1045,
    solutions=[
        sol("HAVING distinct count", "O(n)", "O(n)", "A customer qualifies when the number of distinct products bought equals the size of the catalogue.",
            "SELECT customer_id\nFROM Customer\nGROUP BY customer_id\nHAVING COUNT(DISTINCT product_key) = (SELECT COUNT(*) FROM Product);"),
        sol("Double NOT EXISTS", "O(c*p*n)", "O(1)", "Relational division: keep a customer if there is no product they are missing.",
            "SELECT DISTINCT c.customer_id\nFROM Customer c\nWHERE NOT EXISTS (\n  SELECT 1 FROM Product p\n  WHERE NOT EXISTS (\n    SELECT 1 FROM Customer c2\n    WHERE c2.customer_id = c.customer_id AND c2.product_key = p.product_key\n  )\n);"),
    ],
)


# ------------------------------------------------------------------ 1070 Product Sales Analysis III
def gen1070(rng):
    n = rng.randint(2, 12)
    return {"Sales": [[i + 1, pick(rng, [1, 2, 3, 4]), pick(rng, [2019, 2020, 2021]), pick(rng, [1, 2, 5, 10]), pick(rng, [100, 250, 400, 900])] for i in range(n)]}


def oracle1070(d):
    first = {}
    for _, p, y, q, pr in d["Sales"]:
        first[p] = min(first.get(p, y), y)
    return [[p, y, q, pr] for _, p, y, q, pr in d["Sales"] if y == first[p]]


P1070 = sql_spec(
    slug="1070-product-sales-analysis-iii", number=1070, title="Product Sales Analysis III", difficulty="Medium", tags=["sql", "join", "subquery", "window"],
    url=LEETCODE % "product-sales-analysis-iii",
    desc="<p>The <code>Sales</code> table has one row per sale line. A product may have several lines in the same year.</p>"
         "<p>For every product find the <b>earliest year</b> in which it was sold, then return <b>every sale row of that product from that year</b> with the columns <code>product_id</code>, <code>first_year</code> (that earliest year), <code>quantity</code> and <code>price</code>. Row order does not matter.</p>",
    schema="CREATE TABLE Sales (sale_id INTEGER PRIMARY KEY, product_id INTEGER, year INTEGER, quantity INTEGER, price INTEGER);",
    starter="-- All sale rows of each product in its first year\nSELECT ",
    hints=["Per product, the first year is MIN(year). Compute that in its own query or CTE.",
           "Join Sales back to those (product_id, first_year) pairs on both columns so only first-year rows survive.",
           "Alternative: RANK() OVER (PARTITION BY product_id ORDER BY year) and keep rank 1; RANK keeps ties, ROW_NUMBER would not."],
    examples=[{"Sales": [[1, 100, 2008, 10, 5000], [2, 100, 2009, 12, 5000], [7, 200, 2011, 15, 9000], [8, 200, 2011, 3, 8500]]}],
    edge=[{"Sales": []}, {"Sales": [[1, 1, 2020, 5, 100]]}, {"Sales": [[1, 1, 2021, 5, 100], [2, 1, 2019, 2, 100], [3, 1, 2019, 3, 120], [4, 2, 2020, 1, 10]]}],
    gen=gen1070, oracle=oracle1070,
    solutions=[
        sol("Join to MIN(year)", "O(n)", "O(p)", "Find each product's first year, then join back on product and year to fetch all rows from that year.",
            "WITH firsts AS (\n  SELECT product_id, MIN(year) AS first_year\n  FROM Sales\n  GROUP BY product_id\n)\nSELECT s.product_id, f.first_year, s.quantity, s.price\nFROM Sales s\nJOIN firsts f ON f.product_id = s.product_id AND f.first_year = s.year;"),
        sol("RANK window", "O(n log n)", "O(n)", "Rank sales by year inside each product; rank 1 includes every tied row of the earliest year.",
            "WITH ranked AS (\n  SELECT product_id, year, quantity, price,\n         RANK() OVER (PARTITION BY product_id ORDER BY year) AS rnk\n  FROM Sales\n)\nSELECT product_id, year AS first_year, quantity, price\nFROM ranked\nWHERE rnk = 1;"),
    ],
)


# ------------------------------------------------------------------ 627 Swap Salary
def gen627(rng):
    n = rng.randint(1, 8)
    names = rng.sample(NAMES, n)
    return {"Staff": [[i + 1, names[i], pick(rng, ["m", "f"]), pick(rng, [2500, 3000, 4000, 5500])] for i in range(n)]}


def oracle627(d):
    return [[i, n, {"m": "f", "f": "m"}.get(s, s), sal] for i, n, s, sal in sorted(d["Staff"])]


P627 = sql_spec(
    slug="0627-swap-salary", number=627, title="Swap Salary", difficulty="Easy", tags=["sql", "dml", "update"],
    url=LEETCODE % "swap-salary", ordered=True, verify="SELECT id, name, sex, salary FROM Staff ORDER BY id",
    desc="<p>In the <code>Staff</code> table, <code>sex</code> is either <code>'m'</code> or <code>'f'</code>. Someone typed them the wrong way round. Write a single <code>UPDATE</code> statement that swaps the values: every <code>'m'</code> becomes <code>'f'</code> and every <code>'f'</code> becomes <code>'m'</code>.</p>"
         "<p>Do not use a temporary table and do not run two separate updates (the second would undo the first). No <code>SELECT</code> is needed.</p>",
    schema="CREATE TABLE Staff (id INTEGER PRIMARY KEY, name TEXT, sex TEXT, salary INTEGER);",
    starter="-- Write one UPDATE statement that flips m and f\nUPDATE Staff SET ",
    hints=["An UPDATE reads the old row values before it writes new ones, so one statement can swap safely.",
           "SET sex = CASE ... END lets you pick a new value based on the old one.",
           "UPDATE Staff SET sex = CASE sex WHEN 'm' THEN 'f' ELSE 'm' END;"],
    examples=[{"Staff": [[1, "Ann", "m", 2500], [2, "Bo", "f", 1500], [3, "Cy", "m", 5500], [4, "Di", "f", 500]]}],
    edge=[{"Staff": [[1, "A", "m", 100]]}, {"Staff": [[1, "A", "f", 100], [2, "B", "f", 200]]}, {"Staff": [[1, "A", "m", 100], [2, "B", "m", 100], [3, "C", "f", 300]]}],
    gen=gen627, oracle=oracle627,
    solutions=[
        sol("CASE expression", "O(n)", "O(1)", "The new value of each row is computed from its own old value, so both directions happen in the same pass.",
            "UPDATE Staff\nSET sex = CASE sex\n             WHEN 'm' THEN 'f'\n             WHEN 'f' THEN 'm'\n             ELSE sex\n           END;"),
        sol("Character arithmetic", "O(n)", "O(1)", "'m' has code 109 and 'f' has code 102, so 211 minus the code of one gives the code of the other.",
            "UPDATE Staff\nSET sex = CHAR(211 - UNICODE(sex))\nWHERE sex IN ('m', 'f');"),
    ],
)


# ------------------------------------------------------------------ 1667 Fix Names in a Table
def gen1667(rng):
    n = rng.randint(1, 8)
    rows = []
    for i in range(n):
        base = pick(rng, ["anna", "BOB", "cArLa", "dEV", "e", "F", "gus", "HANA"])
        rows.append([i + 1, base])
    return {"Users": rows}


def oracle1667(d):
    return [[i, n[:1].upper() + n[1:].lower()] for i, n in sorted(d["Users"])]


P1667 = sql_spec(
    slug="1667-fix-names-in-a-table", number=1667, title="Fix Names in a Table", difficulty="Easy", tags=["sql", "string"],
    url=LEETCODE % "fix-names-in-a-table", ordered=True,
    desc="<p>The names in <code>Users</code> were typed with random capitalisation. Return <code>user_id</code> and a cleaned <code>name</code> in which the <b>first letter is upper case and every other letter is lower case</b> (so <code>cArLa</code> becomes <code>Carla</code>). Names are plain ASCII letters and are never empty.</p>"
         "<p>Order the result by <code>user_id</code> ascending.</p>",
    schema="CREATE TABLE Users (user_id INTEGER PRIMARY KEY, name TEXT);",
    starter="-- user_id and the name with a capital first letter\nSELECT ",
    hints=["Split the name into its first character and the rest with substr(name, 1, 1) and substr(name, 2).",
           "UPPER the first part, LOWER the second part.",
           "Join them with the || operator and finish with ORDER BY user_id."],
    examples=[{"Users": [[1, "aLice"], [2, "bOB"], [3, "C"]]}],
    edge=[{"Users": [[1, "x"]]}, {"Users": [[2, "ZED"], [1, "zed"]]}, {"Users": [[1, "Already"], [2, "mIXED"], [3, "q"]]}],
    gen=gen1667, oracle=oracle1667,
    solutions=[
        sol("UPPER + LOWER with substr", "O(n)", "O(1)", "Capitalise the first character, lower-case the remainder and concatenate.",
            "WITH parts AS (\n  SELECT user_id,\n         substr(name, 1, 1) AS first_ch,\n         substr(name, 2) AS rest\n  FROM Users\n)\nSELECT user_id, UPPER(first_ch) || LOWER(rest) AS name\nFROM parts\nORDER BY user_id;"),
        sol("Lower first, then fix first letter", "O(n)", "O(1)", "Lower-case everything, then replace the first character with its upper-case version using substr on the lowered text.",
            "SELECT user_id, UPPER(substr(name, 1, 1)) || substr(LOWER(name), 2) AS name\nFROM Users\nORDER BY user_id;"),
    ],
)

PROBLEMS = [P601, P603, P1204, P1321, P1193, P1484, P1527, P1795, P1907, P1280, P1407, P1045, P1070, P627, P1667]
