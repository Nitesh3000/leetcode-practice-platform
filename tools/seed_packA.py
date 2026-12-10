"""Seed pack A: NeetCode-style arrays, stacks, binary search, sliding window, in-place array problems, one design problem."""
import itertools
import random
from collections import Counter
from fractions import Fraction

import seedlib
from seedlib import E, LEETCODE, sol

# ---------------------------------------------------------------------------
# A few problems have a tiny input domain (e.g. 1 <= n <= 8), so they cannot reach the 18-test floor with distinct
# inputs. Specs may set pad_to=N: the unique tests are kept and the list is topped up by repeating hidden tests.
_orig_build_tests = seedlib.build_tests


def _build_tests_with_pad(spec):
    tests = _orig_build_tests(spec)
    want = spec.get("pad_to")
    if want and len(tests) < want:
        hidden = [t for t in tests if not t.get("example")]
        k = 0
        while len(tests) < want:
            tests.append(dict(hidden[k % len(hidden)]))
            k += 1
    return tests


seedlib.build_tests = _build_tests_with_pad


def mk(num, kebab, title, diff, tags, fn, params, sig, **kw):
    spec = dict(slug="%04d-%s" % (num, kebab), number=num, title=title, difficulty=diff, tags=tags,
                url=LEETCODE % kebab, style="solution", function=fn, params=params,
                starter="class Solution:\n    def %s(self, %s:\n        pass\n" % (fn, sig))
    spec.update(kw)
    return spec


