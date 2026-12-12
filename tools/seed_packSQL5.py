"""SQL pack 5: pivots, running totals, date ranges, first-per-group, tie-breaks, set operations."""
import datetime
from fractions import Fraction
from sqllib import LEETCODE, NAMES, pick, sol, sql_spec


def day(base, n):
    return (datetime.date.fromisoformat(base) + datetime.timedelta(days=n)).isoformat()


def half_up(x, places=2):
    """Round a Fraction half up to `places` decimals, returned as a float (same as SQLite ROUND for these inputs)."""
    k = 10 ** places
    return float((x * k + Fraction(1, 2)).__floor__() / k)


# ------------------------------------------------------------------ 1445 Apples & Oranges
def gen1445(rng):
    n = rng.randint(1, 8)
    rows, off = [], 0
    for i in range(n):
        off += rng.randint(1, 3)
        d = day("2020-05-01", off)
        rows.append([d, "apples", rng.randint(0, 40)])
        rows.append([d, "oranges", rng.randint(0, 40)])
    return {"Sales": rows}


def oracle1445(d):
    by = {}
    for dt, fruit, n in d["Sales"]:
        by.setdefault(dt, 0)
        by[dt] += n if fruit == "apples" else -n
    return [[k, v] for k, v in sorted(by.items())]


P1445 = sql_spec(
    slug="1445-apples-oranges", number=1445, title="Apples & Oranges", difficulty="Medium", tags=["sql", "pivot", "group-by"],
    url=LEETCODE % "apples-oranges", ordered=True,
    desc="<p>A fruit stall records how many pieces it sold each day. The <code>Sales</code> table has one row per day per fruit, and the fruit is always either <code>apples</code> or <code>oranges</code>. Every selling day has exactly one row for each fruit.</p>"
         "<p>For each date, work out how many more apples than oranges were sold (a negative number when oranges won). Return <code>sale_date</code> and <code>diff</code>, sorted by date from earliest to latest.</p>",
    schema="CREATE TABLE Sales (sale_date TEXT, fruit TEXT, sold_num INTEGER, PRIMARY KEY (sale_date, fruit));",
    starter="-- Return sale_date and diff (apples sold minus oranges sold), earliest date first\nSELECT ",
    hints=["You need both fruits of a date on the same output row, but they are stored on two rows.",
           "Either join the table to itself on sale_date, or turn each row into a signed number and add them up per date.",
           "SUM(CASE WHEN fruit = 'apples' THEN sold_num ELSE -sold_num END) grouped by sale_date does it in one pass."],
    examples=[{"Sales": [["2020-05-01", "apples", 10], ["2020-05-01", "oranges", 8], ["2020-05-02", "apples", 15], ["2020-05-02", "oranges", 15],
                         ["2020-05-03", "apples", 20], ["2020-05-03", "oranges", 0], ["2020-05-04", "apples", 15], ["2020-05-04", "oranges", 16]]}],
    edge=[{"Sales": []}, {"Sales": [["2020-01-01", "apples", 0], ["2020-01-01", "oranges", 0]]},
          {"Sales": [["2020-02-01", "oranges", 9], ["2020-02-01", "apples", 3]]}],
    gen=gen1445, oracle=oracle1445,
    solutions=[
        sol("Signed sum (conditional aggregation)", "O(n)", "O(d)", "Count apples as +n and oranges as -n, then add up per date. This is the standard pivot-by-CASE trick.",
            "SELECT sale_date,\n       SUM(CASE WHEN fruit = 'apples' THEN sold_num ELSE -sold_num END) AS diff\nFROM Sales\nGROUP BY sale_date\nORDER BY sale_date;"),
        sol("Self-join", "O(n)", "O(d)", "Pair each apples row with the oranges row of the same date.",
            "SELECT a.sale_date, a.sold_num - o.sold_num AS diff\nFROM Sales a\nJOIN Sales o ON o.sale_date = a.sale_date AND o.fruit = 'oranges'\nWHERE a.fruit = 'apples'\nORDER BY a.sale_date;"),
    ],
)


# ------------------------------------------------------------------ 1393 Capital Gain/Loss
def gen1393(rng):
    rows = []
    for s in ["Alpha", "Beta", "Gamma", "Delta"][:rng.randint(1, 4)]:
        d = 1
        for _ in range(rng.randint(1, 3)):
            rows.append([s, "Buy", d, rng.randint(1, 50) * 10])
            d += rng.randint(1, 5)
            rows.append([s, "Sell", d, rng.randint(1, 50) * 10])
            d += rng.randint(1, 5)
    rng.shuffle(rows)
    return {"Stocks": rows}


def oracle1393(d):
    by = {}
    for s, op, _day, p in d["Stocks"]:
        by[s] = by.get(s, 0) + (p if op == "Sell" else -p)
    return [[s, v] for s, v in by.items()]


