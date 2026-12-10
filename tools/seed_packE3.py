"""Pack E3: problems that are subscription-only on LeetCode, restated in original wording."""
import itertools

from seedlib import E, LEETCODE, sol


def _lc(slug_tail):
    return LEETCODE % slug_tail


# ------------------------------------------------------------------ 252 Meeting Rooms
def mr_oracle(intervals):
    for (a, b), (c, d) in itertools.combinations(intervals, 2):
        if a < d and c < b:
            return False
    return True


def _intervals(rng, lo, hi, maxlen, count):
    out = []
    for _ in range(count):
        s = rng.randint(lo, hi)
        out.append([s, s + rng.randint(1, maxlen)])
    return out


def mr_gen(rng):
    if rng.random() < 0.4:  # build a clash-free schedule, then maybe nudge it
        t, out = rng.randint(0, 3), []
        for _ in range(rng.randint(1, 7)):
            d = rng.randint(1, 5)
            out.append([t, t + d])
            t += d + rng.randint(0, 3)
        rng.shuffle(out)
        if rng.random() < 0.3 and len(out) > 1:
            out[0][1] += rng.randint(1, 3)
        return [out]
    return [_intervals(rng, 0, 25, 8, rng.randint(0, 8))]


MEETING_ROOMS = dict(
    slug="0252-meeting-rooms", number=252, title="Meeting Rooms", difficulty="Easy", tags=["array", "sorting"],
    url=_lc("meeting-rooms"), style="solution", function="canAttendMeetings", params=["intervals"],
    desc=["A calendar is given as a list <code>intervals</code> where <code>intervals[i] = [start, end]</code> describes a meeting that begins at <code>start</code> and finishes at <code>end</code>.",
          "A meeting that ends at exactly the moment another one begins does <b>not</b> clash with it. Return <code>true</code> if one person can sit through every meeting, otherwise <code>false</code>."],
    examples=[
        E(args=[[[9, 11], [13, 15], [11, 12]]], expected=True, why="The meetings at 9-11 and 11-12 only touch at 11, so nothing overlaps."),
        E(args=[[[2, 6], [5, 8], [10, 12]]], expected=False, why="Between 5 and 6 the first two meetings are both running."),
    ],
    constraints=["0 <= intervals.length <= 10^4", "intervals[i].length == 2", "0 <= start < end <= 10^6"],
    hints=["Compare every pair of meetings: two meetings clash when each starts before the other ends.",
           "Checking all pairs is slow for 10^4 meetings. What changes if the meetings are ordered by start time?",
           "After sorting by start, it is enough to compare each meeting with the one just before it: if start < previous end, return false."],
    starter="class Solution:\n    def canAttendMeetings(self, intervals: list[list[int]]) -> bool:\n        pass\n",
    edges=[[[]], [[[0, 5]]], [[[0, 5], [5, 10]]], [[[0, 10], [2, 3]]], [[[5, 6], [1, 5], [3, 4]]], [[[1, 2], [1, 2]]]],
    oracle=mr_oracle, gen=mr_gen, n_random=22,
    solutions=[
        sol("Check every pair", "O(n^2)", "O(1)",
            "Two meetings overlap when a.start < b.end and b.start < a.end. Test every pair and fail on the first overlap.",
            """
class Solution:
    def canAttendMeetings(self, intervals: list[list[int]]) -> bool:
        n = len(intervals)
        for i in range(n):
            for j in range(i + 1, n):
                a, b = intervals[i], intervals[j]
                if a[0] < b[1] and b[0] < a[1]:
                    return False
        return True
"""),
        sol("Sort by start time", "O(n log n)", "O(1) extra",
            "With meetings sorted by start, any overlap must involve neighbours. If a meeting starts before the previous one ends, there is a clash.",
            """
class Solution:
    def canAttendMeetings(self, intervals: list[list[int]]) -> bool:
        ordered = sorted(intervals)
        for i in range(1, len(ordered)):
            if ordered[i][0] < ordered[i - 1][1]:
                return False
        return True
"""),
    ],
)


# ------------------------------------------------------------- 253 Meeting Rooms II
def mr2_oracle(intervals):
    if not intervals:
        return 0
    horizon = max(e for _, e in intervals)
    return max(sum(1 for s, e in intervals if s <= t < e) for t in range(horizon + 1))


def mr2_gen(rng):
    return [_intervals(rng, 0, 25, 10, rng.randint(1, 10))]


MEETING_ROOMS2 = dict(
    slug="0253-meeting-rooms-ii", number=253, title="Meeting Rooms II", difficulty="Medium", tags=["array", "two-pointers", "greedy", "sorting", "heap-priority-queue"],
    url=_lc("meeting-rooms-ii"), style="solution", function="minMeetingRooms", params=["intervals"],
    desc=["You are given meetings as <code>intervals[i] = [start, end]</code>. Every meeting needs a room to itself for its whole duration, and a room freed at time <code>t</code> can host a meeting that starts at <code>t</code>.",
          "Return the smallest number of rooms that lets every meeting take place."],
    examples=[
        E(args=[[[1, 4], [2, 5], [4, 8]]], expected=2, why="Meetings 1 and 2 overlap, but meeting 3 can reuse the room of meeting 1 because that one ends at 4."),
        E(args=[[[3, 4], [1, 2], [2, 3]]], expected=1, why="They run back to back, so one room is enough."),
    ],
    constraints=["1 <= intervals.length <= 10^4", "0 <= start < end <= 10^6"],
    hints=["The answer equals the largest number of meetings that are running at the same moment.",
           "Sort the meetings by start time. Track the end times of the meetings currently holding a room.",
           "A min-heap of end times works: before giving a new meeting a room, pop the earliest end if it is <= the new start. The heap size peaks at the answer."],
    starter="class Solution:\n    def minMeetingRooms(self, intervals: list[list[int]]) -> int:\n        pass\n",
    edges=[[[[0, 1]]], [[[0, 5], [0, 5], [0, 5]]], [[[1, 2], [2, 3], [3, 4]]], [[[0, 30], [5, 10], [15, 20]]], [[[1, 10], [2, 3], [3, 4], [4, 5], [5, 6]]]],
    oracle=mr2_oracle, gen=mr2_gen, n_random=22,
    solutions=[
        sol("Min-heap of end times", "O(n log n)", "O(n)",
            "Process meetings by start time. The heap holds end times of occupied rooms; if the earliest one is not after the new start, that room is reused. The final heap size is the rooms needed.",
            """
import heapq


class Solution:
    def minMeetingRooms(self, intervals: list[list[int]]) -> int:
        ends = []
        for start, end in sorted(intervals):
            if ends and ends[0] <= start:
                heapq.heapreplace(ends, end)
            else:
                heapq.heappush(ends, end)
        return len(ends)
"""),
        sol("Sorted starts and ends", "O(n log n)", "O(n)",
            "Sort start times and end times separately. Walk through starts; whenever the smallest unmatched end is <= the current start, a room has been freed, otherwise a new room is counted.",
            """
class Solution:
    def minMeetingRooms(self, intervals: list[list[int]]) -> int:
        starts = sorted(s for s, _ in intervals)
        ends = sorted(e for _, e in intervals)
        rooms = 0
        j = 0
        for s in starts:
            if ends[j] <= s:
                j += 1
            else:
                rooms += 1
        return rooms
"""),
    ],
)


