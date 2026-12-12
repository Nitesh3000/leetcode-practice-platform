"""Seed pack H3: more dynamic programming (bitmask, interval, digit DP, string DP, matrix counting)."""
import itertools
import re
from collections import deque
from functools import lru_cache

from seedlib import E, LEETCODE, sol
from seed_packH1 import mk


def rs(rng, n, alpha="ab"):
    return "".join(rng.choice(alpha) for _ in range(n))


# ------------------------------------------------------------ 1349 Maximum Students Taking Exam
def o1349(seats):
    cells = [(i, j) for i, row in enumerate(seats) for j, ch in enumerate(row) if ch == "."]

    def clash(a, b):
        (r1, c1), (r2, c2) = a, b
        return (r1 == r2 and abs(c1 - c2) == 1) or (abs(r1 - r2) == 1 and abs(c1 - c2) == 1)

    best = 0
    for mask in range(1 << len(cells)):
        chosen = [cells[i] for i in range(len(cells)) if mask >> i & 1]
        if len(chosen) > best and not any(clash(a, b) for a, b in itertools.combinations(chosen, 2)):
            best = len(chosen)
    return best


def g1349(rng):
    while True:
        r, c = rng.randint(1, 4), rng.randint(1, 4)
        g = [["." if rng.random() < rng.choice([0.6, 0.8, 1.0]) else "#" for _ in range(c)] for _ in range(r)]
        if sum(row.count(".") for row in g) <= 12:
            return [g]


P1349 = mk(1349, "maximum-students-taking-exam", "Maximum Students Taking Exam", "Hard", ["dynamic-programming", "bitmask", "matrix", "graph"],
           "maxStudents", ["seats"], "seats: list[list[str]]) -> int",
           desc=["A classroom is a grid <code>seats</code> where <code>'.'</code> is a usable seat and <code>'#'</code> is a broken one. Students can copy from a neighbour who sits directly to their left or right, or diagonally in front of them (upper left or upper right). They cannot see straight ahead or straight behind.",
                 "Place students on usable seats so that nobody can copy from anybody. Return the largest number of students that can sit the exam."],
           examples=[E(args=[[["#", ".", "#", "#", ".", "#"], [".", "#", "#", "#", "#", "."], ["#", ".", "#", "#", ".", "#"]]], expected=4, why="Every usable seat can be taken: no two are side by side or diagonal."),
                     E(args=[[[".", "#"], ["#", "#"], ["#", "."], ["#", "#"], [".", "#"]]], expected=3)],
           constraints=["1 <= rows <= 8", "1 <= columns <= 8", "seats[i][j] is '.' or '#'"],
           hints=["Two seats conflict when they are in the same row and adjacent columns, or in adjacent rows and adjacent columns.",
                  "Describe a row as a bitmask of occupied seats. A mask is valid if it uses only good seats and has no two adjacent bits.",
                  "dp[row][mask] = popcount(mask) + best dp[row - 1][prev] over compatible previous masks (no overlap with mask << 1 or mask >> 1). Alternatively view the conflicts as a bipartite graph and use n - maximum matching."],
           edges=[[[["#"]]], [[["."]]], [[[".", "."]]], [[["."], ["."]]], [[[".", ".", "."], [".", ".", "."]]], [[["#", "#"], ["#", "#"]]], [[[".", "#", "."], ["#", ".", "#"]]]],
           oracle=o1349, gen=g1349, n_random=26,
           solutions=[
               sol("Row-mask DP", "O(rows * 4^cols)", "O(2^cols)", "Enumerate valid masks per row and, for each, take the best compatible mask of the previous row.",
                   """
class Solution:
    def maxStudents(self, seats: list[list[str]]) -> int:
        m, n = len(seats), len(seats[0])
        prev = {0: 0}
        for i in range(m):
            ok = sum(1 << j for j in range(n) if seats[i][j] == '.')
            cur = {}
            for mask in range(1 << n):
                if mask & ~ok or mask & (mask << 1):
                    continue
                best = max((v for pm, v in prev.items() if not (mask & (pm << 1)) and not (mask & (pm >> 1))), default=-1)
                if best >= 0:
                    cur[mask] = best + bin(mask).count('1')
            prev = cur
        return max(prev.values())
"""),
               sol("Bipartite matching (independent set)", "O(V * E)", "O(V + E)", "The conflict graph only joins seats in neighbouring columns, so seats of even columns and seats of odd columns form a bipartite graph. The biggest set without conflicts has size V - (maximum matching).",
                   """
class Solution:
    def maxStudents(self, seats: list[list[str]]) -> int:
        m, n = len(seats), len(seats[0])
        good = [(i, j) for i in range(m) for j in range(n) if seats[i][j] == '.']
        ids = {p: k for k, p in enumerate(good)}
        adj = {}
        for (i, j) in good:
            if j % 2 == 0:
                adj[(i, j)] = [(a, b) for a in (i - 1, i, i + 1) for b in (j - 1, j + 1) if (a, b) in ids]
        match = {}

        def try_match(u, seen):
            for v in adj[u]:
                if v in seen:
                    continue
                seen.add(v)
                if v not in match or try_match(match[v], seen):
                    match[v] = u
                    return True
            return False

        matched = sum(1 for u in adj if try_match(u, set()))
        return len(good) - matched
"""),
           ])


# ------------------------------------------------------------ 1547 Minimum Cost to Cut a Stick
def o1547(n, cuts):
    best = None
    for order in itertools.permutations(cuts):
        points = [0, n]
        cost = 0
        for c in order:
            lo = max(p for p in points if p < c)
            hi = min(p for p in points if p > c)
            cost += hi - lo
            points.append(c)
        best = cost if best is None else min(best, cost)
    return best


def g1547(rng):
    n = rng.randint(2, 30)
    k = rng.randint(1, min(6, n - 1))
    return [n, rng.sample(range(1, n), k)]


P1547 = mk(1547, "minimum-cost-to-cut-a-stick", "Minimum Cost to Cut a Stick", "Hard", ["dynamic-programming", "interval-dp", "sorting"],
           "minCost", ["n", "cuts"], "n: int, cuts: list[int]) -> int",
           desc=["A wooden stick of length <code>n</code> has marks at positions <code>0</code> to <code>n</code>. You must cut it at every position listed in <code>cuts</code>, in any order you like. The cost of one cut is the <b>length of the piece being cut</b> at that moment, and each cut splits that piece in two.",
                 "Return the smallest total cost of making all the cuts."],
           examples=[E(args=[7, [1, 3, 4, 5]], expected=16, why="Cut in the order 3, 5, 1, 4: costs 7 + 4 + 3 + 2 = 16."),
                     E(args=[9, [5, 6, 1, 4, 2]], expected=22)],
           constraints=["2 <= n <= 10^6", "1 <= cuts.length <= min(n - 1, 100)", "1 <= cuts[i] <= n - 1", "All cut positions are distinct"],
           hints=["Try the cut that is made first (on the whole stick) and see that the two halves are independent sub-problems.",
                  "Sort the cuts and add 0 and n as boundaries. Let f(i, j) be the cheapest way to make every cut strictly between boundaries i and j.",
                  "f(i, j) = (pos[j] - pos[i]) + min over k in (i, j) of f(i, k) + f(k, j); f(i, i + 1) = 0."],
           edges=[[2, [1]], [3, [1]], [3, [1, 2]], [10, [5]], [10, [2, 4, 6, 8]], [12, [1, 2, 3, 4, 5]], [30, [29, 1, 15]]],
           oracle=o1547, gen=g1547, n_random=26,
           solutions=[
               sol("Interval DP over sorted cuts", "O(c^3)", "O(c^2)", "Add the stick ends to the sorted cut list. The cost of the first cut inside segment (i, j) is its full length, and each side is a smaller segment.",
                   """
class Solution:
    def minCost(self, n: int, cuts: list[int]) -> int:
        pos = [0] + sorted(cuts) + [n]
        m = len(pos)
        dp = [[0] * m for _ in range(m)]
        for length in range(2, m):
            for i in range(m - length):
                j = i + length
                dp[i][j] = pos[j] - pos[i] + min(dp[i][k] + dp[k][j] for k in range(i + 1, j))
        return dp[0][m - 1]
"""),
               sol("Top-down with memo", "O(c^3)", "O(c^2)", "f(i, j) is the cheapest way to cut a segment: try every possible first cut inside it.",
                   """
from functools import lru_cache


class Solution:
    def minCost(self, n: int, cuts: list[int]) -> int:
        pos = [0] + sorted(cuts) + [n]

        @lru_cache(None)
        def f(i, j):
            if j - i < 2:
                return 0
            return pos[j] - pos[i] + min(f(i, k) + f(k, j) for k in range(i + 1, j))

        return f(0, len(pos) - 1)
"""),
           ])


# ------------------------------------------------------------ 44 Wildcard Matching
def o44(s, p):
    rx = "".join("." if ch == "?" else ".*" if ch == "*" else re.escape(ch) for ch in p)
    return re.fullmatch(rx, s, re.S) is not None


def g44(rng):
    s = rs(rng, rng.randint(0, 7), "abc")
    if rng.random() < 0.5:  # a pattern derived from s, so that matches are common
        p = []
        for ch in s:
            r = rng.random()
            p.append(ch if r < 0.5 else "?" if r < 0.75 else "*" if r < 0.9 else "")
        if rng.random() < 0.3:
            p.insert(rng.randint(0, len(p)), "*")
        return [s, "".join(p)]
    return [s, "".join(rng.choice("abc?*") for _ in range(rng.randint(0, 6)))]