P1393 = sql_spec(
    slug="1393-capital-gain-loss", number=1393, title="Capital Gain/Loss", difficulty="Medium", tags=["sql", "group-by", "aggregate", "pivot"],
    url=LEETCODE % "capital-gainloss",
    desc="<p>A trader's log is kept in the <code>Stocks</code> table: one row per <code>Buy</code> or <code>Sell</code> operation of a named stock, with the day it happened and the price paid or received. For every stock the first operation is a buy, and each buy is later followed by exactly one sell, so nothing is left unsold.</p>"
         "<p>Report the total profit or loss of each stock, which is everything received from sells minus everything paid for buys. Return <code>stock_name</code> and <code>capital_gain_loss</code>. Row order does not matter.</p>",
    schema="CREATE TABLE Stocks (stock_name TEXT, operation TEXT, operation_day INTEGER, price INTEGER, PRIMARY KEY (stock_name, operation_day));",
    starter="-- Return stock_name and capital_gain_loss (sells minus buys)\nSELECT ",
    hints=["You do not need to match each buy with its sell: the total is simply sells minus buys.",
           "Treat a buy price as negative and a sell price as positive.",
           "SUM(CASE WHEN operation = 'Sell' THEN price ELSE -price END) ... GROUP BY stock_name."],
    examples=[{"Stocks": [["Leetcode", "Buy", 1, 1000], ["Corona Masks", "Buy", 2, 10], ["Leetcode", "Sell", 5, 9000], ["Handbags", "Buy", 17, 30000],
                          ["Corona Masks", "Sell", 3, 1010], ["Corona Masks", "Buy", 4, 1000], ["Corona Masks", "Sell", 5, 500], ["Corona Masks", "Buy", 6, 1000],
                          ["Handbags", "Sell", 29, 7000], ["Corona Masks", "Sell", 10, 10000]]}],
    edge=[{"Stocks": []}, {"Stocks": [["A", "Buy", 1, 5], ["A", "Sell", 2, 5]]}, {"Stocks": [["A", "Buy", 1, 50], ["A", "Sell", 2, 10]]}],
    gen=gen1393, oracle=oracle1393,
    solutions=[
        sol("Signed sum per stock", "O(n)", "O(s)", "Give sells a plus sign and buys a minus sign, then add per stock.",
            "SELECT stock_name,\n       SUM(CASE WHEN operation = 'Sell' THEN price ELSE -price END) AS capital_gain_loss\nFROM Stocks\nGROUP BY stock_name;"),
        sol("Sell total minus buy total", "O(n)", "O(s)", "Total the sells and the buys in two grouped subqueries and subtract.",
            "SELECT s.stock_name, s.total - b.total AS capital_gain_loss\nFROM (SELECT stock_name, SUM(price) AS total FROM Stocks WHERE operation = 'Sell' GROUP BY stock_name) s\nJOIN (SELECT stock_name, SUM(price) AS total FROM Stocks WHERE operation = 'Buy' GROUP BY stock_name) b\n  ON b.stock_name = s.stock_name;"),
    ],
)


# ------------------------------------------------------------------ 1308 Running Total for Different Genders
def gen1308(rng):
    rows = []
    for g in ("F", "M"):
        days = sorted(rng.sample(range(1, 15), rng.randint(0, 5)))
        for dd in days:
            rows.append([pick(rng, NAMES), g, day("2020-06-01", dd), rng.randint(1, 20)])
    rng.shuffle(rows)
    return {"Scores": rows}


def oracle1308(d):
    out, run = [], {}
    for name, g, dt, pts in sorted(d["Scores"], key=lambda r: (r[1], r[2])):
        run[g] = run.get(g, 0) + pts
        out.append([g, dt, run[g]])
    return out


P1308 = sql_spec(
    slug="1308-running-total-for-different-genders", number=1308, title="Running Total for Different Genders", difficulty="Medium",
    tags=["sql", "window", "aggregate"], url=LEETCODE % "running-total-for-different-genders", ordered=True,
    desc="<p>Players of a two-team tournament score points on match days, stored one row per team gender and day in the <code>Scores</code> table. The gender is <code>F</code> or <code>M</code>, and a gender has at most one row per day.</p>"
         "<p>For each gender, show the <b>running total</b>: on every day, the points scored by that gender up to and including that day. Return <code>gender</code>, <code>day</code> and <code>total</code>, sorted by gender and then day.</p>",
    schema="CREATE TABLE Scores (player_name TEXT, gender TEXT, day TEXT, score_points INTEGER, PRIMARY KEY (gender, day));",
    starter="-- Return gender, day and total (running sum of score_points within the gender), sorted by gender then day\nSELECT ",
    hints=["A running total adds up every earlier row of the same group plus the current one.",
           "Window functions can do this: SUM(...) OVER (PARTITION BY gender ORDER BY day).",
           "The default frame of an ordered SUM OVER already runs from the first row to the current one."],
    examples=[{"Scores": [["Aron", "F", "2020-01-01", 17], ["Alice", "F", "2020-01-07", 23], ["Bajrang", "M", "2019-12-25", 7], ["Khali", "M", "2019-12-30", 11],
                          ["Slaman", "M", "2019-12-31", 13], ["Joe", "M", "2020-01-07", 3], ["Jose", "M", "2019-12-18", 2], ["Priya", "F", "2019-12-31", 23],
                          ["Priyanka", "F", "2019-12-30", 17]]}],
    edge=[{"Scores": []}, {"Scores": [["Z", "M", "2020-01-01", 5]]}, {"Scores": [["A", "F", "2020-01-02", 4], ["B", "F", "2020-01-01", 6], ["C", "M", "2020-01-01", 1]]}],
    gen=gen1308, oracle=oracle1308,
    solutions=[
        sol("SUM window per gender", "O(n log n)", "O(n)", "SUM OVER partitioned by gender and ordered by day gives the running total directly.",
            "SELECT gender, day,\n       SUM(score_points) OVER (PARTITION BY gender ORDER BY day) AS total\nFROM Scores\nORDER BY gender, day;"),
        sol("Correlated subquery", "O(n^2)", "O(1)", "For each row, add every row of the same gender whose day is not later.",
            "SELECT s.gender, s.day,\n       (SELECT SUM(t.score_points) FROM Scores t WHERE t.gender = s.gender AND t.day <= s.day) AS total\nFROM Scores s\nORDER BY s.gender, s.day;"),
    ],
)


# ------------------------------------------------------------------ 1164 Product Price at a Given Date
def gen1164(rng):
    rows = []
    for pid in range(1, rng.randint(2, 5) + 1):
        for dd in rng.sample(range(0, 30), rng.randint(1, 4)):
            rows.append([pid, rng.randint(1, 40) * 5, day("2019-08-01", dd)])
    return {"Products": rows}