# --------------------------------------------------------- graph helpers (oracles)
def _labels(n, edges):
    """Connected-component labels by repeated min-label relaxation (no DFS/BFS/union-find)."""
    lab = list(range(n))
    changed = True
    while changed:
        changed = False
        for a, b in edges:
            m = min(lab[a], lab[b])
            if lab[a] != m or lab[b] != m:
                lab[a] = lab[b] = m
                changed = True
    return lab


def _rand_graph(rng, n, m):
    pairs = [[a, b] for a in range(n) for b in range(a + 1, n)]
    rng.shuffle(pairs)
    edges = pairs[:m]
    return [[b, a] if rng.random() < 0.5 else [a, b] for a, b in edges]


def _rand_tree(rng, n):
    perm = list(range(n))
    rng.shuffle(perm)
    edges = []
    for i in range(1, n):
        a, b = perm[i], perm[rng.randint(0, i - 1)]
        edges.append([a, b] if rng.random() < 0.5 else [b, a])
    rng.shuffle(edges)
    return edges


# ------------------------------------------------------------ 261 Graph Valid Tree
def vt_oracle(n, edges):
    return len(edges) == n - 1 and len(set(_labels(n, edges))) == 1


def vt_gen(rng):
    n = rng.randint(1, 9)
    r = rng.random()
    if r < 0.35:
        return [n, _rand_tree(rng, n)]
    if r < 0.6 and n >= 2:
        e = _rand_tree(rng, n)
        e.pop(rng.randrange(len(e)))            # disconnected forest
        return [n, e]
    if r < 0.8 and n >= 3:
        e = _rand_tree(rng, n)
        used = {tuple(sorted(x)) for x in e}
        extra = [[a, b] for a in range(n) for b in range(a + 1, n) if (a, b) not in used]
        if extra:
            e.pop(rng.randrange(len(e)))        # right edge count but contains a cycle
            e.append(rng.choice(extra))
            return [n, e]
    return [n, _rand_graph(rng, n, rng.randint(0, n * (n - 1) // 2 if n > 1 else 0))]


VALID_TREE = dict(
    slug="0261-graph-valid-tree", number=261, title="Graph Valid Tree", difficulty="Medium", tags=["depth-first-search", "breadth-first-search", "union-find", "graph"],
    url=_lc("graph-valid-tree"), style="solution", function="validTree", params=["n", "edges"],
    desc=["There are <code>n</code> nodes numbered <code>0</code> to <code>n - 1</code>, and <code>edges[i] = [a, b]</code> is an undirected link between nodes <code>a</code> and <code>b</code>.",
          "Return <code>true</code> if these links form a tree: every node can reach every other node and there is no cycle. Otherwise return <code>false</code>."],
    examples=[
        E(args=[4, [[0, 1], [1, 2], [1, 3]]], expected=True, why="Four nodes, three links, all reachable and no loop."),
        E(args=[4, [[0, 1], [1, 2], [2, 0]]], expected=False, why="Nodes 0, 1, 2 form a loop and node 3 is isolated."),
    ],
    constraints=["1 <= n <= 2000", "0 <= edges.length <= 5000", "edges[i].length == 2", "0 <= a, b < n, a != b", "There are no repeated edges."],
    hints=["A tree on n nodes has exactly n - 1 edges. That is a quick necessary test.",
           "With n - 1 edges, the graph is a tree exactly when it is connected (equivalently, when it has no cycle).",
           "Check connectivity with one DFS/BFS from node 0, or union the endpoints of every edge and fail if an edge joins two nodes that are already together."],
    starter="class Solution:\n    def validTree(self, n: int, edges: list[list[int]]) -> bool:\n        pass\n",
    edges=[[1, []], [2, []], [2, [[1, 0]]], [3, [[0, 1], [1, 2], [2, 0]]], [5, [[0, 1], [0, 2], [3, 4]]],
           [5, [[0, 1], [1, 2], [2, 0], [3, 4]]], [6, [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5]]], [3, [[0, 1], [0, 2]]]],
    oracle=vt_oracle, gen=vt_gen, n_random=24,
    solutions=[
        sol("Union-Find", "O(n + e * alpha(n))", "O(n)",
            "Reject immediately unless there are exactly n - 1 edges. Then union each edge; if both ends already share a root there is a cycle. With n - 1 successful unions the graph is connected.",
            """
class Solution:
    def validTree(self, n: int, edges: list[list[int]]) -> bool:
        if len(edges) != n - 1:
            return False
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:
                return False
            parent[ra] = rb
        return True
"""),
        sol("Edge count + DFS", "O(n + e)", "O(n + e)",
            "If edges != n - 1 the answer is no. Otherwise run an iterative DFS from node 0; the graph is a tree only if every node is visited.",
            """
class Solution:
    def validTree(self, n: int, edges: list[list[int]]) -> bool:
        if len(edges) != n - 1:
            return False
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        seen = {0}
        stack = [0]
        while stack:
            node = stack.pop()
            for nxt in adj[node]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return len(seen) == n
"""),
    ],
)


# ----------------------------------------------- 323 Connected Components in Undirected Graph
def cc_oracle(n, edges):
    return len(set(_labels(n, edges)))


def cc_gen(rng):
    n = rng.randint(1, 12)
    maxm = n * (n - 1) // 2
    return [n, _rand_graph(rng, n, rng.randint(0, min(maxm, n + 2)))]


CONN_COMP = dict(
    slug="0323-number-of-connected-components-in-an-undirected-graph", number=323,
    title="Number of Connected Components in an Undirected Graph", difficulty="Medium",
    tags=["depth-first-search", "breadth-first-search", "union-find", "graph"],
    url=_lc("number-of-connected-components-in-an-undirected-graph"), style="solution", function="countComponents", params=["n", "edges"],
    desc=["A network has <code>n</code> machines labelled <code>0</code> to <code>n - 1</code>. Each entry <code>edges[i] = [a, b]</code> is a two-way cable between machines <code>a</code> and <code>b</code>.",
          "Two machines are in the same group if a chain of cables joins them. Return the number of separate groups (a machine with no cable is a group by itself)."],
    examples=[
        E(args=[6, [[0, 1], [1, 2], [4, 5]]], expected=3, why="Groups: {0,1,2}, {3}, {4,5}."),
        E(args=[4, [[0, 1], [1, 2], [2, 3]]], expected=1, why="One long chain links everybody."),
    ],
    constraints=["1 <= n <= 2000", "1 <= edges.length <= 5000", "edges[i].length == 2", "0 <= a, b < n, a != b", "No edge is listed twice."],
    hints=["Each group is a set of machines reachable from one another.",
           "Start a DFS or BFS from any unvisited machine; everything it reaches is one group. Count how many searches you start.",
           "Alternative: start with n groups and merge with union-find; every successful union reduces the count by one."],
    starter="class Solution:\n    def countComponents(self, n: int, edges: list[list[int]]) -> int:\n        pass\n",
    edges=[[1, []], [3, []], [5, [[0, 1], [1, 2], [2, 3], [3, 4]]], [4, [[0, 1], [2, 3]]], [4, [[0, 1], [1, 2], [2, 0]]], [2, [[1, 0]]]],
    oracle=cc_oracle, gen=cc_gen, n_random=24,
    solutions=[
        sol("Union-Find", "O(n + e * alpha(n))", "O(n)",
            "Begin with n components. For each cable, find the roots of both ends; if different, join them and decrease the count.",
            """
class Solution:
    def countComponents(self, n: int, edges: list[list[int]]) -> int:
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        count = n
        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                count -= 1
        return count
"""),
        sol("DFS flood fill", "O(n + e)", "O(n + e)",
            "Build adjacency lists. For every machine not yet visited, increment the answer and walk everything reachable from it with a stack.",
            """
class Solution:
    def countComponents(self, n: int, edges: list[list[int]]) -> int:
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        seen = [False] * n
        groups = 0
        for start in range(n):
            if seen[start]:
                continue
            groups += 1
            seen[start] = True
            stack = [start]
            while stack:
                node = stack.pop()
                for nxt in adj[node]:
                    if not seen[nxt]:
                        seen[nxt] = True
                        stack.append(nxt)
        return groups
"""),
    ],
)


# ------------------------------------------------------------- 1065 Index Pairs of a String
def ip_oracle(text, words):
    ws = set(words)
    return [[i, j] for i in range(len(text)) for j in range(i, len(text)) if text[i:j + 1] in ws]


def ip_gen(rng):
    text = "".join(rng.choice("abc") for _ in range(rng.randint(1, 14)))
    words = set()
    for _ in range(rng.randint(1, 5)):
        words.add("".join(rng.choice("abc") for _ in range(rng.randint(1, 4))))
    words = sorted(words)
    rng.shuffle(words)
    return [text, words]


INDEX_PAIRS = dict(
    slug="1065-index-pairs-of-a-string", number=1065, title="Index Pairs of a String", difficulty="Easy", tags=["array", "string", "trie", "sorting"],
    url=_lc("index-pairs-of-a-string"), style="solution", function="indexPairs", params=["text", "words"],
    desc=["Given a string <code>text</code> and a list of distinct strings <code>words</code>, find every substring of <code>text</code> that equals some word in the list.",
          "Report each occurrence as a pair <code>[i, j]</code> meaning <code>text[i..j]</code> (both ends inclusive). Occurrences may overlap. Return the pairs sorted by <code>i</code>, and by <code>j</code> when the <code>i</code> values tie."],
    examples=[
        E(args=["xyzxy", ["xy", "yz", "zx"]], expected=[[0, 1], [1, 2], [2, 3], [3, 4]], why="xy at 0-1 and 3-4, yz at 1-2, zx at 2-3."),
        E(args=["aaa", ["a", "aa"]], expected=[[0, 0], [0, 1], [1, 1], [1, 2], [2, 2]]),
    ],
    constraints=["1 <= text.length <= 100", "1 <= words.length <= 20", "1 <= words[i].length <= 50", "text and words[i] use lowercase English letters.", "All words are different."],
    hints=["With text up to 100 characters there are only about 5000 substrings.",
           "Put the words in a set and test every substring text[i:j+1] for membership.",
           "Loop i in increasing order and j in increasing order inside it and the output is already sorted. A trie lets you stop extending j as soon as no word has that prefix."],
    starter="class Solution:\n    def indexPairs(self, text: str, words: list[str]) -> list[list[int]]:\n        pass\n",
    edges=[["a", ["a"]], ["a", ["b"]], ["abc", ["abcd", "bc", "c"]], ["aaaa", ["aaaa", "a"]], ["abab", ["ab", "ba", "aba", "bab", "abab"]]],
    oracle=ip_oracle, gen=ip_gen, n_random=22,
    solutions=[
        sol("Substring set lookup", "O(n^2 * L)", "O(total word length)",
            "Store the words in a set and test every substring. Iterating i then j yields pairs in sorted order automatically.",
            """
class Solution:
    def indexPairs(self, text: str, words: list[str]) -> list[list[int]]:
        wordset = set(words)
        longest = max(len(w) for w in words)
        result = []
        for i in range(len(text)):
            for j in range(i, min(len(text), i + longest)):
                if text[i:j + 1] in wordset:
                    result.append([i, j])
        return result
"""),
        sol("Trie walk from each start", "O(n * L)", "O(total word length)",
            "Insert all words in a trie. From each start index walk down the trie along the text, recording a pair whenever a word ends, and stop when the path breaks.",
            """
class Solution:
    def indexPairs(self, text: str, words: list[str]) -> list[list[int]]:
        root = {}
        for w in words:
            node = root
            for ch in w:
                node = node.setdefault(ch, {})
            node["$"] = True
        result = []
        for i in range(len(text)):
            node = root
            for j in range(i, len(text)):
                node = node.get(text[j])
                if node is None:
                    break
                if "$" in node:
                    result.append([i, j])
        return result
"""),
    ],
)


# ------------------------------------------------------- 320 Generalized Abbreviation
def ga_oracle(word):
    n = len(word)
    out = []
    for mask in range(1 << n):  # bit set = this letter is swallowed into a number
        s, run = "", 0
        for i in range(n):
            if mask >> i & 1:
                run += 1
            else:
                if run:
                    s += str(run)
                    run = 0
                s += word[i]
        if run:
            s += str(run)
        out.append(s)
    return out


def ga_gen(rng):
    return ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(rng.randint(1, 8)))]


