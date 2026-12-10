"""SQL sample pack (format reference for the other SQL packs)."""
import random
from sqllib import LEETCODE, NAMES, pick, sol, sql_spec


# ------------------------------------------------------------------ 175 Combine Two Tables
def gen175(rng):
    n = rng.randint(1, 8)
    people = [[i, pick(rng, NAMES), pick(rng, ["Smith", "Lee", "Khan", "Rossi"])] for i in range(1, n + 1)]
    addr = [[100 + i, p[0], pick(rng, ["Oslo", "Pune", "Lima", "Kyiv"]), pick(rng, ["NO", "IN", "PE", "UA"])] for i, p in enumerate(people) if rng.random() < 0.6]
    return {"Person": people, "Address": addr}


def oracle175(d):
    by = {a[1]: a for a in d["Address"]}
    return [[p[1], p[2], by[p[0]][2] if p[0] in by else None, by[p[0]][3] if p[0] in by else None] for p in d["Person"]]


P175 = sql_spec(
    slug="0175-combine-two-tables", number=175, title="Combine Two Tables", difficulty="Easy", tags=["sql", "join"],
    url=LEETCODE % "combine-two-tables",
    desc="<p>Every person must appear in the result, whether or not we know where they live. For each person report the first name, last name, city and country. If a person has no address row, show <code>NULL</code> for both city and country.</p>",
    schema="CREATE TABLE Person (personId INTEGER PRIMARY KEY, firstName TEXT, lastName TEXT);\nCREATE TABLE Address (addressId INTEGER PRIMARY KEY, personId INTEGER, city TEXT, country TEXT);",
    starter="-- Return firstName, lastName, city, country for every person\nSELECT ",
    hints=["An inner join drops people without an address. Which join keeps every row of the left table?", "Put Person on the left, join Address ON the personId, and select the four columns."],
    examples=[{"Person": [[1, "Wang", "Allen"], [2, "Alice", "Bob"]], "Address": [[1, 2, "New York City", "New York"]]}],
    edge=[{"Person": [[1, "A", "B"]], "Address": []}, {"Person": [[1, "A", "B"], [2, "C", "D"]], "Address": [[1, 1, "X", "Y"], [2, 2, "Z", "W"]]}],
    gen=gen175, oracle=oracle175,
    solutions=[sol("LEFT JOIN", "O(n+m)", "O(1)", "Start from Person and attach the matching Address; people with no match keep NULLs.", "SELECT p.firstName, p.lastName, a.city, a.country\nFROM Person p LEFT JOIN Address a ON a.personId = p.personId;")],
)


# ------------------------------------------------------------------ 196 Delete Duplicate Emails (DML)
def gen196(rng):
    n = rng.randint(1, 9)
    return {"Person": [[i, pick(rng, ["a@x.io", "b@x.io", "c@x.io", "d@x.io"])] for i in range(1, n + 1)]}


def oracle196(d):
    best = {}
    for i, e in d["Person"]:
        best[e] = min(best.get(e, i), i)
    return sorted([[i, e] for e, i in best.items()])


P196 = sql_spec(
    slug="0196-delete-duplicate-emails", number=196, title="Delete Duplicate Emails", difficulty="Easy", tags=["sql", "dml", "delete"],
    url=LEETCODE % "delete-duplicate-emails", verify="SELECT id, email FROM Person ORDER BY id",
    desc="<p>The <code>Person</code> table has repeated email addresses. Delete rows so that every email appears once, keeping the row with the <b>smallest id</b> for each email. Write a <code>DELETE</code> statement (you do not return rows yourself).</p>",
    schema="CREATE TABLE Person (id INTEGER PRIMARY KEY, email TEXT);",
    starter="-- Write a DELETE statement\nDELETE FROM Person WHERE ",
    hints=["A row is a duplicate when another row has the same email and a smaller id.", "DELETE FROM Person WHERE id NOT IN (SELECT MIN(id) ...)."],
    examples=[{"Person": [[1, "john@example.com"], [2, "bob@example.com"], [3, "john@example.com"]]}],
    edge=[{"Person": [[1, "a@x.io"]]}, {"Person": [[1, "a@x.io"], [2, "a@x.io"], [3, "a@x.io"]]}],
    gen=gen196, oracle=oracle196, ordered=True,
    solutions=[sol("NOT IN smallest id", "O(n)", "O(n)", "Keep only the minimum id of each email.", "DELETE FROM Person WHERE id NOT IN (SELECT MIN(id) FROM Person GROUP BY email);"),
               sol("Self join", "O(n^2)", "O(1)", "Delete a row if a twin with a smaller id exists.", "DELETE FROM Person WHERE EXISTS (SELECT 1 FROM Person q WHERE q.email = Person.email AND q.id < Person.id);")],
)
PROBLEMS = [P175, P196]