def oracle1164(d):
    ids = sorted({r[0] for r in d["Products"]})
    out = []
    for pid in ids:
        before = sorted((r[2], r[1]) for r in d["Products"] if r[0] == pid and r[2] <= "2019-08-16")
        out.append([pid, before[-1][1] if before else 10])
    return out


P1164 = sql_spec(
    slug="1164-product-price-at-a-given-date", number=1164, title="Product Price at a Given Date", difficulty="Medium",
    tags=["sql", "date", "subquery", "cte", "window"], url=LEETCODE % "product-price-at-a-given-date",
    desc="<p>The <code>Products</code> table logs every price change: from <code>change_date</code> onwards the product costs <code>new_price</code>, until the next change. A product's price before its first change was <b>10</b>.</p>"
         "<p>Find the price of <b>every</b> product on <code>2019-08-16</code>. Return <code>product_id</code> and <code>price</code>. Products whose first change happens after that date still have to appear, with the price 10. Row order does not matter.</p>",
    schema="CREATE TABLE Products (product_id INTEGER, new_price INTEGER, change_date TEXT, PRIMARY KEY (product_id, change_date));",
    starter="-- Return product_id and price on 2019-08-16 (10 if the first change is later)\nSELECT ",
    hints=["For one product, the right price is the one from its latest change on or before 2019-08-16.",
           "Handle the products with no change before that date separately, or give them a default of 10 with COALESCE.",
           "Take the distinct product ids, then look up the newest earlier change with a correlated subquery ordered by change_date DESC LIMIT 1."],
    examples=[{"Products": [[1, 20, "2019-08-14"], [2, 50, "2019-08-14"], [1, 30, "2019-08-15"], [1, 35, "2019-08-16"], [2, 65, "2019-08-17"], [3, 20, "2019-08-18"]]}],
    edge=[{"Products": []}, {"Products": [[1, 99, "2019-08-17"]]}, {"Products": [[1, 7, "2019-08-16"]]}, {"Products": [[1, 5, "2019-01-01"], [1, 9, "2019-12-31"]]}],
    gen=gen1164, oracle=oracle1164,
    solutions=[
        sol("Latest change per product (subquery)", "O(n^2)", "O(1)", "For every product id, fetch the newest price change on or before the date; COALESCE supplies 10 when there is none.",
            "SELECT p.product_id,\n       COALESCE((SELECT x.new_price FROM Products x\n                 WHERE x.product_id = p.product_id AND x.change_date <= '2019-08-16'\n                 ORDER BY x.change_date DESC LIMIT 1), 10) AS price\nFROM (SELECT DISTINCT product_id FROM Products) p;"),
        sol("Window ranking + left join", "O(n log n)", "O(n)", "Rank each product's qualifying changes newest first, keep rank 1, and left join back onto all products.",
            "WITH r AS (\n  SELECT product_id, new_price,\n         ROW_NUMBER() OVER (PARTITION BY product_id ORDER BY change_date DESC) AS rn\n  FROM Products\n  WHERE change_date <= '2019-08-16'\n)\nSELECT p.product_id, COALESCE(r.new_price, 10) AS price\nFROM (SELECT DISTINCT product_id FROM Products) p\nLEFT JOIN r ON r.product_id = p.product_id AND r.rn = 1;"),
    ],
)


# ------------------------------------------------------------------ 1174 Immediate Food Delivery II
def gen1174(rng):
    rows, k = [], 1
    for c in range(1, rng.randint(1, 6) + 1):
        days = sorted(rng.sample(range(0, 20), rng.randint(1, 3)))
        for dd in days:
            order = day("2019-08-01", dd)
            pref = order if rng.random() < 0.5 else day(order, rng.randint(1, 3))
            rows.append([k, c, order, pref])
            k += 1
    rng.shuffle(rows)
    return {"Delivery": rows}


def oracle1174(d):
    first = {}
    for _id, c, od, pd in d["Delivery"]:
        if c not in first or od < first[c][0]:
            first[c] = (od, pd)
    t = len(first)
    x = sum(1 for od, pd in first.values() if od == pd)
    return [[half_up(Fraction(100 * x, t))]] if t else []