GEN_ABBR = dict(
    slug="0320-generalized-abbreviation", number=320, title="Generalized Abbreviation", difficulty="Medium", tags=["string", "backtracking", "bit-manipulation"],
    url=_lc("generalized-abbreviation"), style="solution", function="generateAbbreviations", params=["word"], compare="unordered",
    desc=["You may shorten a word by choosing any number of <b>non-touching</b> pieces (runs of consecutive letters) and writing each piece's length in place of its letters. For example <code>\"planet\"</code> can become <code>\"p2et\"</code>, <code>\"5t\"</code> or <code>\"planet\"</code> (nothing replaced), but <code>\"p11et\"</code> is not allowed because two replaced pieces would be adjacent.",
          "Return every distinct abbreviation of <code>word</code>. The order of the list does not matter."],
    examples=[
        E(args=["ab"], expected=["ab", "a1", "1b", "2"]),
        E(args=["xyz"], expected=["xyz", "xy1", "x1z", "x2", "1yz", "1y1", "2z", "3"]),
    ],
    constraints=["1 <= word.length <= 15", "word contains lowercase English letters only."],
    hints=["Every letter is either kept or swallowed into a count. That gives 2^n results.",
           "Backtrack over positions, carrying how many letters are currently being swallowed; flush that count to the string when you keep a letter or reach the end.",
           "Or loop over all bitmasks: a set bit means the letter is replaced, and a run of set bits becomes a single number."],
    starter="class Solution:\n    def generateAbbreviations(self, word: str) -> list[str]:\n        pass\n",
    edges=[["a"], ["ab"], ["abcd"], ["zzzz"], ["abcdefghij"]],
    oracle=ga_oracle, gen=ga_gen, n_random=22,
    solutions=[
        sol("Backtracking with pending count", "O(n * 2^n)", "O(n)",
            "At position i either abbreviate the letter (increase a pending counter) or keep it (write the pending number, if any, then the letter). At the end flush the counter.",
            """
class Solution:
    def generateAbbreviations(self, word: str) -> list[str]:
        n = len(word)
        out = []

        def go(i, pending, built):
            if i == n:
                out.append(built + (str(pending) if pending else ""))
                return
            go(i + 1, pending + 1, built)
            go(i + 1, 0, built + (str(pending) if pending else "") + word[i])

        go(0, 0, "")
        return out
"""),
        sol("Bitmask enumeration", "O(n * 2^n)", "O(1) extra",
            "Each mask from 0 to 2^n - 1 decides which letters are replaced. Scan the letters, collapsing runs of replaced letters into one count.",
            """
class Solution:
    def generateAbbreviations(self, word: str) -> list[str]:
        n = len(word)
        out = []
        for mask in range(1 << n):
            parts = []
            run = 0
            for i in range(n):
                if mask >> i & 1:
                    run += 1
                else:
                    if run:
                        parts.append(str(run))
                        run = 0
                    parts.append(word[i])
            if run:
                parts.append(str(run))
            out.append("".join(parts))
        return out
"""),
    ],
)