P44 = mk(44, "wildcard-matching", "Wildcard Matching", "Hard", ["dynamic-programming", "greedy", "string", "two-pointers"],
         "isMatch", ["s", "p"], "s: str, p: str) -> bool",
         desc=["Decide whether the whole text <code>s</code> matches the pattern <code>p</code>. In the pattern, <code>'?'</code> matches any single character and <code>'*'</code> matches any sequence of characters, including the empty one. Every other character must match itself. The match has to cover all of <code>s</code>, not just a part."],
         examples=[E(args=["aa", "a"], expected=False, why="The pattern only covers one character."),
                   E(args=["aa", "*"], expected=True),
                   E(args=["cb", "?a"], expected=False, why="'?' matches 'c' but 'a' does not match 'b'.")],
         constraints=["0 <= s.length, p.length <= 2000", "s has only lowercase letters", "p has lowercase letters, '?' and '*'"],
         hints=["Define match[i][j] as 'the first i characters of s match the first j characters of p'.",
                "For '?' or an equal letter: match[i][j] = match[i - 1][j - 1]. For '*': it matches empty (match[i][j - 1]) or swallows one more character (match[i - 1][j]).",
                "A greedy alternative remembers the position of the last '*' and, on a mismatch, lets that star absorb one more character of s."],
         edges=[["", ""], ["", "*"], ["", "?"], ["a", ""], ["abc", "a*c"], ["abc", "*?*"], ["ab", "*a"], ["acdcb", "a*c?b"], ["adceb", "*a*b"]],
         oracle=o44, gen=g44, n_random=28,
         solutions=[
             sol("2D DP", "O(|s| * |p|)", "O(|s| * |p|)", "match[i][j] combines the three rules: letters/'?' consume one character of each, '*' either vanishes or consumes one character of s.",
                 """
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        m, n = len(s), len(p)
        dp = [[False] * (n + 1) for _ in range(m + 1)]
        dp[0][0] = True
        for j in range(1, n + 1):
            if p[j - 1] == '*':
                dp[0][j] = dp[0][j - 1]
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if p[j - 1] == '*':
                    dp[i][j] = dp[i][j - 1] or dp[i - 1][j]
                elif p[j - 1] in ('?', s[i - 1]):
                    dp[i][j] = dp[i - 1][j - 1]
        return dp[m][n]
"""),
             sol("Greedy with star backtracking", "O(|s| * |p|) worst, usually linear", "O(1)", "Walk both strings. Remember where the last star was and which character of s it had reached; on a mismatch return to it and let it swallow one more character.",
                 """
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        i = j = 0
        star = -1
        mark = 0
        while i < len(s):
            if j < len(p) and (p[j] == '?' or p[j] == s[i]):
                i += 1
                j += 1
            elif j < len(p) and p[j] == '*':
                star = j
                mark = i
                j += 1
            elif star != -1:
                j = star + 1
                mark += 1
                i = mark
            else:
                return False
        while j < len(p) and p[j] == '*':
            j += 1
        return j == len(p)
"""),
         ])


# ------------------------------------------------------------ 87 Scramble String
@lru_cache(None)
def _scrambles(s):
    if len(s) == 1:
        return frozenset([s])
    out = set()
    for i in range(1, len(s)):
        for a in _scrambles(s[:i]):
            for b in _scrambles(s[i:]):
                out.add(a + b)
                out.add(b + a)
    return frozenset(out)


def o87(s1, s2):
    return s2 in _scrambles(s1)


def g87(rng):
    s1 = rs(rng, rng.randint(1, 7), rng.choice(["abc", "abcd"]))

    def scr(s):
        if len(s) == 1:
            return s
        i = rng.randint(1, len(s) - 1)
        a, b = scr(s[:i]), scr(s[i:])
        return b + a if rng.random() < 0.5 else a + b

    r = rng.random()
    if r < 0.3:
        return [s1, scr(s1)]
    if r < 0.55:
        chars = list(s1)
        rng.shuffle(chars)
        return [s1, "".join(chars)]
    t = list(scr(s1))
    t[rng.randrange(len(t))] = rng.choice("abcd")
    return [s1, "".join(t)]


P87 = mk(87, "scramble-string", "Scramble String", "Hard", ["dynamic-programming", "string", "recursion"],
         "isScramble", ["s1", "s2"], "s1: str, s2: str) -> bool",
         desc=["A string can be <i>scrambled</i> by this recursive process: if its length is 1 stop. Otherwise cut it at some position into two non-empty parts <code>x</code> and <code>y</code>, optionally swap them (giving <code>y + x</code> instead of <code>x + y</code>), and scramble each of the two parts the same way, independently.",
               "Given two strings of equal length, return <code>True</code> if <code>s2</code> can be obtained by scrambling <code>s1</code>."],
         examples=[E(args=["great", "rgeat"], expected=True, why="great -> gr|eat -> swap not needed at the first cut, then gr -> rg and eat stays."),
                   E(args=["abcde", "caebd"], expected=False),
                   E(args=["a", "a"], expected=True)],
         constraints=["s1.length == s2.length", "1 <= s1.length <= 30", "Strings use lowercase letters"],
         hints=["Try every cut position of s1. For a cut of length k the left part of s1 must match either the first k characters of s2 (no swap) or the last k characters (swap).",
                "Write isScramble(a, b) recursively and memoise it on the pair of substrings.",
                "Prune early: two strings with different letter counts can never be scrambles of each other."],
         edges=[["a", "b"], ["ab", "ba"], ["ab", "ab"], ["abc", "bca"], ["abcd", "dacb"], ["aab", "aba"], ["abb", "bba"]],
         oracle=o87, gen=g87, n_random=28,
         solutions=[
             sol("Memoised recursion with count pruning", "O(n^4)", "O(n^3)", "Split at every position and test both the no-swap and swap pairings recursively; cache results per (start1, start2, length) or per substring pair.",
                 """
from functools import lru_cache


class Solution:
    def isScramble(self, s1: str, s2: str) -> bool:
        @lru_cache(None)
        def go(a, b):
            if a == b:
                return True
            if sorted(a) != sorted(b):
                return False
            n = len(a)
            for k in range(1, n):
                if go(a[:k], b[:k]) and go(a[k:], b[k:]):
                    return True
                if go(a[:k], b[n - k:]) and go(a[k:], b[:n - k]):
                    return True
            return False

        return go(s1, s2)
"""),
             sol("Bottom-up interval DP", "O(n^4)", "O(n^3)", "dp[len][i][j] says whether s1[i:i + len] is a scramble of s2[j:j + len]; build it from shorter lengths.",
                 """
class Solution:
    def isScramble(self, s1: str, s2: str) -> bool:
        n = len(s1)
        dp = [[[False] * n for _ in range(n)] for _ in range(n + 1)]
        for i in range(n):
            for j in range(n):
                dp[1][i][j] = s1[i] == s2[j]
        for length in range(2, n + 1):
            for i in range(n - length + 1):
                for j in range(n - length + 1):
                    for k in range(1, length):
                        if (dp[k][i][j] and dp[length - k][i + k][j + k]) or \\
                           (dp[k][i][j + length - k] and dp[length - k][i + k][j]):
                            dp[length][i][j] = True
                            break
        return dp[n][0][0]
"""),
         ])


# ------------------------------------------------------------ 368 Largest Divisible Subset
def o368(nums):
    nums = sorted(nums)
    best = []
    for mask in range(1 << len(nums)):
        sub = [nums[i] for i in range(len(nums)) if mask >> i & 1]
        if (len(sub), [-x for x in sub]) > (len(best), [-x for x in best]) and all(b % a == 0 for a, b in zip(sub, sub[1:])):
            best = sub
    return best


def chk368(raw, expected):
    return ("len(result) == %d and len(set(result)) == len(result) and set(result) <= set(nums) and "
            "all(a %% b == 0 or b %% a == 0 for a in result for b in result)" % len(expected))


def g368(rng):
    return [rng.sample(range(1, rng.choice([12, 30, 64])), rng.randint(1, 9))]


P368 = mk(368, "largest-divisible-subset", "Largest Divisible Subset", "Medium", ["dynamic-programming", "math", "sorting"],
          "largestDivisibleSubset", ["nums"], "nums: list[int]) -> list[int]", check_fn=chk368, no_expected=True,
          desc=["Given a list of distinct positive integers <code>nums</code>, find the largest subset in which, for every two numbers <code>a</code> and <code>b</code> of the subset, either <code>a</code> divides <code>b</code> or <code>b</code> divides <code>a</code>.",
                "Return that subset in any order. If several subsets have the maximum size, <b>any one of them is accepted</b>: the judge checks the size and the divisibility rule."],
          examples=[E(args=[[1, 2, 3]], expected=[1, 2], why="[1, 3] is just as good."),
                    E(args=[[1, 2, 4, 8]], expected=[1, 2, 4, 8])],
          constraints=["1 <= nums.length <= 1000", "1 <= nums[i] <= 2 * 10^9", "All numbers are distinct"],
          hints=["If a divides b and b divides c, then a divides c. So after sorting, only neighbouring elements of a chain have to be compared.",
                 "Sort the numbers. Let best[i] be the size of the largest valid subset whose largest element is nums[i].",
                 "best[i] = 1 + max(best[j]) over j < i with nums[i] % nums[j] == 0. Keep a parent pointer to rebuild the subset."],
          edges=[[[7]], [[2, 3]], [[4, 2]], [[1, 2, 4, 8, 3]], [[3, 6, 9, 18]], [[5, 10, 20, 7, 14]]],
          oracle=o368, gen=g368, n_random=26,
          solutions=[
              sol("Sort + DP with parents", "O(n^2)", "O(n)", "After sorting, chain[i] is the longest divisor chain ending at nums[i]. Remember the previous index so the chain can be rebuilt from the best end.",
                  """
class Solution:
    def largestDivisibleSubset(self, nums: list[int]) -> list[int]:
        nums = sorted(nums)
        n = len(nums)
        size = [1] * n
        parent = [-1] * n
        for i in range(n):
            for j in range(i):
                if nums[i] % nums[j] == 0 and size[j] + 1 > size[i]:
                    size[i] = size[j] + 1
                    parent[i] = j
        i = max(range(n), key=lambda k: size[k])
        out = []
        while i != -1:
            out.append(nums[i])
            i = parent[i]
        return out[::-1]
"""),
              sol("Memoised longest chain per start", "O(n^2)", "O(n)", "From each number take the best chain that starts there and continues with a larger multiple; memoise by index.",
                  """
from functools import lru_cache


class Solution:
    def largestDivisibleSubset(self, nums: list[int]) -> list[int]:
        nums = sorted(nums)
        n = len(nums)

        @lru_cache(None)
        def chain(i):
            best = []
            for j in range(i + 1, n):
                if nums[j] % nums[i] == 0:
                    cand = chain(j)
                    if len(cand) > len(best):
                        best = cand
            return [nums[i]] + best

        return max((chain(i) for i in range(n)), key=len)
"""),
          ])