P1174 = sql_spec(
    slug="1174-immediate-food-delivery-ii", number=1174, title="Immediate Food Delivery II", difficulty="Medium",
    tags=["sql", "subquery", "window", "aggregate"], url=LEETCODE % "immediate-food-delivery-ii",
    desc="<p>The <code>Delivery</code> table holds food orders. Each customer states a preferred delivery date, and an order is called <b>immediate</b> when that date equals the day the order was placed. A customer's <b>first order</b> is the one with their earliest <code>order_date</code> (no customer has two orders on their first day).</p>"
         "<p>Among all customers, what percentage have an immediate first order? Return one row with a single column <code>immediate_percentage</code>, rounded to 2 decimals. The table always contains at least one order.</p>",
    schema="CREATE TABLE Delivery (delivery_id INTEGER PRIMARY KEY, customer_id INTEGER, order_date TEXT, customer_pref_delivery_date TEXT);",
    starter="-- Return immediate_percentage: share of customers whose FIRST order is immediate, rounded to 2 decimals\nSELECT ",
    hints=["First reduce the table to one row per customer: that customer's earliest order.",
           "Compare order_date with customer_pref_delivery_date on those rows; a true comparison is 1 and a false one is 0 in SQLite.",
           "Average the 0/1 flag over the first-order rows, multiply by 100 and ROUND to 2 places."],
    examples=[{"Delivery": [[1, 1, "2019-08-01", "2019-08-02"], [2, 2, "2019-08-02", "2019-08-02"], [3, 1, "2019-08-11", "2019-08-12"], [4, 3, "2019-08-24", "2019-08-24"],
                            [5, 3, "2019-08-21", "2019-08-22"], [6, 2, "2019-08-11", "2019-08-13"], [7, 4, "2019-08-09", "2019-08-09"]]}],
    edge=[{"Delivery": [[1, 1, "2020-01-01", "2020-01-01"]]}, {"Delivery": [[1, 1, "2020-01-01", "2020-01-03"]]},
          {"Delivery": [[1, 1, "2020-01-05", "2020-01-05"], [2, 1, "2020-01-01", "2020-01-02"], [3, 2, "2020-01-01", "2020-01-01"]]}],
    gen=gen1174, oracle=oracle1174,
    solutions=[
        sol("Earliest-date subquery", "O(n)", "O(n)", "Keep each customer's row whose order_date equals their minimum, then average the immediate flag.",
            "SELECT ROUND(100.0 * AVG(order_date = customer_pref_delivery_date), 2) AS immediate_percentage\nFROM Delivery\nWHERE (customer_id, order_date) IN (SELECT customer_id, MIN(order_date) FROM Delivery GROUP BY customer_id);"),
        sol("ROW_NUMBER per customer", "O(n log n)", "O(n)", "Number each customer's orders by date and use only number 1.",
            "WITH r AS (\n  SELECT order_date, customer_pref_delivery_date,\n         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date) AS rn\n  FROM Delivery\n)\nSELECT ROUND(100.0 * SUM(CASE WHEN order_date = customer_pref_delivery_date THEN 1 ELSE 0 END) / COUNT(*), 2) AS immediate_percentage\nFROM r\nWHERE rn = 1;"),
    ],
)


# ------------------------------------------------------------------ 1341 Movie Rating
def gen1341(rng):
    users = [[i + 1, n] for i, n in enumerate(rng.sample(NAMES, rng.randint(2, 4)))]
    movies = [[i + 1, t] for i, t in enumerate(rng.sample(["Atlas", "Birdcage", "Cosmos", "Drift", "Ember", "Fable"], rng.randint(2, 4)))]
    rows = []
    for m in movies:
        for u in users:
            if rng.random() < 0.7:
                rows.append([m[0], u[0], rng.randint(1, 5), day("2020-01-20", rng.randint(0, 45))])
    return {"Movies": movies, "Users": users, "MovieRating": rows}


def oracle1341(d):
    cnt = {}
    for m, u, r, dt in d["MovieRating"]:
        cnt[u] = cnt.get(u, 0) + 1
    name = {u: n for u, n in d["Users"]}
    title = {m: t for m, t in d["Movies"]}
    out = []
    if cnt:
        out.append([min(name[u] for u, c in cnt.items() if c == max(cnt.values()))])
    feb = {}
    for m, u, r, dt in d["MovieRating"]:
        if "2020-02-01" <= dt <= "2020-02-29":
            feb.setdefault(m, []).append(r)
    if feb:
        avg = {m: Fraction(sum(v), len(v)) for m, v in feb.items()}
        best = max(avg.values())
        out.append([min(title[m] for m, a in avg.items() if a == best)])
    return out


P1341 = sql_spec(
    slug="1341-movie-rating", number=1341, title="Movie Rating", difficulty="Medium", tags=["sql", "join", "group-by", "set-ops"],
    url=LEETCODE % "movie-rating", ordered=True,
    desc="<p>A film club stores its members in <code>Users</code>, its films in <code>Movies</code>, and every rating in <code>MovieRating</code> (who rated which film, with what score from 1 to 5, and on which date).</p>"
         "<p>Produce a single column <code>results</code> with up to two rows, in this order: first, the <b>name of the member who rated the most films</b>; second, the <b>title of the film with the highest average rating during February 2020</b> (dates from <code>2020-02-01</code> to <code>2020-02-29</code>). Break ties in either case by choosing the name or title that comes first alphabetically. If nothing qualifies for a part, leave that row out.</p>",
    schema="CREATE TABLE Movies (movie_id INTEGER PRIMARY KEY, title TEXT);\nCREATE TABLE Users (user_id INTEGER PRIMARY KEY, name TEXT);\nCREATE TABLE MovieRating (movie_id INTEGER, user_id INTEGER, rating INTEGER, created_at TEXT, PRIMARY KEY (movie_id, user_id));",
    starter="-- Return one column 'results': the most active rater, then the best February-2020 film\nSELECT ",
    hints=["There are two independent questions; answer each with its own query and stack them with UNION ALL.",
           "Each part needs ORDER BY ... LIMIT 1. In SQLite, wrap each part in a subquery (SELECT ... FROM (SELECT ... LIMIT 1)) so UNION ALL accepts it.",
           "Order the first part by COUNT(*) DESC, name; the second by AVG(rating) DESC, title, filtering created_at to February."],
    examples=[{"Movies": [[1, "Avengers"], [2, "Frozen 2"], [3, "Joker"]], "Users": [[1, "Daniel"], [2, "Monica"], [3, "Maria"], [4, "James"]],
               "MovieRating": [[1, 1, 3, "2020-01-12"], [1, 2, 4, "2020-02-11"], [1, 3, 2, "2020-02-12"], [1, 4, 1, "2020-01-01"], [2, 1, 5, "2020-02-17"],
                               [2, 2, 2, "2020-02-01"], [2, 3, 2, "2020-03-01"], [3, 1, 3, "2020-02-22"], [3, 2, 4, "2020-02-25"]]}],
    edge=[{"Movies": [], "Users": [], "MovieRating": []},
          {"Movies": [[1, "Solo"]], "Users": [[1, "Zed"]], "MovieRating": [[1, 1, 5, "2020-03-05"]]},
          {"Movies": [[1, "B"], [2, "A"]], "Users": [[1, "Y"], [2, "X"]], "MovieRating": [[1, 1, 4, "2020-02-02"], [2, 1, 4, "2020-02-03"], [1, 2, 4, "2020-02-29"], [2, 2, 4, "2020-02-01"]]}],
    gen=gen1341, oracle=oracle1341,
    solutions=[
        sol("Two ranked subqueries with UNION ALL", "O(n log n)", "O(n)", "The top rater and the top February film are separate questions. Each takes the first row of its own ordering; UNION ALL stacks them.",
            "SELECT name AS results FROM (\n  SELECT u.name\n  FROM MovieRating r JOIN Users u ON u.user_id = r.user_id\n  GROUP BY u.user_id, u.name\n  ORDER BY COUNT(*) DESC, u.name\n  LIMIT 1\n)\nUNION ALL\nSELECT title FROM (\n  SELECT m.title\n  FROM MovieRating r JOIN Movies m ON m.movie_id = r.movie_id\n  WHERE r.created_at BETWEEN '2020-02-01' AND '2020-02-29'\n  GROUP BY m.movie_id, m.title\n  ORDER BY AVG(r.rating) DESC, m.title\n  LIMIT 1\n);"),
        sol("CTEs with ROW_NUMBER", "O(n log n)", "O(n)", "Compute per-user counts and per-film averages in CTEs, number them by the required ordering and keep number 1.",
            "WITH ur AS (\n  SELECT u.name, ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, u.name) AS rn\n  FROM MovieRating r JOIN Users u ON u.user_id = r.user_id\n  GROUP BY u.user_id, u.name\n),\nfr AS (\n  SELECT m.title, ROW_NUMBER() OVER (ORDER BY AVG(r.rating) DESC, m.title) AS rn\n  FROM MovieRating r JOIN Movies m ON m.movie_id = r.movie_id\n  WHERE r.created_at BETWEEN '2020-02-01' AND '2020-02-29'\n  GROUP BY m.movie_id, m.title\n)\nSELECT name AS results FROM ur WHERE rn = 1\nUNION ALL\nSELECT title FROM fr WHERE rn = 1;"),
    ],
)