# ------------------------------------------------------------------ 254 Factor Combinations
def fc_oracle(n):
    divs = [d for d in range(2, n) if n % d == 0]
    out = []
    for r in range(2, n.bit_length() + 1):
        for combo in itertools.combinations_with_replacement(divs, r):
            p = 1
            for x in combo:
                p *= x
            if p == n:
                out.append(list(combo))
    return out


def fc_gen(rng):
    return [rng.randint(2, 400)]


FACTORS = dict(
    slug="0254-factor-combinations", number=254, title="Factor Combinations", difficulty="Medium", tags=["backtracking"],
    url=_lc("factor-combinations"), style="solution", function="getFactors", params=["n"], compare="unordered_nested",
    desc=["Write the integer <code>n</code> as a product of two or more factors, where every factor lies in the range <code>[2, n - 1]</code>. List every distinct way to do so.",
          "Two ways are the same if they only differ by the order of factors, so list each way once (for instance in non-decreasing order). The order of the outer list does not matter. If <code>n</code> has no such factorisation, return an empty list."],
    examples=[
        E(args=[12], expected=[[2, 6], [3, 4], [2, 2, 3]]),
        E(args=[30], expected=[[2, 15], [3, 10], [5, 6], [2, 3, 5]]),
        E(args=[13], expected=[], why="13 is prime, so it cannot be split."),
    ],
    constraints=["1 <= n <= 10^7"],
    hints=["Recursively pick a first factor f, then factorise n / f.",
           "To avoid the same set in a different order, only allow factors that are >= the previous factor you picked.",
           "Loop f from the previous factor while f * f <= remaining; record [f, remaining] and recurse on remaining with min factor f."],
    starter="class Solution:\n    def getFactors(self, n: int) -> list[list[int]]:\n        pass\n",
    edges=[[1], [2], [4], [8], [16], [37], [64], [100], [360], [391]],
    oracle=fc_oracle, gen=fc_gen, n_random=22,
    solutions=[
        sol("Backtracking with non-decreasing factors", "exponential in the number of divisors", "O(log n) depth",
            "Keep the current factor list. For each f >= the last factor with f * f <= remaining, record path + [f, remaining/f], then recurse with remaining/f so deeper factors are no smaller than f.",
            """
class Solution:
    def getFactors(self, n: int) -> list[list[int]]:
        result = []

        def go(remaining, start, path):
            f = start
            while f * f <= remaining:
                if remaining % f == 0:
                    result.append(path + [f, remaining // f])
                    go(remaining // f, f, path + [f])
                f += 1

        go(n, 2, [])
        return result
"""),
        sol("Recursion returning sub-lists", "exponential in the number of divisors", "O(log n) depth",
            "Define split(m, lo) as all factorisations of m (with at least two parts) using factors >= lo. For each divisor f of m, combine [f] with split(m // f, f) and with the single part m // f.",
            """
class Solution:
    def getFactors(self, n: int) -> list[list[int]]:
        def split(m, lo):
            out = []
            f = lo
            while f * f <= m:
                if m % f == 0:
                    q = m // f
                    out.append([f, q])
                    for rest in split(q, f):
                        out.append([f] + rest)
                f += 1
            return out

        return split(n, 2)
"""),
    ],
)