# ------------------------------------------------------------ 801 Minimum Swaps To Make Sequences Increasing
def o801(nums1, nums2):
    n = len(nums1)
    best = None
    for mask in range(1 << n):
        a = [nums2[i] if mask >> i & 1 else nums1[i] for i in range(n)]
        b = [nums1[i] if mask >> i & 1 else nums2[i] for i in range(n)]
        if all(a[i] < a[i + 1] and b[i] < b[i + 1] for i in range(n - 1)):
            c = bin(mask).count("1")
            best = c if best is None else min(best, c)
    return best


def g801(rng):
    n = rng.randint(2, 8)
    x, y = 0, rng.randint(0, 6)
    a, b = [], []
    for _ in range(n):
        x += rng.randint(1, 6)
        y += rng.randint(1, 6)
        a.append(x)
        b.append(y)
    n1, n2 = [], []
    for u, v in zip(a, b):
        if rng.random() < 0.5:
            u, v = v, u
        n1.append(u)
        n2.append(v)
    return [n1, n2]


P801 = mk(801, "minimum-swaps-to-make-sequences-increasing", "Minimum Swaps To Make Sequences Increasing", "Hard", ["dynamic-programming"],
          "minSwap", ["nums1", "nums2"], "nums1: list[int], nums2: list[int]) -> int",
          desc=["Two integer lists <code>nums1</code> and <code>nums2</code> of the same length are given. In one operation you may swap <code>nums1[i]</code> with <code>nums2[i]</code> (the two elements at the <b>same</b> index).",
                "Return the smallest number of swaps that makes both lists strictly increasing. The input is built so that this is always possible."],
          examples=[E(args=[[1, 3, 5, 4], [1, 2, 3, 7]], expected=1, why="Swap index 3: the lists become [1, 3, 5, 7] and [1, 2, 3, 4]."),
                    E(args=[[0, 3, 5, 8, 9], [2, 1, 4, 6, 9]], expected=1)],
          constraints=["2 <= nums1.length <= 10^5", "nums2.length == nums1.length", "0 <= nums1[i], nums2[i] <= 2 * 10^5", "A solution always exists"],
          hints=["At each index there are only two situations: the pair is swapped or it is not.",
                 "Track keep[i] and swap[i], the fewest swaps for the prefix up to i when index i is not / is swapped.",
                 "If both lists already increase without touching index i, a state can come from the same state of i - 1; if they increase crosswise, it can come from the opposite state. Both can hold at once."],
          edges=[[[1, 2], [3, 4]], [[1, 4], [2, 3]], [[1, 2, 3], [4, 5, 6]], [[3, 4, 5], [1, 2, 6]], [[1, 5, 3, 7], [4, 2, 6, 8]]],
          oracle=o801, gen=g801, n_random=26,
          solutions=[
              sol("Two-state DP", "O(n)", "O(1)", "For each position keep the cheapest cost if the pair is kept as is, and if it is swapped. Transitions depend on whether the previous pair is already smaller as is, crosswise, or both.",
                  """
class Solution:
    def minSwap(self, nums1: list[int], nums2: list[int]) -> int:
        keep, swap = 0, 1
        for i in range(1, len(nums1)):
            nk, ns = float('inf'), float('inf')
            if nums1[i - 1] < nums1[i] and nums2[i - 1] < nums2[i]:
                nk = min(nk, keep)
                ns = min(ns, swap + 1)
            if nums1[i - 1] < nums2[i] and nums2[i - 1] < nums1[i]:
                nk = min(nk, swap)
                ns = min(ns, keep + 1)
            keep, swap = nk, ns
        return min(keep, swap)
"""),
              sol("Memoised recursion over (index, swapped?)", "O(n)", "O(n)", "f(i, s) is the fewest further swaps for positions i.. given whether position i - 1 was swapped; try swapping or keeping position i when it keeps both lists increasing.",
                  """
import sys
from functools import lru_cache


class Solution:
    def minSwap(self, nums1: list[int], nums2: list[int]) -> int:
        sys.setrecursionlimit(20000)
        n = len(nums1)

        def vals(i, s):
            return (nums2[i], nums1[i]) if s else (nums1[i], nums2[i])

        @lru_cache(None)
        def f(i, s):
            if i == n - 1:
                return 0
            a, b = vals(i, s)
            best = float('inf')
            for t in (0, 1):
                c, d = vals(i + 1, t)
                if a < c and b < d:
                    best = min(best, t + f(i + 1, t))
            return best

        return min(f(0, 0), 1 + f(0, 1))
"""),
          ])


# ------------------------------------------------------------ 1000 Minimum Cost to Merge Stones
def o1000(stones, k):
    INF = float("inf")

    @lru_cache(None)
    def f(t):
        if len(t) == 1:
            return 0
        best = INF
        for i in range(len(t) - k + 1):
            m = sum(t[i:i + k])
            best = min(best, m + f(t[:i] + (m,) + t[i + k:]))
        return best

    r = f(tuple(stones))
    return -1 if r == INF else r


def g1000(rng):
    return [[rng.randint(1, 9) for _ in range(rng.randint(1, 7))], rng.randint(2, 4)]


P1000 = mk(1000, "minimum-cost-to-merge-stones", "Minimum Cost to Merge Stones", "Hard", ["dynamic-programming", "interval-dp"],
           "mergeStones", ["stones", "k"], "stones: list[int], k: int) -> int",
           desc=["There is a row of piles of stones, <code>stones[i]</code> stones in pile <code>i</code>. One move takes exactly <code>k</code> <b>consecutive</b> piles and merges them into a single pile; the move costs the total number of stones in those <code>k</code> piles, and the new pile holds that many stones.",
                 "Return the minimum total cost of merging all piles into one pile, or <code>-1</code> if it cannot be done."],
           examples=[E(args=[[3, 2, 4, 1], 2], expected=20, why="[3, 2, 4, 1] -> [5, 4, 1] (cost 5) -> [5, 5] (cost 5) -> [10] (cost 10): 20."),
                     E(args=[[3, 2, 4, 1], 3], expected=-1, why="After one merge of three piles two piles remain, which cannot be merged by a group of three."),
                     E(args=[[3, 5, 1, 2, 6], 3], expected=25)],
           constraints=["1 <= stones.length <= 30", "2 <= k <= 30", "1 <= stones[i] <= 100"],
           hints=["Every merge removes k - 1 piles, so a single pile is reachable only when (n - 1) is divisible by (k - 1).",
                  "Let dp[i][j] be the cheapest way to merge piles i..j into as few piles as possible (between 1 and k - 1). Split the range at positions that step by k - 1.",
                  "When (j - i) is divisible by (k - 1), the range collapses into one pile and costs an extra sum(stones[i..j]); use prefix sums."],
           edges=[[[5], 2], [[5, 6], 2], [[5, 6], 3], [[1, 1, 1, 1], 2], [[1, 1, 1, 1], 4], [[9, 1, 9, 1, 9], 3], [[2, 3, 4, 5, 6, 7, 8], 4]],
           oracle=o1000, gen=g1000, n_random=26,
           solutions=[
               sol("Interval DP with prefix sums", "O(n^3 / k)", "O(n^2)", "dp[i][j] is the cheapest cost to reduce piles i..j as far as possible. Combine a prefix i..m (merged into one) with the remaining m + 1..j, stepping m by k - 1; add the range sum when the whole range becomes a single pile.",
                   """
class Solution:
    def mergeStones(self, stones: list[int], k: int) -> int:
        n = len(stones)
        if (n - 1) % (k - 1):
            return -1
        pre = [0]
        for x in stones:
            pre.append(pre[-1] + x)
        INF = float('inf')
        dp = [[0] * n for _ in range(n)]
        for length in range(2, n + 1):
            for i in range(n - length + 1):
                j = i + length - 1
                dp[i][j] = min(dp[i][m] + dp[m + 1][j] for m in range(i, j, k - 1))
                if (length - 1) % (k - 1) == 0:
                    dp[i][j] += pre[j + 1] - pre[i]
        return dp[0][n - 1]
"""),
               sol("Memoised search over the pile list", "exponential (tiny inputs)", "O(states)", "Literally simulate the process: from a tuple of piles try every window of k piles, merge it, and recurse. Memoise on the tuple. Only usable for small n, but it follows the statement exactly.",
                   """
from functools import lru_cache


class Solution:
    def mergeStones(self, stones: list[int], k: int) -> int:
        INF = float('inf')

        @lru_cache(None)
        def f(t):
            if len(t) == 1:
                return 0
            best = INF
            for i in range(len(t) - k + 1):
                m = sum(t[i:i + k])
                best = min(best, m + f(t[:i] + (m,) + t[i + k:]))
            return best

        r = f(tuple(stones))
        return -1 if r == INF else r
"""),
           ])