# ------------------------------------------------------------------ 2066 Account Balance
def gen2066(rng):
    rows, tid = [], 1
    for acc in range(1, rng.randint(1, 4) + 1):
        bal = 0
        for dd in sorted(rng.sample(range(1, 25), rng.randint(1, 5))):
            if bal > 0 and rng.random() < 0.4:
                amt = rng.randint(1, bal)
                rows.append([tid, acc, "Withdraw", amt, day("2021-03-01", dd)])
                bal -= amt
            else:
                amt = rng.randint(1, 100)
                rows.append([tid, acc, "Deposit", amt, day("2021-03-01", dd)])
                bal += amt
            tid += 1
    rng.shuffle(rows)
    return {"Transactions": rows}


def oracle2066(d):
    out, bal = [], {}
    for _t, acc, typ, amt, dt in sorted(d["Transactions"], key=lambda r: (r[1], r[4])):
        bal[acc] = bal.get(acc, 0) + (amt if typ == "Deposit" else -amt)
        out.append([acc, dt, bal[acc]])
    return out


P2066 = sql_spec(
    slug="2066-account-balance", number=2066, title="Account Balance", difficulty="Medium", tags=["sql", "window", "aggregate"],
    url=LEETCODE % "account-balance", ordered=True,
    desc="<p>Bank accounts start at zero. The <code>Transactions</code> table lists each <code>Deposit</code> or <code>Withdraw</code> with its amount and day; an account has at most one transaction per day, and a balance never drops below zero.</p>"
         "<p>After every transaction, show the account's balance. Return <code>account_id</code>, <code>day</code> and <code>balance</code>, sorted by account and then day.</p>",
    schema="CREATE TABLE Transactions (transaction_id INTEGER PRIMARY KEY, account_id INTEGER, type TEXT, amount INTEGER, day TEXT);",
    starter="-- Return account_id, day and balance after that day's transaction, sorted by account_id then day\nSELECT ",
    hints=["A balance is a running total in which withdrawals count as negative amounts.",
           "Turn each row into a signed amount first with CASE WHEN type = 'Deposit' THEN amount ELSE -amount END.",
           "SUM(signed amount) OVER (PARTITION BY account_id ORDER BY day) gives the balance after each day."],
    examples=[{"Transactions": [[1, 1, "Deposit", 500, "2021-11-09"], [2, 1, "Deposit", 400, "2021-11-11"], [3, 1, "Withdraw", 200, "2021-11-12"],
                                [4, 2, "Deposit", 150, "2021-11-10"], [5, 2, "Withdraw", 150, "2021-11-13"]]}],
    edge=[{"Transactions": []}, {"Transactions": [[1, 7, "Deposit", 1, "2021-01-01"]]},
          {"Transactions": [[1, 1, "Deposit", 10, "2021-01-02"], [2, 1, "Withdraw", 10, "2021-01-03"], [3, 1, "Deposit", 5, "2021-01-04"]]}],
    gen=gen2066, oracle=oracle2066,
    solutions=[
        sol("Signed amount + SUM window", "O(n log n)", "O(n)", "Deposits add and withdrawals subtract; a window SUM per account in day order is the balance.",
            "SELECT account_id, day,\n       SUM(CASE WHEN type = 'Deposit' THEN amount ELSE -amount END)\n         OVER (PARTITION BY account_id ORDER BY day) AS balance\nFROM Transactions\nORDER BY account_id, day;"),
        sol("Correlated subquery", "O(n^2)", "O(1)", "Sum the signed amounts of every transaction of the account up to this day.",
            "SELECT t.account_id, t.day,\n       (SELECT SUM(CASE WHEN x.type = 'Deposit' THEN x.amount ELSE -x.amount END)\n        FROM Transactions x WHERE x.account_id = t.account_id AND x.day <= t.day) AS balance\nFROM Transactions t\nORDER BY t.account_id, t.day;"),
    ],
)