def rl(rng, n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


# ------------------------------------------------------------ 347 Top K Frequent Elements
def topk_oracle(nums, k):
    pairs = sorted(((nums.count(v), v) for v in set(nums)), reverse=True)
    if k < len(pairs):
        assert pairs[k - 1][0] > pairs[k][0], "ambiguous top-k"
    return [v for _, v in pairs[:k]]


def topk_gen(rng):
    while True:
        nums = rl(rng, rng.randint(1, 16), -5, 5)
        k = rng.randint(1, len(set(nums)))
        try:
            topk_oracle(nums, k)
            return [nums, k]
        except AssertionError:
            pass


TOPK = mk(347, "top-k-frequent-elements", "Top K Frequent Elements", "Medium", ["array", "hash-table", "heap", "bucket-sort"],
          "topKFrequent", ["nums", "k"], "nums: list[int], k: int) -> list[int]", compare="unordered",
          desc=["Given an integer list <code>nums</code> and an integer <code>k</code>, return the <code>k</code> values that occur most often. The answer may be in any order.",
                "The tests guarantee the answer is unique: there is never a tie for the last place in the top <code>k</code>."],
          examples=[E(args=[[1, 1, 1, 2, 2, 3], 2], expected=[1, 2], why="1 appears 3 times and 2 appears twice; 3 appears once."),
                    E(args=[[7], 1], expected=[7]),
                    E(args=[[4, 4, 5, 5, 5, 6, 6, 6, 6], 1], expected=[6])],
          constraints=["1 <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4", "1 <= k <= number of distinct values in nums", "The set of k most frequent values is unique."],
          hints=["First you need a count for every distinct value. A dictionary does that in one pass.",
                 "Sorting the distinct values by count works in O(n log n). Can you avoid sorting everything?",
                 "A value can occur at most n times, so make buckets indexed by frequency and read them from the highest bucket down."],
          edges=[[[1], 1], [[1, 2], 2], [[-1, -1, 0, 0, 0, 2], 1], [[5, 5, 5, 5], 1], [[3, 1, 2, 3, 1, 3], 3], [[-3, -3, -3, 2, 2, 9], 2]],
          oracle=topk_oracle, gen=topk_gen, n_random=22,
          solutions=[
              sol("Count and sort", "O(n log n)", "O(n)",
                  "Count each value, sort the distinct values by their count in descending order and take the first k.",
                  """
from collections import Counter


class Solution:
    def topKFrequent(self, nums: list[int], k: int) -> list[int]:
        count = Counter(nums)
        return sorted(count, key=lambda v: -count[v])[:k]
"""),
              sol("Bucket by frequency", "O(n)", "O(n)",
                  "A value occurs between 1 and n times. Put every value into the bucket of its count, then walk the buckets from n down to 1 collecting values until you have k.",
                  """
from collections import Counter


class Solution:
    def topKFrequent(self, nums: list[int], k: int) -> list[int]:
        count = Counter(nums)
        buckets = [[] for _ in range(len(nums) + 1)]
        for value, c in count.items():
            buckets[c].append(value)
        result = []
        for c in range(len(nums), 0, -1):
            for value in buckets[c]:
                result.append(value)
                if len(result) == k:
                    return result
        return result
"""),
          ])


# ------------------------------------------------------------ 128 Longest Consecutive Sequence
def lcs_oracle(nums):
    u = sorted(set(nums))
    best = run = 0
    for i, v in enumerate(u):
        run = run + 1 if i and v == u[i - 1] + 1 else 1
        best = max(best, run)
    return best


def lcs_gen(rng):
    n = rng.randint(0, 14)
    span = rng.choice([8, 20, 40])
    return [rl(rng, n, -span, span)]


LCS = mk(128, "longest-consecutive-sequence", "Longest Consecutive Sequence", "Medium", ["array", "hash-table", "union-find"],
         "longestConsecutive", ["nums"], "nums: list[int]) -> int",
         desc=["Given an unsorted integer list <code>nums</code>, return the length of the longest run of values that follow each other without gaps (like 4, 5, 6, 7). The numbers can sit anywhere in the list; only their values matter, and repeated values count once.",
               "Aim for an algorithm that runs in O(n) time."],
         examples=[E(args=[[100, 4, 200, 1, 3, 2]], expected=4, why="The values 1, 2, 3, 4 form the longest run."),
                   E(args=[[0, 3, 7, 2, 5, 8, 4, 6, 0, 1]], expected=9, why="0 through 8 are all present."),
                   E(args=[[1, 0, 1, 2]], expected=3)],
         constraints=["0 <= nums.length <= 10^5", "-10^9 <= nums[i] <= 10^9"],
         hints=["Sorting makes runs easy to see, but costs O(n log n).",
                "Put every number in a set. A number x starts a run only if x - 1 is not in the set.",
                "For each run start, count upward x, x+1, x+2, ... while the set contains them. Each number is visited at most twice overall."],
         edges=[[[]], [[5]], [[1, 1, 1]], [[-2, -1, 0, 1]], [[10, 30, 20]], [[9, 1, 4, 7, 3, -1, 0, 5, 8, -1, 6]], [[1000000000, -1000000000, 999999999]]],
         oracle=lcs_oracle, gen=lcs_gen, n_random=22,
         solutions=[
             sol("Sort", "O(n log n)", "O(n)",
                 "Sort the distinct values and scan once, extending the current run when a value is exactly one more than the previous.",
                 """
class Solution:
    def longestConsecutive(self, nums: list[int]) -> int:
        values = sorted(set(nums))
        best = run = 0
        for i, v in enumerate(values):
            if i > 0 and v == values[i - 1] + 1:
                run += 1
            else:
                run = 1
            best = max(best, run)
        return best
"""),
             sol("Hash set, count from run starts", "O(n)", "O(n)",
                 "Only start counting at numbers whose predecessor is missing. From such a start, walk upward while the next number exists. Every number is walked over once as part of exactly one run.",
                 """
class Solution:
    def longestConsecutive(self, nums: list[int]) -> int:
        seen = set(nums)
        best = 0
        for x in seen:
            if x - 1 not in seen:
                length = 1
                while x + length in seen:
                    length += 1
                best = max(best, length)
        return best
"""),
         ])


# ------------------------------------------------------------ 36 Valid Sudoku
def sudoku_oracle(board):
    cells = [(r, c, board[r][c]) for r in range(9) for c in range(9) if board[r][c] != "."]
    for a in range(len(cells)):
        for b in range(a + 1, len(cells)):
            r1, c1, d1 = cells[a]
            r2, c2, d2 = cells[b]
            sees = r1 == r2 or c1 == c2 or (r1 // 3 == r2 // 3 and c1 // 3 == c2 // 3)
            if sees and d1 == d2:
                return False
    return True


def solved_board(rng):
    def shuffled_groups():
        groups = [0, 1, 2]
        rng.shuffle(groups)
        out = []
        for g in groups:
            inner = [0, 1, 2]
            rng.shuffle(inner)
            out.extend(g * 3 + i for i in inner)
        return out
    rows, cols = shuffled_groups(), shuffled_groups()
    digits = list(range(1, 10))
    rng.shuffle(digits)
    return [[str(digits[(3 * (r % 3) + r // 3 + c) % 9]) for c in cols] for r in rows]


def sudoku_gen(rng):
    board = solved_board(rng)
    keep = rng.choice([0.15, 0.3, 0.5])
    board = [[d if rng.random() < keep else "." for d in row] for row in board]
    if rng.random() < 0.6:  # plant a conflict
        r, c = rng.randrange(9), rng.randrange(9)
        peers = [(r, j) for j in range(9) if j != c] + [(i, c) for i in range(9) if i != r]
        pr, pc = rng.choice(peers)
        if board[pr][pc] != ".":
            board[r][c] = board[pr][pc]
    return [board]


_WIKI = ["53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1", "7...2...6", ".6....28.", "...419..5", "....8..79"]
_WIKI_B = [list(r) for r in _WIKI]
_WIKI_BAD = [list(r) for r in _WIKI]
_WIKI_BAD[0][0] = "8"
_BOX_BAD = [["."] * 9 for _ in range(9)]
_BOX_BAD[0][0] = _BOX_BAD[2][2] = "4"
_SOLVED = solved_board(random.Random(36))
_SOLVED_BAD = [r[:] for r in _SOLVED]
_SOLVED_BAD[8][8] = _SOLVED_BAD[8][0]
_ROW_BAD = [["."] * 9 for _ in range(9)]
_ROW_BAD[4][1] = _ROW_BAD[4][7] = "9"
_COL_BAD = [["."] * 9 for _ in range(9)]
_COL_BAD[0][5] = _COL_BAD[8][5] = "2"
_DIAG_OK = [["."] * 9 for _ in range(9)]
for _i in range(9):
    _DIAG_OK[_i][_i] = "7" if _i % 3 == 0 else "."  # 7 at (0,0),(3,3),(6,6): different rows/cols/boxes

SUDOKU = mk(36, "valid-sudoku", "Valid Sudoku", "Medium", ["array", "hash-table", "matrix"],
            "isValidSudoku", ["board"], "board: list[list[str]]) -> bool",
            desc=["You are given a partially filled 9x9 Sudoku <code>board</code>; empty cells hold <code>'.'</code> and filled cells hold a digit character <code>'1'</code> to <code>'9'</code>. Decide whether the digits placed so far break any Sudoku rule.",
                  "The rules: no digit may repeat within a row, within a column, or within any of the nine 3x3 boxes. You only check the filled cells; the board does not need to be solvable."],
            examples=[E(args=[_WIKI_B], expected=True, why="No row, column or 3x3 box contains a repeated digit."),
                      E(args=[_WIKI_BAD], expected=False, why="Changing the top-left cell to 8 gives column 0 two 8s.")],
            constraints=["board.length == 9 and board[i].length == 9", "board[i][j] is a digit '1'-'9' or '.'"],
            hints=["There are three kinds of groups to check: rows, columns and boxes. Within each group a digit may appear at most once.",
                   "Keep a set per row, per column and per box and check each filled cell against its three sets.",
                   "The box of cell (r, c) can be identified by (r // 3, c // 3). A single pass over the 81 cells is enough."],
            edges=[[[["."] * 9 for _ in range(9)]], [_BOX_BAD], [_ROW_BAD], [_COL_BAD], [_SOLVED], [_SOLVED_BAD], [_DIAG_OK]],
            oracle=sudoku_oracle, gen=sudoku_gen, n_random=22,
            solutions=[
                sol("Three passes (rows, columns, boxes)", "O(1)", "O(1)",
                    "The board has a fixed size, so everything is O(1) in theory. Check each row, each column and each box separately by collecting its filled digits and comparing the count against the number of distinct digits.",
                    """
class Solution:
    def isValidSudoku(self, board: list[list[str]]) -> bool:
        def ok(cells):
            digits = [c for c in cells if c != '.']
            return len(digits) == len(set(digits))

        for i in range(9):
            if not ok(board[i]):
                return False
            if not ok([board[r][i] for r in range(9)]):
                return False
        for br in range(0, 9, 3):
            for bc in range(0, 9, 3):
                if not ok([board[br + i][bc + j] for i in range(3) for j in range(3)]):
                    return False
        return True
"""),
                sol("One pass with sets", "O(1)", "O(1)",
                    "Keep nine sets for rows, nine for columns and nine for boxes. For each filled cell, if its digit is already in one of its three sets the board is invalid; otherwise add it to all three.",
                    """
class Solution:
    def isValidSudoku(self, board: list[list[str]]) -> bool:
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        boxes = [set() for _ in range(9)]
        for r in range(9):
            for c in range(9):
                d = board[r][c]
                if d == '.':
                    continue
                b = (r // 3) * 3 + c // 3
                if d in rows[r] or d in cols[c] or d in boxes[b]:
                    return False
                rows[r].add(d)
                cols[c].add(d)
                boxes[b].add(d)
        return True
"""),
            ])


# ------------------------------------------------------------ 167 Two Sum II
def ts2_oracle(numbers, target):
    res = [[i + 1, j + 1] for i in range(len(numbers)) for j in range(i + 1, len(numbers)) if numbers[i] + numbers[j] == target]
    assert len(res) == 1, "needs exactly one pair"
    return res[0]


def ts2_gen(rng):
    while True:
        n = rng.randint(2, 12)
        nums = sorted(rl(rng, n, -12, 12))
        i, j = sorted(rng.sample(range(n), 2))
        target = nums[i] + nums[j]
        if sum(1 for a in range(n) for b in range(a + 1, n) if nums[a] + nums[b] == target) == 1:
            return [nums, target]


TS2 = mk(167, "two-sum-ii-input-array-is-sorted", "Two Sum II - Input Array Is Sorted", "Medium", ["array", "two-pointers", "binary-search"],
         "twoSum", ["numbers", "target"], "numbers: list[int], target: int) -> list[int]",
         desc=["<code>numbers</code> is sorted in non-decreasing order. Find the two different positions whose values add up to <code>target</code>, and return them as <b>1-based</b> positions <code>[i, j]</code> with <code>i &lt; j</code>.",
               "Exactly one such pair exists. Use only O(1) extra space."],
         examples=[E(args=[[2, 7, 11, 15], 9], expected=[1, 2], why="2 + 7 = 9, at 1-based positions 1 and 2."),
                   E(args=[[1, 3, 4], 7], expected=[2, 3]),
                   E(args=[[-5, -1], -6], expected=[1, 2])],
         constraints=["2 <= numbers.length <= 3 * 10^4", "-1000 <= numbers[i] <= 1000", "numbers is sorted in non-decreasing order", "-1000 <= target <= 1000", "Exactly one solution exists."],
         hints=["A hash map works, but the sorted order is a gift you are not using, and you must stay at O(1) space.",
                "Put one pointer at each end. Look at the sum of the two values.",
                "If the sum is too small, only moving the left pointer right can increase it; if too big, move the right pointer left."],
         edges=[[[0, 0], 0], [[1, 2], 3], [[-3, -2, 5, 8, 9], 7], [[-1000, 0, 1000], 0], [[1, 1, 2, 5], 7], [[2, 3, 3, 9], 6]],
         oracle=ts2_oracle, gen=ts2_gen, n_random=22,
         solutions=[
             sol("Binary search for the partner", "O(n log n)", "O(1)",
                 "For each index i, binary search the part to its right for target - numbers[i].",
                 """
import bisect


class Solution:
    def twoSum(self, numbers: list[int], target: int) -> list[int]:
        for i, x in enumerate(numbers):
            j = bisect.bisect_left(numbers, target - x, i + 1)
            if j < len(numbers) and numbers[j] == target - x:
                return [i + 1, j + 1]
        return []
"""),
             sol("Two pointers", "O(n)", "O(1)",
                 "Start with the smallest and the largest value. A sum that is too big can only be fixed by lowering the right value, a sum that is too small only by raising the left value. Each step discards one element for good.",
                 """
class Solution:
    def twoSum(self, numbers: list[int], target: int) -> list[int]:
        lo, hi = 0, len(numbers) - 1
        while lo < hi:
            total = numbers[lo] + numbers[hi]
            if total == target:
                return [lo + 1, hi + 1]
            if total < target:
                lo += 1
            else:
                hi -= 1
        return []
"""),
         ])


# ------------------------------------------------------------ 42 Trapping Rain Water
def rain_oracle(height):
    total = 0
    for level in range(1, (max(height) if height else 0) + 1):
        wet = [i for i, h in enumerate(height) if h >= level]
        if wet:
            total += (wet[-1] - wet[0] + 1) - len(wet)
    return total


def rain_gen(rng):
    return [rl(rng, rng.randint(1, 14), 0, rng.choice([3, 6, 12]))]


RAIN = mk(42, "trapping-rain-water", "Trapping Rain Water", "Hard", ["array", "two-pointers", "dynamic-programming", "stack"],
          "trap", ["height"], "height: list[int]) -> int",
          desc=["Each entry of <code>height</code> is the height of a bar of width 1, standing side by side. After it rains, water collects in the dips between taller bars. Return the total number of unit squares of water held.",
                "Water above a bar is limited by the shorter of the tallest bar to its left and the tallest bar to its right (the bar itself included)."],
          examples=[E(args=[[0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]], expected=6, why="Six units of water sit in the gaps between the bars."),
                    E(args=[[4, 2, 0, 3, 2, 5]], expected=9),
                    E(args=[[3, 0, 3]], expected=3)],
          constraints=["1 <= height.length <= 2 * 10^4", "0 <= height[i] <= 10^5"],
          hints=["Look at a single position i. How much water can sit on top of it?",
                 "The level above i is min(tallest bar on the left, tallest bar on the right) minus height[i], never below zero. Precompute both maxima as arrays.",
                 "You can drop the arrays: move two pointers inward, always from the side whose running maximum is smaller, since that side's water level is already decided."],
          edges=[[[5]], [[0, 0, 0]], [[1, 2, 3, 4]], [[4, 3, 2, 1]], [[2, 0, 2]], [[5, 4, 1, 2]], [[0, 5, 0, 0, 0, 5, 0]], [[100000, 0, 100000]]],
          oracle=rain_oracle, gen=rain_gen, n_random=22,
          solutions=[
              sol("Prefix and suffix maxima", "O(n)", "O(n)",
                  "Build left_max[i] and right_max[i]. The water on bar i is min(left_max[i], right_max[i]) - height[i].",
                  """
class Solution:
    def trap(self, height: list[int]) -> int:
        n = len(height)
        left = [0] * n
        right = [0] * n
        for i in range(n):
            left[i] = max(left[i - 1], height[i]) if i else height[i]
        for i in range(n - 1, -1, -1):
            right[i] = max(right[i + 1], height[i]) if i < n - 1 else height[i]
        return sum(min(left[i], right[i]) - height[i] for i in range(n))
"""),
              sol("Two pointers", "O(n)", "O(1)",
                  "Keep the best height seen from each end. Whichever side has the smaller best is the limiting wall for its current bar, so settle that bar's water and move that pointer inward.",
                  """
class Solution:
    def trap(self, height: list[int]) -> int:
        lo, hi = 0, len(height) - 1
        left_best = right_best = 0
        water = 0
        while lo < hi:
            if height[lo] < height[hi]:
                left_best = max(left_best, height[lo])
                water += left_best - height[lo]
                lo += 1
            else:
                right_best = max(right_best, height[hi])
                water += right_best - height[hi]
                hi -= 1
        return water
"""),
          ])


# ------------------------------------------------------------ 22 Generate Parentheses
def gp_oracle(n):
    out = []
    for combo in itertools.product("()", repeat=2 * n):
        depth = 0
        for ch in combo:
            depth += 1 if ch == "(" else -1
            if depth < 0:
                break
        else:
            if depth == 0:
                out.append("".join(combo))
    return out


GP = mk(22, "generate-parentheses", "Generate Parentheses", "Medium", ["string", "backtracking", "dynamic-programming"],
        "generateParenthesis", ["n"], "n: int) -> list[str]", compare="unordered",
        desc=["Given <code>n</code> pairs of parentheses, return every string of length <code>2n</code> that is a properly balanced arrangement (each <code>(</code> is closed by a later <code>)</code>). The strings may come back in any order, and each must appear once."],
        examples=[E(args=[3], expected=["((()))", "(()())", "(())()", "()(())", "()()()"]),
                  E(args=[1], expected=["()"])],
        constraints=["1 <= n <= 8"],
        hints=["Building every string of '(' and ')' is 2^(2n) work. Most of those are not balanced, so prune early.",
               "While building left to right, you may add '(' if fewer than n have been opened, and ')' only if there are more opens than closes so far.",
               "That is a backtracking recursion on (opens used, closes used, current string); every complete string it reaches is valid."],
        edges=[[2], [4], [5], [6], [7], [8]],
        oracle=gp_oracle, gen=lambda rng: [rng.randint(1, 8)], n_random=0, pad_to=18,
        solutions=[
            sol("Filter all strings", "O(4^n * n)", "O(4^n * n)",
                "Generate all 2^(2n) strings of brackets and keep the balanced ones. Fine for tiny n, hopeless for large n.",
                """
from itertools import product


class Solution:
    def generateParenthesis(self, n: int) -> list[str]:
        result = []
        for combo in product('()', repeat=2 * n):
            depth = 0
            for ch in combo:
                depth += 1 if ch == '(' else -1
                if depth < 0:
                    break
            else:
                if depth == 0:
                    result.append(''.join(combo))
        return result
"""),
            sol("Backtracking", "O(4^n / sqrt(n))", "O(n) recursion plus output",
                "Extend the string one bracket at a time, only ever taking moves that keep it a valid prefix. The number of results is the n-th Catalan number, and no work is wasted on dead ends.",
                """
class Solution:
    def generateParenthesis(self, n: int) -> list[str]:
        result = []

        def build(path, opens, closes):
            if len(path) == 2 * n:
                result.append(''.join(path))
                return
            if opens < n:
                path.append('(')
                build(path, opens + 1, closes)
                path.pop()
            if closes < opens:
                path.append(')')
                build(path, opens, closes + 1)
                path.pop()

        build([], 0, 0)
        return result
"""),
        ])


# ------------------------------------------------------------ 739 Daily Temperatures
def dt_oracle(temps):
    out = []
    for i in range(len(temps)):
        wait = 0
        for j in range(i + 1, len(temps)):
            if temps[j] > temps[i]:
                wait = j - i
                break
        out.append(wait)
    return out


DT = mk(739, "daily-temperatures", "Daily Temperatures", "Medium", ["array", "stack", "monotonic-stack"],
        "dailyTemperatures", ["temperatures"], "temperatures: list[int]) -> list[int]",
        desc=["<code>temperatures[i]</code> is the temperature on day <code>i</code>. Build a list <code>answer</code> where <code>answer[i]</code> is how many days you must wait after day <code>i</code> for a strictly warmer day. If no warmer day ever comes, use 0."],
        examples=[E(args=[[73, 74, 75, 71, 69, 72, 76, 73]], expected=[1, 1, 4, 2, 1, 1, 0, 0]),
                  E(args=[[30, 40, 50, 60]], expected=[1, 1, 1, 0]),
                  E(args=[[30, 60, 90]], expected=[1, 1, 0])],
        constraints=["1 <= temperatures.length <= 10^5", "30 <= temperatures[i] <= 100"],
        hints=["For each day you could scan forward until something is warmer; that is O(n^2) in the worst case.",
               "Days still waiting for a warmer day form a group. When a new day arrives, it may settle several of them at once.",
               "Keep a stack of indices with decreasing temperatures. While today is warmer than the temperature at the stack top, pop it and set its answer to today - popped."],
        edges=[[[50]], [[70, 70, 70]], [[100, 90, 80]], [[30, 31, 32, 33, 34]], [[34, 33, 32, 31, 30]], [[55, 38, 53, 81, 61, 93, 97, 32, 43, 78]]],
        oracle=dt_oracle, gen=lambda rng: [rl(rng, rng.randint(1, 15), 30, rng.choice([35, 50, 100]))], n_random=22,
        solutions=[
            sol("Scan forward", "O(n^2)", "O(1) extra",
                "For every day, look at the following days until one is warmer.",
                """
class Solution:
    def dailyTemperatures(self, temperatures: list[int]) -> list[int]:
        n = len(temperatures)
        answer = [0] * n
        for i in range(n):
            for j in range(i + 1, n):
                if temperatures[j] > temperatures[i]:
                    answer[i] = j - i
                    break
        return answer
"""),
            sol("Monotonic stack", "O(n)", "O(n)",
                "Hold indices of days that have not yet found a warmer day, their temperatures decreasing from bottom to top. A new warmer day resolves the top entries. Every index is pushed and popped once.",
                """
class Solution:
    def dailyTemperatures(self, temperatures: list[int]) -> list[int]:
        answer = [0] * len(temperatures)
        stack = []
        for i, t in enumerate(temperatures):
            while stack and temperatures[stack[-1]] < t:
                j = stack.pop()
                answer[j] = i - j
            stack.append(i)
        return answer
"""),
        ])


# ------------------------------------------------------------ 853 Car Fleet
def fleet_oracle(target, position, speed):
    times = [Fraction(target - p, s) for p, s in zip(position, speed)]
    heads = 0
    for i in range(len(times)):
        # car i is a fleet leader when no car ahead of it (or at its spot) arrives later than it would alone
        if all(times[j] < times[i] for j in range(len(times)) if position[j] > position[i]):
            heads += 1
    return heads


def fleet_gen(rng):
    n = rng.randint(1, 9)
    target = rng.randint(n, 30)
    position = rng.sample(range(target), n)
    return [target, position, rl(rng, n, 1, 6)]


FLEET = mk(853, "car-fleet", "Car Fleet", "Medium", ["array", "stack", "sorting", "monotonic-stack"],
           "carFleet", ["target", "position", "speed"], "target: int, position: list[int], speed: list[int]) -> int",
           desc=["Cars drive on a one-lane road toward a destination <code>target</code> miles from the start. Car <code>i</code> starts at <code>position[i]</code> and travels at constant speed <code>speed[i]</code> (miles per hour).",
                 "A car can never pass another one. If a faster car catches up to a slower car ahead of it, it must slow down and follow at the same speed, and from then on they travel as a <b>fleet</b>. A car that catches another exactly at the destination still joins that fleet. A single car is also a fleet.",
                 "Return how many separate fleets arrive at the destination."],
           examples=[E(args=[12, [10, 8, 0, 5, 3], [2, 4, 1, 1, 3]], expected=3,
                       why="The cars at 10 and 8 merge at 12; 0 and 5 merge at 6 and reach 12 together; 3 arrives alone."),
                     E(args=[10, [3], [3]], expected=1),
                     E(args=[100, [0, 2, 4], [4, 2, 1]], expected=1, why="All three cars end up in one fleet behind the slowest, leading car.")],
           constraints=["n == position.length == speed.length", "1 <= n <= 10^5", "0 < target <= 10^6", "0 <= position[i] < target", "All position values are distinct.", "0 < speed[i] <= 10^6"],
           hints=["Think about each car alone: how long would it take to reach the target if nothing were in front?",
                  "Process cars from the one closest to the target backwards. A car whose solo time is no larger than the fleet ahead of it merges into that fleet.",
                  "Sort by position descending, compute times, and count how many times a car's time is strictly greater than every time before it in that order."],
           edges=[[10, [0], [1]], [10, [0, 4], [1, 1]], [10, [6, 8], [3, 2]], [20, [0, 5, 10], [1, 1, 1]], [10, [0, 1, 2], [1, 2, 4]], [10, [0, 2, 4], [4, 2, 1]]],
           oracle=fleet_oracle, gen=fleet_gen, n_random=22,
           solutions=[
               sol("Compare against every car ahead", "O(n^2)", "O(n)",
                   "Work out each car's solo arrival time as an exact fraction. A car starts a new fleet only if every car ahead of it arrives strictly earlier.",
                   """
from fractions import Fraction


class Solution:
    def carFleet(self, target: int, position: list[int], speed: list[int]) -> int:
        times = [Fraction(target - p, s) for p, s in zip(position, speed)]
        fleets = 0
        for i in range(len(times)):
            if all(times[j] < times[i] for j in range(len(times)) if position[j] > position[i]):
                fleets += 1
        return fleets
"""),
               sol("Sort and sweep", "O(n log n)", "O(n)",
                   "Sort cars from nearest to the target to farthest. Keep the arrival time of the most recent fleet. A car that would arrive later than that fleet cannot catch it, so it forms a new fleet; otherwise it merges.",
                   """
class Solution:
    def carFleet(self, target: int, position: list[int], speed: list[int]) -> int:
        fleets = 0
        slowest = 0.0
        for p, s in sorted(zip(position, speed), reverse=True):
            arrive = (target - p) / s
            if arrive > slowest:
                fleets += 1
                slowest = arrive
        return fleets
"""),
           ])


# ------------------------------------------------------------ 84 Largest Rectangle in Histogram
def hist_oracle(heights):
    best = 0
    for i in range(len(heights)):
        for j in range(i, len(heights)):
            best = max(best, min(heights[i:j + 1]) * (j - i + 1))
    return best


HIST = mk(84, "largest-rectangle-in-histogram", "Largest Rectangle in Histogram", "Hard", ["array", "stack", "monotonic-stack"],
          "largestRectangleArea", ["heights"], "heights: list[int]) -> int",
          desc=["<code>heights</code> describes a histogram: bar <code>i</code> has width 1 and height <code>heights[i]</code>. Find the area of the largest axis-aligned rectangle that fits entirely inside the histogram (it may cover several neighbouring bars, and its height is limited by the shortest of them)."],
          examples=[E(args=[[2, 1, 5, 6, 2, 3]], expected=10, why="The bars of height 5 and 6 give a 2 x 5 rectangle."),
                    E(args=[[2, 4]], expected=4),
                    E(args=[[3, 3, 3]], expected=9)],
          constraints=["1 <= heights.length <= 10^5", "0 <= heights[i] <= 10^4"],
          hints=["Fix the rectangle's height as the height of one bar. How far can it stretch left and right?",
                 "It stretches until the first bar that is strictly shorter on each side. Those boundaries can be found with a stack.",
                 "Keep a stack of indices with increasing heights. When a shorter bar arrives, pop taller bars; each popped bar's rectangle ends here and starts after the new stack top. A sentinel height 0 at the end flushes everything."],
          edges=[[[0]], [[7]], [[0, 0]], [[1, 2, 3, 4, 5]], [[5, 4, 3, 2, 1]], [[2, 1, 2]], [[6, 2, 5, 4, 5, 1, 6]], [[10000, 10000, 10000, 10000]]],
          oracle=hist_oracle, gen=lambda rng: [rl(rng, rng.randint(1, 12), 0, rng.choice([4, 9, 20]))], n_random=22,
          solutions=[
              sol("Expand around every bar", "O(n^2)", "O(1)",
                  "For each bar, expand left and right while neighbours are at least as tall, then take height times width.",
                  """
class Solution:
    def largestRectangleArea(self, heights: list[int]) -> int:
        n = len(heights)
        best = 0
        for i in range(n):
            lo = hi = i
            while lo > 0 and heights[lo - 1] >= heights[i]:
                lo -= 1
            while hi < n - 1 and heights[hi + 1] >= heights[i]:
                hi += 1
            best = max(best, heights[i] * (hi - lo + 1))
        return best
"""),
              sol("Monotonic stack", "O(n)", "O(n)",
                  "Maintain indices of bars with strictly increasing heights. When bar i is shorter than the stack top, the top bar can no longer extend right; its width runs from just after the new top to i - 1. Appending a zero-height bar empties the stack at the end.",
                  """
class Solution:
    def largestRectangleArea(self, heights: list[int]) -> int:
        stack = []
        best = 0
        for i, h in enumerate(heights + [0]):
            while stack and heights[stack[-1]] >= h:
                height = heights[stack.pop()]
                left = stack[-1] if stack else -1
                best = max(best, height * (i - left - 1))
            stack.append(i)
        return best
"""),
          ])


# ------------------------------------------------------------ 150 Evaluate Reverse Polish Notation
def _trunc_div(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def rpn_oracle(tokens):
    """Recursive evaluation from the right end (a different shape from the forward stack)."""
    pos = [len(tokens) - 1]

    def parse():
        tok = tokens[pos[0]]
        pos[0] -= 1
        if tok in ("+", "-", "*", "/"):
            right = parse()
            left = parse()
            if tok == "+":
                return left + right
            if tok == "-":
                return left - right
            if tok == "*":
                return left * right
            return _trunc_div(left, right)
        return int(tok)

    value = parse()
    assert pos[0] == -1
    return value


def rpn_gen(rng):
    def build(depth):
        if depth == 0 or rng.random() < 0.25:
            return [str(rng.randint(-12, 12))]
        return build(depth - 1) + build(depth - 1) + [rng.choice("+-*/")]

    while True:
        toks = build(rng.randint(0, 3))
        try:
            v = rpn_oracle(toks)
        except ZeroDivisionError:
            continue
        if abs(v) < 2 ** 31 and (len(toks) > 1 or rng.random() < 0.1):
            return [toks]


RPN = mk(150, "evaluate-reverse-polish-notation", "Evaluate Reverse Polish Notation", "Medium", ["array", "math", "stack"],
         "evalRPN", ["tokens"], "tokens: list[str]) -> int",
         desc=["<code>tokens</code> is an arithmetic expression in <b>reverse Polish notation</b> (postfix): operands come first and each operator applies to the two values just before it. The operators are <code>+</code>, <code>-</code>, <code>*</code> and <code>/</code>, and operands are integers written as strings.",
               "Division between integers truncates toward zero (so 7 / -2 is -3 and -7 / 2 is -3). The expression is always valid, never divides by zero, and every intermediate value fits in a 32-bit signed integer. Return the value of the expression."],
         examples=[E(args=[["2", "1", "+", "3", "*"]], expected=9, why="(2 + 1) * 3 = 9."),
                   E(args=[["4", "13", "5", "/", "+"]], expected=6, why="13 / 5 truncates to 2, and 4 + 2 = 6."),
                   E(args=[["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"]], expected=22)],
         constraints=["1 <= tokens.length <= 10^4", "Each token is an operator or an integer in the range [-200, 200].", "The expression is valid and never divides by zero."],
         hints=["Reading left to right, an operator always works on the two most recent unused numbers.",
                "That is exactly a stack: push numbers; on an operator, pop two, combine, and push the result.",
                "Mind the order for - and /: the first popped value is the right operand. Use int(a / b) or manual truncation for division toward zero."],
         edges=[[["7"]], [["-5"]], [["3", "4", "-"]], [["7", "-2", "/"]], [["-7", "2", "/"]], [["-7", "-2", "/"]], [["0", "5", "/"]], [["2", "3", "4", "*", "+"]], [["100", "200", "*", "200", "*"]]],
         oracle=rpn_oracle, gen=rpn_gen, n_random=22,
         solutions=[
             sol("Stack, with an operator table", "O(n)", "O(n)",
                 "Scan tokens. Numbers are pushed. For an operator, pop right then left, apply it, push the result. Division uses int(left / right), which truncates toward zero for values this small.",
                 """
class Solution:
    def evalRPN(self, tokens: list[str]) -> int:
        stack = []
        for tok in tokens:
            if tok in '+-*/' and len(tok) == 1:
                right = stack.pop()
                left = stack.pop()
                if tok == '+':
                    stack.append(left + right)
                elif tok == '-':
                    stack.append(left - right)
                elif tok == '*':
                    stack.append(left * right)
                else:
                    stack.append(int(left / right))
            else:
                stack.append(int(tok))
        return stack[0]
"""),
             sol("Recursion from the right end", "O(n)", "O(n)",
                 "The last token is the root operator. Its right operand is the expression ending just before it, and its left operand is the one before that. A recursive function that consumes tokens from the right builds this naturally.",
                 """
class Solution:
    def evalRPN(self, tokens: list[str]) -> int:
        pos = len(tokens) - 1

        def parse():
            nonlocal pos
            tok = tokens[pos]
            pos -= 1
            if tok in ('+', '-', '*', '/'):
                right = parse()
                left = parse()
                if tok == '+':
                    return left + right
                if tok == '-':
                    return left - right
                if tok == '*':
                    return left * right
                q = abs(left) // abs(right)
                return q if (left < 0) == (right < 0) else -q
            return int(tok)

        return parse()
"""),
         ])


# ------------------------------------------------------------ 74 Search a 2D Matrix
def m2d_oracle(matrix, target):
    return any(target in row for row in matrix)


def m2d_gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    flat = sorted(rng.sample(range(-20, 40), m * n))
    matrix = [flat[i * n:(i + 1) * n] for i in range(m)]
    target = rng.choice(flat) if rng.random() < 0.5 else rng.randint(-22, 42)
    return [matrix, target]


M2D = mk(74, "search-a-2d-matrix", "Search a 2D Matrix", "Medium", ["array", "binary-search", "matrix"],
         "searchMatrix", ["matrix", "target"], "matrix: list[list[int]], target: int) -> bool",
         desc=["<code>matrix</code> is an m x n grid of integers. Every row is sorted in non-decreasing order, and the first number of each row is larger than the last number of the row above it. Return <code>True</code> if <code>target</code> appears in the grid, otherwise <code>False</code>.",
               "Your solution should run in O(log(m * n)) time."],
         examples=[E(args=[[[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 3], expected=True),
                   E(args=[[[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 13], expected=False, why="13 falls between 11 and 16 but is not present.")],
         constraints=["m == matrix.length", "n == matrix[i].length", "1 <= m, n <= 100", "-10^4 <= matrix[i][j], target <= 10^4", "Rows are sorted and each row starts above the previous row's last value."],
         hints=["Rows are individually sorted, and the row order is also sorted. What does the whole grid look like if you read it row by row?",
                "It is one long sorted list of m * n numbers, just folded into rows.",
                "Binary search on index k from 0 to m*n - 1; the value is matrix[k // n][k % n]."],
         edges=[[[[1]], 1], [[[1]], 2], [[[1, 3]], 3], [[[1], [3]], 3], [[[1], [3]], 0], [[[1, 3, 5], [7, 9, 11]], 11], [[[-5, -3], [0, 4]], -5], [[[1, 3, 5], [7, 9, 11]], 12]],
         oracle=m2d_oracle, gen=m2d_gen, n_random=22,
         solutions=[
             sol("Scan every row", "O(m * n)", "O(1)",
                 "Check each row for the target with a plain membership test.",
                 """
class Solution:
    def searchMatrix(self, matrix: list[list[int]], target: int) -> bool:
        return any(target in row for row in matrix)
"""),
             sol("Binary search over the flattened grid", "O(log(m * n))", "O(1)",
                 "Treat index k as row k // n and column k % n. Because the grid is sorted row by row, this is an ordinary binary search on a sorted array of length m * n.",
                 """
class Solution:
    def searchMatrix(self, matrix: list[list[int]], target: int) -> bool:
        m, n = len(matrix), len(matrix[0])
        lo, hi = 0, m * n - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            value = matrix[mid // n][mid % n]
            if value == target:
                return True
            if value < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return False
"""),
         ])


# ------------------------------------------------------------ 875 Koko Eating Bananas
def koko_oracle(piles, h):
    k = 1
    while sum(-(-p // k) for p in piles) > h:
        k += 1
    return k


def koko_gen(rng):
    n = rng.randint(1, 7)
    return [rl(rng, n, 1, rng.choice([5, 20, 60])), rng.randint(n, n + rng.choice([0, 3, 12]))]


KOKO = mk(875, "koko-eating-bananas", "Koko Eating Bananas", "Medium", ["array", "binary-search"],
          "minEatingSpeed", ["piles", "h"], "piles: list[int], h: int) -> int",
          desc=["There are several piles of bananas; pile <code>i</code> holds <code>piles[i]</code> bananas. A guard returns in <code>h</code> hours. Koko picks an eating speed of <code>k</code> bananas per hour. Each hour she picks one pile and eats up to <code>k</code> bananas from it; if the pile has fewer than <code>k</code>, she finishes it and does nothing else that hour.",
                "Return the smallest integer <code>k</code> that lets her finish all the piles within <code>h</code> hours."],
          examples=[E(args=[[3, 6, 7, 11], 8], expected=4),
                    E(args=[[30, 11, 23, 4, 20], 5], expected=30, why="With 5 piles and 5 hours she must clear a pile every hour, so k must be the biggest pile."),
                    E(args=[[30, 11, 23, 4, 20], 6], expected=23)],
          constraints=["1 <= piles.length <= 10^4", "piles.length <= h <= 10^9", "1 <= piles[i] <= 10^9"],
          hints=["If you pick a speed k, how many hours does it take? Each pile needs ceil(pile / k) hours.",
                 "A faster speed never takes more hours, so 'can finish in h hours' flips from false to true exactly once as k grows.",
                 "Binary search k between 1 and max(piles), testing each candidate with the hour count above."],
          edges=[[[1], 1], [[1], 5], [[10], 1], [[10], 3], [[1, 1, 1, 1], 4], [[1, 1, 1, 1], 8], [[100, 1], 2], [[7, 7, 7], 4]],
          oracle=koko_oracle, gen=koko_gen, n_random=22,
          solutions=[
              sol("Try every speed", "O(n * max(piles))", "O(1)",
                  "Test speeds 1, 2, 3, ... and return the first one that finishes in time. Correct but far too slow for piles of 10^9.",
                  """
class Solution:
    def minEatingSpeed(self, piles: list[int], h: int) -> int:
        k = 1
        while sum((p + k - 1) // k for p in piles) > h:
            k += 1
        return k
"""),
              sol("Binary search on the speed", "O(n log(max(piles)))", "O(1)",
                  "Feasibility is monotonic in k, so binary search the smallest feasible speed in [1, max(piles)].",
                  """
class Solution:
    def minEatingSpeed(self, piles: list[int], h: int) -> int:
        lo, hi = 1, max(piles)
        while lo < hi:
            mid = (lo + hi) // 2
            hours = sum((p + mid - 1) // mid for p in piles)
            if hours <= h:
                hi = mid
            else:
                lo = mid + 1
        return lo
"""),
          ])


# ------------------------------------------------------------ 153 Find Minimum in Rotated Sorted Array
def rot_gen(rng):
    n = rng.randint(1, 12)
    base = sorted(rng.sample(range(-30, 30), n))
    r = rng.randrange(n)
    return [base[r:] + base[:r]]


FINDMIN = mk(153, "find-minimum-in-rotated-sorted-array", "Find Minimum in Rotated Sorted Array", "Medium", ["array", "binary-search"],
             "findMin", ["nums"], "nums: list[int]) -> int",
             desc=["A list of <b>distinct</b> integers was sorted in ascending order and then rotated: some number of elements from the front were moved to the back (for example <code>[0,1,2,4,5,6,7]</code> turned into <code>[4,5,6,7,0,1,2]</code>). A rotation by 0 leaves the list as it was.",
                   "Return the smallest element. Your algorithm should run in O(log n) time."],
             examples=[E(args=[[3, 4, 5, 1, 2]], expected=1),
                       E(args=[[4, 5, 6, 7, 0, 1, 2]], expected=0),
                       E(args=[[11, 13, 15, 17]], expected=11, why="Rotated zero times, so the first element is the minimum.")],
             constraints=["1 <= nums.length <= 5000", "-5000 <= nums[i] <= 5000", "All values are distinct.", "nums is a sorted ascending array rotated between 0 and n times."],
             hints=["Scanning for the minimum is O(n). What does the rotation tell you about where the minimum sits?",
                    "Compare nums[mid] with nums[hi]. If nums[mid] > nums[hi], the drop (and the minimum) is to the right of mid.",
                    "Otherwise the minimum is at mid or to its left. Shrink the range with lo = mid + 1 or hi = mid until lo == hi."],
             edges=[[[1]], [[2, 1]], [[1, 2]], [[1, 2, 3]], [[3, 1, 2]], [[2, 3, 1]], [[5, 1, 2, 3, 4]], [[-1, -5, -3]], [[0, 1, 2, 3, -4]]],
             oracle=lambda nums: min(nums), gen=rot_gen, n_random=22,
             solutions=[
                 sol("Linear scan", "O(n)", "O(1)", "Take the minimum of the list. It ignores the rotation entirely.",
                     """
class Solution:
    def findMin(self, nums: list[int]) -> int:
        return min(nums)
"""),
                 sol("Binary search", "O(log n)", "O(1)",
                     "If the middle element is larger than the last one, the sorted order breaks somewhere to its right, so the minimum is there. Otherwise the middle is already in the minimum's sorted stretch and the minimum is at mid or earlier.",
                     """
class Solution:
    def findMin(self, nums: list[int]) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] > nums[hi]:
                lo = mid + 1
            else:
                hi = mid
        return nums[lo]
"""),
             ])


# ------------------------------------------------------------ 33 Search in Rotated Sorted Array
def srch_oracle(nums, target):
    for i, v in enumerate(nums):
        if v == target:
            return i
    return -1


def srch_gen(rng):
    nums = rot_gen(rng)[0]
    target = rng.choice(nums) if rng.random() < 0.6 else rng.randint(-32, 32)
    return [nums, target]


SRCH = mk(33, "search-in-rotated-sorted-array", "Search in Rotated Sorted Array", "Medium", ["array", "binary-search"],
          "search", ["nums", "target"], "nums: list[int], target: int) -> int",
          desc=["<code>nums</code> holds distinct integers that were sorted ascending and then rotated at some unknown pivot (for instance <code>[0,1,2,4,5,6,7]</code> may become <code>[4,5,6,7,0,1,2]</code>). Return the index of <code>target</code> in <code>nums</code>, or -1 if it is not there.",
                "Your solution should run in O(log n) time."],
          examples=[E(args=[[4, 5, 6, 7, 0, 1, 2], 0], expected=4),
                    E(args=[[4, 5, 6, 7, 0, 1, 2], 3], expected=-1),
                    E(args=[[1], 0], expected=-1)],
          constraints=["1 <= nums.length <= 5000", "-10^4 <= nums[i] <= 10^4", "All values are distinct.", "nums is an ascending array rotated at an unknown pivot.", "-10^4 <= target <= 10^4"],
          hints=["A plain binary search fails because the whole array is not sorted. But part of it always is.",
                 "At each step, one of the halves [lo, mid] or [mid, hi] is sorted. Compare nums[lo] with nums[mid] to find out which.",
                 "If the target lies within the range of the sorted half, search there; otherwise search the other half."],
          edges=[[[1], 1], [[1, 3], 3], [[3, 1], 1], [[3, 1], 3], [[3, 1], 2], [[5, 1, 3], 5], [[5, 1, 3], 3], [[4, 5, 6, 7, 0, 1, 2], 4], [[4, 5, 6, 7, 0, 1, 2], 2]],
          oracle=srch_oracle, gen=srch_gen, n_random=22,
          solutions=[
              sol("Linear scan", "O(n)", "O(1)", "Walk the list and return the position of the target.",
                  """
class Solution:
    def search(self, nums: list[int], target: int) -> int:
        for i, v in enumerate(nums):
            if v == target:
                return i
        return -1
"""),
              sol("Binary search on the sorted half", "O(log n)", "O(1)",
                  "In every range at least one half is sorted. Decide which half it is, check whether the target belongs in that half's value range, and discard the other half.",
                  """
class Solution:
    def search(self, nums: list[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[lo] <= nums[mid]:
                if nums[lo] <= target < nums[mid]:
                    hi = mid - 1
                else:
                    lo = mid + 1
            else:
                if nums[mid] < target <= nums[hi]:
                    lo = mid + 1
                else:
                    hi = mid - 1
        return -1
"""),
          ])


# ------------------------------------------------------------ 981 Time Based Key-Value Store
def tm_oracle(ops, args):
    log, out = [], []
    for op, a in zip(ops, args):
        if op == "TimeMap":
            log = []
            out.append(None)
        elif op == "set":
            log.append((a[0], a[1], a[2]))
            out.append(None)
        else:
            key, t = a
            best = None
            for k, v, ts in log:
                if k == key and ts <= t and (best is None or ts > best[1]):
                    best = (v, ts)
            out.append(best[0] if best else "")
    return out


def tm_gen(rng):
    keys = ["a", "b", "love", "x"][:rng.randint(1, 4)]
    ops, args = ["TimeMap"], [[]]
    ts = 0
    for _ in range(rng.randint(4, 16)):
        if rng.random() < 0.5:
            ts += rng.randint(1, 4)
            ops.append("set")
            args.append([rng.choice(keys), rng.choice(["v1", "v2", "v3", "high", "low", "z"]) + str(ts), ts])
        else:
            ops.append("get")
            args.append([rng.choice(keys), rng.randint(0, ts + 3)])
    return {"ops": ops, "args": args}


TM = mk(981, "time-based-key-value-store", "Time Based Key-Value Store", "Medium", ["design", "hash-table", "binary-search", "string"],
        "", [], "", style="design", function="",
        starter=("class TimeMap:\n\n    def __init__(self):\n        pass\n\n"
                 "    def set(self, key: str, value: str, timestamp: int) -> None:\n        pass\n\n"
                 "    def get(self, key: str, timestamp: int) -> str:\n        pass\n"),
        desc=["Design a key-value store that remembers every value a key has ever had, together with the time it was stored.",
              "<code>TimeMap()</code> creates the store. <code>set(key, value, timestamp)</code> records that <code>key</code> had <code>value</code> at <code>timestamp</code>. <code>get(key, timestamp)</code> returns the value stored for <code>key</code> with the <b>largest</b> timestamp that is <code>&lt;= timestamp</code>, or the empty string <code>\"\"</code> if there is none.",
              "Timestamps passed to <code>set</code> are strictly increasing across the whole sequence of calls. The tests call the methods in order; the first operation constructs the object."],
        examples=[E(ops=["TimeMap", "set", "get", "get", "set", "get", "get"],
                    args=[[], ["foo", "bar", 1], ["foo", 1], ["foo", 3], ["foo", "bar2", 4], ["foo", 4], ["foo", 5]],
                    expected=[None, None, "bar", "bar", None, "bar2", "bar2"],
                    why="get(foo, 3) sees only the value stored at time 1. After time 4, later queries return bar2.")],
        constraints=["1 <= key.length, value.length <= 100", "key and value contain lowercase letters and digits.", "1 <= timestamp <= 10^7", "All timestamps given to set are strictly increasing.", "At most 2 * 10^5 calls to set and get."],
        hints=["A dictionary from key to a list of (timestamp, value) pairs is a good start.",
               "Because set timestamps only increase, each key's list stays sorted by timestamp automatically.",
               "For get, binary search that list (bisect_right on timestamps) for the last entry with timestamp <= the query."],
        edges=[
            {"ops": ["TimeMap", "get"], "args": [[], ["nothing", 5]]},
            {"ops": ["TimeMap", "set", "get", "get"], "args": [[], ["k", "v", 5], ["k", 4], ["k", 5]]},
            {"ops": ["TimeMap", "set", "set", "get", "get", "get"], "args": [[], ["k", "a", 1], ["k", "b", 2], ["k", 1], ["k", 2], ["k", 100]]},
            {"ops": ["TimeMap", "set", "set", "get", "get"], "args": [[], ["x", "1", 1], ["y", "2", 2], ["x", 9], ["y", 1]]},
            {"ops": ["TimeMap", "set", "get"], "args": [[], ["love", "high", 10], ["love", 10000000]]},
        ],
        oracle=tm_oracle, gen=tm_gen, n_random=22,
        solutions=[
            sol("Linear scan of the history", "O(n) per get", "O(n)",
                "Store every (timestamp, value) pair per key and, for get, scan the whole list for the latest entry not after the query time.",
                """
class TimeMap:

    def __init__(self):
        self.data = {}

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.data.setdefault(key, []).append((timestamp, value))

    def get(self, key: str, timestamp: int) -> str:
        best = ''
        for ts, value in self.data.get(key, []):
            if ts <= timestamp:
                best = value
        return best
"""),
            sol("Binary search per key", "O(1) set, O(log n) get", "O(n)",
                "Each key's history is appended in increasing timestamp order, so it is already sorted. bisect_right finds the first timestamp greater than the query; the entry just before it is the answer.",
                """
import bisect


class TimeMap:

    def __init__(self):
        self.times = {}
        self.values = {}

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.times.setdefault(key, []).append(timestamp)
        self.values.setdefault(key, []).append(value)

    def get(self, key: str, timestamp: int) -> str:
        times = self.times.get(key)
        if not times:
            return ''
        i = bisect.bisect_right(times, timestamp)
        return self.values[key][i - 1] if i else ''
"""),
        ])


# ------------------------------------------------------------ 4 Median of Two Sorted Arrays
def median_oracle(nums1, nums2):
    s = sorted(nums1 + nums2)
    n = len(s)
    return float(s[n // 2]) if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def median_gen(rng):
    while True:
        a = sorted(rl(rng, rng.randint(0, 8), -20, 20))
        b = sorted(rl(rng, rng.randint(0, 8), -20, 20))
        if a or b:
            return [a, b]


MEDIAN = mk(4, "median-of-two-sorted-arrays", "Median of Two Sorted Arrays", "Hard", ["array", "binary-search", "divide-and-conquer"],
            "findMedianSortedArrays", ["nums1", "nums2"], "nums1: list[int], nums2: list[int]) -> float",
            desc=["You get two lists <code>nums1</code> and <code>nums2</code>, each already sorted in ascending order (either may be empty, but not both). Imagine merging them into one sorted list and return its <b>median</b>: the middle value if the merged length is odd, or the average of the two middle values if it is even.",
                  "The intended solution runs in O(log(min(m, n))) time, where m and n are the two lengths."],
            examples=[E(args=[[1, 3], [2]], expected=2.0, why="Merged: [1,2,3]; the median is 2."),
                      E(args=[[1, 2], [3, 4]], expected=2.5, why="Merged: [1,2,3,4]; the median is (2 + 3) / 2."),
                      E(args=[[], [5]], expected=5.0)],
            constraints=["0 <= nums1.length, nums2.length <= 1000", "1 <= nums1.length + nums2.length <= 2000", "-10^6 <= nums1[i], nums2[i] <= 10^6", "Both lists are sorted in non-decreasing order."],
            hints=["Merging the two lists and picking the middle costs O(m + n). Can you find the middle without building it?",
                   "Split both lists with a cut so the left parts together contain half of all elements. The split is right when every value on the left is <= every value on the right.",
                   "Binary search the cut position i in the shorter list; the other cut is j = (m + n + 1) // 2 - i. Compare nums1[i-1] with nums2[j] and nums2[j-1] with nums1[i], using -inf/+inf past the ends."],
            edges=[[[], [1]], [[2], []], [[1], [1]], [[1, 1], [1, 1]], [[1, 2, 3], [4, 5, 6]], [[4, 5, 6], [1, 2, 3]], [[1], [2, 3, 4, 5, 6]], [[-1000000, 1000000], [0]], [[0, 0], [0, 0, 0]], [[1, 3, 8], [7, 9, 10, 11]]],
            oracle=median_oracle, gen=median_gen, n_random=24,
            solutions=[
                sol("Merge and pick", "O((m + n) log(m + n))", "O(m + n)",
                    "Concatenate, sort, and read the middle one or two elements.",
                    """
class Solution:
    def findMedianSortedArrays(self, nums1: list[int], nums2: list[int]) -> float:
        merged = sorted(nums1 + nums2)
        n = len(merged)
        if n % 2:
            return float(merged[n // 2])
        return (merged[n // 2 - 1] + merged[n // 2]) / 2
"""),
                sol("Binary search on the partition", "O(log(min(m, n)))", "O(1)",
                    "Choose how many elements i of the shorter list go in the left half; the rest of the left half (j) comes from the other list. The cut is correct when max(left side) <= min(right side). Adjust i by binary search until that holds, then read the median from the four border values.",
                    """
class Solution:
    def findMedianSortedArrays(self, nums1: list[int], nums2: list[int]) -> float:
        a, b = nums1, nums2
        if len(a) > len(b):
            a, b = b, a
        m, n = len(a), len(b)
        half = (m + n + 1) // 2
        lo, hi = 0, m
        inf = float('inf')
        while lo <= hi:
            i = (lo + hi) // 2
            j = half - i
            a_left = a[i - 1] if i > 0 else -inf
            a_right = a[i] if i < m else inf
            b_left = b[j - 1] if j > 0 else -inf
            b_right = b[j] if j < n else inf
            if a_left > b_right:
                hi = i - 1
            elif b_left > a_right:
                lo = i + 1
            else:
                if (m + n) % 2:
                    return float(max(a_left, b_left))
                return (max(a_left, b_left) + min(a_right, b_right)) / 2
        return 0.0
"""),
            ])


# ------------------------------------------------------------ 424 Longest Repeating Character Replacement
def lrcr_oracle(s, k):
    best = 0
    for i in range(len(s)):
        for j in range(i, len(s)):
            sub = s[i:j + 1]
            if len(sub) - max(sub.count(c) for c in set(sub)) <= k:
                best = max(best, len(sub))
    return best


LRCR = mk(424, "longest-repeating-character-replacement", "Longest Repeating Character Replacement", "Medium", ["string", "sliding-window", "hash-table"],
          "characterReplacement", ["s", "k"], "s: str, k: int) -> int",
          desc=["You have a string <code>s</code> of uppercase letters and may change at most <code>k</code> characters to any other uppercase letter. After doing so, what is the length of the longest substring made of a single repeated letter?"],
          examples=[E(args=["ABAB", 2], expected=4, why="Change both A's to B (or both B's to A) to get four equal letters."),
                    E(args=["AABABBA", 1], expected=4, why='Changing one letter turns "AABA" into "AAAA".'),
                    E(args=["AAAA", 0], expected=4)],
          constraints=["1 <= s.length <= 10^5", "s consists of uppercase English letters", "0 <= k <= s.length"],
          hints=["For a window, how many changes do you need to make all its letters equal?",
                 "You keep the most common letter in the window and change the rest: changes = window size - (count of the most common letter).",
                 "Slide a window; expand right always, and shrink from the left while changes > k. Tracking a running 'max count seen' is enough because the answer only grows when that max grows."],
          edges=[["A", 0], ["A", 1], ["AB", 0], ["AB", 1], ["ABC", 1], ["ABC", 3], ["AAAB", 0], ["ABBB", 2], ["ABCDE", 2], ["AABBAABB", 2]],
          oracle=lrcr_oracle, gen=lambda rng: ["".join(rng.choice("ABC") for _ in range(rng.randint(1, 14))), rng.randint(0, 4)], n_random=22,
          solutions=[
              sol("Check every substring", "O(n^2 * 26)", "O(1)",
                  "For every substring count the letters; it is valid when length minus the largest count is at most k.",
                  """
from collections import Counter


class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        best = 0
        for i in range(len(s)):
            count = Counter()
            top = 0
            for j in range(i, len(s)):
                count[s[j]] += 1
                top = max(top, count[s[j]])
                if (j - i + 1) - top <= k:
                    best = max(best, j - i + 1)
        return best
"""),
              sol("Sliding window", "O(n)", "O(26)",
                  "Grow the window to the right, counting letters. If the window needs more than k changes, slide its left edge one step. The window never shrinks in size, only the max-count can let it grow, so a stale max-count does no harm.",
                  """
class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        count = {}
        left = top = 0
        for right, ch in enumerate(s):
            count[ch] = count.get(ch, 0) + 1
            top = max(top, count[ch])
            if (right - left + 1) - top > k:
                count[s[left]] -= 1
                left += 1
        return len(s) - left
"""),
          ])


# ------------------------------------------------------------ 567 Permutation in String
def perm_oracle(s1, s2):
    n = len(s1)
    return any(sorted(s2[i:i + n]) == sorted(s1) for i in range(len(s2) - n + 1))


def perm_gen(rng):
    s1 = "".join(rng.choice("abc") for _ in range(rng.randint(1, 4)))
    s2 = "".join(rng.choice("abcd") for _ in range(rng.randint(1, 12)))
    if rng.random() < 0.5 and len(s2) >= len(s1):
        p = list(s1)
        rng.shuffle(p)
        at = rng.randint(0, len(s2) - len(s1))
        s2 = s2[:at] + "".join(p) + s2[at + len(s1):]
    return [s1, s2]


PERM = mk(567, "permutation-in-string", "Permutation in String", "Medium", ["string", "sliding-window", "two-pointers", "hash-table"],
          "checkInclusion", ["s1", "s2"], "s1: str, s2: str) -> bool",
          desc=["Return <code>True</code> if some contiguous substring of <code>s2</code> is a rearrangement (permutation) of <code>s1</code>, that is, it uses exactly the same letters with the same counts. Otherwise return <code>False</code>."],
          examples=[E(args=["ab", "eidbaooo"], expected=True, why='"ba" at positions 3-4 is a permutation of "ab".'),
                    E(args=["ab", "eidboaoo"], expected=False)],
          constraints=["1 <= s1.length, s2.length <= 10^4", "s1 and s2 consist of lowercase English letters"],
          hints=["A permutation has the same length as s1, so only windows of that exact length in s2 matter.",
                 "Two strings are permutations of each other when their letter counts match.",
                 "Slide the window across s2 updating counts in O(1): add the new letter, remove the one that left, and compare with the target counts."],
          edges=[["a", "a"], ["a", "b"], ["ab", "a"], ["ab", "ab"], ["ab", "ba"], ["aa", "aba"], ["aab", "baa"], ["abc", "ccccbbbbaaaa"], ["abc", "cbabcacab"], ["adc", "dcda"]],
          oracle=perm_oracle, gen=perm_gen, n_random=22,
          solutions=[
              sol("Sort every window", "O(n * k log k)", "O(k)",
                  "For each window of length len(s1) in s2, sort it and compare to the sorted s1.",
                  """
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        n = len(s1)
        target = sorted(s1)
        for i in range(len(s2) - n + 1):
            if sorted(s2[i:i + n]) == target:
                return True
        return False
"""),
              sol("Sliding window of counts", "O(len(s2))", "O(26)",
                  "Keep a 26-slot count array for the current window and for s1. Slide one step at a time (one letter in, one out) and compare the two arrays, which costs a constant 26 operations.",
                  """
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        n = len(s1)
        if n > len(s2):
            return False
        need = [0] * 26
        window = [0] * 26
        for ch in s1:
            need[ord(ch) - 97] += 1
        for i, ch in enumerate(s2):
            window[ord(ch) - 97] += 1
            if i >= n:
                window[ord(s2[i - n]) - 97] -= 1
            if window == need:
                return True
        return False
"""),
          ])


# ------------------------------------------------------------ 76 Minimum Window Substring
def _windows(s, t):
    need = Counter(t)
    found = []
    for i in range(len(s)):
        for j in range(i + len(t), len(s) + 1):
            c = Counter(s[i:j])
            if all(c[ch] >= v for ch, v in need.items()):
                found.append(s[i:j])
                break  # a longer window starting at i can't be shorter
    return found


def mws_oracle(s, t):
    found = _windows(s, t)
    if not found:
        return ""
    shortest = min(len(w) for w in found)
    best = {w for w in found if len(w) == shortest}
    assert len(best) == 1, "ambiguous minimum window"
    return best.pop()


def mws_gen(rng):
    while True:
        s = "".join(rng.choice("ABCa") for _ in range(rng.randint(1, 14)))
        t = "".join(rng.choice("ABCa") for _ in range(rng.randint(1, 4)))
        try:
            mws_oracle(s, t)
            return [s, t]
        except AssertionError:
            pass


MWS = mk(76, "minimum-window-substring", "Minimum Window Substring", "Hard", ["string", "sliding-window", "hash-table"],
         "minWindow", ["s", "t"], "s: str, t: str) -> str",
         desc=["Find the shortest contiguous piece of <code>s</code> that contains every character of <code>t</code>, counting repeats (if <code>t</code> has two 'A's, the piece needs at least two 'A's). Return that piece, or the empty string if no piece qualifies.",
               "The tests only use inputs where the shortest piece is unique. Letters are case sensitive."],
         examples=[E(args=["ADOBECODEBANC", "ABC"], expected="BANC"),
                   E(args=["a", "a"], expected="a"),
                   E(args=["a", "aa"], expected="", why="s only has one 'a', but t needs two.")],
         constraints=["1 <= s.length, t.length <= 10^5", "s and t consist of uppercase and lowercase English letters", "If a valid window exists, the shortest one is unique."],
         hints=["Any window containing t works; you want the smallest. Which windows are worth examining?",
                "Use two pointers. Expand the right end until the window has everything from t; then shrink from the left while it stays valid.",
                "Track how many distinct letters of t are currently fully satisfied (count in window >= needed). When that number equals the number of distinct letters in t, the window is valid."],
         edges=[["A", "B"], ["AB", "B"], ["ab", "A"], ["ab", "b"], ["aa", "aa"], ["abc", "cba"], ["bba", "ab"], ["aaflslflsldkalskaaa", "aaa"], ["abcdef", "fa"]],
         oracle=mws_oracle, gen=mws_gen, n_random=22,
         solutions=[
             sol("Try every start", "O(n^2 * 52)", "O(52)",
                 "For each starting index, extend right until the window covers t, and keep the shortest.",
                 """
from collections import Counter


class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need = Counter(t)
        best = ''
        for i in range(len(s)):
            have = Counter()
            for j in range(i, len(s)):
                have[s[j]] += 1
                if all(have[ch] >= v for ch, v in need.items()):
                    if not best or j - i + 1 < len(best):
                        best = s[i:j + 1]
                    break
        return best
"""),
             sol("Sliding window with a satisfied counter", "O(|s| + |t|)", "O(52)",
                 "Expand right, counting letters. Once every distinct letter of t is satisfied, record the window and shrink from the left as far as it stays satisfied, recording each smaller valid window.",
                 """
from collections import Counter


class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need = Counter(t)
        have = Counter()
        satisfied = 0
        best = (float('inf'), 0, 0)
        left = 0
        for right, ch in enumerate(s):
            have[ch] += 1
            if ch in need and have[ch] == need[ch]:
                satisfied += 1
            while satisfied == len(need):
                if right - left + 1 < best[0]:
                    best = (right - left + 1, left, right)
                out = s[left]
                have[out] -= 1
                if out in need and have[out] < need[out]:
                    satisfied -= 1
                left += 1
        return '' if best[0] == float('inf') else s[best[1]:best[2] + 1]
"""),
         ])


# ------------------------------------------------------------ 239 Sliding Window Maximum
def swm_oracle(nums, k):
    return [max(nums[i:i + k]) for i in range(len(nums) - k + 1)]


def swm_gen(rng):
    n = rng.randint(1, 14)
    return [rl(rng, n, -10, 10), rng.randint(1, n)]


SWM = mk(239, "sliding-window-maximum", "Sliding Window Maximum", "Hard", ["array", "sliding-window", "queue", "monotonic-queue", "heap"],
         "maxSlidingWindow", ["nums", "k"], "nums: list[int], k: int) -> list[int]",
         desc=["A window of size <code>k</code> starts at the left end of <code>nums</code> and moves one position to the right each step until it reaches the end. Return a list with the largest value inside the window at every position.",
               "The result has <code>len(nums) - k + 1</code> entries."],
         examples=[E(args=[[1, 3, -1, -3, 5, 3, 6, 7], 3], expected=[3, 3, 5, 5, 6, 7]),
                   E(args=[[1], 1], expected=[1]),
                   E(args=[[9, 8, 7], 2], expected=[9, 8])],
         constraints=["1 <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4", "1 <= k <= nums.length"],
         hints=["Taking max() of each window costs O(n * k). Windows overlap heavily, so most of that work repeats.",
                "A value that is smaller than a newer value to its right can never be a window maximum again. Such values can be discarded.",
                "Keep a deque of indices whose values are decreasing. Pop from the back while the new value is larger, pop from the front when the index leaves the window; the front is the current maximum."],
         edges=[[[5], 1], [[1, 2, 3], 3], [[3, 2, 1], 1], [[1, 1, 1, 1], 2], [[4, -2], 2], [[1, 3, 1, 2, 0, 5], 3], [[-7, -8, -9, -6], 2], [[10000, -10000, 10000], 2]],
         oracle=swm_oracle, gen=swm_gen, n_random=22,
         solutions=[
             sol("Max of every window", "O(n * k)", "O(1) extra",
                 "Compute max over each window slice directly.",
                 """
class Solution:
    def maxSlidingWindow(self, nums: list[int], k: int) -> list[int]:
        return [max(nums[i:i + k]) for i in range(len(nums) - k + 1)]
"""),
             sol("Monotonic deque", "O(n)", "O(k)",
                 "Hold indices in a deque so that their values decrease from front to back. The front is always the maximum of the current window. Each index enters and leaves the deque once.",
                 """
from collections import deque


class Solution:
    def maxSlidingWindow(self, nums: list[int], k: int) -> list[int]:
        dq = deque()
        result = []
        for i, x in enumerate(nums):
            while dq and nums[dq[-1]] <= x:
                dq.pop()
            dq.append(i)
            if dq[0] <= i - k:
                dq.popleft()
            if i >= k - 1:
                result.append(nums[dq[0]])
        return result
"""),
         ])


# ------------------------------------------------------------ 75 Sort Colors
SC = mk(75, "sort-colors", "Sort Colors", "Medium", ["array", "two-pointers", "sorting"],
        "sortColors", ["nums"], "nums: list[int]) -> None",
        check_fn=lambda args, expected: "nums == %s" % sorted(args[0]),
        desc=["<code>nums</code> contains only the values 0, 1 and 2 (think of them as red, white and blue). Rearrange the list <b>in place</b> so all 0s come first, then all 1s, then all 2s. Do not use a library sort.",
              "The function returns nothing; the judge inspects <code>nums</code> afterwards. Try to do it in a single pass with O(1) extra space."],
        examples=[E(args=[[2, 0, 2, 1, 1, 0]], expected=None, out="nums = [0,0,1,1,2,2]"),
                  E(args=[[2, 0, 1]], expected=None, out="nums = [0,1,2]")],
        constraints=["1 <= nums.length <= 300", "nums[i] is 0, 1 or 2"],
        hints=["Counting how many 0s, 1s and 2s there are and rewriting the list works, but needs two passes.",
               "Keep three regions: 0s on the left, 2s on the right, and an unknown middle. A pointer scans the middle.",
               "Dutch national flag: swap a 0 into the left region, a 2 into the right region (do not advance the scan pointer after a swap with the right), and just step over 1s."],
        edges=[[[0]], [[2]], [[1, 1, 1]], [[2, 2, 0, 0]], [[0, 1, 2]], [[2, 1, 0]], [[1, 0]], [[0, 2, 0, 2, 1]]],
        oracle=lambda nums: None, gen=lambda rng: [rl(rng, rng.randint(1, 14), 0, 2)], n_random=22,
        solutions=[
            sol("Count and overwrite", "O(n)", "O(1)",
                "Count each colour in one pass, then write the right number of 0s, 1s and 2s back. Two passes, but very simple.",
                """
class Solution:
    def sortColors(self, nums: list[int]) -> None:
        counts = [0, 0, 0]
        for x in nums:
            counts[x] += 1
        i = 0
        for color in range(3):
            for _ in range(counts[color]):
                nums[i] = color
                i += 1
"""),
            sol("Dutch national flag (one pass)", "O(n)", "O(1)",
                "lo marks the end of the 0 region, hi the start of the 2 region, and i scans. A 0 is swapped to lo, a 2 is swapped to hi (and re-examined, since the value that arrives is unknown), a 1 is skipped.",
                """
class Solution:
    def sortColors(self, nums: list[int]) -> None:
        lo, i, hi = 0, 0, len(nums) - 1
        while i <= hi:
            if nums[i] == 0:
                nums[lo], nums[i] = nums[i], nums[lo]
                lo += 1
                i += 1
            elif nums[i] == 2:
                nums[hi], nums[i] = nums[i], nums[hi]
                hi -= 1
            else:
                i += 1
"""),
        ])


# ------------------------------------------------------------ 283 Move Zeroes
MZ = mk(283, "move-zeroes", "Move Zeroes", "Easy", ["array", "two-pointers"],
        "moveZeroes", ["nums"], "nums: list[int]) -> None",
        check_fn=lambda args, expected: "nums == %s" % ([x for x in args[0] if x != 0] + [0] * args[0].count(0)),
        desc=["Move every <code>0</code> in <code>nums</code> to the end of the list <b>in place</b>, keeping the relative order of the non-zero values. Nothing is returned; the judge inspects <code>nums</code> after the call.",
              "Do not make a second list as your answer. Try to minimise the number of writes."],
        examples=[E(args=[[0, 1, 0, 3, 12]], expected=None, out="nums = [1,3,12,0,0]"),
                  E(args=[[0]], expected=None, out="nums = [0]")],
        constraints=["1 <= nums.length <= 10^4", "-2^31 <= nums[i] <= 2^31 - 1"],
        hints=["If you could use a new list, you would copy the non-zeros and pad with zeros. How can you do that within the same list?",
               "Keep a write index for the next non-zero value. Scan the list and copy each non-zero to the write index.",
               "After the scan, fill everything from the write index to the end with zeros. Or swap instead of copy so no second pass is needed."],
        edges=[[[1]], [[0, 0, 0]], [[1, 2, 3]], [[0, 0, 1]], [[1, 0, 0]], [[-1, 0, -2, 0, 3]], [[2147483647, 0, -2147483648]]],
        oracle=lambda nums: None, gen=lambda rng: [rl(rng, rng.randint(1, 14), -3, 3)], n_random=22,
        solutions=[
            sol("Copy non-zeros then fill zeros", "O(n)", "O(1)",
                "Compact the non-zero values to the front with a write pointer, then overwrite the tail with zeros.",
                """
class Solution:
    def moveZeroes(self, nums: list[int]) -> None:
        write = 0
        for x in nums:
            if x != 0:
                nums[write] = x
                write += 1
        for i in range(write, len(nums)):
            nums[i] = 0
"""),
            sol("Single pass with swaps", "O(n)", "O(1)",
                "Keep a pointer to the first zero slot. Whenever the scan finds a non-zero value, swap it with that slot and advance the slot pointer. The region before the pointer is always non-zero, so order is kept.",
                """
class Solution:
    def moveZeroes(self, nums: list[int]) -> None:
        slot = 0
        for i in range(len(nums)):
            if nums[i] != 0:
                nums[slot], nums[i] = nums[i], nums[slot]
                slot += 1
"""),
        ])


# ------------------------------------------------------------ 169 Majority Element
def maj_oracle(nums):
    for v in set(nums):
        if nums.count(v) > len(nums) // 2:
            return v
    raise AssertionError("no majority")


def maj_gen(rng):
    n = rng.randint(1, 15)
    major = rng.randint(-5, 5)
    nums = [major] * (n // 2 + 1) + rl(rng, n - (n // 2 + 1), -5, 5)
    rng.shuffle(nums)
    maj_oracle(nums)
    return [nums]


MAJ = mk(169, "majority-element", "Majority Element", "Easy", ["array", "hash-table", "divide-and-conquer", "sorting", "counting"],
         "majorityElement", ["nums"], "nums: list[int]) -> int",
         desc=["Return the <b>majority element</b> of <code>nums</code>: the value that appears more than <code>n / 2</code> times, where <code>n</code> is the list length. The input always has one.",
               "A solution in linear time and constant extra space exists."],
         examples=[E(args=[[3, 2, 3]], expected=3),
                   E(args=[[2, 2, 1, 1, 1, 2, 2]], expected=2),
                   E(args=[[8]], expected=8)],
         constraints=["n == nums.length", "1 <= n <= 5 * 10^4", "-10^9 <= nums[i] <= 10^9", "A majority element always exists."],
         hints=["A dictionary of counts finds it, using O(n) memory.",
                "If a value occurs more than half the time, then after sorting it must sit at the middle index.",
                "Boyer-Moore voting: keep a candidate and a counter; +1 for the same value, -1 for a different one, and replace the candidate when the counter hits 0."],
         edges=[[[1]], [[5, 5]], [[1, 2, 1]], [[-1, -1, 2, 2, -1]], [[1000000000, -1000000000, 1000000000]], [[7, 7, 7, 7]], [[1, 2, 3, 3, 3]]],
         oracle=maj_oracle, gen=maj_gen, n_random=22,
         solutions=[
             sol("Sort and take the middle", "O(n log n)", "O(n)",
                 "A value occupying more than half the positions covers the middle index of the sorted list.",
                 """
class Solution:
    def majorityElement(self, nums: list[int]) -> int:
        return sorted(nums)[len(nums) // 2]
"""),
             sol("Boyer-Moore voting", "O(n)", "O(1)",
                 "Pair off different values: each non-majority value cancels one majority value. Because the majority is more than half, it survives. The counter tracks how many uncancelled copies of the candidate remain.",
                 """
class Solution:
    def majorityElement(self, nums: list[int]) -> int:
        candidate, count = None, 0
        for x in nums:
            if count == 0:
                candidate = x
            count += 1 if x == candidate else -1
        return candidate
"""),
         ])


# ------------------------------------------------------------ 189 Rotate Array
def rot_check(args, expected):
    nums, k = args
    r = k % len(nums)
    return "nums == %s" % (nums[-r:] + nums[:-r] if r else nums)


def rot_arr_gen(rng):
    n = rng.randint(1, 10)
    return [rl(rng, n, -9, 9), rng.randint(0, rng.choice([n, 3 * n, 1000]))]


ROTARR = mk(189, "rotate-array", "Rotate Array", "Medium", ["array", "math", "two-pointers"],
            "rotate", ["nums", "k"], "nums: list[int], k: int) -> None",
            check_fn=rot_check,
            desc=["Rotate <code>nums</code> to the <b>right</b> by <code>k</code> positions, <b>in place</b>: the last <code>k</code> elements move to the front, in the same order. <code>k</code> can be larger than the list length. Nothing is returned; the judge inspects <code>nums</code> afterwards.",
                  "There are several ways; try for O(1) extra space."],
            examples=[E(args=[[1, 2, 3, 4, 5, 6, 7], 3], expected=None, out="nums = [5,6,7,1,2,3,4]"),
                      E(args=[[-1, -100, 3, 99], 2], expected=None, out="nums = [3,99,-1,-100]")],
            constraints=["1 <= nums.length <= 10^5", "-2^31 <= nums[i] <= 2^31 - 1", "0 <= k <= 10^5"],
            hints=["Rotating by k and by k % n give the same result, so reduce k first.",
                   "A copy of the list lets you place element i at (i + k) % n. That works with O(n) space.",
                   "For O(1) space: reverse the whole list, then reverse the first k elements and the remaining n - k elements separately."],
            edges=[[[1], 0], [[1], 5], [[1, 2], 1], [[1, 2], 2], [[1, 2], 3], [[1, 2, 3], 0], [[1, 2, 3, 4, 5, 6], 4], [[1, 2, 3, 4, 5, 6], 100000]],
            oracle=lambda nums, k: None, gen=rot_arr_gen, n_random=22,
            solutions=[
                sol("Extra array", "O(n)", "O(n)",
                    "Build the rotated order using index arithmetic: element i belongs at (i + k) % n. Then copy it back.",
                    """
class Solution:
    def rotate(self, nums: list[int], k: int) -> None:
        n = len(nums)
        out = [0] * n
        for i, x in enumerate(nums):
            out[(i + k) % n] = x
        nums[:] = out
"""),
                sol("Three reversals", "O(n)", "O(1)",
                    "Reversing everything puts the last k elements first but backwards; reversing the first k and the rest individually restores their order.",
                    """
class Solution:
    def rotate(self, nums: list[int], k: int) -> None:
        n = len(nums)
        k %= n

        def reverse(lo, hi):
            while lo < hi:
                nums[lo], nums[hi] = nums[hi], nums[lo]
                lo += 1
                hi -= 1

        reverse(0, n - 1)
        reverse(0, k - 1)
        reverse(k, n - 1)
"""),
            ])


# ------------------------------------------------------------ 66 Plus One
def p1_oracle(digits):
    return [int(c) for c in str(int("".join(map(str, digits))) + 1)]


def p1_gen(rng):
    n = rng.randint(1, 8)
    digits = [rng.choice([9, 9, rng.randint(0, 9)]) for _ in range(n)]
    if n > 1 and digits[0] == 0:
        digits[0] = rng.randint(1, 9)
    return [digits]


P1 = mk(66, "plus-one", "Plus One", "Easy", ["array", "math"],
        "plusOne", ["digits"], "digits: list[int]) -> list[int]",
        desc=["A non-negative integer is stored as a list of its decimal digits, most significant digit first. The number has no leading zeros (except the number 0 itself, stored as <code>[0]</code>). Add one to the number and return the digits of the result."],
        examples=[E(args=[[1, 2, 3]], expected=[1, 2, 4]),
                  E(args=[[4, 3, 2, 9]], expected=[4, 3, 3, 0], why="The last digit carries over into the next one."),
                  E(args=[[9, 9]], expected=[1, 0, 0], why="The carry creates a new leading digit.")],
        constraints=["1 <= digits.length <= 100", "0 <= digits[i] <= 9", "digits has no leading zeros unless it is exactly [0]."],
        hints=["Adding one only affects the trailing 9s and the digit just before them.",
               "Walk from the right: a 9 becomes 0 and the carry continues; any other digit just gets +1 and you can stop.",
               "If you fall off the left end, every digit was 9, so the answer is a 1 followed by zeros."],
        edges=[[[0]], [[9]], [[1, 9]], [[9, 9, 9]], [[1, 0, 0]], [[8, 9, 9]], [[1] + [0] * 99], [[9] * 100]],
        oracle=p1_oracle, gen=p1_gen, n_random=22,
        solutions=[
            sol("Convert to an integer and back", "O(n)", "O(n)",
                "Python integers are unbounded, so join the digits, add one, and split the string again. It is short, but avoids the point of the exercise.",
                """
class Solution:
    def plusOne(self, digits: list[int]) -> list[int]:
        value = int(''.join(map(str, digits))) + 1
        return [int(c) for c in str(value)]
"""),
            sol("Carry from the right", "O(n)", "O(1) extra",
                "Scan from the last digit. Turn 9s into 0s; the first digit that is not 9 is incremented and you return right away. If every digit was a 9, prepend a 1.",
                """
class Solution:
    def plusOne(self, digits: list[int]) -> list[int]:
        for i in range(len(digits) - 1, -1, -1):
            if digits[i] < 9:
                digits[i] += 1
                return digits
            digits[i] = 0
        return [1] + digits
"""),
        ])


# ------------------------------------------------------------ 88 Merge Sorted Array
def msa_check(args, expected):
    nums1, m, nums2, n = args
    return "nums1 == %s" % sorted(nums1[:m] + nums2[:n])


def msa_gen(rng):
    while True:
        m, n = rng.randint(0, 7), rng.randint(0, 7)
        if m + n:
            break
    a = sorted(rl(rng, m, -9, 9))
    b = sorted(rl(rng, n, -9, 9))
    return [a + [0] * n, m, b, n]


MSA = mk(88, "merge-sorted-array", "Merge Sorted Array", "Easy", ["array", "two-pointers", "sorting"],
         "merge", ["nums1", "m", "nums2", "n"], "nums1: list[int], m: int, nums2: list[int], n: int) -> None",
         check_fn=msa_check,
         desc=["<code>nums1</code> has length <code>m + n</code>. Its first <code>m</code> entries are a sorted list; the last <code>n</code> entries are placeholder zeros reserved for the merge. <code>nums2</code> is a sorted list of length <code>n</code>.",
               "Merge <code>nums2</code> into <code>nums1</code> <b>in place</b> so that <code>nums1</code> ends up fully sorted. Nothing is returned; the judge inspects <code>nums1</code> afterwards."],
         examples=[E(args=[[1, 2, 3, 0, 0, 0], 3, [2, 5, 6], 3], expected=None, out="nums1 = [1,2,2,3,5,6]"),
                   E(args=[[1], 1, [], 0], expected=None, out="nums1 = [1]"),
                   E(args=[[0], 0, [1], 1], expected=None, out="nums1 = [1]")],
         constraints=["nums1.length == m + n", "nums2.length == n", "0 <= m, n <= 200", "1 <= m + n <= 200", "-10^9 <= nums1[i], nums2[j] <= 10^9", "Both input parts are sorted in non-decreasing order."],
         hints=["Merging from the front would overwrite values in nums1 that you still need.",
                "The free space is at the back of nums1. Which end of the merged result can you fill first without clobbering anything?",
                "Use three pointers: the last real element of nums1, the last of nums2, and the write position at the very end. Place the larger of the two each time, moving backwards."],
         edges=[[[0], 0, [5], 1], [[5], 1, [], 0], [[1, 2, 3, 0, 0, 0], 3, [4, 5, 6], 3], [[4, 5, 6, 0, 0, 0], 3, [1, 2, 3], 3], [[2, 0], 1, [1], 1], [[1, 1, 1, 0, 0], 3, [1, 1], 2], [[-3, 0, 0, 0], 1, [-5, -4, 9], 3]],
         oracle=lambda nums1, m, nums2, n: None, gen=msa_gen, n_random=22,
         solutions=[
             sol("Copy and sort", "O((m + n) log(m + n))", "O(1) extra",
                 "Write nums2 into the free tail of nums1 and sort the whole list.",
                 """
class Solution:
    def merge(self, nums1: list[int], m: int, nums2: list[int], n: int) -> None:
        nums1[m:m + n] = nums2[:n]
        nums1.sort()
"""),
             sol("Merge from the back", "O(m + n)", "O(1)",
                 "Fill nums1 from its last slot backwards, each time taking the larger of the two remaining tails. Positions not yet read in nums1 are never overwritten before they are used.",
                 """
class Solution:
    def merge(self, nums1: list[int], m: int, nums2: list[int], n: int) -> None:
        i, j, k = m - 1, n - 1, m + n - 1
        while j >= 0:
            if i >= 0 and nums1[i] > nums2[j]:
                nums1[k] = nums1[i]
                i -= 1
            else:
                nums1[k] = nums2[j]
                j -= 1
            k -= 1
"""),
         ])


# ------------------------------------------------------------ 27 Remove Element
def re_check(args, expected):
    nums, val = args
    return "sorted(nums[:result]) == %s" % sorted(x for x in nums if x != val)


RE = mk(27, "remove-element", "Remove Element", "Easy", ["array", "two-pointers"],
        "removeElement", ["nums", "val"], "nums: list[int], val: int) -> int",
        check_fn=re_check,
        desc=["Delete every occurrence of <code>val</code> from <code>nums</code> <b>in place</b>. Let <code>k</code> be how many elements are left. Put those <code>k</code> elements in the first <code>k</code> slots of <code>nums</code> (their order may change) and return <code>k</code>. Whatever sits beyond index <code>k</code> is ignored.",
              "The judge verifies the returned <code>k</code> and that <code>nums[:k]</code> contains exactly the elements that were not equal to <code>val</code>."],
        examples=[E(args=[[3, 2, 2, 3], 3], expected=2, out="2, nums = [2,2,_,_]"),
                  E(args=[[0, 1, 2, 2, 3, 0, 4, 2], 2], expected=5, out="5, nums = [0,1,4,0,3,_,_,_] (any order of the first five)")],
        constraints=["0 <= nums.length <= 100", "0 <= nums[i] <= 50", "0 <= val <= 100"],
        hints=["Building a new list is easy, but the goal is to reuse nums.",
               "Keep a write index k. Scan the list; whenever a value is not val, store it at nums[k] and increase k.",
               "If val is rare, you can instead overwrite a found val with the last element and shrink the length, doing fewer writes."],
        edges=[[[], 1], [[1], 1], [[1], 2], [[2, 2, 2], 2], [[1, 2, 3], 4], [[4, 4, 1, 4], 4], [[1, 4, 4, 4], 4]],
        oracle=lambda nums, val: sum(1 for x in nums if x != val),
        gen=lambda rng: [rl(rng, rng.randint(0, 14), 0, 6), rng.randint(0, 7)], n_random=22,
        solutions=[
            sol("Rebuild with a filter", "O(n)", "O(n)",
                "Collect the values not equal to val and copy them into the front of nums.",
                """
class Solution:
    def removeElement(self, nums: list[int], val: int) -> int:
        keep = [x for x in nums if x != val]
        nums[:len(keep)] = keep
        return len(keep)
"""),
            sol("Two pointers", "O(n)", "O(1)",
                "A write index k marks the next free slot. Each non-val value met during the scan is written at k.",
                """
class Solution:
    def removeElement(self, nums: list[int], val: int) -> int:
        k = 0
        for x in nums:
            if x != val:
                nums[k] = x
                k += 1
        return k
"""),
        ])


# ------------------------------------------------------------ 560 Subarray Sum Equals K
def sse_oracle(nums, k):
    return sum(1 for i in range(len(nums)) for j in range(i, len(nums)) if sum(nums[i:j + 1]) == k)


SSE = mk(560, "subarray-sum-equals-k", "Subarray Sum Equals K", "Medium", ["array", "hash-table", "prefix-sum"],
         "subarraySum", ["nums", "k"], "nums: list[int], k: int) -> int",
         desc=["Count the contiguous, non-empty subarrays of <code>nums</code> whose elements add up to exactly <code>k</code>. Values can be negative or zero, so two different subarrays may well have the same sum."],
         examples=[E(args=[[1, 1, 1], 2], expected=2, why="The pairs at positions (0,1) and (1,2) both sum to 2."),
                   E(args=[[1, 2, 3], 3], expected=2, why="[1,2] and [3]."),
                   E(args=[[1, -1, 0], 0], expected=3)],
         constraints=["1 <= nums.length <= 2 * 10^4", "-1000 <= nums[i] <= 1000", "-10^7 <= k <= 10^7"],
         hints=["Checking every start and end is O(n^2) (or O(n^3) if you re-sum each time). Prefix sums remove the inner summing.",
                "Let P[j] be the sum of the first j elements. A subarray (i, j] sums to k exactly when P[j] - P[i] = k.",
                "While scanning, keep a dictionary of how many times each prefix sum has occurred. At each position add the count of (current prefix - k) to the answer."],
         edges=[[[1], 1], [[1], 0], [[0, 0, 0], 0], [[0, 0, 0], 1], [[-1, -1, 1], 0], [[3, 4, 7, 2, -3, 1, 4, 2], 7], [[1, -1, 1, -1], 0], [[1000, -1000, 1000], 1000]],
         oracle=sse_oracle, gen=lambda rng: [rl(rng, rng.randint(1, 14), -4, 4), rng.randint(-6, 6)], n_random=22,
         solutions=[
             sol("Prefix sums, all pairs", "O(n^2)", "O(n)",
                 "Compute prefix sums, then compare every pair (i, j) with i < j: the subarray counts if prefix[j] - prefix[i] == k.",
                 """
class Solution:
    def subarraySum(self, nums: list[int], k: int) -> int:
        prefix = [0]
        for x in nums:
            prefix.append(prefix[-1] + x)
        count = 0
        for j in range(1, len(prefix)):
            for i in range(j):
                if prefix[j] - prefix[i] == k:
                    count += 1
        return count
"""),
             sol("Prefix sums with a hash map", "O(n)", "O(n)",
                 "Walk once, keeping the running sum and a count of each earlier prefix sum (the empty prefix 0 counts once). The number of subarrays ending here with sum k equals how many earlier prefixes equal running - k.",
                 """
from collections import defaultdict


class Solution:
    def subarraySum(self, nums: list[int], k: int) -> int:
        seen = defaultdict(int)
        seen[0] = 1
        running = count = 0
        for x in nums:
            running += x
            count += seen[running - k]
            seen[running] += 1
        return count
"""),
         ])


PROBLEMS = [TOPK, LCS, SUDOKU, TS2, RAIN, GP, DT, FLEET, HIST, RPN, M2D, KOKO, FINDMIN, SRCH, TM, MEDIAN, LRCR, PERM, MWS, SWM,
            SC, MZ, MAJ, ROTARR, P1, MSA, RE, SSE]