# ------------------------------------------------------------ 132 Palindrome Partitioning II
def o132(s):
    n = len(s)
    best = n
    for mask in range(1 << (n - 1)):
        parts, start = [], 0
        for i in range(n - 1):
            if mask >> i & 1:
                parts.append(s[start:i + 1])
                start = i + 1
        parts.append(s[start:])
        if all(p == p[::-1] for p in parts):
            best = min(best, len(parts) - 1)
    return best


def g132(rng):
    if rng.random() < 0.5:
        return [rs(rng, rng.randint(3, 10), rng.choice(["ab", "abc"]))]
    base = rs(rng, rng.randint(1, 4), rng.choice(["ab", "abc"]))
    s = base + (base[::-1] if rng.random() < 0.5 else rs(rng, rng.randint(0, 4), "ab"))
    return [s[:rng.randint(1, len(s))] if rng.random() < 0.5 else s]


P132 = mk(132, "palindrome-partitioning-ii", "Palindrome Partitioning II", "Hard", ["dynamic-programming", "string"],
          "minCut", ["s"], "s: str) -> int",
          desc=["Cut the string <code>s</code> into consecutive pieces so that every piece is a palindrome. Return the smallest number of <b>cuts</b> needed (a string that is already a palindrome needs 0 cuts)."],
          examples=[E(args=["aab"], expected=1, why="\"aa\" | \"b\"."), E(args=["a"], expected=0), E(args=["ab"], expected=1)],
          constraints=["1 <= s.length <= 2000", "s consists of lowercase English letters"],
          hints=["First precompute pal[i][j], whether s[i..j] is a palindrome, using pal[i][j] = (s[i] == s[j] and pal[i + 1][j - 1]).",
                 "Let cuts[j] be the fewest cuts for the prefix s[:j + 1]. If the whole prefix is a palindrome it is 0.",
                 "Otherwise cuts[j] = min(cuts[i - 1] + 1) over i for which s[i..j] is a palindrome."],
          edges=[["aa"], ["abc"], ["aba"], ["abab"], ["aaaa"], ["abcba"], ["abccbaabc"]],
          oracle=o132, gen=g132, n_random=28,
          solutions=[
              sol("Palindrome table + prefix DP", "O(n^2)", "O(n^2)", "Mark every palindromic substring in a table, then compute the cheapest cut count of each prefix from the palindromes that end there.",
                  """
class Solution:
    def minCut(self, s: str) -> int:
        n = len(s)
        pal = [[False] * n for _ in range(n)]
        for i in range(n - 1, -1, -1):
            for j in range(i, n):
                if s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1]):
                    pal[i][j] = True
        cuts = [0] * n
        for j in range(n):
            if pal[0][j]:
                cuts[j] = 0
            else:
                cuts[j] = min(cuts[i - 1] + 1 for i in range(1, j + 1) if pal[i][j])
        return cuts[n - 1]
"""),
              sol("Expand around centres", "O(n^2)", "O(n)", "Instead of a table, grow every palindrome outward from each centre and relax cuts[right] with cuts[left - 1] + 1 as it grows.",
                  """
class Solution:
    def minCut(self, s: str) -> int:
        n = len(s)
        cuts = list(range(-1, n))  # cuts[j + 1] = fewest cuts for s[:j + 1]
        for c in range(n):
            for l, r in ((c, c), (c, c + 1)):
                while l >= 0 and r < n and s[l] == s[r]:
                    cuts[r + 1] = min(cuts[r + 1], cuts[l] + 1)
                    l -= 1
                    r += 1
        return cuts[n]
"""),
          ])


# ------------------------------------------------------------ 902 Numbers At Most N Given Digit Set
def o902(digits, n):
    allowed = set(digits)
    return sum(1 for x in range(1, n + 1) if set(str(x)) <= allowed)


def g902(rng):
    ds = sorted(rng.sample("123456789", rng.randint(1, 4)))
    return [ds, rng.randint(1, 6000)]


P902 = mk(902, "numbers-at-most-n-given-digit-set", "Numbers At Most N Given Digit Set", "Hard", ["math", "dynamic-programming", "digit-dp", "binary-search"],
          "atMostNGivenDigitSet", ["digits", "n"], "digits: list[str], n: int) -> int",
          desc=["You have a sorted list <code>digits</code> of distinct non-zero digit characters, and you may use each of them any number of times to write positive integers (so with digits <code>[\"1\", \"3\"]</code> you can write 1, 3, 11, 13, 31, 33, 111, ...).",
                "Return how many positive integers that can be written this way are less than or equal to <code>n</code>."],
          examples=[E(args=[["1", "3", "5", "7"], 100], expected=20, why="4 one-digit numbers and 16 two-digit numbers."),
                    E(args=[["1", "4", "9"], 1000], expected=39, why="3 + 9 + 27 numbers with 1, 2 and 3 digits; all of them are below 1000."),
                    E(args=[["7"], 8], expected=1)],
          constraints=["1 <= digits.length <= 9", "digits[i] is a digit from '1' to '9'", "digits is sorted in increasing order", "1 <= n <= 10^9"],
          hints=["Count by length. Any number with fewer digits than n is automatically smaller: with d digits available that is d^1 + d^2 + ... + d^(len - 1).",
                 "For numbers with exactly as many digits as n, walk through the digits of n from the left. At each position, every available digit strictly smaller than n's digit allows any remaining combination.",
                 "If n's current digit is itself available, continue to the next position with it; otherwise stop. If you get through all positions, n itself is also writable (+1)."],
          edges=[[["1"], 1], [["1"], 10], [["1"], 11], [["2"], 1], [["9"], 99], [["1", "2", "3"], 321], [["1", "2", "3"], 322], [["5", "6"], 5999]],
          oracle=o902, gen=g902, n_random=26,
          solutions=[
              sol("Digit-by-digit counting", "O(len(n) * d)", "O(1)", "Count all shorter lengths, then scan the digits of n: smaller allowed digits at a position multiply by d^(remaining positions); stop early if n's digit is not allowed.",
                  """
class Solution:
    def atMostNGivenDigitSet(self, digits: list[str], n: int) -> int:
        s = str(n)
        L, d = len(s), len(digits)
        total = sum(d ** k for k in range(1, L))
        for i, ch in enumerate(s):
            total += sum(1 for x in digits if x < ch) * d ** (L - i - 1)
            if ch not in digits:
                return total
        return total + 1
"""),
              sol("Memoised digit DP with a tight flag", "O(len(n) * d)", "O(len(n))", "f(pos, tight, started) counts completions. While tight the next digit may not exceed n's digit; a number may also stop being 'unstarted' only by using a digit.",
                  """
from functools import lru_cache


class Solution:
    def atMostNGivenDigitSet(self, digits: list[str], n: int) -> int:
        s = str(n)
        L = len(s)

        @lru_cache(None)
        def f(pos, tight, started):
            if pos == L:
                return 1 if started else 0
            total = 0
            if not started:
                total += f(pos + 1, False, False)  # leave this position empty (shorter number)
            limit = s[pos] if tight else '9'
            for x in digits:
                if x <= limit:
                    total += f(pos + 1, tight and x == s[pos], True)
            return total

        return f(0, True, False)
"""),
          ])


# ------------------------------------------------------------ 233 Number of Digit One
def o233(n):
    return sum(str(x).count("1") for x in range(1, n + 1))


def g233(rng):
    return [rng.randint(0, rng.choice([100, 2000, 20000]))]


P233 = mk(233, "number-of-digit-one", "Number of Digit One", "Hard", ["math", "dynamic-programming", "recursion"],
          "countDigitOne", ["n"], "n: int) -> int",
          desc=["Count how many times the digit <code>1</code> appears when you write down every integer from <code>0</code> to <code>n</code> in decimal. For example, the numbers up to 13 contain the digit 1 in 1, 10, 11 (twice), 12 and 13, which is 6 occurrences."],
          examples=[E(args=[13], expected=6), E(args=[0], expected=0)],
          constraints=["0 <= n <= 10^9"],
          hints=["Counting digit by digit for every number is too slow for n up to a billion. Count per decimal position instead.",
                 "For the position with place value m (1, 10, 100, ...), split n into high = n // (10m), cur = (n // m) % 10 and low = n % m.",
                 "Ones at that position: high * m if cur == 0; high * m + low + 1 if cur == 1; (high + 1) * m if cur > 1. Sum over all positions."],
          edges=[[1], [9], [10], [11], [99], [100], [101], [199], [1000]],
          oracle=o233, gen=g233, n_random=26,
          solutions=[
              sol("Per-position formula", "O(log n)", "O(1)", "For every decimal position count the numbers up to n that have a 1 there, using the digits before (high), at (cur) and after (low) that position.",
                  """
class Solution:
    def countDigitOne(self, n: int) -> int:
        total = 0
        m = 1
        while m <= n:
            high, cur, low = n // (m * 10), (n // m) % 10, n % m
            if cur == 0:
                total += high * m
            elif cur == 1:
                total += high * m + low + 1
            else:
                total += (high + 1) * m
            m *= 10
        return total
"""),
              sol("Recursion on the leading digit", "O(log n)", "O(log n)", "Write n = lead * 10^k + rest. Numbers below lead * 10^k contribute lead full blocks plus the leading-digit ones; the remaining numbers repeat the problem for rest.",
                  """
class Solution:
    def countDigitOne(self, n: int) -> int:
        if n <= 0:
            return 0
        if n < 10:
            return 1
        k = len(str(n)) - 1
        p = 10 ** k
        lead, rest = divmod(n, p)
        full = k * 10 ** (k - 1)  # ones in 0 .. 10^k - 1
        ones_in_front = p if lead > 1 else (rest + 1 if lead == 1 else 0)
        return lead * full + ones_in_front + self.countDigitOne(rest)
"""),
          ])


