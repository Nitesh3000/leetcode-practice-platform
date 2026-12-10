"""Seed pack C: backtracking and graph problems.

Every expected value comes from an oracle that is independent of the reference solutions
(brute force, itertools, fixed-point iteration, exhaustive search), never from the reference code itself.

    python3 tools/seed_packC.py        # writes only this pack's seed/<slug>/ folders
"""
import itertools
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import seedlib  # noqa: E402
from seedlib import E, LEETCODE, sol  # noqa: E402

# Some problems accept any valid answer (or work in place): their tests carry only a `check`
# expression. `no_expected=True` drops the `expected` key after the oracle has been verified against
# the statement examples. `extra_tests(tests)` may append further hand-built tests.
if not getattr(seedlib.build_tests, "_packC", False):
    _orig_build_tests = seedlib.build_tests

    def _build_tests_c(spec):
        tests = _orig_build_tests(spec)
        if spec.get("no_expected"):
            for t in tests:
                t.pop("expected", None)
        if spec.get("extra_tests"):
            tests.extend(spec["extra_tests"](tests))
        return tests

    _build_tests_c._packC = True
    seedlib.build_tests = _build_tests_c

DIRS4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
DIRS8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]


def grid_gen(rng, rows, cols, choices, weights=None):
    return [[rng.choices(choices, weights)[0] if weights else rng.choice(choices) for _ in range(cols)] for _ in range(rows)]