# ------------------------------------------------------------------ 1158 Market Analysis I
def gen1158(rng):
    users = [[i, day("2017-01-01", rng.randint(0, 900))] for i in range(1, rng.randint(1, 6) + 1)]
    orders = []
    for k in range(1, rng.randint(0, 12) + 1):
        orders.append([k, day("2018-06-01", rng.randint(0, 800)), rng.randint(1, 4), rng.choice(users)[0], rng.randint(1, 4)])
    return {"Users": users, "Orders": orders}


def oracle1158(d):
    return [[u, j, sum(1 for o in d["Orders"] if o[3] == u and o[1][:4] == "2019")] for u, j in d["Users"]]


P1158 = sql_spec(
    slug="1158-market-analysis-i", number=1158, title="Market Analysis I", difficulty="Medium", tags=["sql", "join", "group-by", "date"],
    url=LEETCODE % "market-analysis-i",
    desc="<p>An online market keeps its members in <code>Users</code> and every purchase in <code>Orders</code> (the member who bought is <code>buyer_id</code>).</p>"
         "<p>For <b>every</b> member, report how many orders they placed as a buyer during the year 2019. Members who bought nothing in 2019 must still appear, with 0. Return <code>buyer_id</code>, <code>join_date</code> and <code>orders_in_2019</code>. Row order does not matter.</p>",
    schema="CREATE TABLE Users (user_id INTEGER PRIMARY KEY, join_date TEXT);\nCREATE TABLE Orders (order_id INTEGER PRIMARY KEY, order_date TEXT, item_id INTEGER, buyer_id INTEGER, seller_id INTEGER);",
    starter="-- Return buyer_id, join_date and orders_in_2019 for every user (0 when none)\nSELECT ",
    hints=["Start from Users so that members without orders stay in the result.",
           "If you LEFT JOIN Orders and filter the year in WHERE, members without 2019 orders disappear. Where should the date condition go?",
           "Put the 2019 condition in the ON clause (or a subquery) and COUNT(o.order_id) so unmatched rows count as 0."],
    examples=[{"Users": [[1, "2018-01-01"], [2, "2018-02-09"], [3, "2018-01-19"], [4, "2018-05-21"]],
               "Orders": [[1, "2019-08-01", 4, 1, 2], [2, "2018-08-02", 2, 1, 3], [3, "2019-08-03", 3, 2, 3], [4, "2018-08-04", 1, 4, 2], [5, "2018-08-04", 1, 3, 4], [6, "2019-08-05", 2, 2, 4]]}],
    edge=[{"Users": [[1, "2019-01-01"]], "Orders": []}, {"Users": [[1, "2019-01-01"]], "Orders": [[1, "2019-12-31", 1, 1, 2], [2, "2020-01-01", 1, 1, 2], [3, "2018-12-31", 1, 1, 2]]},
          {"Users": [[1, "2018-01-01"], [2, "2018-01-02"]], "Orders": [[1, "2019-03-03", 1, 2, 1]]}],
    gen=gen1158, oracle=oracle1158,
    solutions=[
        sol("LEFT JOIN with the year in ON", "O(n)", "O(u)", "Keeping the date test in the ON clause means members without 2019 orders still produce a row with no match, which COUNT turns into 0.",
            "SELECT u.user_id AS buyer_id, u.join_date, COUNT(o.order_id) AS orders_in_2019\nFROM Users u\nLEFT JOIN Orders o\n  ON o.buyer_id = u.user_id AND o.order_date BETWEEN '2019-01-01' AND '2019-12-31'\nGROUP BY u.user_id, u.join_date;"),
        sol("Correlated count", "O(u*n)", "O(1)", "Count the matching 2019 orders for each member in a scalar subquery.",
            "SELECT u.user_id AS buyer_id, u.join_date,\n       (SELECT COUNT(*) FROM Orders o WHERE o.buyer_id = u.user_id AND o.order_date >= '2019-01-01' AND o.order_date < '2020-01-01') AS orders_in_2019\nFROM Users u;"),
    ],
)


# ------------------------------------------------------------------ 1251 Average Selling Price
def gen1251(rng):
    prices, sold = [], []
    for pid in range(1, rng.randint(1, 4) + 1):
        start, periods = 0, []
        for _ in range(rng.randint(1, 3)):
            ln = rng.randint(3, 12)
            periods.append((start, start + ln - 1, rng.randint(1, 20) * 5))
            prices.append([pid, day("2019-02-01", start), day("2019-02-01", start + ln - 1), periods[-1][2]])
            start += ln
        for _ in range(rng.randint(0, 3)):
            a, b, _p = rng.choice(periods)
            sold.append([pid, day("2019-02-01", rng.randint(a, b)), rng.randint(1, 60)])
    return {"Prices": prices, "UnitsSold": sold}


def oracle1251(d):
    out = []
    for pid in sorted({r[0] for r in d["Prices"]}):
        tot = units = 0
        for p, dt, u in d["UnitsSold"]:
            if p != pid:
                continue
            for q, s, e, price in d["Prices"]:
                if q == pid and s <= dt <= e:
                    tot += price * u
                    units += u
        out.append([pid, half_up(Fraction(tot, units)) if units else 0])
    return out