# ------------------------------------------------------------ 691 Stickers to Spell Word
def o691(stickers, target):
    start = tuple(sorted(target))
    seen = {start}
    q = deque([(start, 0)])
    while q:
        rem, d = q.popleft()
        if not rem:
            return d
        for st in stickers:
            left = list(rem)
            for ch in st:
                if ch in left:
                    left.remove(ch)
            t = tuple(left)
            if t != rem and t not in seen:
                seen.add(t)
                q.append((t, d + 1))
    return -1


def g691(rng):
    al = "abcd"[:rng.randint(2, 4)]
    return [[rs(rng, rng.randint(1, 4), al) for _ in range(rng.randint(1, 4))], rs(rng, rng.randint(1, 6), al)]


P691 = mk(691, "stickers-to-spell-word", "Stickers to Spell Word", "Hard", ["dynamic-programming", "bitmask", "bfs", "memoization"],
          "minStickers", ["stickers", "target"], "stickers: list[str], target: str) -> int",
          desc=["You have an unlimited supply of each sticker in <code>stickers</code> (each sticker is a lowercase word). From a sticker you may cut out individual letters, each letter used once, and arrange all cut letters in any order. You want to spell the string <code>target</code>.",
                "Return the minimum number of stickers needed, or <code>-1</code> if the target cannot be spelled."],
          examples=[E(args=[["with", "example", "science"], "thehat"], expected=3, why="Two copies of \"with\" and one \"example\" supply t, h, e, h, a, t."),
                    E(args=[["notice", "possible"], "basicbasic"], expected=-1, why="No sticker contains the letter 'b'.")],
          constraints=["1 <= stickers.length <= 50", "1 <= target.length <= 15", "stickers[i] and target use lowercase letters"],
          hints=["Only the multiset of letters still missing matters, not which sticker gave which letter.",
                 "Pick the first still-missing letter. Some sticker in your solution must supply it, so try every sticker that contains it and recurse on the remaining letters; memoise on the remaining string.",
                 "With target length at most 15 you can also use a bitmask over the target positions: dp[mask] = fewest stickers covering exactly those positions."],
          edges=[[["a"], "a"], [["a"], "aaa"], [["a"], "b"], [["ab", "bc"], "abc"], [["ab", "bc"], "cba"], [["aa", "b"], "aab"], [["abc"], "abcabcabc"]],
          oracle=o691, gen=g691, n_random=28,
          solutions=[
              sol("Memoised DFS on the remaining letters", "O(S * 2^T) states worst case", "O(2^T)", "Sort the remaining letters into a key, take its first letter, and try each sticker that has it. The stickers' leftovers are subtracted and the recursion continues.",
                  """
from collections import Counter
from functools import lru_cache


class Solution:
    def minStickers(self, stickers: list[str], target: str) -> int:
        counts = [Counter(s) for s in stickers]

        @lru_cache(None)
        def f(rem):
            if not rem:
                return 0
            need = Counter(rem)
            first = rem[0]
            best = float('inf')
            for c in counts:
                if first not in c:
                    continue
                left = need - c
                nxt = ''.join(sorted(left.elements()))
                best = min(best, 1 + f(nxt))
            return best

        r = f(''.join(sorted(target)))
        return -1 if r == float('inf') else r
"""),
              sol("Bitmask DP over target positions", "O(2^T * S * T)", "O(2^T)", "dp[mask] is the fewest stickers that cover the target positions in mask. For each reachable mask and sticker, greedily assign the sticker's letters to the lowest missing positions to get a new mask.",
                  """
class Solution:
    def minStickers(self, stickers: list[str], target: str) -> int:
        T = len(target)
        INF = float('inf')
        dp = [INF] * (1 << T)
        dp[0] = 0
        for mask in range(1 << T):
            if dp[mask] == INF:
                continue
            for s in stickers:
                cnt = {}
                for ch in s:
                    cnt[ch] = cnt.get(ch, 0) + 1
                nm = mask
                for i in range(T):
                    if not nm >> i & 1 and cnt.get(target[i], 0) > 0:
                        cnt[target[i]] -= 1
                        nm |= 1 << i
                if nm != mask and dp[mask] + 1 < dp[nm]:
                    dp[nm] = dp[mask] + 1
        return -1 if dp[-1] == INF else dp[-1]
"""),
          ])


# ------------------------------------------------------------ 473 Matchsticks to Square
def o473(sticks):
    total = sum(sticks)
    for assign in itertools.product(range(4), repeat=len(sticks)):
        sides = [0] * 4
        for s, a in zip(sticks, assign):
            sides[a] += s
        if len(set(sides)) == 1 and sides[0] > 0:
            return True
    return False


def g473(rng):
    if rng.random() < 0.5:
        side = rng.randint(2, 6)
        sticks = []
        for _ in range(4):
            if rng.random() < 0.5:
                a = rng.randint(1, side - 1)
                sticks += [a, side - a]
            else:
                sticks.append(side)
        if rng.random() < 0.3 and sticks:
            sticks[rng.randrange(len(sticks))] += rng.choice([-1, 1]) if sticks[0] > 1 else 1
    else:
        sticks = [rng.randint(1, 6) for _ in range(rng.randint(1, 8))]
    rng.shuffle(sticks)
    return [sticks[:8]]


P473 = mk(473, "matchsticks-to-square", "Matchsticks to Square", "Medium", ["backtracking", "bitmask", "dynamic-programming"],
          "makesquare", ["matchsticks"], "matchsticks: list[int]) -> bool",
          desc=["Each element of <code>matchsticks</code> is the length of one matchstick. You may not break a stick, but you may link sticks end to end. Decide whether <b>all</b> the sticks can be used, each exactly once, to form the four equal sides of a square.",
                "Return <code>True</code> if it is possible."],
          examples=[E(args=[[1, 1, 2, 2, 2]], expected=True, why="Sides: 2, 2, 2 and 1 + 1."),
                    E(args=[[3, 3, 3, 3, 4]], expected=False)],
          constraints=["1 <= matchsticks.length <= 15", "1 <= matchsticks[i] <= 10^8"],
          hints=["The total length must be divisible by 4, and no stick may be longer than a side.",
                 "Put sticks into four buckets of capacity total / 4 with backtracking; try the longest sticks first to fail fast.",
                 "To avoid trying equivalent buckets, skip a bucket whose current fill equals that of one you already tried for this stick."],
          edges=[[[1]], [[1, 1, 1, 1]], [[2, 2, 2, 2]], [[1, 2, 3, 4]], [[1, 1, 1, 1, 1, 1, 1, 1]], [[4, 1, 1, 1, 1]], [[3, 3, 3, 3, 3]]],
          oracle=o473, gen=g473, n_random=28,
          solutions=[
              sol("Backtracking into four sides", "O(4^n) worst", "O(n)", "Sort descending and try to place each stick into one of four sides with room. Prune when the sum is not divisible by 4, when a stick is too long, and when equivalent sides were already tried.",
                  """
class Solution:
    def makesquare(self, matchsticks: list[int]) -> bool:
        total = sum(matchsticks)
        if total % 4 or max(matchsticks) > total // 4:
            return False
        side = total // 4
        sticks = sorted(matchsticks, reverse=True)
        sides = [0] * 4

        def place(i):
            if i == len(sticks):
                return True
            tried = set()
            for k in range(4):
                if sides[k] + sticks[i] <= side and sides[k] not in tried:
                    tried.add(sides[k])
                    sides[k] += sticks[i]
                    if place(i + 1):
                        return True
                    sides[k] -= sticks[i]
            return False

        return place(0)
"""),
              sol("Bitmask DP", "O(2^n * n)", "O(2^n)", "dp[mask] is the length filled on the current side after using the sticks of mask (in a fixed order of filling), or -1 if unreachable. Reaching the full mask means the last side closes exactly.",
                  """
class Solution:
    def makesquare(self, matchsticks: list[int]) -> bool:
        total = sum(matchsticks)
        if total % 4 or max(matchsticks) > total // 4:
            return False
        side = total // 4
        n = len(matchsticks)
        dp = [-1] * (1 << n)
        dp[0] = 0
        for mask in range(1 << n):
            if dp[mask] == -1:
                continue
            for i in range(n):
                if not mask >> i & 1 and dp[mask] + matchsticks[i] <= side:
                    nm = mask | (1 << i)
                    if dp[nm] == -1:
                        dp[nm] = (dp[mask] + matchsticks[i]) % side
        return dp[(1 << n) - 1] == 0
"""),
          ])


# ------------------------------------------------------------ 1155 Number of Dice Rolls With Target Sum
def o1155(n, k, target):
    return sum(1 for roll in itertools.product(range(1, k + 1), repeat=n) if sum(roll) == target) % (10 ** 9 + 7)


def g1155(rng):
    n, k = rng.randint(1, 5), rng.randint(1, 6)
    return [n, k, rng.randint(1, n * k + 1)]