# ------------------------------------------------------------------ 759 Employee Free Time
def eft_oracle(schedule):
    busy = set()
    for emp in schedule:
        for s, e in emp:
            busy.update(range(s, e))  # unit slot t covers [t, t+1)
    if not busy:
        return []
    lo, hi = min(busy), max(busy)
    out, t = [], lo
    while t <= hi:
        if t not in busy:
            u = t
            while u not in busy:
                u += 1
            out.append([t, u])
            t = u
        else:
            t += 1
    return out


def eft_gen(rng):
    sched = []
    for _ in range(rng.randint(1, 4)):
        k = rng.randint(1, 3)
        pts = sorted(rng.sample(range(0, 40), 2 * k))
        sched.append([[pts[2 * i], pts[2 * i + 1]] for i in range(k)])
    return [sched]


EMP_FREE = dict(
    slug="0759-employee-free-time", number=759, title="Employee Free Time", difficulty="Hard", tags=["array", "line-sweep", "sorting", "heap-priority-queue"],
    url=_lc("employee-free-time"), style="solution", function="employeeFreeTime", params=["schedule"],
    desc=["Each employee has a personal list of busy periods, given as sorted, non-overlapping <code>[start, end]</code> pairs. <code>schedule[i]</code> is the list for employee <code>i</code>.",
          "Find the time ranges of positive length during which <b>every</b> employee is free, restricted to the span between the earliest start and the latest end over all employees (free time before anyone starts or after everyone finishes is not counted). Return these ranges as <code>[start, end]</code> pairs sorted by start."],
    examples=[
        E(args=[[[[1, 2], [5, 6]], [[1, 3]], [[4, 10]]]], expected=[[3, 4]], why="Only the window 3 to 4 is free for all three people."),
        E(args=[[[[1, 3], [6, 7]], [[2, 4]], [[2, 5], [9, 12]]]], expected=[[5, 6], [7, 9]]),
    ],
    notes=["Each period is given as a plain list <code>[start, end]</code>; periods that merely touch (like [1,3] and [3,5]) leave no gap."],
    constraints=["1 <= schedule.length <= 50", "1 <= schedule[i].length <= 50", "0 <= start < end <= 10^8", "Within one employee the periods are sorted and do not overlap."],
    hints=["Throw every employee's periods into one big list; who owns a period no longer matters.",
           "Sort by start and merge overlapping or touching periods (merge intervals). Free time can only hide between merged blocks.",
           "After merging, each gap [prev_end, next_start] with prev_end < next_start is an answer."],
    starter="class Solution:\n    def employeeFreeTime(self, schedule: list[list[list[int]]]) -> list[list[int]]:\n        pass\n",
    edges=[[[[[1, 5]]]], [[[[1, 3]], [[3, 5]]]], [[[[1, 2]], [[5, 6]]]], [[[[0, 10]], [[2, 3]], [[4, 5]]]], [[[[1, 2], [8, 9]], [[3, 4], [6, 7]]]]],
    oracle=eft_oracle, gen=eft_gen, n_random=24,
    solutions=[
        sol("Flatten, sort, merge", "O(N log N)", "O(N)",
            "N is the total number of periods. Flatten them, sort by start, and keep the furthest end seen so far; if the next start is later than that end the gap between them is free for everyone.",
            """
class Solution:
    def employeeFreeTime(self, schedule: list[list[list[int]]]) -> list[list[int]]:
        periods = sorted(p for emp in schedule for p in emp)
        free = []
        reach = periods[0][1]
        for start, end in periods[1:]:
            if start > reach:
                free.append([reach, start])
            reach = max(reach, end)
        return free
"""),
        sol("Sweep line over events", "O(N log N)", "O(N)",
            "Create +1 at each start and -1 at each end and sort the events by time, starts before ends on ties. Sweep while counting busy people; when the count has dropped to zero, the time of the next event is the end of a free gap if it is later than the time the count hit zero.",
            """
class Solution:
    def employeeFreeTime(self, schedule: list[list[list[int]]]) -> list[list[int]]:
        events = []
        for emp in schedule:
            for s, e in emp:
                events.append((s, 1))
                events.append((e, -1))
        events.sort(key=lambda x: (x[0], -x[1]))  # starts first at equal time, so touching periods never open a gap
        free = []
        active = 0
        gap_from = None
        for time, delta in events:
            if active == 0 and gap_from is not None and time > gap_from:
                free.append([gap_from, time])
            active += delta
            gap_from = time if active == 0 else None
        return free
"""),
    ],
)


