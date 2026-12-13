"""Study notes shown on the Notes tab once a problem is solved.

Built from data the app already has: the user's accepted code, the reference solutions (name, time, space, idea) and the
problem's tags. Nothing here is written per problem. The time and space of the user's code are an estimate read from its
loops, sorting, recursion and containers (a heuristic, and the notes say so)."""
import ast
import re

# ---------------------------------------------------------------- complexity estimate
_ORDER = ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n^2)", "O(n^3)", "O(2^n)"]


def rank(text):
    """Position of a complexity string such as 'O(n log n)' in _ORDER (None when it cannot be read)."""
    t = (text or "").lower().replace(" ", "").replace("\u00b2", "^2").replace("\u00b3", "^3").replace("**", "^").replace("*", "")
    if not t:
        return None
    if re.search(r"2\^|n!|k\^|\bn\^n", t):
        return 6
    if "^3" in t:
        return 5
    if "^2" in t or re.search(r"nm|mn|n\u00b7m", t):
        return 4
    if re.search(r"[a-z)]log", t):
        return 3
    if "log" in t:
        return 1
    if re.fullmatch(r"o\(1\)", t):
        return 0
    return 2


def _fn_node(tree, name):
    best = None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            best = node
    return best


class _Est(ast.NodeVisitor):
    def __init__(self, fname):
        self.fname = fname
        self.depth = 0
        self.maxdepth = 0
        self.log_loops = 0
        self.sorts = False
        self.heap = False
        self.recursion = 0
        self.alloc = False
        self.reasons = []

    def _loop(self, node, halving=False):
        self.depth += 1
        self.maxdepth = max(self.maxdepth, self.depth)
        if halving:
            self.log_loops += 1
        self.generic_visit(node)
        self.depth -= 1

    def visit_For(self, node):
        self._loop(node)

    visit_AsyncFor = visit_For

    def visit_While(self, node):
        src = ast.unparse(node)
        halving = bool(re.search(r"(//=\s*2|>>=\s*1|/=\s*2|\bmid\b)", src)) and "lo" in src or bool(re.search(r"(//=\s*2|>>=\s*1)", src))
        self._loop(node, halving)

    def _comp(self, node):
        self.alloc = True
        self.depth += len(node.generators)
        self.maxdepth = max(self.maxdepth, self.depth)
        self.generic_visit(node)
        self.depth -= len(node.generators)

    visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = _comp

    def visit_Call(self, node):
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
        if name in ("sorted", "sort"):
            self.sorts = True
        if name in ("heappush", "heappop", "heapify", "nlargest", "nsmallest", "insort", "bisect_left", "bisect_right", "bisect"):
            self.heap = True
        if name == self.fname:
            self.recursion += 1
        if name in ("list", "dict", "set", "defaultdict", "Counter", "deque", "bytearray", "sorted"):
            self.alloc = True
        self.generic_visit(node)

    def visit_Assign(self, node):
        if isinstance(node.value, (ast.List, ast.Dict, ast.Set)):
            self.alloc = True
        self.generic_visit(node)