P1155 = mk(1155, "number-of-dice-rolls-with-target-sum", "Number of Dice Rolls With Target Sum", "Medium", ["dynamic-programming"],
           "numRollsToTarget", ["n", "k", "target"], "n: int, k: int, target: int) -> int",
           desc=["You roll <code>n</code> dice, each with <code>k</code> faces numbered <code>1</code> to <code>k</code>. Count the number of different outcomes (ordered sequences of faces, so 1 then 2 differs from 2 then 1) whose faces add up to exactly <code>target</code>.",
                 "The count can be huge, so return it modulo <code>10^9 + 7</code>."],
           examples=[E(args=[1, 6, 3], expected=1), E(args=[2, 6, 7], expected=6, why="(1,6), (2,5), (3,4), (4,3), (5,2), (6,1)."),
                     E(args=[2, 5, 10], expected=1, why="Only (5, 5).")],
           constraints=["1 <= n, k <= 30", "1 <= target <= 1000"],
           hints=["Let ways[d][s] be the number of ways d dice can add up to s.",
                  "The last die shows some face f from 1 to k, so ways[d][s] = sum of ways[d - 1][s - f] over valid f.",
                  "Only the previous row is needed, and sums above n * k or below n are impossible."],
           edges=[[1, 1, 1], [1, 1, 2], [1, 6, 7], [2, 2, 4], [3, 1, 3], [3, 3, 9], [4, 6, 24], [5, 6, 3]],
           oracle=o1155, gen=g1155, n_random=28,
           solutions=[
               sol("Dice-by-dice table", "O(n * target * k)", "O(target)", "Build the counts one die at a time: every sum can be reached from the sums that are 1..k smaller with one fewer die.",
                   """
class Solution:
    def numRollsToTarget(self, n: int, k: int, target: int) -> int:
        MOD = 10 ** 9 + 7
        ways = [0] * (target + 1)
        ways[0] = 1
        for _ in range(n):
            nxt = [0] * (target + 1)
            for s in range(target + 1):
                if ways[s]:
                    for f in range(1, k + 1):
                        if s + f <= target:
                            nxt[s + f] = (nxt[s + f] + ways[s]) % MOD
            ways = nxt
        return ways[target]
"""),
               sol("Memoised recursion", "O(n * target * k)", "O(n * target)", "f(dice left, remaining sum) tries each face for the next die; remember results per state.",
                   """
from functools import lru_cache


class Solution:
    def numRollsToTarget(self, n: int, k: int, target: int) -> int:
        MOD = 10 ** 9 + 7

        @lru_cache(None)
        def f(d, rem):
            if d == 0:
                return 1 if rem == 0 else 0
            if rem < d or rem > d * k:
                return 0
            return sum(f(d - 1, rem - face) for face in range(1, k + 1)) % MOD

        return f(n, target)
"""),
           ])


# ------------------------------------------------------------ 1043 Partition Array for Maximum Sum
def o1043(arr, k):
    n = len(arr)
    best = None
    for mask in range(1 << (n - 1)):
        parts, start = [], 0
        for i in range(n - 1):
            if mask >> i & 1:
                parts.append(arr[start:i + 1])
                start = i + 1
        parts.append(arr[start:])
        if all(len(p) <= k for p in parts):
            v = sum(max(p) * len(p) for p in parts)
            best = v if best is None else max(best, v)
    return best


def g1043(rng):
    return [[rng.randint(0, 20) for _ in range(rng.randint(1, 10))], rng.randint(1, 5)]


P1043 = mk(1043, "partition-array-for-maximum-sum", "Partition Array for Maximum Sum", "Medium", ["dynamic-programming", "array"],
           "maxSumAfterPartitioning", ["arr", "k"], "arr: list[int], k: int) -> int",
           desc=["Cut the list <code>arr</code> into consecutive sub-lists, each of length at most <code>k</code>. Then replace every element of a sub-list by the maximum value of that sub-list.",
                 "Return the largest possible sum of the list after this operation."],
           examples=[E(args=[[1, 15, 7, 9, 2, 5, 10], 3], expected=84, why="[15, 15, 15, 9, 10, 10, 10]."),
                     E(args=[[1, 4, 1, 5, 7, 3, 6, 1, 9, 9, 3], 4], expected=83),
                     E(args=[[1], 1], expected=1)],
           constraints=["1 <= arr.length <= 500", "0 <= arr[i] <= 10^9", "1 <= k <= arr.length"],
           hints=["Think about where the last sub-list starts. If it covers the last j elements (1 <= j <= k), its contribution is j * max of those elements.",
                  "Let best[i] be the answer for the first i elements.",
                  "best[i] = max over j in 1..min(k, i) of best[i - j] + j * max(arr[i - j .. i - 1]). Track the running maximum while j grows."],
           edges=[[[5], 1], [[5, 1], 1], [[5, 1], 2], [[1, 2, 3, 4], 4], [[9, 1, 1, 1, 9], 2], [[0, 0, 0], 3]],
           oracle=o1043, gen=g1043, n_random=28,
           solutions=[
               sol("Prefix DP", "O(n * k)", "O(n)", "best[i] tries every length j of the final block and combines it with best[i - j], keeping a running maximum of the block.",
                   """
class Solution:
    def maxSumAfterPartitioning(self, arr: list[int], k: int) -> int:
        n = len(arr)
        best = [0] * (n + 1)
        for i in range(1, n + 1):
            mx = 0
            for j in range(1, min(k, i) + 1):
                mx = max(mx, arr[i - j])
                best[i] = max(best[i], best[i - j] + mx * j)
        return best[n]
"""),
               sol("Memoised recursion from the left", "O(n * k)", "O(n)", "f(i) is the best sum for arr[i:]: choose the length of the block starting at i.",
                   """
from functools import lru_cache


class Solution:
    def maxSumAfterPartitioning(self, arr: list[int], k: int) -> int:
        n = len(arr)

        @lru_cache(None)
        def f(i):
            if i == n:
                return 0
            best = mx = 0
            for j in range(i, min(n, i + k)):
                mx = max(mx, arr[j])
                best = max(best, mx * (j - i + 1) + f(j + 1))
            return best

        return f(0)
"""),
           ])


# ------------------------------------------------------------ 975 Odd Even Jump
def o975(arr):
    n = len(arr)
    good = 0
    for s in range(n):
        i, odd = s, True
        while i != n - 1:
            cands = [j for j in range(i + 1, n) if (arr[j] >= arr[i] if odd else arr[j] <= arr[i])]
            if not cands:
                break
            tgt = min(arr[j] for j in cands) if odd else max(arr[j] for j in cands)
            i = min(j for j in cands if arr[j] == tgt)
            odd = not odd
        if i == n - 1:
            good += 1
    return good


def g975(rng):
    return [[rng.randint(0, rng.choice([4, 9])) for _ in range(rng.randint(1, 10))]]


P975 = mk(975, "odd-even-jump", "Odd Even Jump", "Hard", ["dynamic-programming", "monotonic-stack", "sorting"],
          "oddEvenJumps", ["arr"], "arr: list[int]) -> int",
          desc=["From index <code>i</code> you make a series of jumps to larger indices. The 1st, 3rd, 5th, ... jumps are <i>odd</i> jumps and the 2nd, 4th, ... are <i>even</i> jumps.",
                "An odd jump goes to the index <code>j &gt; i</code> with <code>arr[j] &gt;= arr[i]</code> and the <b>smallest</b> such <code>arr[j]</code>; among equal values the smallest <code>j</code>. An even jump goes to the index <code>j &gt; i</code> with <code>arr[j] &lt;= arr[i]</code> and the <b>largest</b> such <code>arr[j]</code>; among equal values the smallest <code>j</code>. If no valid index exists, you cannot jump.",
                "A starting index is <i>good</i> if repeated jumps (starting with an odd jump) can reach the last index. Return the number of good starting indices."],
          examples=[E(args=[[10, 13, 12, 14, 15]], expected=2, why="From index 3 and 4 (the last) the end is reachable; from 0, 1 and 2 the chain gets stuck."),
                    E(args=[[2, 3, 1, 1, 4]], expected=3),
                    E(args=[[5, 1, 3, 4, 2]], expected=3)],
          constraints=["1 <= arr.length <= 2 * 10^4", "0 <= arr[i] < 10^5"],
          hints=["For each index precompute two things: where an odd jump lands and where an even jump lands.",
                 "Process indices from right to left with two booleans per index: higher[i] (can reach the end when the next jump is odd) and lower[i] (when the next jump is even). higher[i] = lower[odd_next[i]] and lower[i] = higher[even_next[i]].",
                 "Compute the landing spots in O(n log n): sort the indices by (value, index) and use a monotonic stack to assign each index the next larger index in that order. Do the same with values descending for even jumps."],
          edges=[[[1]], [[1, 1]], [[1, 2]], [[2, 1]], [[3, 3, 3]], [[5, 4, 3, 2, 1]], [[1, 2, 3, 4, 5]]],
          oracle=o975, gen=g975, n_random=28,
          solutions=[
              sol("Sorted order + monotonic stack", "O(n log n)", "O(n)", "Find every index's odd and even landing spot by sweeping the indices in sorted order with a stack, then fill two boolean arrays from right to left.",
                  """
class Solution:
    def oddEvenJumps(self, arr: list[int]) -> int:
        n = len(arr)

        def landing(order):
            res = [None] * n
            stack = []
            for i in order:
                while stack and stack[-1] < i:
                    res[stack.pop()] = i
                stack.append(i)
            return res

        odd = landing(sorted(range(n), key=lambda i: (arr[i], i)))
        even = landing(sorted(range(n), key=lambda i: (-arr[i], i)))
        higher = [False] * n
        lower = [False] * n
        higher[-1] = lower[-1] = True
        for i in range(n - 2, -1, -1):
            if odd[i] is not None:
                higher[i] = lower[odd[i]]
            if even[i] is not None:
                lower[i] = higher[even[i]]
        return sum(higher)
"""),
              sol("Quadratic landing search", "O(n^2)", "O(n)", "Find each landing spot by scanning the later indices directly, then use the same right-to-left DP.",
                  """
class Solution:
    def oddEvenJumps(self, arr: list[int]) -> int:
        n = len(arr)
        higher = [False] * n
        lower = [False] * n
        higher[-1] = lower[-1] = True
        for i in range(n - 2, -1, -1):
            up = down = None
            for j in range(i + 1, n):
                if arr[j] >= arr[i] and (up is None or arr[j] < arr[up]):
                    up = j
                if arr[j] <= arr[i] and (down is None or arr[j] > arr[down]):
                    down = j
            if up is not None:
                higher[i] = lower[up]
            if down is not None:
                lower[i] = higher[down]
        return sum(higher)
"""),
          ])