# ============================================================ 39 Combination Sum
def cs_oracle(candidates, target):
    out = []
    for counts in itertools.product(*[range(target // c + 1) for c in candidates]):
        if sum(c * k for c, k in zip(candidates, counts)) == target:
            out.append([c for c, k in zip(candidates, counts) for _ in range(k)])
    return out


def cs_gen(rng):
    return [rng.sample(range(2, 13), rng.randint(1, 4)), rng.randint(1, 25)]


COMB_SUM = dict(
    slug="0039-combination-sum", number=39, title="Combination Sum", difficulty="Medium", tags=["array", "backtracking"],
    url=LEETCODE % "combination-sum", style="solution", function="combinationSum", params=["candidates", "target"],
    compare="unordered_nested",
    desc=["You get a list of <b>distinct</b> positive integers <code>candidates</code> and a positive integer <code>target</code>. Return every unique multiset of candidates whose sum equals <code>target</code>. A candidate may be used any number of times.",
          "Two combinations are the same if they use each number the same number of times. You may return the combinations and the numbers inside them in any order."],
    examples=[
        E(args=[[2, 3, 6, 7], 7], expected=[[2, 2, 3], [7]], why="2+2+3 = 7 and 7 = 7. No other multiset adds up to 7."),
        E(args=[[2, 3, 5], 8], expected=[[2, 2, 2, 2], [2, 3, 3], [3, 5]]),
        E(args=[[2], 1], expected=[], why="Nothing adds up to 1."),
    ],
    constraints=["1 <= candidates.length <= 30", "2 <= candidates[i] <= 40", "All candidates are distinct.", "1 <= target <= 40"],
    hints=["Each candidate can be taken 0, 1, 2, ... times. Think of it as a decision per candidate, not per position.",
           "Recurse on (start index, remaining target). Either use candidates[start] again (stay at the same index) or move on to start + 1.",
           "Stop when remaining == 0 (record the path) or remaining < 0 (dead end). Never go back to a lower index, otherwise you list the same multiset in a different order."],
    starter="class Solution:\n    def combinationSum(self, candidates: List[int], target: int) -> List[List[int]]:\n        pass\n",
    edges=[[[7], 7], [[7], 3], [[3, 5, 8], 11], [[2, 3], 6], [[5, 10, 25], 40], [[4, 2, 8], 8]],
    oracle=cs_oracle, gen=cs_gen, n_random=20,
    solutions=[
        sol("Backtracking over start index", "O(N^(T/M)) worst case", "O(T/M)",
            "dfs(i, remaining) tries every candidate from index i onward. Reusing a number keeps the index, so each multiset is built in exactly one order. Branches with a negative remainder are cut.",
            """
class Solution:
    def combinationSum(self, candidates: List[int], target: int) -> List[List[int]]:
        result, path = [], []

        def dfs(i, remaining):
            if remaining == 0:
                result.append(path[:])
                return
            for j in range(i, len(candidates)):
                c = candidates[j]
                if c <= remaining:
                    path.append(c)
                    dfs(j, remaining - c)
                    path.pop()

        dfs(0, target)
        return result
"""),
        sol("Sorted candidates with early break", "O(N^(T/M)) worst case, usually far fewer calls", "O(T/M)",
            "Sort the candidates. Once one candidate is larger than the remaining sum, every later candidate is too, so the loop can break instead of continuing.",
            """
class Solution:
    def combinationSum(self, candidates: List[int], target: int) -> List[List[int]]:
        candidates = sorted(candidates)
        result, path = [], []

        def dfs(i, remaining):
            if remaining == 0:
                result.append(path[:])
                return
            for j in range(i, len(candidates)):
                if candidates[j] > remaining:
                    break
                path.append(candidates[j])
                dfs(j, remaining - candidates[j])
                path.pop()

        dfs(0, target)
        return result
"""),
    ],
)


# ================================================================ 46 Permutations
def perm_oracle(nums):
    return [list(p) for p in itertools.permutations(nums)]


def perm_gen(rng):
    return [rng.sample(range(-9, 10), rng.randint(1, 6))]


PERMS = dict(
    slug="0046-permutations", number=46, title="Permutations", difficulty="Medium", tags=["array", "backtracking"],
    url=LEETCODE % "permutations", style="solution", function="permute", params=["nums"], compare="unordered",
    desc=["Given a list <code>nums</code> of distinct integers, return every ordering (permutation) of its elements. The permutations may be returned in any order, but each ordering must appear exactly once."],
    examples=[
        E(args=[[1, 2, 3]], expected=[[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]),
        E(args=[[0, 1]], expected=[[0, 1], [1, 0]]),
        E(args=[[1]], expected=[[1]]),
    ],
    constraints=["1 <= nums.length <= 6", "-10 <= nums[i] <= 10", "All values in nums are distinct."],
    hints=["There are n! results, so you will have to build them one by one. Think about how many choices you have for the first slot, then the second.",
           "Keep a <code>used</code> flag per index (or swap elements into place). Fill positions left to right, trying every unused element.",
           "When the current path has n elements, copy it into the answer; then undo the last choice and try the next one."],
    starter="class Solution:\n    def permute(self, nums: List[int]) -> List[List[int]]:\n        pass\n",
    edges=[[[5]], [[-1, 1]], [[1, 2, 3, 4]], [[6, 5, 4, 3, 2, 1]]],
    oracle=perm_oracle, gen=perm_gen, n_random=16,
    solutions=[
        sol("Backtracking with used flags", "O(n * n!)", "O(n)",
            "Fill the path left to right. At each step try every element not yet used, recurse, then un-mark it. A full path is one permutation.",
            """
class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        n = len(nums)
        result, path, used = [], [], [False] * n

        def dfs():
            if len(path) == n:
                result.append(path[:])
                return
            for i in range(n):
                if not used[i]:
                    used[i] = True
                    path.append(nums[i])
                    dfs()
                    path.pop()
                    used[i] = False

        dfs()
        return result
"""),
        sol("Swap in place", "O(n * n!)", "O(n)",
            "Position k is fixed by swapping each element from k..n-1 into it, recursing on k + 1, and swapping back. No extra used array is needed.",
            """
class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        result = []
        arr = nums[:]

        def dfs(k):
            if k == len(arr):
                result.append(arr[:])
                return
            for i in range(k, len(arr)):
                arr[k], arr[i] = arr[i], arr[k]
                dfs(k + 1)
                arr[k], arr[i] = arr[i], arr[k]

        dfs(0)
        return result
"""),
    ],
)


# ================================================================== 90 Subsets II
def ss2_oracle(nums):
    n = len(nums)
    seen = {tuple(sorted(nums[i] for i in range(n) if mask >> i & 1)) for mask in range(1 << n)}
    return [list(t) for t in sorted(seen)]


def ss2_gen(rng):
    return [[rng.randint(-3, 3) for _ in range(rng.randint(1, 8))]]


SUBSETS2 = dict(
    slug="0090-subsets-ii", number=90, title="Subsets II", difficulty="Medium", tags=["array", "backtracking", "bit-manipulation"],
    url=LEETCODE % "subsets-ii", style="solution", function="subsetsWithDup", params=["nums"], compare="unordered_nested",
    desc=["<code>nums</code> may contain repeated values. Return all distinct subsets, including the empty one. Two subsets count as equal when they contain the same values with the same multiplicities, whatever the order.",
          "Subsets may be returned in any order."],
    examples=[
        E(args=[[1, 2, 2]], expected=[[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]),
        E(args=[[0]], expected=[[], [0]]),
    ],
    constraints=["1 <= nums.length <= 10", "-10 <= nums[i] <= 10"],
    hints=["If all values were distinct this would be the plain power-set problem. The only new difficulty is avoiding duplicates.",
           "Sort the array first so equal values sit next to each other.",
           "In the backtracking loop over candidates for the next element, skip nums[j] if j > start and nums[j] == nums[j-1]."],
    starter="class Solution:\n    def subsetsWithDup(self, nums: List[int]) -> List[List[int]]:\n        pass\n",
    edges=[[[3]], [[2, 2, 2]], [[1, 1, 2, 2]], [[4, 4, 4, 1, 4]], [[-1, 0, 1]]],
    oracle=ss2_oracle, gen=ss2_gen, n_random=18,
    solutions=[
        sol("Sort + skip duplicates in backtracking", "O(n * 2^n)", "O(n)",
            "After sorting, every subset is recorded when reached. At one recursion level we never pick the same value twice as the 'next element', which removes duplicate subsets.",
            """
class Solution:
    def subsetsWithDup(self, nums: List[int]) -> List[List[int]]:
        nums = sorted(nums)
        result, path = [], []

        def dfs(start):
            result.append(path[:])
            for j in range(start, len(nums)):
                if j > start and nums[j] == nums[j - 1]:
                    continue
                path.append(nums[j])
                dfs(j + 1)
                path.pop()

        dfs(0)
        return result
"""),
        sol("Iterative doubling with duplicate tail", "O(n * 2^n)", "O(n * 2^n)",
            "Process sorted values. For a fresh value extend every subset built so far. For a repeated value extend only the subsets created in the previous round, since extending older ones would repeat earlier results.",
            """
class Solution:
    def subsetsWithDup(self, nums: List[int]) -> List[List[int]]:
        nums = sorted(nums)
        result = [[]]
        begin = 0
        for i, v in enumerate(nums):
            start = begin if i > 0 and v == nums[i - 1] else 0
            begin = len(result)
            for k in range(start, begin):
                result.append(result[k] + [v])
        return result
"""),
    ],
)


# ============================================================ 40 Combination Sum II
def cs2_oracle(candidates, target):
    n = len(candidates)
    seen = set()
    for mask in range(1 << n):
        picked = [candidates[i] for i in range(n) if mask >> i & 1]
        if sum(picked) == target:
            seen.add(tuple(sorted(picked)))
    return [list(t) for t in sorted(seen)]


def cs2_gen(rng):
    return [[rng.randint(1, 8) for _ in range(rng.randint(1, 10))], rng.randint(1, 20)]


COMB_SUM2 = dict(
    slug="0040-combination-sum-ii", number=40, title="Combination Sum II", difficulty="Medium", tags=["array", "backtracking"],
    url=LEETCODE % "combination-sum-ii", style="solution", function="combinationSum2", params=["candidates", "target"],
    compare="unordered_nested",
    desc=["<code>candidates</code> is a list of positive integers that may contain repeats, and <code>target</code> is a positive integer. Return all distinct multisets of numbers from <code>candidates</code> that add up to <code>target</code>.",
          "Each <b>position</b> of <code>candidates</code> can be used at most once. Two results that contain the same values the same number of times are the same result, so list it only once. Any order is accepted."],
    examples=[
        E(args=[[10, 1, 2, 7, 6, 1, 5], 8], expected=[[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]),
        E(args=[[2, 5, 2, 1, 2], 5], expected=[[1, 2, 2], [5]]),
    ],
    constraints=["1 <= candidates.length <= 100", "1 <= candidates[i] <= 50", "1 <= target <= 30"],
    hints=["Using each position once is the subset-sum pattern: for each element take it or leave it.",
           "Sort the list. Equal numbers become neighbours, which lets you spot would-be duplicates.",
           "In the loop that picks the next element from index start, skip index j when j > start and candidates[j] == candidates[j-1]. Also stop as soon as a number exceeds the remaining sum."],
    starter="class Solution:\n    def combinationSum2(self, candidates: List[int], target: int) -> List[List[int]]:\n        pass\n",
    edges=[[[1], 1], [[1], 2], [[1, 1, 1, 1], 2], [[3, 3, 3], 6], [[5, 5, 5], 3], [[1, 2, 3, 4, 5], 9], [[2, 2, 2, 2, 2, 2], 6]],
    oracle=cs2_oracle, gen=cs2_gen, n_random=22,
    solutions=[
        sol("Sorted backtracking, skip equal siblings", "O(2^n)", "O(n)",
            "Sort first. At each level, loop over the remaining positions but skip a value equal to the previous one at the same level (it would start an identical branch). Break once a value is too big.",
            """
class Solution:
    def combinationSum2(self, candidates: List[int], target: int) -> List[List[int]]:
        nums = sorted(candidates)
        result, path = [], []

        def dfs(start, remaining):
            if remaining == 0:
                result.append(path[:])
                return
            for j in range(start, len(nums)):
                if nums[j] > remaining:
                    break
                if j > start and nums[j] == nums[j - 1]:
                    continue
                path.append(nums[j])
                dfs(j + 1, remaining - nums[j])
                path.pop()

        dfs(0, target)
        return result
"""),
        sol("Counting distinct values", "O(2^n)", "O(n)",
            "Count each distinct value, then for each value choose how many copies (0..count) to use. Because the choice is a count, duplicate combinations cannot arise at all.",
            """
class Solution:
    def combinationSum2(self, candidates: List[int], target: int) -> List[List[int]]:
        counts = sorted(Counter(candidates).items())
        result, path = [], []

        def dfs(i, remaining):
            if remaining == 0:
                result.append(path[:])
                return
            if i == len(counts) or counts[i][0] > remaining:
                return
            value, available = counts[i]
            dfs(i + 1, remaining)
            used = 0
            while used < available and (used + 1) * value <= remaining:
                used += 1
                path.append(value)
                dfs(i + 1, remaining - used * value)
            for _ in range(used):
                path.pop()

        dfs(0, target)
        return result
"""),
    ],
)


# ================================================================== 79 Word Search
def ws_oracle(board, word):
    rows, cols = len(board), len(board[0])
    stack = [((r, c), ((r, c),)) for r in range(rows) for c in range(cols) if board[r][c] == word[0]]
    while stack:  # explicit enumeration of self-avoiding paths, no recursion and no marking
        (r, c), path = stack.pop()
        if len(path) == len(word):
            return True
        for dr, dc in DIRS4:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in path and board[nr][nc] == word[len(path)]:
                stack.append(((nr, nc), path + ((nr, nc),)))
    return False


def ws_gen(rng):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    board = grid_gen(rng, rows, cols, list("ABC"))
    if rng.random() < 0.55:  # a word read along a random self-avoiding walk (mutated half the time)
        r, c = rng.randrange(rows), rng.randrange(cols)
        path = [(r, c)]
        for _ in range(rng.randint(0, 6)):
            options = [(r + a, c + b) for a, b in DIRS4 if 0 <= r + a < rows and 0 <= c + b < cols and (r + a, c + b) not in path]
            if not options:
                break
            r, c = rng.choice(options)
            path.append((r, c))
        word = "".join(board[i][j] for i, j in path)
        if rng.random() < 0.3:
            k = rng.randrange(len(word))
            word = word[:k] + rng.choice("ABCD") + word[k + 1:]
    else:
        word = "".join(rng.choice("ABCD") for _ in range(rng.randint(1, 8)))
    return [board, word]


WORD_SEARCH = dict(
    slug="0079-word-search", number=79, title="Word Search", difficulty="Medium", tags=["array", "string", "backtracking", "matrix"],
    url=LEETCODE % "word-search", style="solution", function="exist", params=["board", "word"],
    desc=["<code>board</code> is a grid of single characters. Decide whether <code>word</code> can be spelled by walking through the grid: start at any cell, then repeatedly step to a cell directly above, below, left or right of the current one.",
          "A cell may appear at most once in a single spelling. Return <code>true</code> if some walk spells the word, otherwise <code>false</code>."],
    examples=[
        E(args=[[["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], "ABCCED"], expected=True),
        E(args=[[["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], "SEE"], expected=True),
        E(args=[[["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], "ABCB"], expected=False, why="The only B would have to be used twice."),
    ],
    constraints=["1 <= rows, cols <= 6", "1 <= word.length <= 15", "board and word contain only uppercase English letters."],
    hints=["Try every cell as the starting point; the question is whether a path of matching letters exists from there.",
           "From (r, c) matching word[k], recurse into the four neighbours looking for word[k + 1]. You need a way to avoid reusing the cell you are standing on.",
           "Mark the cell (for example overwrite it with '#') before recursing and restore it afterwards. Return False immediately if the letter does not match."],
    starter="class Solution:\n    def exist(self, board: List[List[str]], word: str) -> bool:\n        pass\n",
    edges=[[[["A"]], "A"], [[["A"]], "B"], [[["A"]], "AA"], [[["A", "A"]], "AAA"], [[["A", "B"], ["C", "D"]], "ACDB"],
           [[["A", "B"], ["C", "D"]], "ADCB"], [[["A", "B"], ["B", "A"]], "ABBA"]],
    oracle=ws_oracle, gen=ws_gen, n_random=22,
    solutions=[
        sol("Backtracking with in-place marking", "O(R*C*3^L)", "O(L)",
            "From each cell run a DFS that matches one letter per call. The cell being used is overwritten with '#' so it cannot be revisited, and restored on the way back.",
            """
class Solution:
    def exist(self, board: List[List[str]], word: str) -> bool:
        rows, cols = len(board), len(board[0])

        def dfs(r, c, k):
            if k == len(word):
                return True
            if not (0 <= r < rows and 0 <= c < cols) or board[r][c] != word[k]:
                return False
            saved = board[r][c]
            board[r][c] = '#'
            found = (dfs(r + 1, c, k + 1) or dfs(r - 1, c, k + 1) or
                     dfs(r, c + 1, k + 1) or dfs(r, c - 1, k + 1))
            board[r][c] = saved
            return found

        return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))
"""),
        sol("Backtracking with pruning (letter counts, rarer end first)", "O(R*C*3^L) worst case, much faster in practice", "O(L + R*C)",
            "Reject immediately if the board lacks enough of some letter. If the last letter of the word is rarer than the first, search for the reversed word instead, which shrinks the number of starting cells. Then run the same marked DFS using a visited set.",
            """
class Solution:
    def exist(self, board: List[List[str]], word: str) -> bool:
        rows, cols = len(board), len(board[0])
        have = Counter(ch for row in board for ch in row)
        need = Counter(word)
        if any(have[ch] < k for ch, k in need.items()):
            return False
        if have[word[0]] > have[word[-1]]:
            word = word[::-1]
        seen = set()

        def dfs(r, c, k):
            if board[r][c] != word[k]:
                return False
            if k == len(word) - 1:
                return True
            seen.add((r, c))
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen and dfs(nr, nc, k + 1):
                    seen.discard((r, c))
                    return True
            seen.discard((r, c))
            return False

        return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))
"""),
    ],
)


# ================================================== 131 Palindrome Partitioning
def pp_oracle(s):
    n = len(s)
    out = []
    for mask in range(1 << (n - 1)):  # bit i set = cut between s[i] and s[i+1]
        parts, last = [], 0
        for i in range(n - 1):
            if mask >> i & 1:
                parts.append(s[last:i + 1])
                last = i + 1
        parts.append(s[last:])
        if all(p == p[::-1] for p in parts):
            out.append(parts)
    return out


def pp_gen(rng):
    return ["".join(rng.choice(rng.choice(["ab", "abc", "a"])) for _ in range(rng.randint(1, 10)))]


PAL_PART = dict(
    slug="0131-palindrome-partitioning", number=131, title="Palindrome Partitioning", difficulty="Medium",
    tags=["string", "dynamic-programming", "backtracking"], url=LEETCODE % "palindrome-partitioning",
    style="solution", function="partition", params=["s"], compare="unordered",
    desc=["Cut the string <code>s</code> into consecutive non-empty pieces so that every piece reads the same forwards and backwards. Return every possible way to do this, each as the list of pieces from left to right. The partitions may be listed in any order."],
    examples=[
        E(args=["aab"], expected=[["a", "a", "b"], ["aa", "b"]]),
        E(args=["a"], expected=[["a"]]),
    ],
    constraints=["1 <= s.length <= 16", "s consists of lowercase English letters."],
    hints=["Decide where the first piece ends. It is only allowed if it is a palindrome.",
           "After choosing a first piece s[start:end], solve the same problem for s[end:]. Keep the pieces chosen so far in a path list.",
           "When start reaches the end of the string, copy the path into the answer. Precompute a table is_pal[i][j] to avoid re-checking substrings."],
    starter="class Solution:\n    def partition(self, s: str) -> List[List[str]]:\n        pass\n",
    edges=[["aaaa"], ["abc"], ["aba"], ["abba"], ["racecar"], ["aaaaaaaaaaaa"], ["abacaba"]],
    oracle=pp_oracle, gen=pp_gen, n_random=18,
    solutions=[
        sol("Backtracking with substring check", "O(n * 2^n)", "O(n)",
            "Try every end position for the next piece; recurse only if the piece is a palindrome. A path that consumes the whole string is a valid partition.",
            """
class Solution:
    def partition(self, s: str) -> List[List[str]]:
        result, path = [], []

        def dfs(start):
            if start == len(s):
                result.append(path[:])
                return
            for end in range(start + 1, len(s) + 1):
                piece = s[start:end]
                if piece == piece[::-1]:
                    path.append(piece)
                    dfs(end)
                    path.pop()

        dfs(0)
        return result
"""),
        sol("Backtracking with a palindrome table", "O(n * 2^n)", "O(n^2)",
            "Fill is_pal[i][j] by dynamic programming (ends equal and the inside is a palindrome) so each palindrome test inside the search takes O(1).",
            """
class Solution:
    def partition(self, s: str) -> List[List[str]]:
        n = len(s)
        is_pal = [[False] * n for _ in range(n)]
        for i in range(n - 1, -1, -1):
            for j in range(i, n):
                is_pal[i][j] = s[i] == s[j] and (j - i < 2 or is_pal[i + 1][j - 1])
        result, path = [], []

        def dfs(start):
            if start == n:
                result.append(path[:])
                return
            for end in range(start, n):
                if is_pal[start][end]:
                    path.append(s[start:end + 1])
                    dfs(end + 1)
                    path.pop()

        dfs(0)
        return result
"""),
    ],
)


# ================================================== 17 Letter Combinations
PHONE = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}


def lc_oracle(digits):
    if not digits:
        return []
    return ["".join(t) for t in itertools.product(*[PHONE[d] for d in digits])]


def lc_gen(rng):
    return ["".join(rng.choice("23456789") for _ in range(rng.randint(1, 4)))]


LETTERS = dict(
    slug="0017-letter-combinations-of-a-phone-number", number=17, title="Letter Combinations of a Phone Number", difficulty="Medium",
    tags=["hash-table", "string", "backtracking"], url=LEETCODE % "letter-combinations-of-a-phone-number",
    style="solution", function="letterCombinations", params=["digits"], compare="unordered",
    desc=["On an old phone keypad each digit from 2 to 9 stands for some letters: 2 = abc, 3 = def, 4 = ghi, 5 = jkl, 6 = mno, 7 = pqrs, 8 = tuv, 9 = wxyz.",
          "Given a string <code>digits</code>, return every string you could type by picking one letter for each digit, keeping the digit order. The strings may be returned in any order. If <code>digits</code> is empty, return an empty list."],
    examples=[
        E(args=["23"], expected=["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"]),
        E(args=[""], expected=[]),
        E(args=["7"], expected=["p", "q", "r", "s"]),
    ],
    constraints=["0 <= digits.length <= 4", "Each character of digits is between '2' and '9'."],
    hints=["The number of results is the product of the group sizes (3 or 4 letters per digit).",
           "Build each answer one position at a time: for digit i try each of its letters, then move to digit i + 1.",
           "Treat the empty input as a special case: it returns [] and not ['']."],
    starter="class Solution:\n    def letterCombinations(self, digits: str) -> List[str]:\n        pass\n",
    edges=[["2"], ["9"], ["79"], ["2222"], ["7979"], ["234"], ["8"]],
    oracle=lc_oracle, gen=lc_gen, n_random=16,
    solutions=[
        sol("Backtracking", "O(4^n * n)", "O(n)",
            "Recursion index i picks a letter for digits[i]. When i reaches the end, the characters chosen form one answer.",
            """
class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        if not digits:
            return []
        keys = {'2': 'abc', '3': 'def', '4': 'ghi', '5': 'jkl',
                '6': 'mno', '7': 'pqrs', '8': 'tuv', '9': 'wxyz'}
        result, path = [], []

        def dfs(i):
            if i == len(digits):
                result.append(''.join(path))
                return
            for ch in keys[digits[i]]:
                path.append(ch)
                dfs(i + 1)
                path.pop()

        dfs(0)
        return result
"""),
        sol("Iterative expansion (BFS-style)", "O(4^n * n)", "O(4^n * n)",
            "Start with ['']. For each digit replace the list by every old string extended with every letter of that digit.",
            """
class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        if not digits:
            return []
        keys = {'2': 'abc', '3': 'def', '4': 'ghi', '5': 'jkl',
                '6': 'mno', '7': 'pqrs', '8': 'tuv', '9': 'wxyz'}
        words = ['']
        for d in digits:
            words = [w + ch for w in words for ch in keys[d]]
        return words
"""),
    ],
)


# ======================================================================= 51 N-Queens
def nq_oracle(n):
    out = []
    for perm in itertools.permutations(range(n)):  # perm[row] = column of that row's queen
        if all(abs(perm[i] - perm[j]) != j - i for i in range(n) for j in range(i + 1, n)):
            out.append(["." * c + "Q" + "." * (n - c - 1) for c in perm])
    return out


NQ_COUNTS = {1: 1, 2: 0, 3: 0, 4: 2, 5: 10, 6: 4, 7: 40, 8: 92, 9: 352}


def nq_extra(tests):
    # Only nine different inputs exist for n <= 9, so also add property-based checks that do not
    # compare against a stored list: count, distinct boards, one queen per row/column/diagonal.
    out = []
    for n, k in NQ_COUNTS.items():
        check = ("len(result) == %d and len({tuple(b) for b in result}) == %d and all(len(b) == n and "
                 "all(len(r) == n and r.count('Q') == 1 and set(r) <= {'Q', '.'} for r in b) and "
                 "len({r.index('Q') for r in b}) == n and len({i + r.index('Q') for i, r in enumerate(b)}) == n and "
                 "len({i - r.index('Q') for i, r in enumerate(b)}) == n for b in result)") % (k, k)
        out.append({"args": [n], "check": check})
    return out


NQUEENS = dict(
    slug="0051-n-queens", number=51, title="N-Queens", difficulty="Hard", tags=["array", "backtracking"],
    url=LEETCODE % "n-queens", style="solution", function="solveNQueens", params=["n"], compare="unordered",
    desc=["Place <code>n</code> chess queens on an <code>n x n</code> board so that no two queens attack each other. Queens attack along rows, columns and both diagonals.",
          "Return every distinct arrangement. Draw an arrangement as a list of <code>n</code> strings, one per row, using <code>'Q'</code> for a queen and <code>'.'</code> for an empty square. The arrangements may be returned in any order."],
    examples=[
        E(args=[4], expected=[[".Q..", "...Q", "Q...", "..Q."], ["..Q.", "Q...", "...Q", ".Q.."]], why="Four queens have exactly two safe layouts; they are mirror images."),
        E(args=[1], expected=[["Q"]]),
    ],
    constraints=["1 <= n <= 9"],
    hints=["Every row must hold exactly one queen, so place queens row by row and choose a column for each.",
           "To check safety in O(1), remember which columns, which 'row - col' diagonals and which 'row + col' anti-diagonals are already taken (three sets).",
           "When you have placed n queens, convert the column list into strings. Remove the queen from the sets when you backtrack."],
    starter="class Solution:\n    def solveNQueens(self, n: int) -> List[List[str]]:\n        pass\n",
    edges=[[2], [3], [5], [6], [7], [8], [9]],
    n_random=0, extra_tests=nq_extra,
    oracle=nq_oracle, gen=lambda rng: [rng.randint(1, 9)],
    solutions=[
        sol("Backtracking with three sets", "O(n!)", "O(n)",
            "Process rows top to bottom. A column c is allowed in row r if c, r - c and r + c are not in the occupied-column, diagonal and anti-diagonal sets. Recurse, then release the three entries.",
            """
class Solution:
    def solveNQueens(self, n: int) -> List[List[str]]:
        cols, diag, anti = set(), set(), set()
        placed = []
        result = []

        def dfs(r):
            if r == n:
                result.append(['.' * c + 'Q' + '.' * (n - c - 1) for c in placed])
                return
            for c in range(n):
                if c in cols or r - c in diag or r + c in anti:
                    continue
                cols.add(c); diag.add(r - c); anti.add(r + c)
                placed.append(c)
                dfs(r + 1)
                placed.pop()
                cols.remove(c); diag.remove(r - c); anti.remove(r + c)

        dfs(0)
        return result
"""),
        sol("Backtracking with bitmasks", "O(n!)", "O(n)",
            "Encode the blocked columns and both diagonals as integers. The free squares in a row are the bits not set in (cols | diag | anti); shifting the diagonal masks by one per row keeps them aligned.",
            """
class Solution:
    def solveNQueens(self, n: int) -> List[List[str]]:
        full = (1 << n) - 1
        placed = []
        result = []

        def dfs(cols, diag, anti):
            if len(placed) == n:
                result.append(['.' * c + 'Q' + '.' * (n - c - 1) for c in placed])
                return
            free = full & ~(cols | diag | anti)
            while free:
                bit = free & -free
                free -= bit
                placed.append(bit.bit_length() - 1)
                dfs(cols | bit, ((diag | bit) << 1) & full, (anti | bit) >> 1)
                placed.pop()

        dfs(0, 0, 0)
        return result
"""),
    ],
)


# ================================================================ GRID PROBLEMS
def comp_labels(cells, nbrs):
    """Connected components by min-label propagation until nothing changes (no search, no union-find)."""
    label = {c: i for i, c in enumerate(sorted(cells))}
    changed = True
    while changed:
        changed = False
        for c in label:
            for d in nbrs(c):
                if d in label and label[d] < label[c]:
                    label[c] = label[d]
                    changed = True
    return label


def n4(c):
    return [(c[0] + a, c[1] + b) for a, b in DIRS4]


# ------------------------------------------------------------ 695 Max Area of Island
def area_oracle(grid):
    cells = {(r, c) for r, row in enumerate(grid) for c, v in enumerate(row) if v}
    label = comp_labels(cells, n4)
    sizes = {}
    for v in label.values():
        sizes[v] = sizes.get(v, 0) + 1
    return max(sizes.values(), default=0)


def area_gen(rng):
    p = rng.choice([0.3, 0.5, 0.7])
    return [grid_gen(rng, rng.randint(1, 7), rng.randint(1, 7), [0, 1], [1 - p, p])]


MAX_AREA = dict(
    slug="0695-max-area-of-island", number=695, title="Max Area of Island", difficulty="Medium",
    tags=["array", "depth-first-search", "breadth-first-search", "union-find", "matrix"], url=LEETCODE % "max-area-of-island",
    style="solution", function="maxAreaOfIsland", params=["grid"],
    desc=["<code>grid</code> is a rectangle of 0s (water) and 1s (land). An island is a group of land cells connected through shared edges (up, down, left, right; diagonals do not count). Its area is the number of cells in it.",
          "Return the largest island area in the grid, or 0 if there is no land."],
    examples=[
        E(args=[[[1, 1, 0, 0], [1, 0, 0, 1], [0, 0, 1, 1]]], expected=3, why="The island at the left has 3 cells; so does the one at the bottom right. The two do not touch."),
        E(args=[[[0, 0, 0]]], expected=0),
        E(args=[[[1, 0, 1], [0, 1, 0], [1, 0, 1]]], expected=1, why="Diagonal neighbours are not connected, so every island is one cell."),
    ],
    constraints=["1 <= rows, cols <= 50", "grid[i][j] is 0 or 1."],
    hints=["Whenever you find an unvisited land cell, you have found a new island: measure it completely before moving on.",
           "Measuring = flood fill. Count the cell, mark it visited (for example set it to 0), then add the areas reached from its four neighbours.",
           "Keep the maximum of all areas you measure. Use an iterative stack or a union-find if you worry about deep recursion on a 50 x 50 grid."],
    starter="class Solution:\n    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:\n        pass\n",
    edges=[[[[1]]], [[[0]]], [[[1, 1, 1], [1, 1, 1]]], [[[1, 0, 1, 0, 1]]], [[[1], [1], [0], [1]]], [[[1, 1], [1, 0], [0, 1]]]],
    oracle=area_oracle, gen=area_gen, n_random=20,
    solutions=[
        sol("DFS flood fill", "O(R*C)", "O(R*C) recursion in the worst case",
            "For each land cell, a recursive function returns 1 plus the sizes of the islands parts reached from its four neighbours, after sinking the cell to 0 so it is never counted twice. The answer is the biggest value returned from a fresh start.",
            """
class Solution:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])

        def dfs(r, c):
            if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] != 1:
                return 0
            grid[r][c] = 0
            return 1 + dfs(r + 1, c) + dfs(r - 1, c) + dfs(r, c + 1) + dfs(r, c - 1)

        return max((dfs(r, c) for r in range(rows) for c in range(cols)), default=0)
"""),
        sol("Union-Find with sizes", "O(R*C * alpha)", "O(R*C)",
            "Give every land cell its own set. Walk the grid and merge each land cell with its land neighbour above and to the left, adding the sizes. The largest set size seen is the answer.",
            """
class Solution:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        parent = list(range(rows * cols))
        size = [1] * (rows * cols)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        best = 0
        for r in range(rows):
            for c in range(cols):
                if not grid[r][c]:
                    continue
                best = max(best, 1)
                for nr, nc in ((r - 1, c), (r, c - 1)):
                    if nr >= 0 and nc >= 0 and grid[nr][nc]:
                        a, b = find(r * cols + c), find(nr * cols + nc)
                        if a != b:
                            parent[a] = b
                            size[b] += size[a]
                        best = max(best, size[find(r * cols + c)])
        return best
"""),
    ],
)


# --------------------------------------------------- 417 Pacific Atlantic Water Flow
def pac_oracle(h):
    R, C = len(h), len(h[0])
    pac = [[r == 0 or c == 0 for c in range(C)] for r in range(R)]
    atl = [[r == R - 1 or c == C - 1 for c in range(C)] for r in range(R)]
    for ocean in (pac, atl):  # a cell reaches the ocean if a neighbour that is not higher does
        changed = True
        while changed:
            changed = False
            for r in range(R):
                for c in range(C):
                    if not ocean[r][c] and any(0 <= a < R and 0 <= b < C and h[a][b] <= h[r][c] and ocean[a][b] for a, b in n4((r, c))):
                        ocean[r][c] = True
                        changed = True
    return [[r, c] for r in range(R) for c in range(C) if pac[r][c] and atl[r][c]]


def pac_gen(rng):
    return [grid_gen(rng, rng.randint(1, 5), rng.randint(1, 5), list(range(rng.choice([3, 5, 8]))))]


PACIFIC = dict(
    slug="0417-pacific-atlantic-water-flow", number=417, title="Pacific Atlantic Water Flow", difficulty="Medium",
    tags=["array", "depth-first-search", "breadth-first-search", "matrix"], url=LEETCODE % "pacific-atlantic-water-flow",
    style="solution", function="pacificAtlantic", params=["heights"], compare="unordered",
    desc=["<code>heights[r][c]</code> is the height of a square of land in a rectangular island. The Pacific Ocean touches the top and left edges of the grid; the Atlantic Ocean touches the bottom and right edges.",
          "Rain on a square can flow to any of its four neighbours whose height is <b>less than or equal</b> to its own, and from an edge square it can run into the adjacent ocean. Return the coordinates <code>[row, col]</code> of every square from which water can reach <b>both</b> oceans. Any order is fine."],
    examples=[
        E(args=[[[1, 2, 3], [8, 9, 4], [7, 6, 5]]], expected=[[0, 2], [1, 0], [1, 1], [1, 2], [2, 0], [2, 1], [2, 2]]),
        E(args=[[[3]]], expected=[[0, 0]], why="The single square touches both oceans."),
    ],
    constraints=["1 <= rows, cols <= 200", "0 <= heights[r][c] <= 10^5"],
    hints=["Checking every square separately with its own search works but is slow: O((R*C)^2).",
           "Reverse the question: start at the ocean borders and climb uphill (move to neighbours with height >= current). Everything you reach can drain to that ocean.",
           "Run that climb once from the Pacific edges and once from the Atlantic edges, then intersect the two reached sets."],
    starter="class Solution:\n    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:\n        pass\n",
    edges=[[[[0]]], [[[1, 1], [1, 1]]], [[[1, 2, 3, 4]]], [[[4], [3], [2], [1]]], [[[5, 1, 5], [1, 0, 1], [5, 1, 5]]]],
    oracle=pac_oracle, gen=pac_gen, n_random=20,
    solutions=[
        sol("Brute force: search from every square", "O((R*C)^2)", "O(R*C)",
            "For each square run a flood search that moves to neighbours of equal or lower height. Record whether the search touches a Pacific edge and whether it touches an Atlantic edge.",
            """
class Solution:
    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:
        rows, cols = len(heights), len(heights[0])

        def flows(sr, sc):
            seen = {(sr, sc)}
            stack = [(sr, sc)]
            pac = atl = False
            while stack:
                r, c = stack.pop()
                pac = pac or r == 0 or c == 0
                atl = atl or r == rows - 1 or c == cols - 1
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen and heights[nr][nc] <= heights[r][c]:
                        seen.add((nr, nc))
                        stack.append((nr, nc))
            return pac and atl

        return [[r, c] for r in range(rows) for c in range(cols) if flows(r, c)]
"""),
        sol("Reverse search from both oceans", "O(R*C)", "O(R*C)",
            "Water that can reach an ocean must have come from squares that are not lower than the path. So start at each ocean's border squares and move to neighbours that are at least as high; the squares visited are exactly those that drain into that ocean. Answer = visited by both.",
            """
class Solution:
    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:
        rows, cols = len(heights), len(heights[0])

        def climb(starts):
            seen = set(starts)
            queue = deque(starts)
            while queue:
                r, c = queue.popleft()
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen and heights[nr][nc] >= heights[r][c]:
                        seen.add((nr, nc))
                        queue.append((nr, nc))
            return seen

        pacific = climb([(0, c) for c in range(cols)] + [(r, 0) for r in range(1, rows)])
        atlantic = climb([(rows - 1, c) for c in range(cols)] + [(r, cols - 1) for r in range(rows - 1)])
        return [[r, c] for r, c in pacific & atlantic]
"""),
    ],
)


# --------------------------------------------------------- 130 Surrounded Regions
def surr_oracle(board):
    """Returns the board after the operation. A component of O cells survives iff one of its cells is on the border."""
    R, C = len(board), len(board[0])
    cells = {(r, c) for r in range(R) for c in range(C) if board[r][c] == "O"}
    label = comp_labels(cells, n4)
    keep = {label[(r, c)] for (r, c) in cells if r in (0, R - 1) or c in (0, C - 1)}
    return [["O" if (r, c) in cells and label[(r, c)] in keep else "X" for c in range(C)] for r in range(R)]


def surr_check(raw, expected):
    return "board == %s" % seedlib.fmt(expected)


def surr_gen(rng):
    p = rng.choice([0.4, 0.6, 0.8])
    return [grid_gen(rng, rng.randint(1, 6), rng.randint(1, 6), ["X", "O"], [1 - p, p])]


SURROUNDED = dict(
    slug="0130-surrounded-regions", number=130, title="Surrounded Regions", difficulty="Medium",
    tags=["array", "depth-first-search", "breadth-first-search", "union-find", "matrix"], url=LEETCODE % "surrounded-regions",
    style="solution", function="solve", params=["board"], check_fn=surr_check, no_expected=True,
    desc=["<code>board</code> is a grid of <code>'X'</code> and <code>'O'</code>. Group the <code>'O'</code> cells into regions of cells connected up, down, left or right. A region is <b>surrounded</b> when none of its cells lies on the border of the board (first or last row or column).",
          "Change every cell of every surrounded region from <code>'O'</code> to <code>'X'</code>. Modify <code>board</code> <b>in place</b> and return nothing. The judge compares the final board."],
    examples=[
        E(args=[[["X", "X", "X", "X"], ["X", "O", "O", "X"], ["X", "X", "O", "X"], ["X", "O", "X", "X"]]],
          expected=[["X", "X", "X", "X"], ["X", "X", "X", "X"], ["X", "X", "X", "X"], ["X", "O", "X", "X"]],
          why="The three O cells in the middle are enclosed. The O in the bottom row is on the border, so it stays (and is not connected to the others)."),
        E(args=[[["O"]]], expected=[["O"]]),
    ],
    constraints=["1 <= rows, cols <= 200", "board[i][j] is 'X' or 'O'."],
    hints=["Deciding which regions are surrounded directly is awkward. Ask the opposite question: which O cells are safe?",
           "A region is safe exactly when it contains a border cell. Start a flood fill from every border 'O' and mark everything reached (for example as '#').",
           "Finally sweep the board once: 'O' (never reached) becomes 'X', and '#' goes back to 'O'."],
    starter="class Solution:\n    def solve(self, board: List[List[str]]) -> None:\n        \"\"\"Modify board in place, do not return anything.\"\"\"\n        pass\n",
    edges=[[[["X"]]], [[["O", "O"], ["O", "O"]]], [[["X", "X", "X"], ["X", "O", "X"], ["X", "X", "X"]]],
           [[["X", "O", "X"], ["O", "O", "O"], ["X", "O", "X"]]], [[["O", "X", "O"], ["X", "O", "X"], ["O", "X", "O"]]],
           [[["X", "X", "X", "X", "X"], ["X", "O", "O", "O", "X"], ["X", "O", "X", "O", "X"], ["X", "O", "O", "O", "X"], ["X", "X", "X", "X", "X"]]]],
    oracle=surr_oracle, gen=surr_gen, n_random=20,
    solutions=[
        sol("Flood fill from the border", "O(R*C)", "O(R*C)",
            "Every O connected to the border survives. Mark those with '#' using a stack-based fill started at each border O, then convert the remaining O to X and '#' back to O.",
            """
class Solution:
    def solve(self, board: List[List[str]]) -> None:
        rows, cols = len(board), len(board[0])
        stack = [(r, c) for r in range(rows) for c in range(cols)
                 if (r in (0, rows - 1) or c in (0, cols - 1)) and board[r][c] == 'O']
        while stack:
            r, c = stack.pop()
            if 0 <= r < rows and 0 <= c < cols and board[r][c] == 'O':
                board[r][c] = '#'
                stack.extend(((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)))
        for r in range(rows):
            for c in range(cols):
                board[r][c] = 'O' if board[r][c] == '#' else 'X'
"""),
        sol("Union-Find with a border node", "O(R*C * alpha)", "O(R*C)",
            "Add one extra node meaning 'the border'. Union every border O with it, and union neighbouring O cells with each other. Any O whose set is not the border's set is surrounded.",
            """
class Solution:
    def solve(self, board: List[List[str]]) -> None:
        rows, cols = len(board), len(board[0])
        border = rows * cols
        parent = list(range(border + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            parent[find(a)] = find(b)

        for r in range(rows):
            for c in range(cols):
                if board[r][c] != 'O':
                    continue
                i = r * cols + c
                if r in (0, rows - 1) or c in (0, cols - 1):
                    union(i, border)
                if r + 1 < rows and board[r + 1][c] == 'O':
                    union(i, i + cols)
                if c + 1 < cols and board[r][c + 1] == 'O':
                    union(i, i + 1)
        for r in range(rows):
            for c in range(cols):
                if board[r][c] == 'O' and find(r * cols + c) != find(border):
                    board[r][c] = 'X'
"""),
    ],
)


# ------------------------------------------------------------- 994 Rotting Oranges
def rot_oracle(grid):
    g = [row[:] for row in grid]
    minutes = 0
    while True:  # simulate whole minutes until nothing changes
        new = [row[:] for row in g]
        changed = False
        for r in range(len(g)):
            for c in range(len(g[0])):
                if g[r][c] == 1 and any(0 <= a < len(g) and 0 <= b < len(g[0]) and g[a][b] == 2 for a, b in n4((r, c))):
                    new[r][c] = 2
                    changed = True
        if not changed:
            break
        g = new
        minutes += 1
    return -1 if any(1 in row for row in g) else minutes


def rot_gen(rng):
    w = rng.choice([[2, 6, 1], [1, 5, 1], [3, 4, 2]])
    return [grid_gen(rng, rng.randint(1, 6), rng.randint(1, 6), [0, 1, 2], w)]


ROTTING = dict(
    slug="0994-rotting-oranges", number=994, title="Rotting Oranges", difficulty="Medium",
    tags=["array", "breadth-first-search", "matrix"], url=LEETCODE % "rotting-oranges",
    style="solution", function="orangesRotting", params=["grid"],
    desc=["Each cell of <code>grid</code> is 0 (empty), 1 (fresh orange) or 2 (rotten orange). Every minute, each fresh orange that shares an edge (up, down, left, right) with a rotten orange becomes rotten.",
          "Return the number of minutes until no fresh orange is left. If some fresh orange can never rot, return -1. If there are no fresh oranges at the start, the answer is 0."],
    examples=[
        E(args=[[[2, 1, 1], [1, 1, 0], [0, 1, 1]]], expected=4),
        E(args=[[[2, 1, 1], [0, 1, 1], [1, 0, 1]]], expected=-1, why="The orange in the bottom left corner is cut off from the rot."),
        E(args=[[[0, 2]]], expected=0, why="There is nothing fresh to rot."),
    ],
    constraints=["1 <= rows, cols <= 10", "grid[i][j] is 0, 1 or 2."],
    hints=["Rotting spreads outward from all rotten oranges at the same time, one step per minute.",
           "That is a breadth-first search with several sources. Put every initially rotten orange in the queue together.",
           "Process the queue level by level; each level is one minute. At the end, if any fresh orange remains, return -1. Count fresh oranges at the start to know."],
    starter="class Solution:\n    def orangesRotting(self, grid: List[List[int]]) -> int:\n        pass\n",
    edges=[[[[0]]], [[[1]]], [[[2]]], [[[2, 2], [2, 2]]], [[[1, 1, 1]]], [[[2, 1, 1, 1, 1]]], [[[1, 2, 1]]], [[[2, 0, 1]]]],
    oracle=rot_oracle, gen=rot_gen, n_random=20,
    solutions=[
        sol("Multi-source BFS by levels", "O(R*C)", "O(R*C)",
            "Queue all rotten oranges and count the fresh ones. Each round, rot the neighbours of everything currently in the queue, decrement the fresh count and add the newly rotten oranges to the queue. The number of rounds that rot something is the answer if no fresh orange remains.",
            """
class Solution:
    def orangesRotting(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        queue = deque((r, c) for r in range(rows) for c in range(cols) if grid[r][c] == 2)
        fresh = sum(row.count(1) for row in grid)
        minutes = 0
        while queue and fresh:
            minutes += 1
            for _ in range(len(queue)):
                r, c = queue.popleft()
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                        grid[nr][nc] = 2
                        fresh -= 1
                        queue.append((nr, nc))
        return minutes if fresh == 0 else -1
"""),
        sol("Minute-by-minute simulation", "O((R*C)^2)", "O(R*C)",
            "Literally repeat the rule: scan the grid, collect every fresh orange next to a rotten one, rot them all at once, count a minute. Stop when a scan changes nothing.",
            """
class Solution:
    def orangesRotting(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        minutes = 0
        while True:
            to_rot = []
            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] == 1:
                        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 2:
                                to_rot.append((r, c))
                                break
            if not to_rot:
                break
            for r, c in to_rot:
                grid[r][c] = 2
            minutes += 1
        return -1 if any(1 in row for row in grid) else minutes
"""),
    ],
)


# ================================================================ GRAPH PROBLEMS (edge lists)
def has_cycle_closure(n, pairs):
    """pairs (a, b) = edge b -> a. Warshall transitive closure; a cycle exists iff some node reaches itself."""
    reach = [[False] * n for _ in range(n)]
    for a, b in pairs:
        reach[b][a] = True
    for k in range(n):
        for i in range(n):
            if reach[i][k]:
                for j in range(n):
                    if reach[k][j]:
                        reach[i][j] = True
    return any(reach[i][i] for i in range(n))


def sched_gen(rng):
    n = rng.randint(1, 7)
    allp = [[a, b] for a in range(n) for b in range(n) if a != b]
    if rng.random() < 0.5:  # acyclic: only edges that follow a hidden order
        order = rng.sample(range(n), n)
        rank = {v: i for i, v in enumerate(order)}
        allp = [p for p in allp if rank[p[1]] < rank[p[0]]]
    k = rng.randint(0, min(len(allp), 2 * n))
    return [n, rng.sample(allp, k)]


# --------------------------------------------------------------- 207 Course Schedule
def cs_can_oracle(n, prerequisites):
    return not has_cycle_closure(n, prerequisites)


CSCHED = dict(
    slug="0207-course-schedule", number=207, title="Course Schedule", difficulty="Medium",
    tags=["depth-first-search", "breadth-first-search", "graph", "topological-sort"], url=LEETCODE % "course-schedule",
    style="solution", function="canFinish", params=["numCourses", "prerequisites"],
    desc=["There are <code>numCourses</code> courses numbered <code>0</code> to <code>numCourses - 1</code>. Each entry <code>[a, b]</code> of <code>prerequisites</code> says that course <code>b</code> must be completed before course <code>a</code> can be taken.",
          "Return <code>true</code> if it is possible to complete all courses in some order, and <code>false</code> if the requirements contain a circular dependency."],
    examples=[
        E(args=[2, [[1, 0]]], expected=True, why="Take course 0, then course 1."),
        E(args=[2, [[1, 0], [0, 1]]], expected=False, why="Each course needs the other first."),
        E(args=[3, []], expected=True),
    ],
    constraints=["1 <= numCourses <= 2000", "0 <= prerequisites.length <= 5000", "prerequisites[i] = [a, b] with 0 <= a, b < numCourses and a != b", "All pairs are distinct."],
    hints=["Draw an arrow b -> a for every pair. You can finish everything exactly when this directed graph has no cycle.",
           "Count how many prerequisites each course still has (its in-degree). A course with zero can be taken now.",
           "Repeatedly take a course with in-degree 0 and decrease the count of the courses that depend on it. If you take all numCourses courses, return true. (Or run DFS with three colours and look for a back edge.)"],
    starter="class Solution:\n    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:\n        pass\n",
    edges=[[1, []], [3, [[1, 0], [2, 1]]], [3, [[1, 0], [2, 1], [0, 2]]], [4, [[1, 0], [2, 0], [3, 1], [3, 2]]],
           [5, [[1, 0], [2, 1], [3, 2], [4, 3], [1, 4]]], [4, [[0, 1], [2, 3]]]],
    oracle=cs_can_oracle, gen=sched_gen, n_random=22,
    solutions=[
        sol("Kahn's algorithm (BFS on in-degrees)", "O(V + E)", "O(V + E)",
            "Build adjacency lists and in-degrees. Start with all courses of in-degree 0, pop one, count it, and lower the in-degree of everything that depends on it, queueing anything that reaches 0. A cycle leaves some courses stuck above 0, so the count falls short.",
            """
class Solution:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        graph = [[] for _ in range(numCourses)]
        indeg = [0] * numCourses
        for a, b in prerequisites:
            graph[b].append(a)
            indeg[a] += 1
        queue = deque(i for i in range(numCourses) if indeg[i] == 0)
        taken = 0
        while queue:
            u = queue.popleft()
            taken += 1
            for v in graph[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    queue.append(v)
        return taken == numCourses
"""),
        sol("DFS with three colours", "O(V + E)", "O(V + E)",
            "Colour a node 1 while it is on the current DFS path and 2 once fully explored. Reaching a node coloured 1 means we returned to our own path: a cycle.",
            """
class Solution:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        graph = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            graph[b].append(a)
        color = [0] * numCourses

        def has_cycle(u):
            color[u] = 1
            for v in graph[u]:
                if color[v] == 1 or (color[v] == 0 and has_cycle(v)):
                    return True
            color[u] = 2
            return False

        return not any(color[i] == 0 and has_cycle(i) for i in range(numCourses))
"""),
    ],
)


# ------------------------------------------------------------ 210 Course Schedule II
def csorder_oracle(n, prerequisites):
    """Lexicographically smallest valid order via a min-heap (cross-checked against brute force below); [] on a cycle."""
    import heapq
    graph = [[] for _ in range(n)]
    indeg = [0] * n
    for a, b in prerequisites:
        graph[b].append(a)
        indeg[a] += 1
    heap = [i for i in range(n) if indeg[i] == 0]
    heapq.heapify(heap)
    out = []
    while heap:
        u = heapq.heappop(heap)
        out.append(u)
        for v in graph[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, v)
    return out if len(out) == n else []


def _csorder_brute(n, prerequisites):
    for perm in itertools.permutations(range(n)):
        pos = {c: i for i, c in enumerate(perm)}
        if all(pos[b] < pos[a] for a, b in prerequisites):
            return list(perm)
    return []


_r = random.Random(210)
for _ in range(150):
    _a = sched_gen(_r)
    assert csorder_oracle(*_a) == _csorder_brute(*_a), _a


def csorder_check(raw, expected):
    if expected == []:
        return "result == []"
    return ("sorted(result) == list(range(numCourses)) and "
            "(lambda pos: all(pos[a] > pos[b] for a, b in prerequisites))({c: i for i, c in enumerate(result)})")


CSCHED2 = dict(
    slug="0210-course-schedule-ii", number=210, title="Course Schedule II", difficulty="Medium",
    tags=["depth-first-search", "breadth-first-search", "graph", "topological-sort"], url=LEETCODE % "course-schedule-ii",
    style="solution", function="findOrder", params=["numCourses", "prerequisites"], check_fn=csorder_check, no_expected=True,
    desc=["Courses are numbered <code>0</code> to <code>numCourses - 1</code>. Each pair <code>[a, b]</code> in <code>prerequisites</code> means course <code>b</code> has to be taken before course <code>a</code>.",
          "Return an order in which all courses can be taken so that every prerequisite comes first. If several orders work, <b>any valid order is accepted</b> (the judge checks the order, not a fixed answer). If the courses cannot all be finished because of a cycle, return an empty list."],
    examples=[
        E(args=[2, [[1, 0]]], expected=[0, 1]),
        E(args=[4, [[1, 0], [2, 0], [3, 1], [3, 2]]], expected=[0, 1, 2, 3], why="[0, 2, 1, 3] is just as valid."),
        E(args=[2, [[0, 1], [1, 0]]], expected=[], why="A cycle: no order exists."),
    ],
    constraints=["1 <= numCourses <= 2000", "0 <= prerequisites.length <= 5000", "prerequisites[i] = [a, b] with 0 <= a, b < numCourses and a != b", "All pairs are distinct."],
    hints=["This is topological sorting: list the nodes of a directed graph so every edge points forward.",
           "Kahn's algorithm: repeatedly output a course whose prerequisites are all done (in-degree 0) and update the courses that depend on it.",
           "If your output has fewer than numCourses entries, a cycle blocked the rest, so return []."],
    starter="class Solution:\n    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:\n        pass\n",
    edges=[[1, []], [3, []], [3, [[1, 0], [2, 1]]], [3, [[1, 0], [2, 1], [0, 2]]], [5, [[1, 0], [2, 1], [3, 2], [4, 3]]],
           [5, [[0, 1], [0, 2], [0, 3], [0, 4]]], [4, [[0, 1], [2, 3]]]],
    oracle=csorder_oracle, gen=sched_gen, n_random=22,
    solutions=[
        sol("Kahn's algorithm", "O(V + E)", "O(V + E)",
            "Take courses with in-degree 0 from a queue, append them to the order and release the courses waiting on them. If every course ended up in the order it is valid; otherwise a cycle remains.",
            """
class Solution:
    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        graph = [[] for _ in range(numCourses)]
        indeg = [0] * numCourses
        for a, b in prerequisites:
            graph[b].append(a)
            indeg[a] += 1
        queue = deque(i for i in range(numCourses) if indeg[i] == 0)
        order = []
        while queue:
            u = queue.popleft()
            order.append(u)
            for v in graph[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    queue.append(v)
        return order if len(order) == numCourses else []
"""),
        sol("DFS post-order reversed", "O(V + E)", "O(V + E)",
            "Run DFS along 'b unlocks a' edges and append a node after all its dependents are finished. Reversing that post-order gives a topological order. A node reached while still on the stack proves a cycle.",
            """
class Solution:
    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        graph = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            graph[b].append(a)
        state = [0] * numCourses  # 0 new, 1 on stack, 2 done
        post = []

        def dfs(u):
            state[u] = 1
            for v in graph[u]:
                if state[v] == 1:
                    return False
                if state[v] == 0 and not dfs(v):
                    return False
            state[u] = 2
            post.append(u)
            return True

        for i in range(numCourses):
            if state[i] == 0 and not dfs(i):
                return []
        return post[::-1]
"""),
    ],
)


# ---------------------------------------------------------- 684 Redundant Connection
def redund_oracle(edges):
    n = len(edges)

    def is_tree(es):
        adj = {i: [] for i in range(1, n + 1)}
        for u, v in es:
            adj[u].append(v)
            adj[v].append(u)
        seen, stack = {1}, [1]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        return len(seen) == n  # n - 1 edges and connected: a tree

    for i in range(n - 1, -1, -1):  # latest edge whose removal leaves a tree
        if is_tree(edges[:i] + edges[i + 1:]):
            return edges[i]


def redund_gen(rng):
    n = rng.randint(3, 8)
    es = [[rng.randint(1, v - 1), v] for v in range(2, n + 1)]
    labels = rng.sample(range(1, n + 1), n)
    es = [[labels[a - 1], labels[b - 1]] for a, b in es]
    present = {frozenset(e) for e in es}
    while True:
        u, v = rng.sample(range(1, n + 1), 2)
        if frozenset((u, v)) not in present:
            break
    es.append([u, v])
    rng.shuffle(es)
    return [[sorted(e) for e in es]]


REDUNDANT = dict(
    slug="0684-redundant-connection", number=684, title="Redundant Connection", difficulty="Medium",
    tags=["depth-first-search", "breadth-first-search", "union-find", "graph"], url=LEETCODE % "redundant-connection",
    style="solution", function="findRedundantConnection", params=["edges"],
    desc=["A tree on <code>n</code> labelled nodes (<code>1..n</code>) had exactly one extra edge added, producing <code>edges</code>, a list of <code>n</code> pairs <code>[u, v]</code>. The extra edge connects two nodes that were already connected, and no pair appears twice.",
          "Return an edge whose removal leaves a tree. If several edges qualify (all edges on the unique cycle do), return the one that appears <b>last</b> in the input."],
    examples=[
        E(args=[[[1, 2], [1, 3], [2, 3]]], expected=[2, 3]),
        E(args=[[[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]]], expected=[1, 4], why="The cycle is 1-2-3-4-1; of its edges, [1, 4] comes last."),
    ],
    constraints=["3 <= n <= 1000", "edges.length == n", "edges[i] = [u, v] with 1 <= u < v <= n", "No repeated pairs; the graph is connected."],
    hints=["A tree with n nodes has n - 1 edges, so the input has exactly one cycle. You want the last input edge that lies on it.",
           "Add edges in the given order while keeping track of which nodes are already connected.",
           "With union-find, the first edge whose endpoints already share a root closes the cycle: that is the answer."],
    starter="class Solution:\n    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:\n        pass\n",
    edges=[[[[1, 2], [1, 3], [2, 3]]], [[[1, 2], [2, 3], [1, 3]]],
           [[[3, 4], [1, 2], [2, 4], [3, 5], [2, 5]]], [[[1, 2], [2, 3], [3, 4], [4, 5], [1, 5]]]],
    oracle=redund_oracle, gen=redund_gen, n_random=22,
    solutions=[
        sol("Union-Find", "O(n * alpha(n))", "O(n)",
            "Process edges in order. If both endpoints already have the same root they were connected before this edge, so this edge closes the cycle; return it. Otherwise merge the two sets.",
            """
class Solution:
    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:
        parent = list(range(len(edges) + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for u, v in edges:
            ru, rv = find(u), find(v)
            if ru == rv:
                return [u, v]
            parent[ru] = rv
"""),
        sol("DFS connectivity test before each edge", "O(n^2)", "O(n)",
            "Keep an adjacency list of the edges accepted so far. Before adding edge (u, v), search from u: if v is reachable the edge would close a cycle, so return it.",
            """
class Solution:
    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:
        adj = defaultdict(list)

        def connected(a, b):
            seen, stack = {a}, [a]
            while stack:
                x = stack.pop()
                if x == b:
                    return True
                for y in adj[x]:
                    if y not in seen:
                        seen.add(y)
                        stack.append(y)
            return False

        for u, v in edges:
            if connected(u, v):
                return [u, v]
            adj[u].append(v)
            adj[v].append(u)
"""),
    ],
)


# --------------------------------------------------------------- 127 Word Ladder
def ladder_oracle(beginWord, endWord, wordList):
    words = set(wordList) | {beginWord}
    if endWord not in wordList:
        return 0
    INF = float("inf")
    dist = {w: INF for w in words}
    dist[beginWord] = 1

    def adjacent(a, b):
        return len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1

    changed = True
    while changed:  # Bellman-Ford style relaxation over all pairs
        changed = False
        for a in words:
            for b in words:
                if adjacent(a, b) and dist[a] + 1 < dist[b]:
                    dist[b] = dist[a] + 1
                    changed = True
    return 0 if dist[endWord] == INF else dist[endWord]


def ladder_gen(rng):
    length, alpha = rng.choice([(2, "abcd"), (3, "abc"), (3, "ab"), (4, "ab")])
    pool = ["".join(t) for t in itertools.product(alpha, repeat=length)]
    k = rng.randint(2, min(14, len(pool) - 1))
    lst = rng.sample(pool, k)
    begin = rng.choice(pool)
    if rng.random() < 0.8:
        choices = [w for w in lst if w != begin]
        end = rng.choice(choices) if choices else rng.choice([w for w in pool if w != begin])
    else:
        end = rng.choice([w for w in pool if w != begin])
    if end not in lst and rng.random() < 0.8:
        lst.append(end)
    return [begin, end, lst]


LADDER = dict(
    slug="0127-word-ladder", number=127, title="Word Ladder", difficulty="Hard",
    tags=["hash-table", "string", "breadth-first-search"], url=LEETCODE % "word-ladder",
    style="solution", function="ladderLength", params=["beginWord", "endWord", "wordList"],
    desc=["You turn <code>beginWord</code> into <code>endWord</code> by changing <b>exactly one letter at a time</b>. After every change the new word must be in <code>wordList</code>. The starting word itself does not need to be in the list.",
          "Return the number of words in the shortest such sequence, counting both <code>beginWord</code> and <code>endWord</code>. Return 0 if the target cannot be reached."],
    examples=[
        E(args=["cat", "dog", ["cot", "cog", "dot", "dog"]], expected=4, why="cat -> cot -> cog -> dog is 4 words (cat -> cot -> dot -> dog also works)."),
        E(args=["cat", "dog", ["cot", "dot"]], expected=0, why="dog is not in the list, so it can never be reached."),
        E(args=["aa", "bb", ["ab", "bb"]], expected=3),
    ],
    constraints=["1 <= beginWord.length <= 10", "endWord.length == beginWord.length", "1 <= wordList.length <= 5000", "All words have the same length and use lowercase letters.", "beginWord != endWord", "All words in wordList are distinct."],
    hints=["Treat words as graph nodes, with an edge between two words that differ in exactly one position. You want the shortest path in an unweighted graph.",
           "Shortest path in an unweighted graph = BFS. Comparing every pair of words is slow; instead group words by wildcard patterns such as 'c*t'.",
           "Words sharing a pattern are neighbours. Run BFS from beginWord, counting levels, and stop when you reach endWord. Return 0 if endWord is not in the list."],
    starter="class Solution:\n    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:\n        pass\n",
    edges=[["a", "c", ["a", "b", "c"]], ["ab", "ba", ["aa", "bb", "ba"]], ["abc", "abd", ["abd"]],
           ["abc", "abd", ["abc"]], ["aaa", "bbb", ["aab", "abb", "bbb"]], ["aaa", "bbb", ["aab", "bbb"]],
           ["abc", "cba", ["cbc", "abc", "cba", "aba"]]],
    oracle=ladder_oracle, gen=ladder_gen, n_random=22,
    solutions=[
        sol("BFS with wildcard buckets", "O(N * L^2)", "O(N * L^2)",
            "Map every pattern obtained by hiding one letter to the words that match it. BFS from beginWord: the neighbours of a word are all words in the buckets of its L patterns. The BFS level at endWord is the answer.",
            """
class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        if endWord not in wordList:
            return 0
        buckets = defaultdict(list)
        for w in wordList + [beginWord]:
            for i in range(len(w)):
                buckets[w[:i] + '*' + w[i + 1:]].append(w)
        seen = {beginWord}
        queue = deque([(beginWord, 1)])
        while queue:
            w, d = queue.popleft()
            if w == endWord:
                return d
            for i in range(len(w)):
                key = w[:i] + '*' + w[i + 1:]
                for nxt in buckets[key]:
                    if nxt not in seen:
                        seen.add(nxt)
                        queue.append((nxt, d + 1))
        return 0
"""),
        sol("Bidirectional BFS", "O(N * L * 26) in the worst case, usually much faster", "O(N * L)",
            "Search from both ends at once, always expanding the smaller frontier by trying all 26 replacements per position. When a candidate lies in the opposite frontier the two searches have met.",
            """
class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        words = set(wordList)
        if endWord not in words:
            return 0
        front, back = {beginWord}, {endWord}
        seen = {beginWord, endWord}
        steps = 1
        letters = string.ascii_lowercase
        while front and back:
            if len(front) > len(back):
                front, back = back, front
            nxt = set()
            for w in front:
                for i in range(len(w)):
                    for ch in letters:
                        x = w[:i] + ch + w[i + 1:]
                        if x in back:
                            return steps + 1
                        if x in words and x not in seen:
                            seen.add(x)
                            nxt.add(x)
            front = nxt
            steps += 1
        return 0
"""),
    ],
)


# ------------------------------------------------------------ 743 Network Delay Time
def delay_oracle(times, n, k):
    INF = float("inf")
    d = [[INF] * (n + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        d[i][i] = 0
    for u, v, w in times:
        d[u][v] = min(d[u][v], w)
    for m in range(1, n + 1):  # Floyd-Warshall
        for i in range(1, n + 1):
            for j in range(1, n + 1):
                if d[i][m] + d[m][j] < d[i][j]:
                    d[i][j] = d[i][m] + d[m][j]
    worst = max(d[k][1:])
    return -1 if worst == INF else worst


def delay_gen(rng):
    n = rng.randint(1, 7)
    pairs = [(a, b) for a in range(1, n + 1) for b in range(1, n + 1) if a != b]
    m = rng.randint(0, min(len(pairs), 2 * n + 2))
    times = [[a, b, rng.randint(1, 9)] for a, b in rng.sample(pairs, m)]
    return [times, n, rng.randint(1, n)]


DELAY = dict(
    slug="0743-network-delay-time", number=743, title="Network Delay Time", difficulty="Medium",
    tags=["depth-first-search", "breadth-first-search", "graph", "heap-priority-queue", "shortest-path"], url=LEETCODE % "network-delay-time",
    style="solution", function="networkDelayTime", params=["times", "n", "k"],
    desc=["A network has nodes labelled <code>1</code> to <code>n</code>. Each entry <code>[u, v, w]</code> of <code>times</code> is a one-way link: a signal sent from <code>u</code> reaches <code>v</code> after <code>w</code> time units.",
          "A signal is sent from node <code>k</code> at time 0 and is forwarded along every link as soon as it arrives. Return the time at which the last node receives it, or -1 if some node never receives it."],
    examples=[
        E(args=[[[1, 2, 1], [2, 3, 2]], 3, 1], expected=3),
        E(args=[[[1, 2, 1]], 2, 2], expected=-1, why="Links only go from 1 to 2, so node 1 is unreachable from node 2."),
        E(args=[[], 1, 1], expected=0),
    ],
    constraints=["1 <= k <= n <= 100", "1 <= times.length <= 6000", "times[i] = [u, v, w] with 1 <= u, v <= n, u != v, 1 <= w <= 100", "Each ordered pair (u, v) appears at most once."],
    hints=["The signal reaches each node at the time of the shortest path from k. The answer is the longest of these shortest-path distances.",
           "Weights differ, so plain BFS does not work. Use Dijkstra's algorithm with a min-heap, or Bellman-Ford because n is small.",
           "If any node still has infinite distance after the search, return -1; otherwise return the maximum distance."],
    starter="class Solution:\n    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:\n        pass\n",
    edges=[[[[1, 2, 5]], 2, 1], [[[1, 2, 5]], 2, 2], [[[1, 2, 1], [1, 3, 10], [2, 3, 2]], 3, 1], [[[1, 2, 1], [2, 1, 1]], 3, 1],
           [[[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2], [[[1, 2, 7], [1, 3, 7], [1, 4, 7]], 4, 1]],
    oracle=delay_oracle, gen=delay_gen, n_random=22,
    solutions=[
        sol("Dijkstra with a heap", "O(E log V)", "O(V + E)",
            "Pop the closest unsettled node from a min-heap, then try to improve the distance of each neighbour. Once the heap is empty, the largest settled distance is the answer (or -1 if a node was never reached).",
            """
class Solution:
    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:
        graph = defaultdict(list)
        for u, v, w in times:
            graph[u].append((v, w))
        dist = {}
        heap = [(0, k)]
        while heap:
            d, u = heappop(heap)
            if u in dist:
                continue
            dist[u] = d
            for v, w in graph[u]:
                if v not in dist:
                    heappush(heap, (d + w, v))
        return max(dist.values()) if len(dist) == n else -1
"""),
        sol("Bellman-Ford", "O(V * E)", "O(V)",
            "Start with dist[k] = 0 and everything else infinite. Relax every link up to n - 1 times (stopping early when nothing changes): if dist[u] + w beats dist[v], update it.",
            """
class Solution:
    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:
        dist = [inf] * (n + 1)
        dist[k] = 0
        for _ in range(n - 1):
            changed = False
            for u, v, w in times:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
            if not changed:
                break
        worst = max(dist[1:])
        return -1 if worst == inf else worst
"""),
    ],
)


# ------------------------------------------------ 787 Cheapest Flights Within K Stops
def flights_oracle(n, flights, src, dst, k):
    out = {}
    for a, b, p in flights:
        out.setdefault(a, []).append((b, p))
    best = [float("inf")]

    def walk(node, edges_used, cost):  # exhaustive enumeration of every walk with at most k + 1 flights
        if node == dst:
            best[0] = min(best[0], cost)
        if edges_used == k + 1:
            return
        for nxt, p in out.get(node, []):
            walk(nxt, edges_used + 1, cost + p)

    walk(src, 0, 0)
    return -1 if best[0] == float("inf") else best[0]


def flights_gen(rng):
    n = rng.randint(2, 6)
    pairs = [(a, b) for a in range(n) for b in range(n) if a != b]
    fl = [[a, b, rng.randint(1, 9)] for a, b in rng.sample(pairs, rng.randint(1, min(len(pairs), 2 * n)))]
    src, dst = rng.sample(range(n), 2)
    return [n, fl, src, dst, rng.randint(0, 4)]


FLIGHTS = dict(
    slug="0787-cheapest-flights-within-k-stops", number=787, title="Cheapest Flights Within K Stops", difficulty="Medium",
    tags=["dynamic-programming", "depth-first-search", "breadth-first-search", "graph", "heap-priority-queue", "shortest-path"],
    url=LEETCODE % "cheapest-flights-within-k-stops", style="solution", function="findCheapestPrice",
    params=["n", "flights", "src", "dst", "k"],
    desc=["There are <code>n</code> cities numbered <code>0</code> to <code>n - 1</code>. Each entry <code>[from, to, price]</code> of <code>flights</code> is a one-way direct flight.",
          "Find the cheapest total price to travel from <code>src</code> to <code>dst</code> using at most <code>k</code> <b>intermediate stops</b> (so at most <code>k + 1</code> flights). Return -1 if no such trip exists."],
    examples=[
        E(args=[3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 1], expected=200, why="0 -> 1 -> 2 uses one stop and costs 200."),
        E(args=[3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 0], expected=500, why="With no stops only the direct flight is allowed."),
        E(args=[2, [[1, 0, 5]], 0, 1, 3], expected=-1),
    ],
    constraints=["1 <= n <= 100", "0 <= flights.length <= n * (n - 1) / 2", "flights[i] = [from, to, price] with from != to and 1 <= price <= 10^4", "There is at most one flight for each ordered pair of cities.", "0 <= src, dst, k < n and src != dst"],
    hints=["Plain Dijkstra can fail because the cheapest path might use too many stops, while a pricier path with fewer stops is the only legal one.",
           "Track the number of flights used. Dynamic programming over rounds works: after round i, dist[v] = cheapest price using at most i flights.",
           "Do k + 1 rounds of relaxation, each round reading from a copy of the previous round's distances so a round never chains two flights."],
    starter="class Solution:\n    def findCheapestPrice(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:\n        pass\n",
    edges=[[2, [[0, 1, 5]], 0, 1, 0], [2, [[0, 1, 5]], 1, 0, 3], [4, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 3, 10]], 0, 3, 1],
           [4, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 3, 10]], 0, 3, 2], [3, [[0, 1, 2], [1, 0, 2], [1, 2, 2]], 0, 2, 0],
           [5, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [3, 4, 1]], 0, 4, 2], [5, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [3, 4, 1]], 0, 4, 3]],
    oracle=flights_oracle, gen=flights_gen, n_random=22,
    solutions=[
        sol("Bellman-Ford limited to k + 1 rounds", "O(k * E)", "O(n)",
            "dist[v] is the cheapest known price. In each of k + 1 rounds, relax all flights using the previous round's distances only (a copy), so round i uses at most i flights.",
            """
class Solution:
    def findCheapestPrice(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
        dist = [inf] * n
        dist[src] = 0
        for _ in range(k + 1):
            nxt = dist[:]
            for u, v, p in flights:
                if dist[u] + p < nxt[v]:
                    nxt[v] = dist[u] + p
            dist = nxt
        return -1 if dist[dst] == inf else dist[dst]
"""),
        sol("Dijkstra on (city, flights used)", "O(E log E) ", "O(n + E)",
            "Pop the cheapest state from a heap. Skip it when the same city was already popped using fewer or equal flights (that earlier visit was cheaper and at least as flexible). Stop expanding once k + 1 flights are used.",
            """
class Solution:
    def findCheapestPrice(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
        graph = defaultdict(list)
        for u, v, p in flights:
            graph[u].append((v, p))
        fewest = [inf] * n
        heap = [(0, src, 0)]
        while heap:
            cost, u, used = heappop(heap)
            if u == dst:
                return cost
            if used >= fewest[u] or used > k:
                continue
            fewest[u] = used
            for v, p in graph[u]:
                heappush(heap, (cost + p, v, used + 1))
        return -1
"""),
    ],
)


# ------------------------------------------------------------ 778 Swim in Rising Water
def swim_oracle(grid):
    n = len(grid)
    for t in range(n * n):  # smallest t for which a path of cells with height <= t exists
        if grid[0][0] > t:
            continue
        seen, stack = {(0, 0)}, [(0, 0)]
        while stack:
            r, c = stack.pop()
            for a, b in n4((r, c)):
                if 0 <= a < n and 0 <= b < n and (a, b) not in seen and grid[a][b] <= t:
                    seen.add((a, b))
                    stack.append((a, b))
        if (n - 1, n - 1) in seen:
            return t


def swim_gen(rng):
    n = rng.randint(1, 6)
    vals = list(range(n * n))
    rng.shuffle(vals)
    return [[vals[i * n:(i + 1) * n] for i in range(n)]]


SWIM = dict(
    slug="0778-swim-in-rising-water", number=778, title="Swim in Rising Water", difficulty="Hard",
    tags=["array", "binary-search", "depth-first-search", "breadth-first-search", "union-find", "heap-priority-queue", "matrix"],
    url=LEETCODE % "swim-in-rising-water", style="solution", function="swimInWater", params=["grid"],
    desc=["<code>grid</code> is an <code>n x n</code> square in which <code>grid[i][j]</code> is the elevation of that cell. Every value from <code>0</code> to <code>n*n - 1</code> appears exactly once.",
          "At time <code>t</code> the water level is <code>t</code>, and you may stand on or move into a cell only if its elevation is at most <code>t</code>. You can move to the four neighbouring cells instantly and swim as far as you like within one instant. Starting at the top-left cell at time 0, return the earliest time at which you can reach the bottom-right cell."],
    examples=[
        E(args=[[[0, 2], [1, 3]]], expected=3, why="The destination itself has elevation 3, so you cannot arrive before time 3."),
        E(args=[[[2, 0, 8], [7, 5, 3], [1, 4, 6]]], expected=6, why="Path 2, 0, 5, 4, 6 has maximum 6."),
        E(args=[[[0]]], expected=0),
    ],
    constraints=["n == grid.length == grid[i].length", "1 <= n <= 50", "0 <= grid[i][j] < n * n", "All values of grid are unique."],
    hints=["The time you need is the smallest possible maximum elevation along some path from corner to corner.",
           "Idea 1: binary search the answer t, and test with a flood fill whether the end is reachable using only cells <= t.",
           "Idea 2: Dijkstra-style search with a heap keyed by the largest elevation seen so far on the path; the first time you pop the target is the answer."],
    starter="class Solution:\n    def swimInWater(self, grid: List[List[int]]) -> int:\n        pass\n",
    edges=[[[[3, 2], [0, 1]]], [[[0, 1, 2], [3, 4, 5], [6, 7, 8]]], [[[8, 7, 6], [5, 4, 3], [2, 1, 0]]], [[[0, 3], [2, 1]]],
           [[[0, 5, 6], [1, 4, 7], [2, 3, 8]]]],
    oracle=swim_oracle, gen=swim_gen, n_random=22,
    solutions=[
        sol("Dijkstra / Prim style with a heap", "O(n^2 log n)", "O(n^2)",
            "Heap entries are (largest elevation on the path so far, cell). Pop the smallest, and push each unvisited neighbour with max(current, neighbour elevation). When the bottom-right cell is popped its key is the answer.",
            """
class Solution:
    def swimInWater(self, grid: List[List[int]]) -> int:
        n = len(grid)
        heap = [(grid[0][0], 0, 0)]
        seen = {(0, 0)}
        while heap:
            t, r, c = heappop(heap)
            if (r, c) == (n - 1, n - 1):
                return t
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    heappush(heap, (max(t, grid[nr][nc]), nr, nc))
"""),
        sol("Binary search on time + flood fill", "O(n^2 log n)", "O(n^2)",
            "A time t works if the target is reachable from the start using only cells with elevation <= t. Reachability only gets easier as t grows, so binary search the smallest working t between max(start, end) and n*n - 1.",
            """
class Solution:
    def swimInWater(self, grid: List[List[int]]) -> int:
        n = len(grid)

        def reachable(t):
            if grid[0][0] > t:
                return False
            seen = {(0, 0)}
            queue = deque([(0, 0)])
            while queue:
                r, c = queue.popleft()
                if (r, c) == (n - 1, n - 1):
                    return True
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen and grid[nr][nc] <= t:
                        seen.add((nr, nc))
                        queue.append((nr, nc))
            return False

        lo, hi = max(grid[0][0], grid[n - 1][n - 1]), n * n - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if reachable(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo
"""),
    ],
)


# ------------------------------------------------------- 332 Reconstruct Itinerary
def itin_oracle(tickets):
    """Exhaustive backtracking over tickets in sorted order: the first complete route found is the smallest."""
    ts = sorted(tickets)
    m = len(ts)
    used = [False] * m
    path = ["JFK"]

    def go(cur):
        if len(path) == m + 1:
            return True
        prev = None
        for i, (a, b) in enumerate(ts):
            if used[i] or a != cur or b == prev:
                continue
            prev = b
            used[i] = True
            path.append(b)
            if go(b):
                return True
            path.pop()
            used[i] = False
        return False

    return list(path) if go("JFK") else None


def itin_gen(rng):
    pool = ["JFK"] + rng.sample(["ATL", "SFO", "LAX", "ORD", "SEA", "DEN"], rng.randint(1, 4))
    cur, route = "JFK", ["JFK"]
    for _ in range(rng.randint(1, 8)):
        cur = rng.choice([a for a in pool if a != cur])
        route.append(cur)
    tickets = [[a, b] for a, b in zip(route, route[1:])]
    rng.shuffle(tickets)
    return [tickets]


ITINERARY = dict(
    slug="0332-reconstruct-itinerary", number=332, title="Reconstruct Itinerary", difficulty="Hard",
    tags=["depth-first-search", "graph", "eulerian-circuit"], url=LEETCODE % "reconstruct-itinerary",
    style="solution", function="findItinerary", params=["tickets"],
    desc=["Each entry <code>[from, to]</code> of <code>tickets</code> is one flight between airports named by three capital letters. Rebuild the journey of someone who starts at <code>\"JFK\"</code> and uses <b>every ticket exactly once</b>.",
          "If several complete journeys exist, return the one that is smallest when compared airport by airport as strings (for example <code>[\"JFK\",\"ATL\",...]</code> is smaller than <code>[\"JFK\",\"SFO\",...]</code>). The tests always have at least one valid journey."],
    examples=[
        E(args=[[["JFK", "LAX"], ["LAX", "SFO"]]], expected=["JFK", "LAX", "SFO"]),
        E(args=[[["JFK", "ATL"], ["ATL", "JFK"], ["JFK", "SEA"]]], expected=["JFK", "ATL", "JFK", "SEA"], why="Going to SEA first would strand the ATL ticket."),
        E(args=[[["JFK", "AAA"], ["JFK", "BBB"], ["BBB", "JFK"]]], expected=["JFK", "BBB", "JFK", "AAA"], why="AAA is alphabetically first but is a dead end, so it must be the last stop."),
    ],
    constraints=["1 <= tickets.length <= 300", "tickets[i] = [from, to]; both are 3 uppercase letters and from != to", "A valid itinerary using all tickets always exists."],
    hints=["Every ticket is a directed edge and you must walk all edges once starting at JFK: an Eulerian path.",
           "Greedy 'always take the alphabetically smallest ticket' can get stuck at a dead end while tickets remain. Backtracking fixes it but can be slow.",
           "Hierholzer's algorithm: DFS taking the smallest remaining destination, and append an airport to the route only when it has no tickets left. Reverse the finished route."],
    starter="class Solution:\n    def findItinerary(self, tickets: List[List[str]]) -> List[str]:\n        pass\n",
    edges=[[[["JFK", "ATL"]]], [[["JFK", "ATL"], ["ATL", "JFK"]]], [[["JFK", "SFO"], ["JFK", "ATL"], ["SFO", "ATL"], ["ATL", "JFK"], ["ATL", "SFO"]]],
           [[["JFK", "ATL"], ["JFK", "ATL"], ["ATL", "JFK"], ["ATL", "JFK"]]], [[["JFK", "KUL"], ["JFK", "NRT"], ["NRT", "JFK"]]]],
    oracle=itin_oracle, gen=itin_gen, n_random=22,
    solutions=[
        sol("Backtracking over sorted tickets", "O(E!) worst case", "O(E)",
            "Sort the tickets and try them in order from the current airport, marking each used. If a branch cannot use all tickets, undo it and try the next ticket. The first full route found is the smallest.",
            """
class Solution:
    def findItinerary(self, tickets: List[List[str]]) -> List[str]:
        tickets = sorted(tickets)
        total = len(tickets)
        used = [False] * total
        route = ['JFK']

        def dfs(cur):
            if len(route) == total + 1:
                return True
            tried = None
            for i, (a, b) in enumerate(tickets):
                if used[i] or a != cur or b == tried:
                    continue
                tried = b
                used[i] = True
                route.append(b)
                if dfs(b):
                    return True
                route.pop()
                used[i] = False
            return False

        dfs('JFK')
        return route
"""),
        sol("Hierholzer's algorithm", "O(E log E)", "O(E)",
            "Store each airport's destinations in descending order so pop() gives the smallest. Walk with a stack; when the top airport has no tickets left, move it to the finished route. Reversing the finished route is the answer.",
            """
class Solution:
    def findItinerary(self, tickets: List[List[str]]) -> List[str]:
        graph = defaultdict(list)
        for a, b in sorted(tickets, reverse=True):
            graph[a].append(b)
        stack, route = ['JFK'], []
        while stack:
            while graph[stack[-1]]:
                stack.append(graph[stack[-1]].pop())
            route.append(stack.pop())
        return route[::-1]
"""),
    ],
)


# ------------------------------------------------ 1584 Min Cost to Connect All Points
def manhattan(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])


def prufer_trees(n):
    if n == 2:
        yield [(0, 1)]
        return
    for seq in itertools.product(range(n), repeat=n - 2):
        degree = [1] * n
        for x in seq:
            degree[x] += 1
        edges = []
        for x in seq:
            for j in range(n):
                if degree[j] == 1:
                    edges.append((j, x))
                    degree[j] -= 1
                    degree[x] -= 1
                    break
        u, v = [j for j in range(n) if degree[j] == 1]
        edges.append((u, v))
        yield edges


def mst_brute(points):
    n = len(points)
    if n == 1:
        return 0
    return min(sum(manhattan(points[a], points[b]) for a, b in tree) for tree in prufer_trees(n))


def mst_prim(points):
    n = len(points)
    best = [float("inf")] * n
    best[0] = 0
    done = [False] * n
    total = 0
    for _ in range(n):
        u = min((i for i in range(n) if not done[i]), key=lambda i: best[i])
        done[u] = True
        total += best[u]
        for v in range(n):
            if not done[v]:
                best[v] = min(best[v], manhattan(points[u], points[v]))
    return total


def mst_oracle(points):
    return mst_brute(points) if len(points) <= 7 else mst_prim(points)


_r = random.Random(1584)
for _ in range(40):  # the two oracles must agree where both are feasible
    _p = _r.sample([[x, y] for x in range(-5, 6) for y in range(-5, 6)], _r.randint(1, 6))
    assert mst_brute(_p) == mst_prim(_p), _p


def mst_gen(rng):
    n = rng.choice([1, 2, 3, 4, 4, 5, 5, 6, 6, 7, 7, 7, 9, 12])
    grid = [[x, y] for x in range(-12, 13) for y in range(-12, 13)]
    return [rng.sample(grid, n)]


MINCOST = dict(
    slug="1584-min-cost-to-connect-all-points", number=1584, title="Min Cost to Connect All Points", difficulty="Medium",
    tags=["array", "union-find", "graph", "minimum-spanning-tree"], url=LEETCODE % "min-cost-to-connect-all-points",
    style="solution", function="minCostConnectPoints", params=["points"],
    desc=["<code>points[i] = [x, y]</code> are distinct points on a plane. Connecting two points costs the Manhattan distance between them, <code>|x1 - x2| + |y1 - y2|</code>.",
          "Return the smallest total cost of a set of connections that makes all points reachable from each other (exactly one simple path between any two points)."],
    examples=[
        E(args=[[[0, 0], [0, 3], [4, 0]]], expected=7, why="Connect (0,0)-(0,3) for 3 and (0,0)-(4,0) for 4."),
        E(args=[[[1, 1]]], expected=0),
        E(args=[[[0, 0], [1, 1], [2, 2], [3, 3]]], expected=6),
    ],
    constraints=["1 <= points.length <= 1000", "-10^6 <= x, y <= 10^6", "All points are distinct."],
    hints=["Think of points as graph nodes and every pair as an edge weighted by its Manhattan distance: this asks for a minimum spanning tree.",
           "Kruskal: sort all pairs by distance and add a pair if it joins two different components (union-find). Stop after n - 1 additions.",
           "Prim also works, and with n up to 1000 an O(n^2) version that keeps a 'cheapest connection to the tree' array avoids building n^2 edges."],
    starter="class Solution:\n    def minCostConnectPoints(self, points: List[List[int]]) -> int:\n        pass\n",
    edges=[[[[0, 0], [1, 0]]], [[[0, 0], [0, 0 + 5], [5, 0], [5, 5]]], [[[-3, 4], [4, -3], [0, 0]]], [[[0, 0], [10, 0], [20, 0], [30, 0]]]],
    oracle=mst_oracle, gen=mst_gen, n_random=22,
    solutions=[
        sol("Kruskal with union-find", "O(n^2 log n)", "O(n^2)",
            "List every pair with its distance, sort by distance, and accept a pair when its endpoints are in different sets, merging them. After n - 1 accepted pairs the points are connected at minimum cost.",
            """
class Solution:
    def minCostConnectPoints(self, points: List[List[int]]) -> int:
        n = len(points)
        pairs = sorted((abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1]), i, j)
                       for i in range(n) for j in range(i + 1, n))
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        total = used = 0
        for d, i, j in pairs:
            a, b = find(i), find(j)
            if a != b:
                parent[a] = b
                total += d
                used += 1
                if used == n - 1:
                    break
        return total
"""),
        sol("Prim's algorithm, dense O(n^2)", "O(n^2)", "O(n)",
            "Grow one tree from point 0. cheapest[v] is the cost to attach v to the tree. Repeatedly add the unattached point with the smallest cheapest value, then update the others with their distance to the new point.",
            """
class Solution:
    def minCostConnectPoints(self, points: List[List[int]]) -> int:
        n = len(points)
        cheapest = [inf] * n
        cheapest[0] = 0
        in_tree = [False] * n
        total = 0
        for _ in range(n):
            u = min((i for i in range(n) if not in_tree[i]), key=lambda i: cheapest[i])
            in_tree[u] = True
            total += cheapest[u]
            for v in range(n):
                if not in_tree[v]:
                    d = abs(points[u][0] - points[v][0]) + abs(points[u][1] - points[v][1])
                    if d < cheapest[v]:
                        cheapest[v] = d
        return total
"""),
    ],
)


# ------------------------------------ 323 Number of Connected Components in an Undirected Graph
def comps_oracle(n, edges):
    adj = {i: set() for i in range(n)}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    label = comp_labels({(i, 0) for i in range(n)}, lambda c: [(j, 0) for j in adj[c[0]]])
    return len(set(label.values()))


def comps_gen(rng):
    n = rng.randint(1, 9)
    pairs = [[a, b] for a in range(n) for b in range(a + 1, n)]
    k = rng.randint(0, min(len(pairs), n + 2))
    es = rng.sample(pairs, k)
    return [n, [e if rng.random() < 0.5 else e[::-1] for e in es]]


COMPONENTS = dict(
    slug="0323-number-of-connected-components-in-an-undirected-graph", number=323,
    title="Number of Connected Components in an Undirected Graph", difficulty="Medium",
    tags=["depth-first-search", "breadth-first-search", "union-find", "graph"],
    url=LEETCODE % "number-of-connected-components-in-an-undirected-graph", style="solution", function="countComponents",
    params=["n", "edges"],
    desc=["A network has <code>n</code> machines numbered <code>0</code> to <code>n - 1</code>. Each pair <code>[a, b]</code> in <code>edges</code> is a two-way cable between machines <code>a</code> and <code>b</code>.",
          "Two machines are in the same group if you can get from one to the other along cables. Return the number of groups. A machine with no cables is a group of its own."],
    examples=[
        E(args=[5, [[0, 1], [1, 2], [3, 4]]], expected=2),
        E(args=[4, []], expected=4),
        E(args=[3, [[0, 1], [1, 2], [2, 0]]], expected=1, why="A cycle does not change the count."),
    ],
    constraints=["1 <= n <= 2000", "0 <= edges.length <= 5000", "edges[i] = [a, b] with 0 <= a, b < n and a != b", "No pair appears twice (in either order)."],
    hints=["Count how many times you have to start a brand-new search to visit every node.",
           "Build adjacency lists. For each unvisited node, increment the counter and mark its whole group visited with DFS or BFS.",
           "Alternative: union-find. Start with n sets, subtract 1 each time an edge merges two different sets."],
    starter="class Solution:\n    def countComponents(self, n: int, edges: List[List[int]]) -> int:\n        pass\n",
    edges=[[1, []], [2, [[0, 1]]], [6, [[0, 1], [2, 3], [4, 5]]], [6, [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5]]], [5, [[1, 0], [2, 0], [3, 0], [4, 0]]],
           [7, [[0, 1], [2, 3], [3, 4], [5, 4]]]],
    oracle=comps_oracle, gen=comps_gen, n_random=22,
    solutions=[
        sol("DFS over adjacency lists", "O(n + E)", "O(n + E)",
            "Start a stack-based DFS from each node not yet seen; one DFS marks exactly one group. The number of DFS starts is the answer.",
            """
class Solution:
    def countComponents(self, n: int, edges: List[List[int]]) -> int:
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        seen = [False] * n
        groups = 0
        for s in range(n):
            if seen[s]:
                continue
            groups += 1
            seen[s] = True
            stack = [s]
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if not seen[v]:
                        seen[v] = True
                        stack.append(v)
        return groups
"""),
        sol("Union-Find", "O(n + E * alpha(n))", "O(n)",
            "Begin with n groups. For each cable, find the roots of both ends; if they differ, merge them and reduce the group count by one.",
            """
class Solution:
    def countComponents(self, n: int, edges: List[List[int]]) -> int:
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        groups = n
        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                groups -= 1
        return groups
"""),
    ],
)


# ------------------------------------------------------------ 547 Number of Provinces
def prov_oracle(m):
    n = len(m)
    reach = [[bool(m[i][j]) or i == j for j in range(n)] for i in range(n)]
    for k in range(n):  # Warshall closure; provinces = distinct reachable sets
        for i in range(n):
            if reach[i][k]:
                for j in range(n):
                    if reach[k][j]:
                        reach[i][j] = True
    return len({tuple(row) for row in reach})


def prov_gen(rng):
    n = rng.randint(1, 7)
    p = rng.choice([0.05, 0.15, 0.3])
    m = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                m[i][j] = m[j][i] = 1
    return [m]


PROVINCES = dict(
    slug="0547-number-of-provinces", number=547, title="Number of Provinces", difficulty="Medium",
    tags=["depth-first-search", "breadth-first-search", "union-find", "graph"], url=LEETCODE % "number-of-provinces",
    style="solution", function="findCircleNum", params=["isConnected"],
    desc=["<code>isConnected</code> is an <code>n x n</code> matrix describing <code>n</code> cities: <code>isConnected[i][j] = 1</code> means cities <code>i</code> and <code>j</code> are directly linked by a road, 0 means they are not. A city is always linked to itself, and the matrix is symmetric.",
          "A province is a maximal group of cities where any two are connected, directly or through other cities. Return the number of provinces."],
    examples=[
        E(args=[[[1, 1, 0, 0], [1, 1, 0, 0], [0, 0, 1, 1], [0, 0, 1, 1]]], expected=2),
        E(args=[[[1, 0, 1], [0, 1, 0], [1, 0, 1]]], expected=2, why="Cities 0 and 2 form one province, city 1 is alone."),
        E(args=[[[1]]], expected=1),
    ],
    constraints=["1 <= n <= 200", "isConnected[i][j] is 0 or 1", "isConnected[i][i] == 1", "isConnected[i][j] == isConnected[j][i]"],
    hints=["Cities are nodes, a 1 in the matrix is an edge; provinces are connected components.",
           "The matrix is already an adjacency matrix: for city i the neighbours are the j with isConnected[i][j] == 1.",
           "Loop over cities; for each one not visited yet add 1 to the answer and visit its whole component with DFS (or merge sets with union-find)."],
    starter="class Solution:\n    def findCircleNum(self, isConnected: List[List[int]]) -> int:\n        pass\n",
    edges=[[[[1, 1], [1, 1]]], [[[1, 0], [0, 1]]], [[[1, 0, 0], [0, 1, 0], [0, 0, 1]]], [[[1, 1, 1], [1, 1, 1], [1, 1, 1]]],
           [[[1, 1, 0, 0], [1, 1, 1, 0], [0, 1, 1, 0], [0, 0, 0, 1]]], [[[1, 0, 0, 1], [0, 1, 1, 0], [0, 1, 1, 0], [1, 0, 0, 1]]]],
    oracle=prov_oracle, gen=prov_gen, n_random=22,
    solutions=[
        sol("DFS on the adjacency matrix", "O(n^2)", "O(n)",
            "For every unvisited city, count a province and run a DFS that marks every city reachable through the matrix rows.",
            """
class Solution:
    def findCircleNum(self, isConnected: List[List[int]]) -> int:
        n = len(isConnected)
        seen = [False] * n
        provinces = 0
        for s in range(n):
            if seen[s]:
                continue
            provinces += 1
            seen[s] = True
            stack = [s]
            while stack:
                u = stack.pop()
                for v in range(n):
                    if isConnected[u][v] and not seen[v]:
                        seen[v] = True
                        stack.append(v)
        return provinces
"""),
        sol("Union-Find", "O(n^2 * alpha(n))", "O(n)",
            "Start with n provinces. Look at every pair i < j with a road; if their roots differ, merge them and subtract one from the count.",
            """
class Solution:
    def findCircleNum(self, isConnected: List[List[int]]) -> int:
        n = len(isConnected)
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        provinces = n
        for i in range(n):
            for j in range(i + 1, n):
                if isConnected[i][j]:
                    a, b = find(i), find(j)
                    if a != b:
                        parent[a] = b
                        provinces -= 1
        return provinces
"""),
    ],
)


# ------------------------------------------------------------- 463 Island Perimeter
def perim_oracle(grid):
    R, C = len(grid), len(grid[0])
    pad = [[0] * (C + 2)] + [[0] + row + [0] for row in grid] + [[0] * (C + 2)]
    count = 0  # every boundary segment is a place where land and water meet along a row or a column
    for r in range(R + 2):
        for c in range(C + 2):
            if c + 1 < C + 2 and pad[r][c] != pad[r][c + 1]:
                count += 1
            if r + 1 < R + 2 and pad[r][c] != pad[r + 1][c]:
                count += 1
    return count


def perim_gen(rng):
    R, C = rng.randint(1, 7), rng.randint(1, 7)
    target = rng.randint(1, R * C)
    cells = {(rng.randrange(R), rng.randrange(C))}
    while len(cells) < target:
        frontier = sorted({n for cell in cells for n in n4(cell) if 0 <= n[0] < R and 0 <= n[1] < C} - cells)
        cells.add(rng.choice(frontier))
    outside, stack = set(), [(-1, -1)]  # fill lakes: water cells that the outside cannot reach
    while stack:
        cell = stack.pop()
        if cell in outside:
            continue
        outside.add(cell)
        for n in n4(cell):
            if -1 <= n[0] <= R and -1 <= n[1] <= C and n not in cells and n not in outside:
                stack.append(n)
    return [[[0 if (r, c) in outside else 1 for c in range(C)] for r in range(R)]]


PERIMETER = dict(
    slug="0463-island-perimeter", number=463, title="Island Perimeter", difficulty="Easy", tags=["array", "depth-first-search", "breadth-first-search", "matrix"],
    url=LEETCODE % "island-perimeter", style="solution", function="islandPerimeter", params=["grid"],
    desc=["<code>grid</code> contains 1 for land and 0 for water. It holds exactly one island: all land cells are connected through shared edges, and there are no lakes (water cells enclosed by land). Everything outside the grid is water.",
          "Each cell is a 1 x 1 square. Return the length of the island's outer boundary."],
    examples=[
        E(args=[[[1]]], expected=4),
        E(args=[[[0, 1, 0, 0], [1, 1, 1, 0], [0, 1, 0, 0]]], expected=12, why="A plus sign: 5 squares have 20 sides in total, and the 4 touching pairs hide 8 of them."),
        E(args=[[[1, 1]]], expected=6),
    ],
    constraints=["1 <= rows, cols <= 100", "grid[i][j] is 0 or 1", "There is exactly one island and it has no lakes."],
    hints=["Every land square starts with 4 sides. A side counts toward the perimeter only if the neighbour on that side is water or off the grid.",
           "So for each land cell, check its four neighbours and add 1 for each non-land one.",
           "Shortcut: perimeter = 4 * (land cells) - 2 * (pairs of adjacent land cells), since each shared edge removes one side from each cell."],
    starter="class Solution:\n    def islandPerimeter(self, grid: List[List[int]]) -> int:\n        pass\n",
    edges=[[[[1, 1], [1, 1]]], [[[1, 0]]], [[[1], [1], [1]]], [[[1, 1, 1], [1, 1, 1], [1, 1, 1]]],
           [[[1, 0], [1, 1]]], [[[1, 1, 0], [0, 1, 1]]]],
    oracle=perim_oracle, gen=perim_gen, n_random=22,
    solutions=[
        sol("Count exposed sides per land cell", "O(R*C)", "O(1)",
            "For each land cell look in the four directions and add 1 whenever the neighbour is outside the grid or water.",
            """
class Solution:
    def islandPerimeter(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        total = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 1:
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nr, nc = r + dr, c + dc
                        if not (0 <= nr < rows and 0 <= nc < cols) or grid[nr][nc] == 0:
                            total += 1
        return total
"""),
        sol("4 * cells - 2 * shared edges", "O(R*C)", "O(1)",
            "Count land cells and the number of adjacent land pairs. Looking only up and left counts every shared edge once. Each shared edge removes 2 from the total of 4 per cell.",
            """
class Solution:
    def islandPerimeter(self, grid: List[List[int]]) -> int:
        land = shared = 0
        for r in range(len(grid)):
            for c in range(len(grid[0])):
                if grid[r][c] == 1:
                    land += 1
                    if r > 0 and grid[r - 1][c] == 1:
                        shared += 1
                    if c > 0 and grid[r][c - 1] == 1:
                        shared += 1
        return 4 * land - 2 * shared
"""),
    ],
)


# ---------------------------------------------------------------- 733 Flood Fill
def fill_oracle(image, sr, sc, color):
    R, C = len(image), len(image[0])
    old = image[sr][sc]
    region = {(sr, sc)}
    changed = True
    while changed:  # grow the region by sweeping the whole grid until it stops growing
        changed = False
        for r in range(R):
            for c in range(C):
                if (r, c) not in region and image[r][c] == old and any(n in region for n in n4((r, c))):
                    region.add((r, c))
                    changed = True
    return [[color if (r, c) in region else image[r][c] for c in range(C)] for r in range(R)]


def fill_gen(rng):
    R, C = rng.randint(1, 5), rng.randint(1, 5)
    img = grid_gen(rng, R, C, list(range(rng.choice([2, 3, 4]))))
    return [img, rng.randrange(R), rng.randrange(C), rng.randint(0, 4)]


FLOOD = dict(
    slug="0733-flood-fill", number=733, title="Flood Fill", difficulty="Easy", tags=["array", "depth-first-search", "breadth-first-search", "matrix"],
    url=LEETCODE % "flood-fill", style="solution", function="floodFill", params=["image", "sr", "sc", "color"],
    desc=["<code>image</code> is a grid of integers, each one a pixel colour. Starting at pixel <code>(sr, sc)</code>, repaint that pixel and every pixel reachable from it by moving up, down, left or right through pixels that have the <b>same original colour</b> as the starting pixel. The new colour is <code>color</code>.",
          "Return the resulting image."],
    examples=[
        E(args=[[[1, 1, 1], [1, 1, 0], [1, 0, 1]], 1, 1, 2], expected=[[2, 2, 2], [2, 2, 0], [2, 0, 1]], why="The bottom-right 1 is only diagonal to the region, so it keeps its colour."),
        E(args=[[[0, 0, 0], [0, 0, 0]], 0, 0, 0], expected=[[0, 0, 0], [0, 0, 0]], why="The colour does not change."),
        E(args=[[[1, 2], [2, 1]], 0, 0, 3], expected=[[3, 2], [2, 1]]),
    ],
    constraints=["1 <= rows, cols <= 50", "0 <= image[i][j], color < 2^16", "0 <= sr < rows, 0 <= sc < cols"],
    hints=["Remember the colour of the starting pixel before painting anything.",
           "Spread outward with DFS or BFS: paint a pixel, then visit its four neighbours that still have the old colour.",
           "If the new colour equals the old colour, return the image immediately; otherwise the search would never see the difference between painted and unpainted pixels and loop forever."],
    starter="class Solution:\n    def floodFill(self, image: List[List[int]], sr: int, sc: int, color: int) -> List[List[int]]:\n        pass\n",
    edges=[[[[5]], 0, 0, 7], [[[5]], 0, 0, 5], [[[1, 1], [1, 1]], 1, 0, 2], [[[1, 0, 1], [0, 1, 0], [1, 0, 1]], 1, 1, 9], [[[1, 2, 1, 2]], 0, 2, 4]],
    oracle=fill_oracle, gen=fill_gen, n_random=22,
    solutions=[
        sol("Recursive DFS", "O(R*C)", "O(R*C) recursion", "Paint the current pixel, then recurse into each neighbour that still has the old colour. Painting first prevents revisiting.",
            """
class Solution:
    def floodFill(self, image: List[List[int]], sr: int, sc: int, color: int) -> List[List[int]]:
        old = image[sr][sc]
        if old == color:
            return image
        rows, cols = len(image), len(image[0])

        def dfs(r, c):
            if 0 <= r < rows and 0 <= c < cols and image[r][c] == old:
                image[r][c] = color
                dfs(r + 1, c)
                dfs(r - 1, c)
                dfs(r, c + 1)
                dfs(r, c - 1)

        dfs(sr, sc)
        return image
"""),
        sol("BFS with a queue", "O(R*C)", "O(R*C)", "Same idea with an explicit queue: pop a pixel, paint it, and queue its old-coloured neighbours. No recursion depth to worry about.",
            """
class Solution:
    def floodFill(self, image: List[List[int]], sr: int, sc: int, color: int) -> List[List[int]]:
        old = image[sr][sc]
        if old == color:
            return image
        rows, cols = len(image), len(image[0])
        image[sr][sc] = color
        queue = deque([(sr, sc)])
        while queue:
            r, c = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and image[nr][nc] == old:
                    image[nr][nc] = color
                    queue.append((nr, nc))
        return image
"""),
    ],
)


# ------------------------------------------------------------------ 542 01 Matrix
def mat01_oracle(mat):
    zeros = [(r, c) for r, row in enumerate(mat) for c, v in enumerate(row) if v == 0]
    # no obstacles, so the walking distance equals the Manhattan distance to the closest zero
    return [[min(abs(r - a) + abs(c - b) for a, b in zeros) for c in range(len(mat[0]))] for r in range(len(mat))]


def mat01_gen(rng):
    R, C = rng.randint(1, 6), rng.randint(1, 6)
    p = rng.choice([0.2, 0.4, 0.6])
    m = grid_gen(rng, R, C, [0, 1], [p, 1 - p])
    if not any(0 in row for row in m):
        m[rng.randrange(R)][rng.randrange(C)] = 0
    return [m]


MAT01 = dict(
    slug="0542-01-matrix", number=542, title="01 Matrix", difficulty="Medium", tags=["array", "dynamic-programming", "breadth-first-search", "matrix"],
    url=LEETCODE % "01-matrix", style="solution", function="updateMatrix", params=["mat"],
    desc=["<code>mat</code> is a grid of 0s and 1s with at least one 0. For every cell, compute the number of steps needed to reach the nearest 0, moving up, down, left or right one cell per step. A 0 cell has distance 0.",
          "Return a grid of the same shape holding these distances."],
    examples=[
        E(args=[[[0, 0, 0], [0, 1, 0], [0, 0, 0]]], expected=[[0, 0, 0], [0, 1, 0], [0, 0, 0]]),
        E(args=[[[0, 0, 0], [0, 1, 0], [1, 1, 1]]], expected=[[0, 0, 0], [0, 1, 0], [1, 2, 1]]),
        E(args=[[[1, 1, 0]]], expected=[[2, 1, 0]]),
    ],
    constraints=["1 <= rows, cols <= 100", "rows * cols <= 10^4", "mat[i][j] is 0 or 1", "mat contains at least one 0."],
    hints=["Searching from every 1 for the nearest 0 is correct but slow. Flip the viewpoint: start at all the 0s.",
           "Put every 0 in a queue (distance 0) and run BFS. The first time BFS reaches a 1-cell, that is its shortest distance.",
           "Alternative: dynamic programming in two sweeps. Top-left to bottom-right take min(up, left) + 1, then bottom-right to top-left take min(down, right) + 1."],
    starter="class Solution:\n    def updateMatrix(self, mat: List[List[int]]) -> List[List[int]]:\n        pass\n",
    edges=[[[[0]]], [[[0, 1]]], [[[1, 1, 1, 0]]], [[[0], [1], [1], [1]]], [[[1, 1], [1, 0]]], [[[0, 1, 1, 1, 0]]]],
    oracle=mat01_oracle, gen=mat01_gen, n_random=22,
    solutions=[
        sol("Multi-source BFS from all zeros", "O(R*C)", "O(R*C)",
            "Initialise 0-cells with distance 0 and queue them; other cells are unknown. Pop a cell and give each unknown neighbour distance + 1, then queue it. BFS order guarantees the first assignment is the smallest.",
            """
class Solution:
    def updateMatrix(self, mat: List[List[int]]) -> List[List[int]]:
        rows, cols = len(mat), len(mat[0])
        dist = [[-1] * cols for _ in range(rows)]
        queue = deque()
        for r in range(rows):
            for c in range(cols):
                if mat[r][c] == 0:
                    dist[r][c] = 0
                    queue.append((r, c))
        while queue:
            r, c = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and dist[nr][nc] == -1:
                    dist[nr][nc] = dist[r][c] + 1
                    queue.append((nr, nc))
        return dist
"""),
        sol("Two-pass dynamic programming", "O(R*C)", "O(R*C)",
            "First sweep (top-left to bottom-right) accounts for zeros above and to the left; second sweep (bottom-right to top-left) accounts for zeros below and to the right. Together they cover all directions.",
            """
class Solution:
    def updateMatrix(self, mat: List[List[int]]) -> List[List[int]]:
        rows, cols = len(mat), len(mat[0])
        big = rows + cols
        dist = [[0 if mat[r][c] == 0 else big for c in range(cols)] for r in range(rows)]
        for r in range(rows):
            for c in range(cols):
                if r > 0:
                    dist[r][c] = min(dist[r][c], dist[r - 1][c] + 1)
                if c > 0:
                    dist[r][c] = min(dist[r][c], dist[r][c - 1] + 1)
        for r in range(rows - 1, -1, -1):
            for c in range(cols - 1, -1, -1):
                if r < rows - 1:
                    dist[r][c] = min(dist[r][c], dist[r + 1][c] + 1)
                if c < cols - 1:
                    dist[r][c] = min(dist[r][c], dist[r][c + 1] + 1)
        return dist
"""),
    ],
)


# ----------------------------------------------- 797 All Paths From Source to Target
def paths_oracle(graph):
    n = len(graph)
    out, stack = [], [[0]]
    while stack:  # iterative enumeration of every path
        path = stack.pop()
        if path[-1] == n - 1:
            out.append(path)
            continue
        for v in graph[path[-1]]:
            stack.append(path + [v])
    return out


def paths_gen(rng):
    n = rng.randint(2, 8)
    order = rng.sample(range(n), n)
    if rng.random() < 0.6:
        order = [0] + [v for v in order if v not in (0, n - 1)] + [n - 1]
    rank = {v: i for i, v in enumerate(order)}
    p = rng.choice([0.3, 0.5])
    g = [[v for v in range(n) if rank[v] > rank[u] and rng.random() < p] for u in range(n)]
    for lst in g:
        rng.shuffle(lst)
    return [g]


ALLPATHS = dict(
    slug="0797-all-paths-from-source-to-target", number=797, title="All Paths From Source to Target", difficulty="Medium",
    tags=["backtracking", "depth-first-search", "breadth-first-search", "graph"], url=LEETCODE % "all-paths-from-source-to-target",
    style="solution", function="allPathsSourceTarget", params=["graph"], compare="unordered",
    desc=["<code>graph</code> describes a directed acyclic graph with nodes <code>0</code> to <code>n - 1</code>: <code>graph[i]</code> lists the nodes that have an edge coming from node <code>i</code>.",
          "Return every path that starts at node <code>0</code> and ends at node <code>n - 1</code>, each written as the list of nodes visited. Paths may be returned in any order. If there is none, return an empty list."],
    examples=[
        E(args=[[[1, 2], [3], [3], []]], expected=[[0, 1, 3], [0, 2, 3]]),
        E(args=[[[1, 2], [2, 3], [3], []]], expected=[[0, 1, 2, 3], [0, 1, 3], [0, 2, 3]]),
        E(args=[[[1], []]], expected=[[0, 1]]),
    ],
    constraints=["2 <= n <= 15", "0 <= graph[i][j] < n and graph[i][j] != i", "All elements of graph[i] are distinct.", "The graph has no directed cycles."],
    hints=["Because there are no cycles, you never need a visited set: a depth-first walk always terminates.",
           "Keep the current path in a list. Append a neighbour, recurse, and remove it again when you come back.",
           "When the current node is n - 1, copy the path into the answer."],
    starter="class Solution:\n    def allPathsSourceTarget(self, graph: List[List[int]]) -> List[List[int]]:\n        pass\n",
    edges=[[[[], []]], [[[], [0], []]], [[[1], [2], [3], []]], [[[1, 2, 3], [3], [3], []]], [[[2], [0], []]],
           [[[1, 2, 3, 4], [2, 3, 4], [3, 4], [4], []]]],
    oracle=paths_oracle, gen=paths_gen, n_random=22,
    solutions=[
        sol("DFS backtracking", "O(2^n * n)", "O(n)",
            "Walk from node 0 keeping the route in a list. On reaching n - 1 store a copy. Because the graph is acyclic every walk ends, and each path is found exactly once.",
            """
class Solution:
    def allPathsSourceTarget(self, graph: List[List[int]]) -> List[List[int]]:
        target = len(graph) - 1
        result, path = [], [0]

        def dfs(u):
            if u == target:
                result.append(path[:])
                return
            for v in graph[u]:
                path.append(v)
                dfs(v)
                path.pop()

        dfs(0)
        return result
"""),
        sol("Memoised suffix paths", "O(2^n * n)", "O(2^n * n)",
            "paths(u) is the list of all routes from u to the target. It equals every route paths(v) for a neighbour v with u prepended. Caching paths(u) avoids recomputing shared suffixes.",
            """
class Solution:
    def allPathsSourceTarget(self, graph: List[List[int]]) -> List[List[int]]:
        target = len(graph) - 1

        @lru_cache(maxsize=None)
        def paths(u):
            if u == target:
                return ((target,),)
            return tuple((u,) + rest for v in graph[u] for rest in paths(v))

        return [list(p) for p in paths(0)]
"""),
    ],
)


# ------------------------------------------------------------------ 841 Keys and Rooms
def rooms_oracle(rooms):
    opened = {0}
    changed = True
    while changed:  # keep opening rooms whose key we hold until nothing new happens
        changed = False
        for r in list(opened):
            for k in rooms[r]:
                if k not in opened:
                    opened.add(k)
                    changed = True
    return len(opened) == len(rooms)


def rooms_gen(rng):
    n = rng.randint(1, 8)
    rooms = [rng.sample(range(n), rng.randint(0, min(2, n))) for _ in range(n)]
    if rng.random() < 0.5:  # chain a random order so that "true" answers are common
        order = [0] + rng.sample(range(1, n), n - 1)
        for a, b in zip(order, order[1:]):
            if rng.random() < 0.9 and b not in rooms[a]:
                rooms[a].append(b)
    return [rooms]


ROOMS = dict(
    slug="0841-keys-and-rooms", number=841, title="Keys and Rooms", difficulty="Medium", tags=["depth-first-search", "breadth-first-search", "graph"],
    url=LEETCODE % "keys-and-rooms", style="solution", function="canVisitAllRooms", params=["rooms"],
    desc=["A building has <code>n</code> locked rooms numbered <code>0</code> to <code>n - 1</code>. Room 0 is open and you start there. <code>rooms[i]</code> is the list of keys lying in room <code>i</code>; key <code>j</code> opens room <code>j</code>.",
          "Whenever you enter a room you may pick up all its keys and use them any time. Return <code>true</code> if you can eventually enter every room, otherwise <code>false</code>."],
    examples=[
        E(args=[[[1], [2], [3], []]], expected=True),
        E(args=[[[2], [], [1]]], expected=True, why="Room 0 gives the key to room 2, whose key opens room 1."),
        E(args=[[[1], [0], []]], expected=False, why="Nothing ever leads to room 2."),
    ],
    constraints=["2 <= n <= 1000", "0 <= rooms[i].length <= 1000", "The total number of keys in all rooms is at most 3000.", "0 <= rooms[i][j] < n", "All keys inside one room are distinct."],
    hints=["Rooms are nodes and each key is a directed edge from the room containing it to the room it opens.",
           "Start at room 0 and explore with DFS or BFS, remembering which rooms you have been in.",
           "You can visit all rooms exactly when the number of visited rooms equals n."],
    starter="class Solution:\n    def canVisitAllRooms(self, rooms: List[List[int]]) -> bool:\n        pass\n",
    edges=[[[[]]], [[[], []]], [[[1], []]], [[[0], [0]]], [[[1, 2, 3], [], [], []]], [[[1], [2], [3], [4], [0]]], [[[3], [], [1], [2]]]],
    oracle=rooms_oracle, gen=rooms_gen, n_random=22,
    solutions=[
        sol("DFS with a stack", "O(n + K)", "O(n)",
            "Keep a stack of rooms to enter. When entering a room, push every key whose room has not been visited. At the end compare the visited count with n.",
            """
class Solution:
    def canVisitAllRooms(self, rooms: List[List[int]]) -> bool:
        seen = {0}
        stack = [0]
        while stack:
            for key in rooms[stack.pop()]:
                if key not in seen:
                    seen.add(key)
                    stack.append(key)
        return len(seen) == len(rooms)
"""),
        sol("BFS with a queue", "O(n + K)", "O(n)",
            "Same traversal with a FIFO queue: enter rooms in the order their keys are found.",
            """
class Solution:
    def canVisitAllRooms(self, rooms: List[List[int]]) -> bool:
        visited = [False] * len(rooms)
        visited[0] = True
        queue = deque([0])
        count = 1
        while queue:
            for key in rooms[queue.popleft()]:
                if not visited[key]:
                    visited[key] = True
                    count += 1
                    queue.append(key)
        return count == len(rooms)
"""),
    ],
)


# ------------------------------------------------ 1091 Shortest Path in Binary Matrix
def binpath_oracle(grid):
    n = len(grid)
    INF = float("inf")
    dist = [[INF] * n for _ in range(n)]
    if grid[0][0] == 1 or grid[n - 1][n - 1] == 1:
        return -1
    dist[0][0] = 1
    changed = True
    while changed:  # repeated relaxation of every cell until no distance improves
        changed = False
        for r in range(n):
            for c in range(n):
                if grid[r][c] == 0:
                    for a, b in DIRS8:
                        x, y = r + a, c + b
                        if 0 <= x < n and 0 <= y < n and dist[x][y] + 1 < dist[r][c]:
                            dist[r][c] = dist[x][y] + 1
                            changed = True
    return -1 if dist[n - 1][n - 1] == INF else dist[n - 1][n - 1]


def binpath_gen(rng):
    n = rng.randint(1, 7)
    p = rng.choice([0.2, 0.3, 0.4])
    g = grid_gen(rng, n, n, [0, 1], [1 - p, p])
    if rng.random() < 0.8:
        g[0][0] = g[n - 1][n - 1] = 0
    return [g]


BINPATH = dict(
    slug="1091-shortest-path-in-binary-matrix", number=1091, title="Shortest Path in Binary Matrix", difficulty="Medium",
    tags=["array", "breadth-first-search", "matrix"], url=LEETCODE % "shortest-path-in-binary-matrix",
    style="solution", function="shortestPathBinaryMatrix", params=["grid"],
    desc=["<code>grid</code> is an <code>n x n</code> grid of 0s (open) and 1s (blocked). A clear path runs from the top-left cell to the bottom-right cell through open cells only, where consecutive cells touch by an edge <b>or a corner</b> (8 directions).",
          "Return the number of cells on the shortest clear path, counting both the first and the last cell. If no clear path exists, return -1."],
    examples=[
        E(args=[[[0, 1], [1, 0]]], expected=2, why="The two open cells touch diagonally."),
        E(args=[[[0, 0, 0], [1, 1, 0], [1, 1, 0]]], expected=4),
        E(args=[[[1, 0, 0], [1, 1, 0], [1, 1, 0]]], expected=-1, why="The start cell is blocked."),
    ],
    constraints=["1 <= n <= 100", "grid[i][j] is 0 or 1"],
    hints=["All moves cost the same, so shortest path means BFS.",
           "Check the endpoints first: if the start or the end is blocked there is no path. Also handle n == 1.",
           "Run BFS from (0, 0) over the 8 neighbours, marking cells as visited when you queue them. The answer is the BFS level (number of cells) when you reach (n-1, n-1)."],
    starter="class Solution:\n    def shortestPathBinaryMatrix(self, grid: List[List[int]]) -> int:\n        pass\n",
    edges=[[[[0]]], [[[1]]], [[[0, 0], [0, 0]]], [[[0, 1, 0], [0, 1, 0], [0, 0, 0]]],
           [[[0, 0], [0, 1]]], [[[0, 0, 0], [0, 1, 0], [1, 1, 0]]]],
    oracle=binpath_oracle, gen=binpath_gen, n_random=22,
    solutions=[
        sol("BFS with a queue", "O(n^2)", "O(n^2)",
            "Queue (row, col, length). Pop a cell, return its length at the goal, otherwise queue every unvisited open neighbour among the 8 around it with length + 1.",
            """
class Solution:
    def shortestPathBinaryMatrix(self, grid: List[List[int]]) -> int:
        n = len(grid)
        if grid[0][0] == 1 or grid[n - 1][n - 1] == 1:
            return -1
        seen = {(0, 0)}
        queue = deque([(0, 0, 1)])
        while queue:
            r, c, d = queue.popleft()
            if r == n - 1 and c == n - 1:
                return d
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0 and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        queue.append((nr, nc, d + 1))
        return -1
"""),
        sol("Level-by-level BFS with in-place marking", "O(n^2)", "O(n^2)",
            "Keep the current frontier as a list. Each round turns the frontier into the next list of newly reached cells, marking them blocked (1) so they are never queued again. The number of rounds + 1 is the path length.",
            """
class Solution:
    def shortestPathBinaryMatrix(self, grid: List[List[int]]) -> int:
        n = len(grid)
        if grid[0][0] == 1 or grid[n - 1][n - 1] == 1:
            return -1
        grid[0][0] = 1
        frontier = [(0, 0)]
        length = 1
        while frontier:
            if (n - 1, n - 1) in frontier:
                return length
            nxt = []
            for r, c in frontier:
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0:
                            grid[nr][nc] = 1
                            nxt.append((nr, nc))
            frontier = nxt
            length += 1
        return -1
"""),
    ],
)


# ===================================================================== registry
PROBLEMS = [
    COMB_SUM, PERMS, SUBSETS2, COMB_SUM2, WORD_SEARCH, PAL_PART, LETTERS, NQUEENS,
    MAX_AREA, PACIFIC, SURROUNDED, ROTTING, CSCHED, CSCHED2, REDUNDANT, LADDER,
    DELAY, FLIGHTS, SWIM, ITINERARY, MINCOST, COMPONENTS, PROVINCES, PERIMETER,
    FLOOD, MAT01, ALLPATHS, ROOMS, BINPATH,
]

if __name__ == "__main__":
    for spec in PROBLEMS:
        print("%-62s %3d tests" % (spec["slug"], seedlib.write_problem(spec)))
    print("wrote %d problems" % len(PROBLEMS))