P1251 = sql_spec(
    slug="1251-average-selling-price", number=1251, title="Average Selling Price", difficulty="Easy", tags=["sql", "join", "group-by", "aggregate", "date"],
    url=LEETCODE % "average-selling-price",
    desc="<p>A shop changes prices over time. <code>Prices</code> lists, for each product, date ranges (both ends inclusive, never overlapping for the same product) and the unit price that applied during each range. <code>UnitsSold</code> records how many units of a product were sold on a given date; every sale falls inside one of that product's price ranges.</p>"
         "<p>For each product, compute the <b>average selling price</b>: total revenue (units times the price valid on the sale date) divided by total units sold, rounded to 2 decimals. A product that sold nothing has average price 0. Return <code>product_id</code> and <code>average_price</code>. Row order does not matter.</p>",
    schema="CREATE TABLE Prices (product_id INTEGER, start_date TEXT, end_date TEXT, price INTEGER, PRIMARY KEY (product_id, start_date));\nCREATE TABLE UnitsSold (product_id INTEGER, purchase_date TEXT, units INTEGER);",
    starter="-- Return product_id and average_price (0 if nothing sold), rounded to 2 decimals\nSELECT ",
    hints=["Join each sale to the price range that contains its date: product ids equal and purchase_date BETWEEN start_date AND end_date.",
           "Products without sales must survive the join, so start from Prices (or a product list) and LEFT JOIN UnitsSold.",
           "ROUND(SUM(price * units) * 1.0 / SUM(units), 2), wrapped in IFNULL(..., 0) for the no-sales case."],
    examples=[{"Prices": [[1, "2019-02-17", "2019-02-28", 5], [1, "2019-03-01", "2019-03-22", 20], [2, "2019-02-01", "2019-02-20", 15], [2, "2019-02-21", "2019-03-31", 30]],
               "UnitsSold": [[1, "2019-02-25", 100], [1, "2019-03-01", 15], [2, "2019-02-10", 200], [2, "2019-03-22", 30]]}],
    edge=[{"Prices": [[1, "2019-01-01", "2019-12-31", 9]], "UnitsSold": []}, {"Prices": [[1, "2019-01-01", "2019-12-31", 9]], "UnitsSold": [[1, "2019-06-01", 1]]},
          {"Prices": [[1, "2019-01-01", "2019-01-05", 10], [1, "2019-01-06", "2019-01-10", 20]], "UnitsSold": [[1, "2019-01-05", 1], [1, "2019-01-06", 3]]}],
    gen=gen1251, oracle=oracle1251,
    solutions=[
        sol("LEFT JOIN on the date range", "O(p*s)", "O(p)", "Match each sale to its price range with BETWEEN; IFNULL gives 0 for products with no sales.",
            "SELECT p.product_id,\n       IFNULL(ROUND(1.0 * SUM(p.price * u.units) / SUM(u.units), 2), 0) AS average_price\nFROM Prices p\nLEFT JOIN UnitsSold u\n  ON u.product_id = p.product_id AND u.purchase_date BETWEEN p.start_date AND p.end_date\nGROUP BY p.product_id;"),
        sol("Revenue per sale then aggregate", "O(p*s)", "O(s)", "Compute the revenue of each sale in a CTE, then total revenue and units per product, with a default for products that have none.",
            "WITH rev AS (\n  SELECT u.product_id, u.units, u.units * p.price AS amount\n  FROM UnitsSold u\n  JOIN Prices p ON p.product_id = u.product_id AND u.purchase_date BETWEEN p.start_date AND p.end_date\n)\nSELECT ids.product_id,\n       COALESCE(ROUND(1.0 * (SELECT SUM(amount) FROM rev WHERE rev.product_id = ids.product_id)\n                          / (SELECT SUM(units) FROM rev WHERE rev.product_id = ids.product_id), 2), 0) AS average_price\nFROM (SELECT DISTINCT product_id FROM Prices) ids;"),
    ],
)


# ------------------------------------------------------------------ 1264 Page Recommendations
def gen1264(rng):
    fr = set()
    for _ in range(rng.randint(1, 8)):
        a, b = rng.sample(range(1, 7), 2)
        fr.add((min(a, b), max(a, b)))
    friends = [list(p) if rng.random() < 0.5 else [p[1], p[0]] for p in sorted(fr)]
    likes = sorted({(rng.randint(1, 6), rng.randint(101, 108)) for _ in range(rng.randint(0, 14))})
    return {"Friendship": friends, "Likes": [list(x) for x in likes]}


def oracle1264(d):
    fs = set()
    for a, b in d["Friendship"]:
        if a == 1:
            fs.add(b)
        if b == 1:
            fs.add(a)
    mine = {p for u, p in d["Likes"] if u == 1}
    return [[p] for p in sorted({p for u, p in d["Likes"] if u in fs} - mine)]