# ------------------------------------------------------------ 1277 Count Square Submatrices with All Ones
def o1277(matrix):
    r, c = len(matrix), len(matrix[0])
    cnt = 0
    for i in range(r):
        for j in range(c):
            for k in range(1, min(r - i, c - j) + 1):
                if all(matrix[a][b] for a in range(i, i + k) for b in range(j, j + k)):
                    cnt += 1
    return cnt


def g1277(rng):
    r, c = rng.randint(1, 5), rng.randint(1, 5)
    p = rng.choice([0.6, 0.8, 0.95])
    return [[[1 if rng.random() < p else 0 for _ in range(c)] for _ in range(r)]]


P1277 = mk(1277, "count-square-submatrices-with-all-ones", "Count Square Submatrices with All Ones", "Medium", ["dynamic-programming", "matrix"],
           "countSquares", ["matrix"], "matrix: list[list[int]]) -> int",
           desc=["Given a grid of <code>0</code> and <code>1</code>, count the square sub-grids (of any size) in which every cell is <code>1</code>. Squares of different sizes or positions are counted separately, even when they overlap."],
           examples=[E(args=[[[0, 1, 1, 1], [1, 1, 1, 1], [0, 1, 1, 1]]], expected=15, why="10 squares of size 1, 4 of size 2 and 1 of size 3."),
                     E(args=[[[1, 0, 1], [1, 1, 0], [1, 1, 0]]], expected=7)],
           constraints=["1 <= rows, columns <= 300", "matrix[i][j] is 0 or 1"],
           hints=["For every cell, ask: what is the largest all-ones square whose bottom-right corner is this cell?",
                  "If that size is s, then s squares end at this cell (sizes 1..s), so the answer is the sum of those s values.",
                  "size[i][j] = 1 + min(size[i - 1][j], size[i][j - 1], size[i - 1][j - 1]) if the cell is 1, otherwise 0."],
           edges=[[[[0]]], [[[1]]], [[[1, 1], [1, 1]]], [[[1, 1, 1], [1, 1, 1], [1, 1, 1]]], [[[0, 0], [0, 0]]], [[[1, 0, 1], [0, 1, 0], [1, 0, 1]]]],
           oracle=o1277, gen=g1277, n_random=28,
           solutions=[
               sol("Largest square ending at each cell", "O(rc)", "O(rc)", "size[i][j] is 1 + the minimum of the three neighbours above/left; the cell contributes that many squares.",
                   """
class Solution:
    def countSquares(self, matrix: list[list[int]]) -> int:
        r, c = len(matrix), len(matrix[0])
        size = [[0] * c for _ in range(r)]
        total = 0
        for i in range(r):
            for j in range(c):
                if matrix[i][j]:
                    if i and j:
                        size[i][j] = 1 + min(size[i - 1][j], size[i][j - 1], size[i - 1][j - 1])
                    else:
                        size[i][j] = 1
                    total += size[i][j]
        return total
"""),
               sol("Prefix sums, test every square", "O(rc * min(r, c))", "O(rc)", "Build a 2D prefix-sum table and check each candidate square in O(1): it is all ones when its sum equals its area.",
                   """
class Solution:
    def countSquares(self, matrix: list[list[int]]) -> int:
        r, c = len(matrix), len(matrix[0])
        pre = [[0] * (c + 1) for _ in range(r + 1)]
        for i in range(r):
            for j in range(c):
                pre[i + 1][j + 1] = matrix[i][j] + pre[i][j + 1] + pre[i + 1][j] - pre[i][j]
        total = 0
        for i in range(r):
            for j in range(c):
                for k in range(1, min(r - i, c - j) + 1):
                    s = pre[i + k][j + k] - pre[i][j + k] - pre[i + k][j] + pre[i][j]
                    if s == k * k:
                        total += 1
                    else:
                        break
        return total
"""),
           ])


# ------------------------------------------------------------ 85 Maximal Rectangle
def o85(matrix):
    r, c = len(matrix), len(matrix[0])
    best = 0
    for i1 in range(r):
        for i2 in range(i1, r):
            for j1 in range(c):
                for j2 in range(j1, c):
                    if all(matrix[a][b] == "1" for a in range(i1, i2 + 1) for b in range(j1, j2 + 1)):
                        best = max(best, (i2 - i1 + 1) * (j2 - j1 + 1))
    return best


def g85(rng):
    r, c = rng.randint(1, 5), rng.randint(1, 5)
    p = rng.choice([0.5, 0.7, 0.9])
    return [[["1" if rng.random() < p else "0" for _ in range(c)] for _ in range(r)]]


P85 = mk(85, "maximal-rectangle", "Maximal Rectangle", "Hard", ["dynamic-programming", "stack", "matrix", "monotonic-stack"],
         "maximalRectangle", ["matrix"], "matrix: list[list[str]]) -> int",
         desc=["<code>matrix</code> is a grid of the characters <code>'0'</code> and <code>'1'</code>. Find the largest axis-aligned rectangle that contains only <code>'1'</code> cells and return its area (the number of cells)."],
         examples=[E(args=[[["1", "0", "1", "0", "0"], ["1", "0", "1", "1", "1"], ["1", "1", "1", "1", "1"], ["1", "0", "0", "1", "0"]]], expected=6),
                   E(args=[[["0"]]], expected=0), E(args=[[["1"]]], expected=1)],
         constraints=["1 <= rows, columns <= 200", "matrix[i][j] is '0' or '1'"],
         hints=["Fix the bottom row of the rectangle. Above each column count how many consecutive 1s end at that row: a histogram of heights.",
                "The best rectangle with that bottom row is the largest rectangle in that histogram, a classic stack problem.",
                "Update the heights row by row (height + 1 on a '1', reset to 0 on a '0') and take the best over all rows."],
         edges=[[[["0", "0"], ["0", "0"]]], [[["1", "1"], ["1", "1"]]], [[["1", "1", "1", "1"]]], [[["1"], ["1"], ["0"], ["1"]]], [[["1", "0"], ["0", "1"]]], [[["0", "1", "1"], ["1", "1", "1"], ["1", "1", "0"]]]],
         oracle=o85, gen=g85, n_random=28,
         solutions=[
             sol("Histogram + monotonic stack per row", "O(rc)", "O(c)", "Maintain column heights of consecutive ones and, for each row, find the largest rectangle in the histogram with an increasing stack.",
                 """
class Solution:
    def maximalRectangle(self, matrix: list[list[str]]) -> int:
        c = len(matrix[0])
        heights = [0] * (c + 1)
        best = 0
        for row in matrix:
            for j in range(c):
                heights[j] = heights[j] + 1 if row[j] == '1' else 0
            stack = [-1]
            for j in range(c + 1):
                while stack[-1] != -1 and heights[stack[-1]] >= heights[j]:
                    h = heights[stack.pop()]
                    best = max(best, h * (j - stack[-1] - 1))
                stack.append(j)
        return best
"""),
             sol("Height/left/right DP", "O(rc)", "O(c)", "For each cell keep the height of its column of ones and the furthest left and right edges (at that height) it can extend to; the area is height * (right - left).",
                 """
class Solution:
    def maximalRectangle(self, matrix: list[list[str]]) -> int:
        c = len(matrix[0])
        height = [0] * c
        left = [0] * c
        right = [c] * c
        best = 0
        for row in matrix:
            cur_left, cur_right = 0, c
            for j in range(c):
                height[j] = height[j] + 1 if row[j] == '1' else 0
            for j in range(c):
                if row[j] == '1':
                    left[j] = max(left[j], cur_left)
                else:
                    left[j] = 0
                    cur_left = j + 1
            for j in range(c - 1, -1, -1):
                if row[j] == '1':
                    right[j] = min(right[j], cur_right)
                else:
                    right[j] = c
                    cur_right = j
            for j in range(c):
                best = max(best, height[j] * (right[j] - left[j]))
        return best
"""),
         ])


# ------------------------------------------------------------ 413 Arithmetic Slices
def o413(nums):
    cnt = 0
    for i in range(len(nums)):
        for j in range(i + 2, len(nums)):
            seg = nums[i:j + 1]
            if len({b - a for a, b in zip(seg, seg[1:])}) == 1:
                cnt += 1
    return cnt


def g413(rng):
    d = rng.randint(-2, 2)
    out, x = [], rng.randint(-3, 3)
    for _ in range(rng.randint(1, 12)):
        out.append(x)
        x = x + d if rng.random() < 0.75 else x + rng.randint(-3, 3)
    return [out]