def estimate(code, fname):
    """(time, space, [reasons]) read from the code with simple rules. Returns None for code that does not parse."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None
    fn = _fn_node(tree, fname) if fname else None
    scope = fn if fn is not None else tree
    e = _Est(fname or "")
    # visit the function body only (not the signature)
    for stmt in (scope.body if hasattr(scope, "body") else []):
        e.visit(stmt)
    why = []
    d = e.maxdepth
    lin = max(0, d - e.log_loops)
    if e.recursion:
        time = "O(?)  (recursive: count the calls per level and the work per call)"
        space = "O(depth of recursion)" + (" plus the containers you build" if e.alloc else "")
        why.append("The function calls itself %d time%s, so the cost depends on how many branches each call makes and how deep it goes." % (e.recursion, "" if e.recursion == 1 else "s"))
        if e.recursion >= 2:
            why.append("Two or more recursive calls per level can grow exponentially unless results are cached (memoisation) or the branches shrink fast.")
        return time, space, why
    if lin == 0 and e.log_loops == 0:
        time = "O(n log n)" if e.sorts else "O(1)"
        if e.sorts:
            why.append("There is a sort and no loop around it, so the sort dominates.")
        else:
            why.append("No loops: the work does not grow with the input.")
    else:
        parts = []
        if lin:
            parts.append("n" if lin == 1 else "n^%d" % lin)
        if e.log_loops:
            parts.append("log n" if e.log_loops == 1 else "log^%d n" % e.log_loops)
        if e.sorts or e.heap:
            parts.append("log n")
            why.append("A sort, heap or binary-search call %s adds a log factor." % ("inside the loop" if lin else "after the loop"))
        time = "O(%s)" % " ".join(parts).replace("n log n log n", "n log n")
        if lin:
            why.append("Loops are nested %d deep, so about %s steps." % (lin, "n" if lin == 1 else "n^%d" % lin))
        if e.log_loops:
            why.append("A loop that halves its range each time runs about log n times.")
    space = "O(n)" if e.alloc else "O(1)"
    why.append("You build a list, dict, set or similar, so extra space grows with the input." if e.alloc else "No extra collections are built, so extra space stays constant.")
    return time, space, why


# ---------------------------------------------------------------- interview approach and follow ups
GENERIC_STEPS = [
    "Repeat the problem in your own words and ask about the input: size, ranges, duplicates, negatives, empty input, sorted or not, and what to return when there is no answer.",
    "Walk through one small example by hand, then one edge case, before you write anything.",
    "State the simplest correct approach first (often brute force) with its time and space. Interviewers want to see you can get to a correct answer.",
    "Find the repeated or wasted work in it, and say what data structure or idea removes it.",
    "Agree on the plan out loud, then code it with clear names. Talk through each part as you write it.",
    "Test with your example and your edge cases by tracing the code, then state the final time and space.",
]

TAGS = {
    "array": {
        "tips": ["Ask whether the array can be changed in place and whether order matters.", "Look for a pass that keeps a running value (sum, max, count) instead of re-scanning."],
        "fu": [("What if the array is sorted?", "Sorted input often allows two pointers or binary search, giving O(n) or O(log n) without extra space."),
               ("What if it does not fit in memory?", "Process it in a stream or in chunks and keep only running state, or sort externally and merge."),
               ("Can you do it in place with O(1) extra space?", "Use two indices (read and write), or swap elements while scanning, so no second array is needed.")],
    },
    "string": {
        "tips": ["Ask about the character set (lowercase letters, ASCII, Unicode) and case sensitivity.", "Strings are immutable in Python: building one with += in a loop is O(n^2); collect pieces in a list and join."],
        "fu": [("What if the alphabet is Unicode?", "A fixed array of 26 or 128 counts no longer works; use a dict, and be careful with normalisation and combining characters."),
               ("How would this change for a very long string?", "Prefer one pass with a rolling window or rolling hash, and avoid slicing, which copies.")],
    },
    "hash-table": {
        "tips": ["A hash map turns a search into a lookup: say what you store as the key and what as the value.", "Mention that average lookup is O(1) and the worst case is O(n) with many collisions."],
        "fu": [("What are the downsides of the hash map here?", "It uses O(n) extra memory, and keys must be hashable. If memory is tight, sorting plus two pointers can trade time for space."),
               ("What if there are many duplicates?", "Store counts or lists of indices as the value, and decide up front which one the answer needs.")],
    },
    "two-pointers": {
        "tips": ["Say why moving a pointer can never skip the answer; that argument is the proof of correctness.", "Most two-pointer solutions need sorted input or a structure that lets you decide which side to move."],
        "fu": [("What if the input is not sorted?", "Sort first (O(n log n)) if indices are not needed, or use a hash map instead."),
               ("Can it be extended to three values?", "Fix one value and run two pointers on the rest: O(n^2) overall.")],
    },
    "sliding-window": {
        "tips": ["Define exactly what the window holds and what makes it valid or invalid.", "Each element enters and leaves the window once, which is why the total is O(n) even with an inner while loop."],
        "fu": [("What changes if the window size is fixed?", "You slide by adding the new element and removing the old one; no shrinking loop is needed."),
               ("What if there are negative numbers?", "Shrinking a window based on a sum stops being monotonic; use prefix sums with a hash map, or a different technique.")],
    },
    "binary-search": {
        "tips": ["Say what is monotonic: the property that is false then true (or the reverse) across the search space.", "Be explicit about the loop invariant and the boundary updates (lo, hi, mid) to avoid off-by-one errors."],
        "fu": [("Can you binary search on the answer instead of an index?", "Yes when you can check 'is value x feasible?' quickly and feasibility is monotonic; the cost is O(check x log range)."),
               ("What about duplicates?", "Decide whether you want the first or last occurrence, and move the boundary so that you keep searching on that side.")],
    },
    "dynamic-programming": {
        "tips": ["State clearly: what does dp[i] (or dp[i][j]) mean, what is the base case, and how does a state depend on smaller states.", "Start with the recursive idea, add memoisation, then convert to a table if the interviewer wants it."],
        "fu": [("Can you reduce the space?", "If a row depends only on the previous row (or two values), keep just those: O(n) or O(1) instead of O(n*m)."),
               ("How would you return the actual answer, not just its value?", "Store a parent choice for each state and walk back from the final state, or rebuild by checking which transition produced the value."),
               ("What is the time complexity?", "Number of states times the work per state. Say both numbers.")],
    },
    "greedy": {
        "tips": ["Name the greedy rule, then justify it with an exchange argument: why swapping to the greedy choice never makes things worse.", "Have a counter-example ready for a tempting rule that fails; it shows you tested the idea."],
        "fu": [("Why does greedy work here but not for a similar problem?", "Greedy needs the optimal-substructure plus greedy-choice property. When a local best choice can block a better global one, use DP."),
               ("Can you prove it?", "Take any optimal solution, show you can swap its first choice for the greedy choice without getting worse, then repeat.")],
    },
    "backtracking": {
        "tips": ["Describe the decision tree: what is a choice, what is a valid partial state, when do you stop.", "Name the pruning you do; it is what separates a fast solution from a slow one."],
        "fu": [("What is the time complexity?", "Roughly the number of nodes in the decision tree: often O(b^d) or O(n!) or O(2^n), times the work to copy or check a result."),
               ("How can you prune more?", "Sort to stop early, skip duplicates at the same level, keep running counts (used sets) instead of rechecking, and bound by the best answer so far.")],
    },
    "depth-first-search": {
        "tips": ["Say what the recursion returns and what is passed down, and when to mark nodes visited.", "Mention recursion depth: deep inputs can hit Python's limit, so an explicit stack is the safer answer."],
        "fu": [("What if the graph or tree is very deep?", "Switch to an iterative DFS with your own stack to avoid a recursion error."),
               ("DFS or BFS, and why?", "DFS for exploring all paths or structure (components, cycles, order); BFS for shortest path in an unweighted graph.")],
    },
    "breadth-first-search": {
        "tips": ["Use BFS when you need the fewest steps in an unweighted graph; say that in one sentence.", "Mark nodes visited when you add them to the queue, not when you pop them, to avoid duplicates."],
        "fu": [("What about weighted edges?", "Use Dijkstra with a heap for non-negative weights, or Bellman-Ford if negative edges are possible."),
               ("How would you return the path itself?", "Store the parent of each node when you first reach it and walk back from the target.")],
    },
    "graph": {
        "tips": ["Ask whether the graph is directed, weighted, connected and whether it can have cycles or self-loops.", "State your representation (adjacency list) and the cost of building it."],
        "fu": [("How do you detect a cycle?", "Directed: DFS with three colours (or Kahn's algorithm). Undirected: DFS tracking the parent, or union-find."),
               ("What if the graph is huge or implicit?", "Do not build it: generate neighbours on demand, and keep only a visited set.")],
    },
    "tree": {
        "tips": ["Say what each recursive call returns for its subtree, and how the parent combines the results.", "Handle the empty tree and a single node explicitly."],
        "fu": [("Can you do it without recursion?", "Use an explicit stack (iterative DFS) or a queue (level order)."),
               ("What changes for a binary search tree?", "The ordering lets you discard half of the tree at each step: O(height), which is O(log n) when balanced and O(n) when skewed.")],
    },
    "linked-list": {
        "tips": ["Draw the nodes and the pointers before you code, and say which pointer you change first.", "A dummy head node removes the special cases at the start of the list."],
        "fu": [("Can you do it in one pass and O(1) space?", "Usually with two pointers (fast and slow, or a gap of k) and in-place pointer changes."),
               ("What changes for a doubly linked list?", "Update both prev and next on every change; it is easier to remove a node when you already hold it.")],
    },
    "stack": {
        "tips": ["Say what the stack holds and what event pops it (a closing bracket, a smaller element, the end of a segment).", "Check for an empty stack before every peek or pop."],
        "fu": [("What is the time complexity if each element is pushed and popped once?", "O(n) amortised, even with a while loop that pops several elements."),
               ("Could a queue or a recursion do this instead?", "Recursion uses the call stack implicitly; say so, and note the depth limit.")],
    },
    "monotonic-stack": {
        "tips": ["State the order you keep (increasing or decreasing) and what a pop means: you just found the answer for the popped element."],
        "fu": [("Why is it O(n)?", "Every element is pushed once and popped at most once.")],
    },
    "heap-priority-queue": {
        "tips": ["Say what you keep in the heap and its size; a heap of size k gives O(n log k)."],
        "fu": [("Heap or sort?", "Sort is O(n log n) and simple. A heap of size k is O(n log k) and works on a stream when you only need the top k."),
               ("Min-heap or max-heap, and why?", "To keep the k largest, use a min-heap of size k: the root is the smallest of them and is the one to evict.")],
    },
    "union-find": {
        "tips": ["Mention path compression and union by size or rank; together they make each operation nearly constant (inverse Ackermann)."],
        "fu": [("When would you use union-find instead of DFS?", "When edges arrive over time or you need many connectivity queries as components merge.")],
    },
    "topological-sort": {
        "tips": ["A valid order exists only if the directed graph has no cycle; say how you detect that (the order has fewer nodes than the graph)."],
        "fu": [("Kahn or DFS?", "Kahn's algorithm uses in-degrees and a queue and detects cycles naturally; DFS uses finish order reversed. Both are O(V+E).")],
    },
    "math": {
        "tips": ["Check for overflow in other languages, and for negative numbers, zero and one."],
        "fu": [("Is there a closed form?", "Look for a formula or a pattern in small cases before you loop.")],
    },
    "bit-manipulation": {
        "tips": ["Write the bit pattern of a small example. Know x & (x-1), x & -x and xor with itself."],
        "fu": [("Why does the trick work?", "Walk through the bits: x & (x-1) clears the lowest set bit; xor cancels equal values.")],
    },
    "prefix-sum": {
        "tips": ["Say what prefix[i] means and how a range sum becomes prefix[r] - prefix[l-1]."],
        "fu": [("What if the array changes?", "A plain prefix array needs O(n) to rebuild; a Fenwick or segment tree gives O(log n) updates and queries.")],
    },
    "trie": {
        "tips": ["Say what a node stores, and the cost: O(length of the word) per operation, independent of how many words there are."],
        "fu": [("Trie or hash set?", "A hash set answers exact matches; a trie also answers prefix questions, but uses more memory.")],
    },
    "design": {
        "tips": ["Clarify the operations and their expected complexity first, then choose the data structures that make each one fast."],
        "fu": [("What if it must be thread safe?", "Protect shared state with a lock, or make updates atomic; say what is shared and what each lock guards."),
               ("What if it must scale beyond one machine?", "Partition by key, replicate for reads, and decide what consistency you need.")],
    },
    "matrix": {
        "tips": ["Name the directions array, and check the bounds before you index."],
        "fu": [("What if the matrix is huge or sparse?", "Store only non-zero cells (a dict of coordinates) and process those.")],
    },
}
ALIAS = {"dfs": "depth-first-search", "bfs": "breadth-first-search", "strings": "string", "heap": "heap-priority-queue", "sort": "sorting",
         "binary-tree": "tree", "binary-search-tree": "tree", "memoization": "dynamic-programming", "recursion": "depth-first-search",
         "window": None, "shortest-path": "graph", "queue": "breadth-first-search"}

SQL_STEPS = [
    "Read the schema and the expected output columns first; note which table each column comes from and the grain of one result row.",
    "Say how the tables relate (keys, one-to-many) and what a join will do to the row count; decide between inner and left join by asking whether missing matches must stay.",
    "Write the filter you need (WHERE for rows, HAVING for groups) and say the logical order: FROM, JOIN, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT.",
    "Build it in small steps (a CTE or a subquery per idea) and check each step on the example data.",
    "Handle NULLs, ties, duplicates and empty groups on purpose, and say what you chose.",
    "Finish with how it would perform on a big table: which columns need an index, and whether a join or a window function avoids a repeated scan.",
]
SQL_TAGS = {
    "join": ("Which join did you use and why?", "Inner keeps only matching rows. Left keeps every row from the left table and fills missing matches with NULL. Pick by asking what should happen to rows without a match."),
    "group-by": ("What is the difference between WHERE and HAVING?", "WHERE filters rows before grouping; HAVING filters groups after aggregation."),
    "window": ("When do you use a window function instead of GROUP BY?", "When you need a per-row result next to an aggregate or rank (running totals, top N per group) without collapsing the rows."),
    "subquery": ("Could you rewrite the subquery as a join or a CTE?", "Often yes. A CTE reads better and can be reused; a correlated subquery can be slow because it runs per row."),
    "cte": ("When is a CTE better than a subquery?", "When you reuse it, when the query has several steps, or for recursion. It names each step so the query reads top to bottom."),
    "self-join": ("How do you avoid pairing a row with itself or counting a pair twice?", "Add a condition such as a.id < b.id, or compare on a key that orders the pair."),
    "date": ("What about time zones and date boundaries?", "Say what 'a day' means, compare with half-open ranges (>= start and < end), and avoid wrapping the column in a function so an index can be used."),
    "aggregate": ("What happens to NULLs in aggregates?", "COUNT(column) and SUM ignore NULLs; COUNT(*) counts rows. AVG ignores NULLs, so the average of present values differs from sum divided by rows."),
    "pivot": ("How do you pivot rows into columns?", "Use conditional aggregation: SUM(CASE WHEN category = 'x' THEN value END) per column."),
}
SQL_GENERIC_FU = [
    ("How would you make this fast on a table with a hundred million rows?", "Check the plan (EXPLAIN), index the join and filter columns, filter early, and avoid functions on indexed columns."),
    ("What if there are duplicates or ties?", "Decide the rule (DISTINCT, ROW_NUMBER with a tie-break, or RANK / DENSE_RANK) and say it out loud."),
    ("How do you check your query is right?", "Try an empty table, a single row, rows with NULLs and ties, and compare row counts before and after each join."),
]


def _tag_keys(tags):
    out = []
    for t in tags or []:
        t = ALIAS.get(t, t)
        if t and t in TAGS and t not in out:
            out.append(t)
    return out


def build(meta, code, tags, style):
    sols = meta.get("solutions") or []
    out = {"approaches": [{"name": s.get("name", ""), "time": s.get("time", ""), "space": s.get("space", ""), "idea": s.get("explanation", "")} for s in sols]}
    best = None
    if sols:
        ranked = [(rank(s.get("time")) if rank(s.get("time")) is not None else 9, i) for i, s in enumerate(sols)]
        best = sols[min(ranked)[1]]
    if style == "sql":
        out["yours"] = {"code": code, "time": None, "space": None, "why": [], "sql": True}
        out["interview"] = SQL_STEPS
        fu = [(SQL_TAGS[t][0], SQL_TAGS[t][1]) for t in (tags or []) if t in SQL_TAGS][:3] + SQL_GENERIC_FU
        out["followups"] = [{"q": q, "a": a} for q, a in fu]
        opt = ["Use EXPLAIN (EXPLAIN QUERY PLAN in SQLite) and look for full table scans on large tables.",
               "Index the columns you join on and filter on; put the most selective column first in a multi-column index.",
               "Filter and aggregate as early as you can, so later joins see fewer rows.",
               "Replace repeated correlated subqueries with a join or a window function that scans once."]
        if best and best.get("explanation"):
            opt.insert(0, "Another way to see it (reference approach: %s): %s" % (best.get("name", ""), best["explanation"]))
        out["optimize"] = opt
        return out
    est = estimate(code, meta.get("function") or "")
    yours = {"code": code, "time": None, "space": None, "why": []}
    if est:
        yours["time"], yours["space"], yours["why"] = est
    out["yours"] = yours
    opt = []
    ry = rank(yours["time"]) if yours["time"] and not yours["time"].startswith("O(?") else None
    rb = rank(best.get("time")) if best else None
    if best and ry is not None and rb is not None:
        if ry > rb:
            opt.append("A faster approach exists: %s, %s time and %s space. %s" % (best.get("name", ""), best.get("time", "?"), best.get("space", "?"), best.get("explanation", "")))
        else:
            opt.append("Your time matches the best reference approach (%s, %s)." % (best.get("name", ""), best.get("time", "?")))
    elif best:
        opt.append("The best reference approach is %s: %s time, %s space. %s" % (best.get("name", ""), best.get("time", "?"), best.get("space", "?"), best.get("explanation", "")))
    if best and yours["space"] and rank(best.get("space")) is not None and rank(yours["space"]) is not None and rank(yours["space"]) > rank(best.get("space")):
        opt.append("Space can come down to %s with the %s approach." % (best.get("space"), best.get("name", "")))
    for s in sols:
        if best is not None and s is not best:
            opt.append("%s: %s time, %s space. %s" % (s.get("name", ""), s.get("time", "?"), s.get("space", "?"), s.get("explanation", "")))
    opt.append("Look for repeated work (the same lookup or scan inside a loop) and replace it with a hash map, a sorted structure, a prefix sum or a cached result.")
    out["optimize"] = opt
    steps = list(GENERIC_STEPS)
    keys = _tag_keys(tags)
    tips = []
    for k in keys[:3]:
        tips += TAGS[k]["tips"]
    out["interview"] = steps + tips
    fu = []
    for k in keys[:4]:
        fu += TAGS[k]["fu"]
    if best and rank(best.get("space")) not in (None, 0):
        fu.append(("Can you do it with less extra space?", "Best known here is %s space (%s). Ask what you can reuse, change in place, or compute on the fly." % (best.get("space"), best.get("name", ""))))
    fu.append(("What are the edge cases, and how does your code handle each?", "Empty input, one element, all equal values, the maximum size, negative numbers, and no valid answer."))
    fu.append(("How would you test this?", "A few hand-worked examples, edge cases, and random inputs compared against a slow but obviously correct brute force."))
    seen = set()
    out["followups"] = [{"q": q, "a": a} for q, a in fu if not (q in seen or seen.add(q))][:10]
    return out
