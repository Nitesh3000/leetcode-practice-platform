# problem.json schema

Each problem is authored as a folder `<slug>/` containing `problem.json`. The server copies it into the problem database (`app/data/problems.db`) at startup; the app reads only from the database, and your code is saved there too (no `solution.py` is written).

Folder naming: LeetCode `0001-two-sum`; other platforms `<prefix>-<id>-<slug>`, prefixes:
`cf` Codeforces, `hr` HackerRank, `gfg` GeeksforGeeks, `cw` Codewars, `abc` AtCoder, `cu` Custom.

```jsonc
{
  "platform": "LeetCode",            // LeetCode | HackerRank | Codeforces | GeeksforGeeks | Codewars | AtCoder | Custom
  "number": 1,                        // int, or omit for platforms without numbers
  "code": "1",                        // display id, e.g. "4A" for Codeforces 4A
  "title": "Two Sum",
  "difficulty": "Easy",               // Easy | Medium | Hard
  "tags": ["array", "hash-table"],
  "url": "https://leetcode.com/problems/two-sum/",
  "style": "solution",                // solution | function | design | stdin
  "function": "twoSum",               // method (solution) or top-level function (function). Not used by design/stdin
  "statement": "<p>...</p><p><b>Example 1:</b></p><pre>Input: ...\nOutput: ...</pre><p><b>Constraints:</b></p><pre>...</pre>",
  "hints": ["gentle nudge", "bigger nudge", "almost the answer"],
  "starter": "class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:\n        pass\n",
  "arg_types": [null, null],          // per-parameter: null | "list_node" | "tree_node" | "list_node_list" | "list_node_cycle"  (see "Linked-list kinds" below)
  "return_type": null,                // null | "list_node" | "tree_node" | "list_node_pos"  (result converted back to plain JSON for comparing)
  "compare": "exact",                 // exact | unordered | unordered_nested   (stdin style: lines | tokens)
  "tests": [ ... ],                   // see below
  "solutions": [
    {"name": "Brute force", "time": "O(n^2)", "space": "O(1)",
     "explanation": "plain-language idea, 2-5 sentences", "code": "class Solution:\n ..."}
  ]
}
```

## Linked-list kinds

| kind | where | test JSON | what the runner does |
|---|---|---|---|
| `list_node` | arg | `[1,2,3]` | builds a `ListNode` chain, passes its head |
| `list_node_list` | arg | `[[1,4,5],[1,3,4],[]]` (list of lists) | builds one chain per inner list and passes a Python list of heads (`None` for an empty list), e.g. Merge k Sorted Lists |
| `list_node_cycle` | arg | `{"list":[3,2,0,-4],"pos":1}` | builds the chain, then points the tail at the node at index `pos` (`-1` or out of range = no cycle); passes the head. `pos` is not given to the function. The built nodes are remembered for `list_node_pos` (one cyclic arg per problem) |
| `graph_node` | arg | `[[2,4],[1,3],[2,4],[1,3]]` | adjacency list: entry `i` = neighbour values of the node with value `i+1` (values 1..n). Builds the connected graph from the global `Node` class and passes node 1 (`None` for `[]`). Originals are remembered to detect shared nodes |
| `random_list` | arg | `[[7,null],[13,0],[11,4]]` | `[[val, random_index_or_null], ...]`: builds a `Node` chain (`next`) with `random` pointers and passes the head (`None` for `[]`). Originals are remembered to detect shared nodes |
| `list_node` | return | `[1,2,3]` | result chain converted to a list |
| `list_node_pos` | return | `1` or `-1` | the returned node is converted to its index in the chain built by `list_node_cycle` (`-1` for `None` or any node not in that chain); `expected` is that index |
| `graph_node` | return | `[[2,4],[1,3],[2,4],[1,3]]` | the returned graph converted to the same adjacency list (nodes ordered by `val`, neighbours sorted). If any returned node is one of the original input nodes the result is the string `SHARED_NODE: ...`, which fails the comparison |
| `random_list` | return | `[[7,null],[13,0]]` | the returned `next` chain converted to `[[val, random_index_or_null], ...]`; same `SHARED_NODE` rule for reused original nodes |

Example (Linked List Cycle II): `"arg_types": ["list_node_cycle"], "return_type": "list_node_pos"`, test `{"args": [{"list":[3,2,0,-4],"pos":1}], "expected": 1}`.
The debugger copes with cyclic lists (its node graph tracks visited nodes). Statements for these problems should say that the judge builds the cycle from the test's `{list,pos}` input.

## tests by style

solution / function:
```json
{"args": [[2,7,11,15], 9], "expected": [0,1], "example": true}
```
`args` = one JSON value per parameter. `expected` = returned value (linked lists/trees as lists, trees level order with null).
Optional `"check"`: Python expression evaluated with the parameter names (after the call, so in-place changes are visible),
`result`, `expected` and helpers `to_list`, `from_list`, `tree_to_list`, `tree_from_list`, `same`. Example (in-place problem):
`{"args": [[1,1,2]], "expected": 2, "check": "nums[:result] == [1, 2]"}`.
If a problem accepts any valid answer, omit `expected` and use only `check`.

design:
```json
{"ops": ["LRUCache","put","get"], "args": [[2],[1,1],[1]], "expected": [null,null,1], "example": true}
```

stdin (whole programs; `expected` is the exact expected stdout):
```json
{"input": "3\n1 2 3\n", "expected": "6\n", "example": true}
```

`example: true` marks tests that appear in the statement. Everything else is treated as a hidden test.

## SQL problems (`"style": "sql"`)

SQL problems run entirely in the browser (sql.js, SQLite compiled to WebAssembly), locally and when hosted, so no server ever executes a query.

```json
{
  "style": "sql",
  "title": "Combine Two Tables",
  "starter": "-- Write one SELECT query\nSELECT ",
  "verify": "",                       // optional: for INSERT/UPDATE/DELETE problems, a SELECT run after the learner's statements
  "tests": [{
    "setup": "CREATE TABLE ...;\nINSERT INTO ... VALUES ...;",
    "expected": {"columns": ["a", "b"], "rows": [[1, "x"]]},
    "ordered": false,                 // true when the row order must match
    "example": true
  }],
  "solutions": [{"name": "...", "time": "...", "space": "...", "explanation": "...", "code": "SELECT ..."}]
}
```

Custom tests: Input = the CREATE/INSERT statements, Expected = rows as JSON, e.g. `[[1, "a"], [2, "b"]]`.
Authoring: `tools/sqllib.py` (see `tools/seed_packSQL0.py`). Each reference query is checked against an independent Python oracle and then in sql.js:

    python3 tools/check_sql_pack.py tools/seed_packSQL1.py     # one pack
    python3 tools/build_seed.py && python3 tools/apply_lab.py  # rebuild all seeds (build_seed drops lab tags, so re-apply them)
    node tools/sqlcheck.js                                     # all SQL seeds through the browser engine

The debugger splits a query into stages (CTEs, FROM, each JOIN, WHERE, GROUP BY, aggregate, HAVING, DISTINCT, ORDER BY, LIMIT, set operations), shows the rows after every stage, animates removed/kept rows, grouping, re-sorting and new columns, and highlights the matching part of the query in the editor.