P413 = mk(413, "arithmetic-slices", "Arithmetic Slices", "Medium", ["dynamic-programming", "array", "sliding-window"],
          "numberOfArithmeticSlices", ["nums"], "nums: list[int]) -> int",
          desc=["An arithmetic slice is a contiguous part of the list with <b>at least three</b> elements in which the difference between every two neighbouring elements is the same.",
                "Return how many arithmetic slices <code>nums</code> contains. Slices at different positions are counted separately."],
          examples=[E(args=[[1, 2, 3, 4]], expected=3, why="[1, 2, 3], [2, 3, 4] and [1, 2, 3, 4]."), E(args=[[1]], expected=0)],
          constraints=["1 <= nums.length <= 5000", "-1000 <= nums[i] <= 1000"],
          hints=["Let ending[i] be the number of arithmetic slices that end exactly at index i.",
                 "If nums[i] - nums[i - 1] equals nums[i - 1] - nums[i - 2], then ending[i] = ending[i - 1] + 1, otherwise 0.",
                 "The answer is the sum of ending[i]. You only need the previous value."],
          edges=[[[0]], [[1, 2]], [[1, 2, 3]], [[1, 1, 1, 1]], [[1, 2, 4, 8]], [[1, 3, 5, 7, 9, 10, 11, 12]]],
          oracle=o413, gen=g413, n_random=28,
          solutions=[
              sol("Running count of slices ending here", "O(n)", "O(1)", "Extending an arithmetic run by one element creates one new slice for every earlier start, so the number ending here grows by one each step; reset it when the pattern breaks.",
                  """
class Solution:
    def numberOfArithmeticSlices(self, nums: list[int]) -> int:
        total = ending = 0
        for i in range(2, len(nums)):
            if nums[i] - nums[i - 1] == nums[i - 1] - nums[i - 2]:
                ending += 1
                total += ending
            else:
                ending = 0
        return total
"""),
              sol("Maximal runs formula", "O(n)", "O(1)", "A maximal run of length L (L >= 3) contains (L - 1) * (L - 2) / 2 slices. Find the runs and add up.",
                  """
class Solution:
    def numberOfArithmeticSlices(self, nums: list[int]) -> int:
        total = 0
        run = 2  # length of the current arithmetic run
        for i in range(2, len(nums)):
            if nums[i] - nums[i - 1] == nums[i - 1] - nums[i - 2]:
                run += 1
            else:
                if run >= 3:
                    total += (run - 1) * (run - 2) // 2
                run = 2
        if run >= 3:
            total += (run - 1) * (run - 2) // 2
        return total
"""),
          ])


# ------------------------------------------------------------ 600 Non-negative Integers without Consecutive Ones
def o600(n):
    return sum(1 for x in range(n + 1) if "11" not in bin(x))


def g600(rng):
    return [rng.randint(1, rng.choice([50, 500, 5000]))]


P600 = mk(600, "non-negative-integers-without-consecutive-ones", "Non-negative Integers without Consecutive Ones", "Hard", ["dynamic-programming", "bit-manipulation", "digit-dp"],
          "findIntegers", ["n"], "n: int) -> int",
          desc=["Count the integers <code>x</code> with <code>0 &lt;= x &lt;= n</code> whose binary representation has <b>no two adjacent 1 bits</b>."],
          examples=[E(args=[5], expected=5, why="0, 1, 2, 4, 5 qualify; 3 (11) does not."), E(args=[1], expected=2), E(args=[2], expected=3)],
          constraints=["1 <= n <= 10^9"],
          hints=["Strings of k bits with no two adjacent ones are counted by Fibonacci numbers: fib[0] = 1, fib[1] = 2, fib[k] = fib[k - 1] + fib[k - 2].",
                 "Walk through the bits of n from the top. Every time you meet a 1, count the numbers that put a 0 there and are free below: fib[remaining bits].",
                 "Then keep a 1 and continue. If two consecutive 1 bits appear in n, stop (nothing larger works). If you finish, n itself qualifies: add 1."],
          edges=[[1], [2], [3], [4], [7], [8], [10], [21], [22]],
          oracle=o600, gen=g600, n_random=28,
          solutions=[
              sol("Fibonacci counting over the bits", "O(log n)", "O(log n)", "Count numbers that share a prefix with n and then drop to 0 where n has a 1; the free suffix has fib[len] valid fillings.",
                  """
class Solution:
    def findIntegers(self, n: int) -> int:
        fib = [1, 2]
        for _ in range(32):
            fib.append(fib[-1] + fib[-2])
        bits = bin(n)[2:]
        L = len(bits)
        total = 0
        prev = 0
        for i, b in enumerate(bits):
            if b == '1':
                total += fib[L - i - 1]
                if prev == 1:
                    return total
                prev = 1
            else:
                prev = 0
        return total + 1
"""),
              sol("Memoised digit DP with a tight flag", "O(log n)", "O(log n)", "f(position, previous bit, tight) counts the completions of the binary string while respecting n's bits on the tight path.",
                  """
from functools import lru_cache


class Solution:
    def findIntegers(self, n: int) -> int:
        bits = bin(n)[2:]
        L = len(bits)

        @lru_cache(None)
        def f(pos, prev, tight):
            if pos == L:
                return 1
            top = int(bits[pos]) if tight else 1
            total = 0
            for b in range(top + 1):
                if b == 1 and prev == 1:
                    continue
                total += f(pos + 1, b, tight and b == top)
            return total

        return f(0, 0, True)
"""),
          ])


# ------------------------------------------------------------ 873 Length of Longest Fibonacci Subsequence
def o873(arr):
    best = 0
    for mask in range(1 << len(arr)):
        sub = [arr[i] for i in range(len(arr)) if mask >> i & 1]
        if len(sub) >= 3 and len(sub) > best and all(sub[i] == sub[i - 1] + sub[i - 2] for i in range(2, len(sub))):
            best = len(sub)
    return best


def g873(rng):
    hi = rng.choice([20, 40])
    if rng.random() < 0.6:
        a, b = rng.randint(1, 5), rng.randint(1, 8)
        vals = {a, b}
        for _ in range(rng.randint(2, 5)):
            a, b = b, a + b
            vals.add(b)
        vals |= {rng.randint(1, hi) for _ in range(rng.randint(0, 4))}
        vals = {v for v in vals if v <= 60}
    else:
        vals = set(rng.sample(range(1, hi), rng.randint(3, 10)))
    return [sorted(vals)[:11]]


P873 = mk(873, "length-of-longest-fibonacci-subsequence", "Length of Longest Fibonacci Subsequence", "Medium", ["dynamic-programming", "hash-table", "array"],
          "lenLongestFibSubseq", ["arr"], "arr: list[int]) -> int",
          desc=["A sequence <code>x1, x2, ..., xk</code> is <i>Fibonacci-like</i> if <code>k &gt;= 3</code> and <code>x[i] = x[i - 1] + x[i - 2]</code> for every <code>i &gt;= 3</code>.",
                "Given a strictly increasing list <code>arr</code> of positive integers, return the length of the longest Fibonacci-like subsequence of <code>arr</code> (picked in order, not necessarily adjacent), or <code>0</code> if there is none."],
          examples=[E(args=[[1, 2, 3, 4, 5, 6, 7, 8]], expected=5, why="1, 2, 3, 5, 8."),
                    E(args=[[1, 3, 7, 11, 12, 14, 18]], expected=3, why="For example 1, 11, 12 or 3, 11, 14.")],
          constraints=["3 <= arr.length <= 1000", "1 <= arr[i] < arr[i + 1] <= 10^9"],
          hints=["Two consecutive terms (a, b) fix the whole sequence: the next term must be a + b.",
                 "Let len[j][k] be the length of the longest Fibonacci-like sequence ending with arr[j], arr[k]. The term before them would be arr[k] - arr[j], found with a value-to-index map.",
                 "If that earlier value exists at an index i < j then len[j][k] = len[i][j] + 1, otherwise 2. Report the maximum if it is at least 3."],
          edges=[[[1, 2, 3]], [[1, 2, 4]], [[1, 2, 3, 5, 8, 13, 21]], [[2, 4, 7, 8, 9, 10, 14]], [[1, 4, 5, 9, 14]], [[5, 6, 11, 17, 28]]],
          oracle=o873, gen=g873, n_random=28,
          solutions=[
              sol("DP over the last two terms", "O(n^2)", "O(n^2)", "Store, for each pair of indices (j, k), the longest sequence that ends with those two values, found from the pair (i, j) where arr[i] = arr[k] - arr[j].",
                  """
class Solution:
    def lenLongestFibSubseq(self, arr: list[int]) -> int:
        index = {v: i for i, v in enumerate(arr)}
        n = len(arr)
        length = {}
        best = 0
        for k in range(n):
            for j in range(k):
                i = index.get(arr[k] - arr[j])
                if i is not None and i < j:
                    length[(j, k)] = length.get((i, j), 2) + 1
                    best = max(best, length[(j, k)])
        return best if best >= 3 else 0
"""),
              sol("Extend every starting pair with a set", "O(n^2 log M)", "O(n)", "Try every pair as the first two terms and keep adding the sum while it is present in the set. The number of steps is logarithmic in the value range.",
                  """
class Solution:
    def lenLongestFibSubseq(self, arr: list[int]) -> int:
        values = set(arr)
        best = 0
        n = len(arr)
        for i in range(n):
            for j in range(i + 1, n):
                a, b = arr[i], arr[j]
                length = 2
                while a + b in values:
                    a, b = b, a + b
                    length += 1
                best = max(best, length)
        return best if best >= 3 else 0
"""),
          ])


PROBLEMS = [v for k, v in list(globals().items()) if k.isupper() and isinstance(v, dict) and "slug" in v]