# --------------------------------------------------- 358 Rearrange String k Distance Apart
def rs_oracle(s, k):
    """Lexicographically smallest valid arrangement by exhaustive backtracking, or ''."""
    from collections import Counter
    cnt = Counter(s)
    letters = sorted(cnt)
    n = len(s)
    out = []

    def go(pos):
        if pos == n:
            return True
        for ch in letters:
            if cnt[ch] == 0:
                continue
            # same letter must not appear within the last k - 1 positions
            if any(out[q] == ch for q in range(max(0, pos - k + 1), pos)):
                continue
            cnt[ch] -= 1
            out.append(ch)
            if go(pos + 1):
                return True
            out.pop()
            cnt[ch] += 1
        return False

    return "".join(out) if go(0) else ""


def rs_check(raw, expected):
    if expected == "":
        return "result == ''"
    return ("sorted(result) == sorted(s) and all(result[i] != result[j] "
            "for i in range(len(result)) for j in range(i + 1, min(len(result), i + k)))")


def rs_gen(rng):
    n = rng.randint(1, 9)
    s = "".join(rng.choice("abcd"[:rng.randint(1, 4)]) for _ in range(n))
    return [s, rng.randint(0, n)]


REARRANGE = dict(
    slug="0358-rearrange-string-k-distance-apart", number=358, title="Rearrange String k Distance Apart", difficulty="Hard",
    tags=["hash-table", "string", "greedy", "sorting", "heap-priority-queue", "counting"],
    url=_lc("rearrange-string-k-distance-apart"), style="solution", function="rearrangeString", params=["s", "k"],
    check_fn=rs_check, no_expected=True,
    desc=["Given a string <code>s</code> and an integer <code>k</code>, reorder the letters of <code>s</code> so that any two equal letters sit at least <code>k</code> positions apart (that is, equal letters at indices <code>i &lt; j</code> must satisfy <code>j - i &gt;= k</code>).",
          "Return any arrangement that works, or the empty string <code>\"\"</code> if none exists. The judge accepts every valid arrangement; the output shown in examples is just one possibility."],
    examples=[
        E(args=["aabbcc", 3], expected="abcabc", out="\"abcabc\"", why="Equal letters are exactly 3 apart. Other valid answers such as \"bcabca\" are also accepted."),
        E(args=["aaabc", 3], expected="", out="\"\"", why="Three a's cannot all be 3 apart in a string of length 5."),
        E(args=["aab", 0], expected="aab", out="\"aab\"", why="k = 0 imposes no restriction, so any permutation works."),
    ],
    constraints=["1 <= s.length <= 3 * 10^5", "s consists of lowercase English letters.", "0 <= k <= s.length"],
    hints=["Letters with the highest remaining count are the hardest to place, so place them first.",
           "At each position take the most frequent letter that is not 'cooling down' (used within the last k - 1 positions).",
           "Use a max-heap of (count, letter) plus a queue of letters waiting out their cooldown; when the queue holds k entries, release the oldest back into the heap. If the heap is empty before the string is complete, return ''."],
    starter="class Solution:\n    def rearrangeString(self, s: str, k: int) -> str:\n        pass\n",
    edges=[["a", 0], ["a", 1], ["aa", 2], ["ab", 2], ["aabb", 2], ["aaa", 1], ["abc", 3], ["aaabbb", 2], ["aaabbb", 3], ["aabbcc", 2], ["aaadbbcc", 2], ["aaaabbbc", 3]],
    oracle=rs_oracle, gen=rs_gen, n_random=24,
    solutions=[
        sol("Max-heap with cooldown queue", "O(n log 26)", "O(26)",
            "Always place the most frequent available letter. After placing it, park it in a queue; once k letters have been placed since, it returns to the heap. Running out of heap candidates early means the task is impossible.",
            """
import heapq
from collections import Counter, deque


class Solution:
    def rearrangeString(self, s: str, k: int) -> str:
        if k <= 1:
            return s
        heap = [(-c, ch) for ch, c in Counter(s).items()]
        heapq.heapify(heap)
        waiting = deque()
        out = []
        while heap:
            c, ch = heapq.heappop(heap)
            out.append(ch)
            waiting.append((c + 1, ch))
            if len(waiting) >= k:
                c2, ch2 = waiting.popleft()
                if c2 < 0:
                    heapq.heappush(heap, (c2, ch2))
        return "".join(out) if len(out) == len(s) else ""
"""),
        sol("Greedy by next-allowed position", "O(n * 26)", "O(26)",
            "Track each letter's remaining count and the earliest index it may be used again. At every position choose, among allowed letters, the one with the most copies left (ties by letter); if none is allowed, fail.",
            """
class Solution:
    def rearrangeString(self, s: str, k: int) -> str:
        if k <= 1:
            return s
        count = [0] * 26
        for ch in s:
            count[ord(ch) - 97] += 1
        ready = [0] * 26
        out = []
        for pos in range(len(s)):
            best = -1
            for i in range(26):
                if count[i] > 0 and ready[i] <= pos and (best == -1 or count[i] > count[best]):
                    best = i
            if best == -1:
                return ""
            out.append(chr(best + 97))
            count[best] -= 1
            ready[best] = pos + k
        return "".join(out)
"""),
    ],
)


# ------------------------------------------------------------------ 269 Alien Dictionary
def _alien_edges(words):
    """Precedence pairs from adjacent words, or None if a longer word precedes its own prefix."""
    edges = []
    for a, b in zip(words, words[1:]):
        for x, y in zip(a, b):
            if x != y:
                edges.append((x, y))
                break
        else:
            if len(a) > len(b):
                return None
    return edges


def al_oracle(words):
    letters = sorted(set("".join(words)))
    edges = _alien_edges(words)
    if edges is None:
        return ""
    assert len(letters) <= 7
    for perm in itertools.permutations(letters):  # smallest valid permutation in lexicographic order
        pos = {c: i for i, c in enumerate(perm)}
        if all(pos[a] < pos[b] for a, b in edges):
            return "".join(perm)
    return ""