P1264 = sql_spec(
    slug="1264-page-recommendations", number=1264, title="Page Recommendations", difficulty="Medium", tags=["sql", "join", "subquery", "set-ops"],
    url=LEETCODE % "page-recommendations",
    desc="<p>A social network stores friendships in <code>Friendship</code> (each pair appears once, in either order, and friendship goes both ways) and the pages each user likes in <code>Likes</code>.</p>"
         "<p>Recommend pages to user <b>1</b>: every page that at least one of user 1's friends likes, <b>except</b> pages user 1 already likes. List each page once in a column named <code>recommended_page</code>. Row order does not matter.</p>",
    schema="CREATE TABLE Friendship (user1_id INTEGER, user2_id INTEGER, PRIMARY KEY (user1_id, user2_id));\nCREATE TABLE Likes (user_id INTEGER, page_id INTEGER, PRIMARY KEY (user_id, page_id));",
    starter="-- Return recommended_page: pages liked by friends of user 1 that user 1 does not like (each once)\nSELECT ",
    hints=["First build the list of user 1's friends. A pair can have user 1 on either side.",
           "UNION of (user2_id where user1_id = 1) and (user1_id where user2_id = 1) gives the friend ids.",
           "Select DISTINCT page_id from Likes for those friends, and remove pages user 1 likes with NOT IN or EXCEPT."],
    examples=[{"Friendship": [[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [2, 5], [6, 1]],
               "Likes": [[1, 88], [2, 23], [3, 24], [4, 56], [5, 11], [6, 33], [2, 77], [3, 77], [6, 88]]}],
    edge=[{"Friendship": [], "Likes": [[1, 5], [2, 6]]}, {"Friendship": [[1, 2]], "Likes": []}, {"Friendship": [[2, 1]], "Likes": [[2, 9], [1, 9], [2, 10]]},
          {"Friendship": [[2, 3]], "Likes": [[2, 50], [3, 51]]}],
    gen=gen1264, oracle=oracle1264,
    solutions=[
        sol("Friend list CTE + NOT IN", "O(n)", "O(n)", "Collect user 1's friends from both columns, gather their liked pages, and drop what user 1 already likes.",
            "WITH friends AS (\n  SELECT user2_id AS f FROM Friendship WHERE user1_id = 1\n  UNION\n  SELECT user1_id FROM Friendship WHERE user2_id = 1\n)\nSELECT DISTINCT page_id AS recommended_page\nFROM Likes\nWHERE user_id IN (SELECT f FROM friends)\n  AND page_id NOT IN (SELECT page_id FROM Likes WHERE user_id = 1);"),
        sol("EXCEPT", "O(n)", "O(n)", "Pages liked by friends, minus pages liked by user 1, using the EXCEPT set operator.",
            "SELECT page_id AS recommended_page\nFROM Likes\nWHERE user_id IN (SELECT user2_id FROM Friendship WHERE user1_id = 1\n                  UNION SELECT user1_id FROM Friendship WHERE user2_id = 1)\nEXCEPT\nSELECT page_id FROM Likes WHERE user_id = 1;"),
    ],
)


# ------------------------------------------------------------------ 1789 Primary Department for Each Employee
def gen1789(rng):
    rows = []
    for e in range(1, rng.randint(1, 7) + 1):
        depts = rng.sample(range(1, 6), rng.randint(1, 3))
        if len(depts) == 1:
            rows.append([e, depts[0], "Y" if rng.random() < 0.3 else "N"])
        else:
            main = rng.choice(depts)
            rows += [[e, dpt, "Y" if dpt == main else "N"] for dpt in depts]
    rng.shuffle(rows)
    return {"Employee": rows}


def oracle1789(d):
    by = {}
    for e, dpt, f in d["Employee"]:
        by.setdefault(e, []).append((dpt, f))
    return [[e, [dp for dp, f in v if f == "Y"][0] if len(v) > 1 else v[0][0]] for e, v in sorted(by.items())]


P1789 = sql_spec(
    slug="1789-primary-department-for-each-employee", number=1789, title="Primary Department for Each Employee", difficulty="Easy",
    tags=["sql", "group-by", "set-ops", "window"], url=LEETCODE % "primary-department-for-each-employee",
    desc="<p>An employee can work in several departments. The <code>Employee</code> table has one row per employee and department, plus <code>primary_flag</code>: <code>Y</code> marks the department the employee considers primary, <code>N</code> otherwise.</p>"
         "<p>An employee who belongs to <b>several</b> departments has exactly one row flagged <code>Y</code>. An employee who belongs to <b>just one</b> department has that single row, and its flag may be either <code>Y</code> or <code>N</code>, yet that department is still their primary one.</p>"
         "<p>Return <code>employee_id</code> and <code>department_id</code> of every employee's primary department. Row order does not matter.</p>",
    schema="CREATE TABLE Employee (employee_id INTEGER, department_id INTEGER, primary_flag TEXT, PRIMARY KEY (employee_id, department_id));",
    starter="-- Return employee_id and department_id of each employee's primary department\nSELECT ",
    hints=["Split the employees into two groups: the ones with a Y row, and the ones with only one department.",
           "Rows flagged 'Y' always qualify. Employees counted once (GROUP BY employee_id HAVING COUNT(*) = 1) qualify with their only row.",
           "Join the two parts with UNION, or use a window function that prefers the Y row (ORDER BY primary_flag DESC)."],
    examples=[{"Employee": [[1, 1, "N"], [2, 1, "Y"], [2, 2, "N"], [3, 3, "N"], [4, 2, "N"], [4, 3, "Y"], [4, 4, "N"]]}],
    edge=[{"Employee": []}, {"Employee": [[1, 9, "Y"]]}, {"Employee": [[1, 9, "N"]]}, {"Employee": [[1, 1, "N"], [1, 2, "Y"], [2, 5, "Y"], [2, 6, "N"]]}],
    gen=gen1789, oracle=oracle1789,
    solutions=[
        sol("UNION of the two cases", "O(n)", "O(n)", "Take every Y row, plus the only row of employees who have a single department.",
            "SELECT employee_id, department_id FROM Employee WHERE primary_flag = 'Y'\nUNION\nSELECT employee_id, department_id FROM Employee\nWHERE employee_id IN (SELECT employee_id FROM Employee GROUP BY employee_id HAVING COUNT(*) = 1);"),
        sol("ROW_NUMBER preferring Y", "O(n log n)", "O(n)", "Number each employee's rows with Y first; the first row is the primary one in both cases (a single row is always first).",
            "WITH r AS (\n  SELECT employee_id, department_id,\n         ROW_NUMBER() OVER (PARTITION BY employee_id ORDER BY primary_flag DESC) AS rn\n  FROM Employee\n)\nSELECT employee_id, department_id FROM r WHERE rn = 1;"),
    ],
)


PROBLEMS = [P1445, P1393, P1308, P1164, P1174, P1341, P2066, P1158, P1251, P1264, P1789]