def al_check(raw, expected):
    if expected == "":
        return "result == ''"
    letters = sorted(set("".join(raw[0])))
    edges = sorted(set(_alien_edges(raw[0])))
    return ("sorted(result) == %r and all(result.index(a) < result.index(b) for a, b in %r)"
            % (letters, [list(e) for e in edges]))


def al_gen(rng):
    k = rng.randint(1, 6)
    alphabet = rng.sample("abcdefghij", k)
    if rng.random() < 0.55:  # words sorted under a secret alphabet (valid), sometimes damaged
        order = {c: i for i, c in enumerate(rng.sample(alphabet, k))}
        words = ["".join(rng.choice(alphabet) for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 7))]
        words = sorted(set(words), key=lambda w: [order[c] for c in w])
        if rng.random() < 0.35 and len(words) > 1:
            i, j = rng.sample(range(len(words)), 2)
            words[i], words[j] = words[j], words[i]
        return [words]
    return [["".join(rng.choice(alphabet) for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 5))]]


ALIEN = dict(
    slug="0269-alien-dictionary", number=269, title="Alien Dictionary", difficulty="Hard", tags=["array", "string", "depth-first-search", "breadth-first-search", "graph", "topological-sort"],
    url=_lc("alien-dictionary"), style="solution", function="alienOrder", params=["words"],
    check_fn=al_check, no_expected=True,
    desc=["A language uses the lowercase Latin letters but in an unknown alphabetical order. You receive <code>words</code>, a list of its words that is claimed to be sorted according to that language's dictionary order.",
          "Work out an alphabet order for the letters that appear in <code>words</code> which is consistent with the list, and return it as a string of those letters (each once). If several orders fit, any of them is accepted. If the list contradicts itself (for example it needs a cycle of precedences, or a longer word comes before its own prefix), return <code>\"\"</code>."],
    examples=[
        E(args=[["zx", "zy", "xy"]], expected="zxy", out="\"zxy\"", why="zx before zy gives x < y; zy before xy gives z < x."),
        E(args=[["bca", "bcb", "cc", "cab"]], expected="", out="\"\"", why="The pairs give a < b, b < c and c < a, which is a cycle."),
        E(args=[["abc", "ab"]], expected="", out="\"\"", why="\"abc\" cannot come before its own prefix \"ab\"."),
    ],
    constraints=["1 <= words.length <= 100", "1 <= words[i].length <= 100", "words[i] contains lowercase English letters only."],
    hints=["Only the first differing letter of two neighbouring words says anything about the order: it tells you x comes before y.",
           "Turn these facts into a directed graph over letters and look for an order consistent with all arrows: a topological sort.",
           "Remember letters with no constraints still belong in the answer, a cycle means return '', and a word followed by its own strict prefix is invalid."],
    starter="class Solution:\n    def alienOrder(self, words: list[str]) -> str:\n        pass\n",
    edges=[[["a"]], [["z", "z"]], [["a", "b"]], [["b", "a"]], [["ab", "a"]], [["a", "ab"]], [["wrt", "wrf", "er", "ett", "rftt"]], [["ba", "bc", "ac", "cab"]], [["abc", "ab"]], [["ab", "adc"]]],
    oracle=al_oracle, gen=al_gen, n_random=26,
    solutions=[
        sol("Kahn's algorithm (BFS topological sort)", "O(total characters)", "O(1) (alphabet is 26)",
            "Compare adjacent words to collect precedence edges and in-degrees. Repeatedly output letters with in-degree zero. If fewer letters are output than exist, there is a cycle.",
            """
from collections import deque


class Solution:
    def alienOrder(self, words: list[str]) -> str:
        adj = {c: set() for w in words for c in w}
        indeg = {c: 0 for c in adj}
        for a, b in zip(words, words[1:]):
            for x, y in zip(a, b):
                if x != y:
                    if y not in adj[x]:
                        adj[x].add(y)
                        indeg[y] += 1
                    break
            else:
                if len(a) > len(b):
                    return ""
        queue = deque(c for c in adj if indeg[c] == 0)
        order = []
        while queue:
            c = queue.popleft()
            order.append(c)
            for nxt in adj[c]:
                indeg[nxt] -= 1
                if indeg[nxt] == 0:
                    queue.append(nxt)
        return "".join(order) if len(order) == len(adj) else ""
"""),
        sol("DFS with three colours", "O(total characters)", "O(1) (alphabet is 26)",
            "Run DFS over the precedence graph. A letter that is revisited while still on the stack proves a cycle. Letters finishing in post-order, reversed, give a valid order.",
            """
class Solution:
    def alienOrder(self, words: list[str]) -> str:
        adj = {c: [] for w in words for c in w}
        for a, b in zip(words, words[1:]):
            for x, y in zip(a, b):
                if x != y:
                    adj[x].append(y)
                    break
            else:
                if len(a) > len(b):
                    return ""
        state = {}
        post = []

        def dfs(c):
            if c in state:
                return state[c] == 2
            state[c] = 1
            for nxt in adj[c]:
                if not dfs(nxt):
                    return False
            state[c] = 2
            post.append(c)
            return True

        for c in adj:
            if not dfs(c):
                return ""
        return "".join(reversed(post))
"""),
    ],
)


# ------------------------------------------------ 642 Design Search Autocomplete System
def ac_oracle(ops, args):
    sentences, times = args[0]
    counts = dict(zip(sentences, times))
    typed = ""
    out = [None]
    for op, a in zip(ops[1:], args[1:]):
        c = a[0]
        if c == "#":
            counts[typed] = counts.get(typed, 0) + 1
            typed = ""
            out.append([])
        else:
            typed += c
            hits = [s for s in counts if s.startswith(typed)]
            hits.sort(key=lambda s: (-counts[s], s))
            out.append(hits[:3])
    return out


def ac_gen(rng):
    alpha = "abc "
    pool = set()
    for _ in range(rng.randint(1, 6)):
        pool.add("".join(rng.choice("abc ") for _ in range(rng.randint(1, 5))).strip() or "a")
    sentences = sorted(pool)
    times = [rng.randint(1, 5) for _ in sentences]
    ops, args = ["AutocompleteSystem", ], [[sentences, times]]
    for _ in range(rng.randint(3, 4)):  # a few queries
        for _ in range(rng.randint(1, 5)):
            ops.append("input")
            args.append([rng.choice(alpha)])
        ops.append("input")
        args.append(["#"])
    return {"ops": ops, "args": args}


AUTOCOMPLETE = dict(
    slug="0642-design-search-autocomplete-system", number=642, title="Design Search Autocomplete System", difficulty="Hard",
    tags=["string", "design", "trie", "data-stream", "heap-priority-queue"],
    url=_lc("design-search-autocomplete-system"), style="design", function="",
    desc=["Build a search box helper. It starts out knowing a list of past searches, <code>sentences[i]</code>, each typed <code>times[i]</code> times.",
          "<code>AutocompleteSystem(sentences, times)</code> loads this history. <code>input(c)</code> receives the next typed character <code>c</code> (a lowercase letter, a space, or <code>'#'</code>).",
          "For a normal character, append it to the text typed so far and return the (at most) 3 best past searches that start with that text. Rank by number of times typed, highest first; break ties by ordinary ASCII string order (so a space sorts before letters, and \"go\" before \"gone\").",
          "When <code>c == '#'</code>, the typed text is a finished search: record it in the history (count +1, or create it with count 1), clear the typed text, and return an empty list.",
          "The tests call the methods in order; the first operation constructs the object."],
    examples=[
        E(ops=["AutocompleteSystem", "input", "input", "input", "input", "input", "input", "input"],
          args=[[["go home", "go to", "gone", "good day"], [3, 3, 1, 2]], ["g"], ["o"], [" "], ["#"], ["g"], ["o"], [" "]],
          expected=[None, ["go home", "go to", "good day"], ["go home", "go to", "good day"], ["go home", "go to"], [],
                    ["go home", "go to", "good day"], ["go home", "go to", "good day"], ["go home", "go to", "go "]],
          why="After '#' the text \"go \" is stored with count 1, so the second time \"go \" is typed it shows up as the third suggestion."),
    ],
    constraints=["1 <= sentences.length <= 100", "1 <= sentences[i].length <= 100", "times.length == sentences.length", "1 <= times[i] <= 50",
                 "c is a lowercase letter, ' ' or '#'.", "At most 200 calls to input."],
    hints=["Every call extends a prefix, so a trie (or a dictionary of prefix to matches) fits naturally.",
           "Store at each trie node the sentences passing through it, or walk the subtree and collect sentences with their counts; sort by (-count, sentence) and cut to 3.",
           "Remember to keep the current prefix between calls, to reset it on '#', and to remember that a dead end (no trie node) must stay dead until '#' arrives."],
    starter=("class AutocompleteSystem:\n\n    def __init__(self, sentences: list[str], times: list[int]):\n        pass\n\n"
             "    def input(self, c: str) -> list[str]:\n        pass\n"),
    edges=[
        {"ops": ["AutocompleteSystem", "input", "input", "input"], "args": [[["abc"], [1]], ["x"], ["#"], ["x"]]},
        {"ops": ["AutocompleteSystem", "input", "input", "input", "input"], "args": [[["a", "ab", "abc", "abd"], [2, 2, 2, 2]], ["a"], ["b"], ["c"], ["#"]]},
        {"ops": ["AutocompleteSystem", "input", "input", "input", "input", "input"], "args": [[["hi"], [1]], ["h"], ["z"], ["i"], ["#"], ["h"]]},
        {"ops": ["AutocompleteSystem", "input", "input", "input", "input", "input", "input"], "args": [[["a b", "ab", "a"], [1, 1, 1]], ["a"], [" "], ["#"], ["a"], [" "], ["b"]]},
        {"ops": ["AutocompleteSystem", "input", "input", "input", "input", "input"], "args": [[["abc", "abd", "abe", "abf"], [5, 5, 5, 5]], ["a"], ["b"], ["#"], ["a"], ["b"]]},
    ],
    oracle=ac_oracle, gen=ac_gen, n_random=22,
    solutions=[
        sol("Trie with per-node sentence counts", "O(L + m log m) per input", "O(total sentence length)",
            "Insert every sentence into a trie; each node knows which sentences end below it. On a character move a pointer down the trie (or mark the path dead) and sort the sentences stored below by (-count, text), returning the first three. On '#' bump the count and insert if new.",
            """
class AutocompleteSystem:

    def __init__(self, sentences: list[str], times: list[int]):
        self.count = {}
        self.root = {}
        for s, t in zip(sentences, times):
            self._add(s, t)
        self.node = self.root
        self.typed = ""

    def _add(self, s, t):
        if s not in self.count:
            node = self.root
            for ch in s:
                node = node.setdefault(ch, {})
                node.setdefault("#set", set()).add(s)
        self.count[s] = self.count.get(s, 0) + t

    def input(self, c: str) -> list[str]:
        if c == "#":
            self._add(self.typed, 1)
            self.typed = ""
            self.node = self.root
            return []
        self.typed += c
        if self.node is not None:
            self.node = self.node.get(c)
        if self.node is None:
            return []
        ranked = sorted(self.node["#set"], key=lambda s: (-self.count[s], s))
        return ranked[:3]
"""),
        sol("Prefix scan over a counter", "O(n * L) per input", "O(total sentence length)",
            "Keep a dictionary sentence -> count. For each typed character filter the dictionary with startswith, sort by (-count, text) and return the top three. Simple, and fine for at most 100 sentences.",
            """
class AutocompleteSystem:

    def __init__(self, sentences: list[str], times: list[int]):
        self.count = dict(zip(sentences, times))
        self.typed = ""

    def input(self, c: str) -> list[str]:
        if c == "#":
            self.count[self.typed] = self.count.get(self.typed, 0) + 1
            self.typed = ""
            return []
        self.typed += c
        hits = [s for s in self.count if s.startswith(self.typed)]
        hits.sort(key=lambda s: (-self.count[s], s))
        return hits[:3]
"""),
    ],
)


PROBLEMS = [MEETING_ROOMS, MEETING_ROOMS2, VALID_TREE, INDEX_PAIRS, GEN_ABBR, FACTORS, EMP_FREE,
            REARRANGE, ALIEN, AUTOCOMPLETE]
