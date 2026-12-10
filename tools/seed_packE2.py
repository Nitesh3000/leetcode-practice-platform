"""Seed pack E2: binary search/matrix, sliding windows, strings, trees, tries, design and hard array problems.

Every expected value comes from an independent brute-force oracle written in this file (never from the reference
solutions). Build only this pack with:  python3 tools/seed_packE2.py
"""
import itertools
import os
import re
import sys
from collections import Counter, deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from seedlib import E, LEETCODE, SEED_DIR, sol, write_problem  # noqa: E402

TN = ("# Definition for a binary tree node (provided by the judge):\n"
      "# class TreeNode:\n#     def __init__(self, val=0, left=None, right=None):\n#         self.val = val\n"
      "#         self.left = left\n#         self.right = right\n")
TREE_NOTE = ("A tree is written as a level-order list in which <code>null</code> marks a missing child "
             "(for example <code>[1,null,2]</code>); the judge turns it into real <code>TreeNode</code> objects for you.")


def prob(num, title, diff, tags, fn, params, **kw):
    slug_title = re.sub(r"[^a-z0-9]+", "-", title.lower().replace("'", "")).strip("-")
    slug = "%04d-%s" % (num, slug_title)
    d = dict(slug=slug, number=num, title=title, difficulty=diff, tags=tags, url=LEETCODE % slug_title,
             style=kw.pop("style", "solution"), function=fn, params=params)
    d.update(kw)
    return d


# ------------------------------------------------------------ tree helpers (test side only)
class N:
    __slots__ = ("v", "l", "r")

    def __init__(self, v):
        self.v, self.l, self.r = v, None, None


def tb(arr):
    """level-order list -> N tree (independent of the judge's builder)."""
    if not arr or arr[0] is None:
        return None
    root = N(arr[0])
    q, i = deque([root]), 1
    while q and i < len(arr):
        n = q.popleft()
        if i < len(arr) and arr[i] is not None:
            n.l = N(arr[i])
            q.append(n.l)
        i += 1
        if i < len(arr) and arr[i] is not None:
            n.r = N(arr[i])
            q.append(n.r)
        i += 1
    return root


def ts(root):
    if root is None:
        return []
    out, q = [], deque([root])
    while q:
        n = q.popleft()
        if n is None:
            out.append(None)
        else:
            out.append(n.v)
            q.append(n.l)
            q.append(n.r)
    while out and out[-1] is None:
        out.pop()
    return out


def rand_tree(rng, n, lo, hi, distinct=False, skew=0.0):
    """Random tree with n nodes as a level-order list. skew > 0 makes deep, stringy trees."""
    vals = rng.sample(range(lo, hi + 1), n) if distinct else [rng.randint(lo, hi) for _ in range(n)]
    root = N(vals[0])
    slots = [(root, 0), (root, 1)]
    for v in vals[1:]:
        if skew and rng.random() < skew:
            idx = len(slots) - 1 - rng.randrange(min(2, len(slots)))
        else:
            idx = rng.randrange(len(slots))
        node, side = slots.pop(idx)
        child = N(v)
        if side == 0:
            node.l = child
        else:
            node.r = child
        slots.append((child, 0))
        slots.append((child, 1))
    return ts(root)


def levels(root):
    out, cur = [], [root] if root else []
    while cur:
        out.append([x.v for x in cur])
        cur = [c for x in cur for c in (x.l, x.r) if c]
    return out


def sub_of(sq, seq):
    it = iter(seq)
    return all(x in it for x in sq)


# ======================================================= 81 Search in Rotated Sorted Array II
def rs2_oracle(nums, target):
    return target in nums


def rs2_gen(rng):
    n = rng.randint(1, 10)
    a = sorted(rng.randint(0, 6) for _ in range(n))
    r = rng.randrange(n)
    return [a[r:] + a[:r], rng.randint(-1, 7)]


RS2 = prob(
    81, "Search in Rotated Sorted Array II", "Medium", ["array", "binary-search"], "search", ["nums", "target"],
    desc=["A non-decreasing array (it may contain repeated values) was rotated left by some unknown number of positions, so for example <code>[0,1,2,4,4,4,7]</code> could now look like <code>[4,4,7,0,1,2,4]</code>.",
          "Given the rotated array <code>nums</code> and an integer <code>target</code>, return <code>true</code> if the target occurs in the array and <code>false</code> otherwise. Try to do fewer comparisons than a plain scan whenever the data allows it."],
    examples=[
        E(args=[[2, 5, 6, 0, 0, 1, 2], 0], expected=True),
        E(args=[[2, 5, 6, 0, 0, 1, 2], 3], expected=False),
        E(args=[[1, 0, 1, 1, 1], 0], expected=True, why="Duplicates hide which half is sorted, so the search sometimes has to step inward one element at a time."),
    ],
    constraints=["1 <= nums.length <= 5000", "-10^4 <= nums[i], target <= 10^4", "nums is a non-decreasing array that has been rotated."],
    hints=["Without duplicates you would compare nums[mid] with nums[lo] to learn which half is sorted. What breaks when nums[lo] == nums[mid]?",
           "If nums[lo], nums[mid] and nums[hi] are all equal you cannot tell which side is sorted. You can safely discard both ends.",
           "Otherwise one half is sorted: check whether the target lies inside the sorted half's range and move lo/hi accordingly."],
    starter="class Solution:\n    def search(self, nums: List[int], target: int) -> bool:\n        pass\n",
    edges=[[[1], 0], [[1], 1], [[1, 0, 1, 1, 1], 0], [[1, 1, 1, 1, 1, 1, 3, 1, 1], 3], [[3, 1], 1], [[1, 3, 1, 1, 1], 3], [[1, 1, 1], 2]],
    oracle=rs2_oracle, gen=rs2_gen, n_random=22,
    solutions=[
        sol("Linear scan", "O(n)", "O(1)", "Just look at every element. This is always correct, and the binary search below degrades to the same cost when most values are equal.",
            """
class Solution:
    def search(self, nums: List[int], target: int) -> bool:
        for x in nums:
            if x == target:
                return True
        return False
"""),
        sol("Binary search with duplicate shrinking", "O(log n) average, O(n) worst", "O(1)",
            "Binary search as usual, but when the two ends and the middle are equal we cannot decide which half is sorted, so we drop both ends. Otherwise determine the sorted half and test whether the target is inside its range.",
            """
class Solution:
    def search(self, nums: List[int], target: int) -> bool:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return True
            if nums[lo] == nums[mid] == nums[hi]:
                lo += 1
                hi -= 1
            elif nums[lo] <= nums[mid]:
                if nums[lo] <= target < nums[mid]:
                    hi = mid - 1
                else:
                    lo = mid + 1
            else:
                if nums[mid] < target <= nums[hi]:
                    lo = mid + 1
                else:
                    hi = mid - 1
        return False
"""),
    ],
)


# ======================================================= 240 Search a 2D Matrix II
def sm2_oracle(matrix, target):
    return any(target in row for row in matrix)


def sm2_gen(rng):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    g = [[0] * n for _ in range(m)]
    for i in range(m):
        for j in range(n):
            up = g[i - 1][j] if i else -10 ** 9
            left = g[i][j - 1] if j else -10 ** 9
            base = max(up, left)
            g[i][j] = rng.randint(-4, 4) if base == -10 ** 9 else base + rng.randint(0, 3)
    hi = g[-1][-1]
    return [g, rng.randint(g[0][0] - 2, hi + 2)]


SM2 = prob(
    240, "Search a 2D Matrix II", "Medium", ["array", "binary-search", "divide-and-conquer", "matrix"], "searchMatrix", ["matrix", "target"],
    desc=["You get an <code>m x n</code> grid of integers where every row is sorted left to right in non-decreasing order and every column is sorted top to bottom in non-decreasing order. Note that the first value of a row is <i>not</i> required to exceed the last value of the row above.",
          "Return <code>true</code> if <code>target</code> appears anywhere in the grid, otherwise <code>false</code>."],
    examples=[
        E(args=[[[1, 4, 7, 11, 15], [2, 5, 8, 12, 19], [3, 6, 9, 16, 22], [10, 13, 14, 17, 24], [18, 21, 23, 26, 30]], 5], expected=True),
        E(args=[[[1, 4, 7, 11, 15], [2, 5, 8, 12, 19], [3, 6, 9, 16, 22], [10, 13, 14, 17, 24], [18, 21, 23, 26, 30]], 20], expected=False),
    ],
    constraints=["1 <= m, n <= 300", "-10^9 <= matrix[i][j], target <= 10^9", "Rows and columns are each sorted in non-decreasing order."],
    hints=["Binary searching the whole grid as one flat list does not work here. Why not?",
           "Binary search each row separately: that already gives O(m log n).",
           "Start at the top-right corner. If the value is too big, the whole column below it is too big: move left. If it is too small, the whole row to its left is too small: move down."],
    starter="class Solution:\n    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:\n        pass\n",
    edges=[[[[5]], 5], [[[5]], 4], [[[1, 2, 3]], 3], [[[1], [2], [3]], 0], [[[1, 1], [1, 1]], 1], [[[1, 3], [2, 4]], 5]],
    oracle=sm2_oracle, gen=sm2_gen, n_random=22,
    solutions=[
        sol("Binary search every row", "O(m log n)", "O(1)", "Rows are sorted, so run a binary search in each row.",
            """
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        for row in matrix:
            i = bisect_left(row, target)
            if i < len(row) and row[i] == target:
                return True
        return False
"""),
        sol("Staircase walk from the top-right", "O(m + n)", "O(1)",
            "At the top-right corner a value larger than target rules out its column, a smaller one rules out its row. Every step discards a full row or column.",
            """
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        r, c = 0, len(matrix[0]) - 1
        while r < len(matrix) and c >= 0:
            v = matrix[r][c]
            if v == target:
                return True
            if v > target:
                c -= 1
            else:
                r += 1
        return False
"""),
    ],
)


# ======================================================= 658 Find K Closest Elements
def kc_oracle(arr, k, x):
    return sorted(sorted(arr, key=lambda v: (abs(v - x), v))[:k])


def kc_gen(rng):
    n = rng.randint(1, 12)
    arr = sorted(rng.randint(-8, 8) for _ in range(n))
    return [arr, rng.randint(1, n), rng.randint(-10, 10)]


KCLOSE = prob(
    658, "Find K Closest Elements", "Medium", ["array", "two-pointers", "binary-search", "sliding-window", "sort"], "findClosestElements", ["arr", "k", "x"],
    desc=["<code>arr</code> is sorted in ascending order. Return the <code>k</code> elements that are nearest to the value <code>x</code>, in ascending order.",
          "Element <code>a</code> is nearer than element <code>b</code> when <code>|a - x| &lt; |b - x|</code>, or when the distances are equal and <code>a &lt; b</code>."],
    examples=[
        E(args=[[1, 2, 3, 4, 5], 4, 3], expected=[1, 2, 3, 4]),
        E(args=[[1, 2, 3, 4, 5], 4, -1], expected=[1, 2, 3, 4]),
        E(args=[[1, 1, 2, 4, 4, 4, 5], 3, 4], expected=[4, 4, 4]),
    ],
    constraints=["1 <= k <= arr.length <= 10^4", "arr is sorted in ascending order", "-10^4 <= arr[i], x <= 10^4"],
    hints=["Sorting all elements by (distance to x, value) and taking the first k works. Can you avoid the sort?",
           "Because arr is sorted, the answer is always a contiguous window of length k. You only need its starting index, between 0 and n - k.",
           "Binary search the start index: compare x - arr[mid] with arr[mid + k] - x to decide whether the window should slide right."],
    starter="class Solution:\n    def findClosestElements(self, arr: List[int], k: int, x: int) -> List[int]:\n        pass\n",
    edges=[[[1], 1, 5], [[1, 2, 3, 4, 5], 5, 3], [[1, 3], 1, 2], [[1, 3], 1, 1], [[0, 0, 1, 2, 3, 3, 4, 7, 7, 8], 3, 5], [[1, 1, 1, 10, 10, 10], 1, 9]],
    oracle=kc_oracle, gen=kc_gen, n_random=22,
    solutions=[
        sol("Sort by distance", "O(n log n)", "O(n)", "Sort by (distance to x, value), keep the first k and sort them back into ascending order.",
            """
class Solution:
    def findClosestElements(self, arr: List[int], k: int, x: int) -> List[int]:
        best = sorted(arr, key=lambda v: (abs(v - x), v))[:k]
        return sorted(best)
"""),
        sol("Binary search for the window start", "O(log(n - k) + k)", "O(1)",
            "The answer is a window arr[s:s+k]. If x is closer to arr[mid + k] than to arr[mid], the window should start to the right of mid; otherwise s is at most mid.",
            """
class Solution:
    def findClosestElements(self, arr: List[int], k: int, x: int) -> List[int]:
        lo, hi = 0, len(arr) - k
        while lo < hi:
            mid = (lo + hi) // 2
            if x - arr[mid] > arr[mid + k] - x:
                lo = mid + 1
            else:
                hi = mid
        return arr[lo:lo + k]
"""),
    ],
)


# ======================================================= 209 Minimum Size Subarray Sum
def mss_oracle(target, nums):
    best = 0
    for i in range(len(nums)):
        s = 0
        for j in range(i, len(nums)):
            s += nums[j]
            if s >= target:
                if best == 0 or j - i + 1 < best:
                    best = j - i + 1
                break
    return best


def mss_gen(rng):
    n = rng.randint(1, 12)
    nums = [rng.randint(1, 9) for _ in range(n)]
    return [rng.randint(1, sum(nums) + 4), nums]


MSS = prob(
    209, "Minimum Size Subarray Sum", "Medium", ["array", "binary-search", "sliding-window", "prefix-sum"], "minSubArrayLen", ["target", "nums"],
    desc=["Given an array of positive integers <code>nums</code> and a positive integer <code>target</code>, find the length of the shortest contiguous subarray whose sum is at least <code>target</code>.",
          "If no subarray reaches the target, return 0."],
    examples=[
        E(args=[7, [2, 3, 1, 2, 4, 3]], expected=2, why="[4,3] sums to 7 and no single element reaches 7."),
        E(args=[4, [1, 4, 4]], expected=1),
        E(args=[11, [1, 1, 1, 1, 1, 1, 1, 1]], expected=0),
    ],
    constraints=["1 <= target <= 10^9", "1 <= nums.length <= 10^5", "1 <= nums[i] <= 10^4"],
    hints=["Try every start index and extend until the sum reaches target. That is O(n^2).",
           "All numbers are positive, so adding an element only increases the sum and removing one only decreases it. A window that grows on the right and shrinks on the left is monotone.",
           "Expand right; while the window sum is >= target, record its length and shrink from the left."],
    starter="class Solution:\n    def minSubArrayLen(self, target: int, nums: List[int]) -> int:\n        pass\n",
    edges=[[5, [5]], [6, [5]], [3, [1, 1, 1]], [100, [10] * 10], [15, [1, 2, 3, 4, 5]], [4, [1, 1, 1, 1, 1, 1, 5]]],
    oracle=mss_oracle, gen=mss_gen, n_random=22,
    solutions=[
        sol("Sliding window", "O(n)", "O(1)", "Keep a running window sum. Each time it reaches the target, shrink from the left as far as possible and record the length.",
            """
class Solution:
    def minSubArrayLen(self, target: int, nums: List[int]) -> int:
        best = inf
        left = total = 0
        for right, x in enumerate(nums):
            total += x
            while total >= target:
                best = min(best, right - left + 1)
                total -= nums[left]
                left += 1
        return 0 if best == inf else best
"""),
        sol("Prefix sums + binary search", "O(n log n)", "O(n)",
            "Prefix sums are strictly increasing because every number is positive. For each start i binary search the first prefix >= pre[i] + target.",
            """
class Solution:
    def minSubArrayLen(self, target: int, nums: List[int]) -> int:
        pre = [0]
        for x in nums:
            pre.append(pre[-1] + x)
        n = len(nums)
        best = inf
        for i in range(n):
            j = bisect_left(pre, pre[i] + target)
            if j <= n:
                best = min(best, j - i)
        return 0 if best == inf else best
"""),
    ],
)


# ======================================================= 904 Fruit Into Baskets
def fruit_oracle(fruits):
    best = 0
    for i in range(len(fruits)):
        for j in range(i, len(fruits)):
            if len(set(fruits[i:j + 1])) <= 2:
                best = max(best, j - i + 1)
    return best


def fruit_gen(rng):
    n = rng.randint(1, 14)
    k = rng.randint(1, 5)
    return [[rng.randint(0, k) for _ in range(n)]]


FRUIT = prob(
    904, "Fruit Into Baskets", "Medium", ["array", "hash-table", "sliding-window"], "totalFruit", ["fruits"],
    desc=["Trees stand in a row and <code>fruits[i]</code> is the kind of fruit on tree <code>i</code>. You carry two baskets and each basket can hold only <b>one kind</b> of fruit (but any number of it).",
          "You pick a starting tree and then walk to the right, taking exactly one fruit from every tree you pass. You must stop as soon as you reach a tree whose fruit fits neither basket. Return the largest number of fruits you can collect."],
    examples=[
        E(args=[[1, 2, 1]], expected=3),
        E(args=[[0, 1, 2, 2]], expected=3, why="Start at the second tree: 1, 2, 2."),
        E(args=[[1, 2, 3, 2, 2]], expected=4, why="Start at the second tree: 2, 3, 2, 2."),
    ],
    constraints=["1 <= fruits.length <= 10^5", "0 <= fruits[i] < fruits.length"],
    hints=["Rephrase it: what is the longest contiguous subarray containing at most two distinct values?",
           "Keep a window with a count dictionary. Grow it to the right.",
           "When the dictionary has three kinds, move the left edge forward (decrementing counts and deleting zeros) until only two remain."],
    starter="class Solution:\n    def totalFruit(self, fruits: List[int]) -> int:\n        pass\n",
    edges=[[[5]], [[1, 1, 1, 1]], [[1, 2]], [[1, 2, 3]], [[3, 3, 3, 1, 2, 1, 1, 2, 3, 3, 4]], [[0, 1, 0, 1, 0, 2, 0, 2]]],
    oracle=fruit_oracle, gen=fruit_gen, n_random=22,
    solutions=[
        sol("Sliding window with counts", "O(n)", "O(1)", "Count kinds in the window; while there are more than two kinds, advance the left end and drop kinds whose count reaches 0.",
            """
class Solution:
    def totalFruit(self, fruits: List[int]) -> int:
        count = {}
        left = best = 0
        for right, f in enumerate(fruits):
            count[f] = count.get(f, 0) + 1
            while len(count) > 2:
                count[fruits[left]] -= 1
                if count[fruits[left]] == 0:
                    del count[fruits[left]]
                left += 1
            best = max(best, right - left + 1)
        return best
"""),
        sol("Track the last two kinds", "O(n)", "O(1)",
            "Remember the two current kinds and how long the tail run of the most recent kind is. When a new kind appears, the window restarts at that tail run.",
            """
class Solution:
    def totalFruit(self, fruits: List[int]) -> int:
        a = b = -1
        run = cur = best = 0
        for f in fruits:
            if f == a or f == b:
                cur += 1
            else:
                cur = run + 1
            if f == b:
                run += 1
            else:
                run = 1
                a, b = b, f
            best = max(best, cur)
        return best
"""),
    ],
)


# ======================================================= 451 Sort Characters By Frequency
def sc_oracle(s):
    c = Counter(s)
    return "".join(sorted(s, key=lambda ch: (-c[ch], ch)))


def sc_check(raw, expected):
    return ("sorted(result) == sorted(s) and len({k for k, _ in groupby(result)}) == len(set(s)) and "
            "(lambda c: all(c[i] >= c[i + 1] for i in range(len(c) - 1)))([len(list(g)) for _, g in groupby(result)])")


def sc_gen(rng):
    n = rng.randint(1, 14)
    return ["".join(rng.choice("aAbBc1") for _ in range(n))]


SORTFREQ = prob(
    451, "Sort Characters By Frequency", "Medium", ["hash-table", "string", "sort", "heap", "bucket-sort", "counting"], "frequencySort", ["s"],
    check_fn=sc_check, no_expected=True,
    desc=["Rearrange the characters of <code>s</code> so that characters that occur more often come first. All copies of one character must sit together. Uppercase and lowercase letters are different characters.",
          "If several arrangements satisfy this (for example when two characters have the same count), return any of them; the judge accepts every valid one."],
    examples=[
        E(args=["tree"], expected="eert", why="'e' occurs twice, 'r' and 't' once each, so \"eetr\" is accepted too."),
        E(args=["cccaaa"], expected="aaaccc", why="\"cccaaa\" is accepted too."),
        E(args=["Aabb"], expected="bbAa", why="'b' comes first; 'A' and 'a' are different characters, so \"bbaA\" is also fine."),
    ],
    constraints=["1 <= s.length <= 5 * 10^5", "s consists of English letters and digits."],
    hints=["Count the occurrences of each character first.",
           "Sort the distinct characters by count, descending, and repeat each one count times.",
           "To avoid the O(k log k) sort, bucket characters by count: bucket[c] lists the characters occurring c times, then walk from c = n down to 1."],
    starter="class Solution:\n    def frequencySort(self, s: str) -> str:\n        pass\n",
    edges=[["a"], ["aaaa"], ["abc"], ["abab"], ["AaAaBb"], ["112233"], ["zzzyyx"]],
    oracle=sc_oracle, gen=sc_gen, n_random=22,
    solutions=[
        sol("Count and sort", "O(n + k log k)", "O(n)", "Counter gives the counts; sort the distinct characters by count and expand each.",
            """
class Solution:
    def frequencySort(self, s: str) -> str:
        count = Counter(s)
        return "".join(ch * cnt for ch, cnt in sorted(count.items(), key=lambda p: -p[1]))
"""),
        sol("Bucket by frequency", "O(n)", "O(n)", "A character can occur at most n times, so index buckets by count and read them from the highest count down.",
            """
class Solution:
    def frequencySort(self, s: str) -> str:
        count = Counter(s)
        buckets = [[] for _ in range(len(s) + 1)]
        for ch, c in count.items():
            buckets[c].append(ch)
        out = []
        for c in range(len(s), 0, -1):
            for ch in buckets[c]:
                out.append(ch * c)
        return "".join(out)
"""),
    ],
)


# ======================================================= 767 Reorganize String
def reorg_oracle(s):
    n = len(s)
    if n <= 7:
        feasible = any(all(p[i] != p[i + 1] for i in range(n - 1)) for p in set(itertools.permutations(s)))
    else:
        feasible = max(Counter(s).values()) <= (n + 1) // 2
    if not feasible:
        return ""
    c = Counter(s)
    order = sorted(s, key=lambda ch: (-c[ch], ch))
    res = [None] * n
    res[0::2] = order[:(n + 1) // 2]
    res[1::2] = order[(n + 1) // 2:]
    out = "".join(res)
    assert all(out[i] != out[i + 1] for i in range(n - 1))
    return out


def reorg_check(raw, expected):
    if expected == "":
        return "result == ''"
    return "sorted(result) == sorted(s) and all(result[i] != result[i + 1] for i in range(len(result) - 1))"


def reorg_gen(rng):
    n = rng.randint(1, 12)
    k = rng.randint(1, 4)
    return ["".join(rng.choice("abcdef"[:k]) for _ in range(n))]


REORG = prob(
    767, "Reorganize String", "Medium", ["hash-table", "string", "greedy", "sort", "heap", "counting"], "reorganizeString", ["s"],
    check_fn=reorg_check, no_expected=True,
    desc=["Rearrange the characters of <code>s</code> so that no two neighbouring characters are equal. Return any such arrangement, or the empty string <code>\"\"</code> if it cannot be done.",
          "The judge accepts every valid arrangement."],
    examples=[
        E(args=["aab"], expected="aba"),
        E(args=["aaab"], expected="", why="Three a's need at least two other characters to separate them."),
    ],
    constraints=["1 <= s.length <= 500", "s consists of lowercase English letters."],
    hints=["When is it impossible? Look at the most frequent character and compare its count with the length of the string.",
           "A character with count c can be separated only if c <= (n + 1) // 2.",
           "Build greedily: repeatedly place the most frequent character that differs from the previous one (a max-heap), or fill positions 0, 2, 4, ... with the most frequent letter first and then the odd positions."],
    starter="class Solution:\n    def reorganizeString(self, s: str) -> str:\n        pass\n",
    edges=[["a"], ["aa"], ["ab"], ["aabb"], ["aaabbc"], ["aaaabbbcc"], ["vvvlo"], ["abcdef"]],
    oracle=reorg_oracle, gen=reorg_gen, n_random=22,
    solutions=[
        sol("Max-heap greedy", "O(n log k)", "O(k)", "Always take the most frequent remaining letter that is not the one just placed. Hold the previous letter back for one round.",
            """
class Solution:
    def reorganizeString(self, s: str) -> str:
        heap = [(-c, ch) for ch, c in Counter(s).items()]
        heapify(heap)
        out = []
        prev = None
        while heap or prev:
            if not heap:
                return ""
            c, ch = heappop(heap)
            out.append(ch)
            if prev:
                heappush(heap, prev)
                prev = None
            if c + 1 < 0:
                prev = (c + 1, ch)
        return "".join(out)
"""),
        sol("Fill even then odd positions", "O(n log n)", "O(n)",
            "If the top count exceeds (n + 1) // 2 the answer is impossible. Otherwise list the characters grouped by frequency (most frequent first) and write them to positions 0, 2, 4, ... and then 1, 3, 5, ...",
            """
class Solution:
    def reorganizeString(self, s: str) -> str:
        n = len(s)
        count = Counter(s)
        if max(count.values()) > (n + 1) // 2:
            return ""
        order = sorted(s, key=lambda ch: (-count[ch], ch))
        res = [""] * n
        res[0::2] = order[:(n + 1) // 2]
        res[1::2] = order[(n + 1) // 2:]
        return "".join(res)
"""),
    ],
)


# ======================================================= 310 Minimum Height Trees
def mht_oracle(n, edges):
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)

    def height(root):
        dist = {root: 0}
        q = deque([root])
        while q:
            x = q.popleft()
            for y in adj[x]:
                if y not in dist:
                    dist[y] = dist[x] + 1
                    q.append(y)
        return max(dist.values())

    hs = [height(r) for r in range(n)]
    return [r for r in range(n) if hs[r] == min(hs)]


def mht_gen(rng):
    n = rng.randint(1, 12)
    lab = list(range(n))
    rng.shuffle(lab)
    edges = []
    for i in range(1, n):
        p = rng.randint(max(0, i - 3), i - 1) if rng.random() < 0.5 else rng.randint(0, i - 1)
        e = [lab[p], lab[i]]
        if rng.random() < 0.5:
            e.reverse()
        edges.append(e)
    rng.shuffle(edges)
    return [n, edges]


MHT = prob(
    310, "Minimum Height Trees", "Medium", ["depth-first-search", "breadth-first-search", "graph", "topological-sort"], "findMinHeightTrees", ["n", "edges"],
    compare="unordered",
    desc=["A tree is a connected graph with no cycles. You get <code>n</code> nodes labelled <code>0..n-1</code> and the <code>n - 1</code> undirected <code>edges</code> of such a tree. Any node can be picked as the root; the height of the rooted tree is the number of edges on its longest root-to-leaf path.",
          "Return every label that, used as the root, gives the smallest possible height. The answer can be returned in any order."],
    examples=[
        E(args=[4, [[1, 0], [1, 2], [1, 3]]], expected=[1], why="Rooted at 1 the height is 1; any other root gives 2."),
        E(args=[6, [[3, 0], [3, 1], [3, 2], [3, 4], [5, 4]]], expected=[3, 4]),
    ],
    constraints=["1 <= n <= 2 * 10^4", "edges.length == n - 1", "The edges form a tree, with no repeated edges."],
    hints=["Trying every node as a root with a BFS is O(n^2). Too slow for n = 20000.",
           "The best roots are the 'centres' of the tree, and there are at most two of them.",
           "Repeatedly strip all current leaves (degree 1). When two or fewer nodes remain, they are the answer."],
    starter="class Solution:\n    def findMinHeightTrees(self, n: int, edges: List[List[int]]) -> List[int]:\n        pass\n",
    edges=[[1, []], [2, [[0, 1]]], [3, [[0, 1], [1, 2]]], [5, [[0, 1], [1, 2], [2, 3], [3, 4]]], [6, [[0, 1], [0, 2], [0, 3], [0, 4], [0, 5]]]],
    oracle=mht_oracle, gen=mht_gen, n_random=24,
    solutions=[
        sol("BFS from every node", "O(n^2)", "O(n)", "Compute the height for each possible root with a BFS and keep the roots with the minimum height. Correct but too slow for the largest inputs.",
            """
class Solution:
    def findMinHeightTrees(self, n: int, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        heights = []
        for root in range(n):
            dist = {root: 0}
            q = deque([root])
            while q:
                x = q.popleft()
                for y in adj[x]:
                    if y not in dist:
                        dist[y] = dist[x] + 1
                        q.append(y)
            heights.append(max(dist.values()))
        lowest = min(heights)
        return [i for i in range(n) if heights[i] == lowest]
"""),
        sol("Peel off leaves", "O(n)", "O(n)", "Remove all leaves layer by layer. The last one or two nodes left are the centre(s) of the tree, which are exactly the best roots.",
            """
class Solution:
    def findMinHeightTrees(self, n: int, edges: List[List[int]]) -> List[int]:
        if n <= 2:
            return list(range(n))
        adj = [set() for _ in range(n)]
        for a, b in edges:
            adj[a].add(b)
            adj[b].add(a)
        leaves = [i for i in range(n) if len(adj[i]) == 1]
        remaining = n
        while remaining > 2:
            remaining -= len(leaves)
            nxt = []
            for leaf in leaves:
                nb = adj[leaf].pop()
                adj[nb].remove(leaf)
                if len(adj[nb]) == 1:
                    nxt.append(nb)
            leaves = nxt
        return leaves
"""),
    ],
)


# ======================================================= 444 Sequence Reconstruction
def seqrec_oracle(nums, sequences):
    if not all(sub_of(sq, nums) for sq in sequences):
        return False
    if {x for sq in sequences for x in sq} != set(nums):
        return False
    return sum(1 for p in itertools.permutations(nums) if all(sub_of(sq, p) for sq in sequences)) == 1


def seqrec_gen(rng):
    n = rng.randint(1, 6)
    nums = list(range(1, n + 1))
    rng.shuffle(nums)
    pairs = [[nums[i], nums[i + 1]] for i in range(n - 1)]
    mode = rng.random()
    seqs = []
    if mode < 0.4:
        seqs = pairs[:]
    elif mode < 0.7 and pairs:
        seqs = pairs[:]
        seqs.pop(rng.randrange(len(seqs)))
    for _ in range(rng.randint(0, 3)):
        idx = sorted(rng.sample(range(n), rng.randint(1, n)))
        sq = [nums[i] for i in idx]
        if rng.random() < 0.2:
            rng.shuffle(sq)
        seqs.append(sq)
    if not seqs:
        seqs = [[nums[0]]]
    rng.shuffle(seqs)
    return [nums, seqs]


SEQREC = prob(
    444, "Sequence Reconstruction", "Medium", ["array", "graph", "topological-sort"], "sequenceReconstruction", ["nums", "sequences"],
    desc=["<code>nums</code> is a permutation of the integers <code>1..n</code>. You are also given a list of non-empty <code>sequences</code> whose elements all lie in <code>1..n</code>.",
          "A sequence <code>S</code> is a <i>supersequence</i> of <code>T</code> if <code>T</code> can be obtained from <code>S</code> by deleting some elements without reordering the rest. Return <code>true</code> if <code>nums</code> is the <b>only shortest</b> sequence that is a supersequence of every list in <code>sequences</code>; otherwise return <code>false</code>."],
    examples=[
        E(args=[[1, 2, 3], [[1, 2], [1, 3]]], expected=False, why="Both [1,2,3] and [1,3,2] contain the two sequences, so nums is not the only candidate."),
        E(args=[[1, 2, 3], [[1, 2]]], expected=False, why="The number 3 appears in no sequence, so [1,2] already covers everything and is shorter."),
        E(args=[[1, 2, 3], [[1, 2], [2, 3]]], expected=True),
    ],
    constraints=["n == nums.length", "1 <= n <= 10^4", "nums is a permutation of [1, n]", "1 <= sequences.length <= 10^4", "1 <= sequences[i].length <= 10^4", "1 <= sequences[i][j] <= n", "The total length of all sequences is at most 10^5."],
    hints=["Every sequence says 'a comes before b' for consecutive elements. Think of these as edges of a directed graph.",
           "nums is the unique valid ordering exactly when a topological sort of that graph is forced at every step.",
           "Equivalently: every element must appear in some sequence, and for each adjacent pair (nums[i], nums[i+1]) some sequence must contain them next to each other, while no sequence may contradict the order of nums."],
    starter="class Solution:\n    def sequenceReconstruction(self, nums: List[int], sequences: List[List[int]]) -> bool:\n        pass\n",
    edges=[[[1], [[1]]], [[1, 2], [[1, 2]]], [[1, 2], [[2, 1]]], [[1, 2], [[1], [2]]], [[4, 1, 5, 2, 6, 3], [[5, 2, 6, 3], [4, 1, 5, 2]]], [[1, 2, 3], [[1, 2], [2, 3], [1, 3]]], [[2, 1], [[1, 2], [2, 1]]]],
    oracle=seqrec_oracle, gen=seqrec_gen, n_random=26,
    solutions=[
        sol("Kahn's algorithm with a uniqueness check", "O(n + total length)", "O(n + total length)",
            "Build the 'must come before' graph. Run Kahn's topological sort; if the queue ever holds more than one node the order is not unique, and each popped node must equal the next element of nums.",
            """
class Solution:
    def sequenceReconstruction(self, nums: List[int], sequences: List[List[int]]) -> bool:
        n = len(nums)
        adj = defaultdict(set)
        indeg = {x: 0 for x in nums}
        seen = set()
        for sq in sequences:
            for x in sq:
                if x not in indeg:
                    return False
                seen.add(x)
            for a, b in zip(sq, sq[1:]):
                if b not in adj[a]:
                    adj[a].add(b)
                    indeg[b] += 1
        if len(seen) != n:
            return False
        queue = [x for x in nums if indeg[x] == 0]
        idx = 0
        while queue:
            if len(queue) > 1:
                return False
            x = queue.pop()
            if nums[idx] != x:
                return False
            idx += 1
            for y in adj[x]:
                indeg[y] -= 1
                if indeg[y] == 0:
                    queue.append(y)
        return idx == n
"""),
        sol("Adjacent pairs of nums must be witnessed", "O(n + total length)", "O(n)",
            "Record each element's position in nums. Reject any sequence that goes against those positions. The order is forced iff every adjacent pair of nums is seen adjacent in some sequence and every number is covered.",
            """
class Solution:
    def sequenceReconstruction(self, nums: List[int], sequences: List[List[int]]) -> bool:
        n = len(nums)
        pos = {x: i for i, x in enumerate(nums)}
        witnessed = [False] * max(n - 1, 0)
        covered = set()
        for sq in sequences:
            covered.update(sq)
            for a, b in zip(sq, sq[1:]):
                if pos[a] >= pos[b]:
                    return False
                if pos[b] == pos[a] + 1:
                    witnessed[pos[a]] = True
        return len(covered) == n and all(witnessed)
"""),
    ],
)


# ======================================================= tree gens shared
def tree_gen(nmax, lo=-9, hi=9, distinct=False, skew=0.0):
    def gen(rng):
        n = rng.randint(0, nmax)
        if n == 0:
            return [[]]
        return [rand_tree(rng, n, lo, hi, distinct, skew if rng.random() < 0.5 else 0.0)]
    return gen


# ======================================================= 107 Binary Tree Level Order Traversal II
def lo2_oracle(arr):
    return levels(tb(arr))[::-1]


LEVEL2 = prob(
    107, "Binary Tree Level Order Traversal II", "Medium", ["tree", "breadth-first-search", "binary-tree"], "levelOrderBottom", ["root"],
    arg_types=["tree_node"],
    desc=["Walk a binary tree level by level and report the node values of each level, left to right. Unlike the usual top-down listing, the levels must be returned <b>from the deepest level up to the root</b>.",
          TREE_NOTE],
    examples=[
        E(args=[[3, 9, 20, None, None, 15, 7]], expected=[[15, 7], [9, 20], [3]]),
        E(args=[[1]], expected=[[1]]),
        E(args=[[]], expected=[]),
    ],
    constraints=["0 <= number of nodes <= 2000", "-1000 <= Node.val <= 1000"],
    hints=["A queue-based breadth-first search naturally produces levels from the top.",
           "Process the queue one level at a time: take len(queue) nodes, record their values, enqueue their children.",
           "Collect levels top-down and reverse the list at the end (or prepend each level to a deque)."],
    starter=TN + "class Solution:\n    def levelOrderBottom(self, root: Optional[TreeNode]) -> List[List[int]]:\n        pass\n",
    edges=[[[]], [[1]], [[1, 2]], [[1, None, 2, None, 3]], [[1, 2, 3, 4, None, None, 5]]],
    oracle=lo2_oracle, gen=tree_gen(14), n_random=22,
    solutions=[
        sol("BFS then reverse", "O(n)", "O(n)", "Standard level-order BFS collecting one list per level, then reverse the list of levels.",
            """
class Solution:
    def levelOrderBottom(self, root: Optional[TreeNode]) -> List[List[int]]:
        if not root:
            return []
        out, queue = [], deque([root])
        while queue:
            level = []
            for _ in range(len(queue)):
                node = queue.popleft()
                level.append(node.val)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            out.append(level)
        return out[::-1]
"""),
        sol("DFS by depth", "O(n)", "O(h + n)", "Visit nodes left to right with the current depth and append each value to the list for that depth; reverse at the end.",
            """
class Solution:
    def levelOrderBottom(self, root: Optional[TreeNode]) -> List[List[int]]:
        out = []

        def dfs(node, depth):
            if not node:
                return
            if depth == len(out):
                out.append([])
            out[depth].append(node.val)
            dfs(node.left, depth + 1)
            dfs(node.right, depth + 1)

        dfs(root, 0)
        return out[::-1]
"""),
    ],
)


# ======================================================= 103 Binary Tree Zigzag Level Order Traversal
def zz_oracle(arr):
    return [lv if d % 2 == 0 else lv[::-1] for d, lv in enumerate(levels(tb(arr)))]


ZIGZAG = prob(
    103, "Binary Tree Zigzag Level Order Traversal", "Medium", ["tree", "breadth-first-search", "binary-tree"], "zigzagLevelOrder", ["root"],
    arg_types=["tree_node"],
    desc=["List the values of a binary tree level by level, but alternate the direction: the root level is read left to right, the next level right to left, the next left to right again, and so on.",
          TREE_NOTE],
    examples=[
        E(args=[[3, 9, 20, None, None, 15, 7]], expected=[[3], [20, 9], [15, 7]]),
        E(args=[[1]], expected=[[1]]),
        E(args=[[]], expected=[]),
    ],
    constraints=["0 <= number of nodes <= 2000", "-100 <= Node.val <= 100"],
    hints=["Start from an ordinary level-order traversal.",
           "Only the order inside each level changes. Track the depth parity.",
           "Reverse every odd-depth level, or fill each level with appendleft/append depending on parity."],
    starter=TN + "class Solution:\n    def zigzagLevelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:\n        pass\n",
    edges=[[[]], [[1]], [[1, 2, 3]], [[1, 2, None, 3, None, 4]], [[1, 2, 3, 4, 5, 6, 7]], [[1, None, 2, None, 3]]],
    oracle=zz_oracle, gen=tree_gen(14), n_random=22,
    solutions=[
        sol("BFS and reverse odd levels", "O(n)", "O(n)", "Do a normal BFS by levels and reverse the list of every level at an odd depth.",
            """
class Solution:
    def zigzagLevelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        if not root:
            return []
        out, queue, depth = [], deque([root]), 0
        while queue:
            level = []
            for _ in range(len(queue)):
                node = queue.popleft()
                level.append(node.val)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            out.append(level[::-1] if depth % 2 else level)
            depth += 1
        return out
"""),
        sol("DFS with deques per level", "O(n)", "O(n)", "Visit nodes in left-to-right DFS order. Even depths append to the right of that level's deque, odd depths append to the left.",
            """
class Solution:
    def zigzagLevelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        levels = []

        def dfs(node, depth):
            if not node:
                return
            if depth == len(levels):
                levels.append(deque())
            if depth % 2 == 0:
                levels[depth].append(node.val)
            else:
                levels[depth].appendleft(node.val)
            dfs(node.left, depth + 1)
            dfs(node.right, depth + 1)

        dfs(root, 0)
        return [list(d) for d in levels]
"""),
    ],
)


# ======================================================= 116 / 117 next pointers
NEXT_NODE = ("# The judge builds the tree out of nodes of this shape. The class is already written for you:\n"
             "# keep it at the top of your file so every node has a `next` attribute (initially None).\n"
             "class TreeNode:\n    def __init__(self, val=0, left=None, right=None, next=None):\n"
             "        self.val = val\n        self.left = left\n        self.right = right\n        self.next = next\n\n\n")
NEXT_CHECK = ("all(getattr(a, 'next', None) is b for lv in itertools.takewhile(bool, itertools.accumulate(range(40), "
              "lambda lv, _: [c for n in lv for c in (n.left, n.right) if c], initial=[root] if root else [])) "
              "for a, b in zip(lv, lv[1:] + [None]))")
NEXT_NOTE = ("The judge verifies, after your function returns, that every node's <code>next</code> points to the node immediately to its right on the same level "
             "(and is <code>None</code> for the rightmost node). The tree shape and values must stay unchanged; the starter defines "
             "<code>TreeNode</code> with a <code>next</code> field, keep that class definition.")


def perfect_gen(rng):
    d = rng.randint(0, 4)
    return [[rng.randint(-20, 20) for _ in range(2 ** d - 1)]]


def next_check(raw, expected):
    return NEXT_CHECK


def ident_oracle(arr):
    return ts(tb(arr))


NEXT1 = prob(
    116, "Populating Next Right Pointers in Each Node", "Medium", ["tree", "depth-first-search", "breadth-first-search", "linked-list", "binary-tree"], "connect", ["root"],
    arg_types=["tree_node"], return_type="tree_node", check_fn=next_check,
    desc=["Every node of a <b>perfect</b> binary tree (all leaves on one level, every inner node has two children) has a <code>next</code> pointer that is initially <code>None</code>. Make each <code>next</code> point to the node on its right on the same level; the rightmost node of a level keeps <code>None</code>.",
          "Return the root. Aim for constant extra space (the recursion stack does not count).",
          NEXT_NOTE, TREE_NOTE],
    examples=[
        E(args=[[1, 2, 3, 4, 5, 6, 7]], expected=[1, 2, 3, 4, 5, 6, 7], out="[1,2,3,4,5,6,7]  (2.next = 3, 4.next = 5, 5.next = 6, 6.next = 7)",
          why="The returned tree is unchanged in shape; only the next links are added."),
        E(args=[[]], expected=[], out="[]"),
    ],
    constraints=["0 <= number of nodes <= 2^12 - 1", "-1000 <= Node.val <= 1000", "The tree is perfect."],
    hints=["Two kinds of links are needed: between siblings, and between cousins that have different parents.",
           "node.left.next = node.right is always valid. For cousins, node.right.next = node.next.left if node.next exists.",
           "If you process one level at a time, the level above is already linked, so you can walk it using next pointers instead of a queue."],
    starter=NEXT_NODE + "class Solution:\n    def connect(self, root: 'Optional[TreeNode]') -> 'Optional[TreeNode]':\n        pass\n",
    edges=[[[]], [[1]], [[1, 2, 3]], [[0] * 15], [[5, 4, 3, 2, 1, 0, -1]]],
    oracle=ident_oracle, gen=perfect_gen, n_random=20,
    solutions=[
        sol("Recursion using already-set parent links", "O(n)", "O(h)", "Link the two children of a node, then link the right child to the left child of the node's right neighbour. Handle a parent before its children so the neighbour link exists.",
            NEXT_NODE + """
class Solution:
    def connect(self, root: 'Optional[TreeNode]') -> 'Optional[TreeNode]':
        if not root:
            return root
        if root.left:
            root.left.next = root.right
            if root.next:
                root.right.next = root.next.left
            self.connect(root.left)
            self.connect(root.right)
        return root
"""),
        sol("Level by level through next pointers", "O(n)", "O(1)", "Walk each level via its next links while wiring up the level below, then drop to the leftmost node of the next level.",
            NEXT_NODE + """
class Solution:
    def connect(self, root: 'Optional[TreeNode]') -> 'Optional[TreeNode]':
        leftmost = root
        while leftmost and leftmost.left:
            head = leftmost
            while head:
                head.left.next = head.right
                if head.next:
                    head.right.next = head.next.left
                head = head.next
            leftmost = leftmost.left
        return root
"""),
    ],
)

NEXT2 = prob(
    117, "Populating Next Right Pointers in Each Node II", "Medium", ["tree", "depth-first-search", "breadth-first-search", "linked-list", "binary-tree"], "connect", ["root"],
    arg_types=["tree_node"], return_type="tree_node", check_fn=next_check,
    desc=["Same task as the perfect-tree version, but now the binary tree can have any shape: nodes may be missing children. Each node has a <code>next</code> pointer, initially <code>None</code>. Set it to the nearest node to its right on the same level, or leave it <code>None</code> if there is none.",
          "Return the root. A solution using only constant extra space is possible (the recursion stack does not count).",
          NEXT_NOTE, TREE_NOTE],
    examples=[
        E(args=[[1, 2, 3, 4, 5, None, 7]], expected=[1, 2, 3, 4, 5, None, 7], out="[1,2,3,4,5,null,7]  (2.next = 3, 4.next = 5, 5.next = 7)",
          why="Node 5 has no child neighbour, so its next skips over the missing node to 7."),
        E(args=[[]], expected=[], out="[]"),
    ],
    constraints=["0 <= number of nodes <= 6000", "-100 <= Node.val <= 100"],
    hints=["A level-order BFS can link each node to the previous one on its level.",
           "To avoid the queue, treat the level you are linking as a linked list: you can traverse it with next pointers.",
           "Use a dummy head for the next level and a tail pointer; append every existing child while walking the current level."],
    starter=NEXT_NODE + "class Solution:\n    def connect(self, root: 'Optional[TreeNode]') -> 'Optional[TreeNode]':\n        pass\n",
    edges=[[[]], [[1]], [[1, 2]], [[1, None, 2, None, 3]], [[1, 2, 3, None, 4, None, 5]], [[1, 2, 3, 4, None, None, 5, 6, None, None, 7]]],
    oracle=ident_oracle, gen=tree_gen(16, -20, 20), n_random=24,
    solutions=[
        sol("BFS by levels", "O(n)", "O(w)", "Process the queue one level at a time, linking each popped node to the previous one of the same level.",
            NEXT_NODE + """
class Solution:
    def connect(self, root: 'Optional[TreeNode]') -> 'Optional[TreeNode]':
        if not root:
            return root
        queue = deque([root])
        while queue:
            prev = None
            for _ in range(len(queue)):
                node = queue.popleft()
                if prev:
                    prev.next = node
                prev = node
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
        return root
"""),
        sol("Constant space with a dummy chain", "O(n)", "O(1)", "While walking one level through its next links, build the next level's chain behind a dummy head. When the walk ends, the chain's first node starts the next level.",
            NEXT_NODE + """
class Solution:
    def connect(self, root: 'Optional[TreeNode]') -> 'Optional[TreeNode]':
        cur = root
        while cur:
            dummy = TreeNode()
            tail = dummy
            while cur:
                if cur.left:
                    tail.next = cur.left
                    tail = tail.next
                if cur.right:
                    tail.next = cur.right
                    tail = tail.next
                cur = cur.next
            cur = dummy.next
        return root
"""),
    ],
)


# ======================================================= 863 All Nodes Distance K in Binary Tree
def dk_oracle(arr, target, k):
    root = tb(arr)
    adj = {}

    def walk(node):
        adj.setdefault(node.v, [])
        for c in (node.l, node.r):
            if c:
                adj.setdefault(c.v, [])
                adj[node.v].append(c.v)
                adj[c.v].append(node.v)
                walk(c)

    if root:
        walk(root)
    dist = {target: 0}
    q = deque([target])
    while q:
        x = q.popleft()
        for y in adj[x]:
            if y not in dist:
                dist[y] = dist[x] + 1
                q.append(y)
    return [v for v, d in dist.items() if d == k]


def dk_gen(rng):
    n = rng.randint(1, 14)
    arr = rand_tree(rng, n, 0, 60, True, 0.3 if rng.random() < 0.4 else 0.0)
    vals = [v for v in arr if v is not None]
    return [arr, rng.choice(vals), rng.randint(0, 5)]


DISTK = prob(
    863, "All Nodes Distance K in Binary Tree", "Medium", ["tree", "depth-first-search", "breadth-first-search", "hash-table", "binary-tree"], "distanceK", ["root", "target", "k"],
    arg_types=["tree_node", None, None], compare="unordered",
    desc=["All node values in a binary tree are distinct. <code>target</code> is the <b>value</b> of one node of the tree. Return the values of all nodes whose distance from the target node is exactly <code>k</code>, where distance counts edges travelled along tree edges in any direction (up to the parent or down to a child). The answer may be in any order.",
          TREE_NOTE],
    examples=[
        E(args=[[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 2], expected=[7, 4, 1], why="Nodes 7 and 4 are two steps below 5; node 1 is two steps away via the root 3."),
        E(args=[[1], 1, 3], expected=[]),
    ],
    constraints=["1 <= number of nodes <= 500", "0 <= Node.val <= 500", "All values are distinct", "target is the value of a node in the tree", "0 <= k <= 1000"],
    hints=["Going down is easy; going up is the hard part, because nodes do not know their parents.",
           "First walk the tree once and record each node's parent (or turn the tree into an undirected graph).",
           "Then BFS outward from the target for k levels; the nodes in the last layer are the answer."],
    starter=TN + "class Solution:\n    def distanceK(self, root: TreeNode, target: int, k: int) -> List[int]:\n        pass\n",
    edges=[[[1], 1, 0], [[1, 2], 2, 1], [[1, 2], 1, 1], [[0, 1, None, 3, 2], 2, 1], [[0, 2, 1, None, None, 3], 3, 3], [[1, 2, 3, 4, 5, 6, 7], 4, 4]],
    oracle=dk_oracle, gen=dk_gen, n_random=22,
    solutions=[
        sol("Parent map + BFS", "O(n)", "O(n)", "Record each node's parent, then run a BFS from the target through left, right and parent links for k steps.",
            """
class Solution:
    def distanceK(self, root: TreeNode, target: int, k: int) -> List[int]:
        parent = {root: None}
        start = None
        stack = [root]
        while stack:
            node = stack.pop()
            if node.val == target:
                start = node
            for child in (node.left, node.right):
                if child:
                    parent[child] = node
                    stack.append(child)
        seen = {start}
        frontier = [start]
        for _ in range(k):
            nxt = []
            for node in frontier:
                for nb in (node.left, node.right, parent[node]):
                    if nb and nb not in seen:
                        seen.add(nb)
                        nxt.append(nb)
            frontier = nxt
        return [node.val for node in frontier]
"""),
        sol("One DFS returning the distance to the target", "O(n)", "O(h)", "dfs(node) returns the distance from node to the target if the target is in its subtree (else -1). On the way back up, collect nodes in the opposite subtree at the matching depth.",
            """
class Solution:
    def distanceK(self, root: TreeNode, target: int, k: int) -> List[int]:
        res = []

        def collect(node, d):
            if not node:
                return
            if d == k:
                res.append(node.val)
                return
            collect(node.left, d + 1)
            collect(node.right, d + 1)

        def dfs(node):
            if not node:
                return -1
            if node.val == target:
                collect(node, 0)
                return 0
            l = dfs(node.left)
            r = dfs(node.right)
            if l == -1 and r == -1:
                return -1
            d = (l if l != -1 else r) + 1
            if d == k:
                res.append(node.val)
            elif d < k:
                collect(node.right if l != -1 else node.left, d + 1)
            return d

        dfs(root)
        return res
"""),
    ],
)


# ======================================================= 113 Path Sum II
def ps2_oracle(arr, target):
    root = tb(arr)
    out = []

    def go(node, path):
        if not node:
            return
        path = path + [node.v]
        if not node.l and not node.r:
            if sum(path) == target:
                out.append(path)
            return
        go(node.l, path)
        go(node.r, path)

    go(root, [])
    return out


def leaf_sums(arr):
    out = []

    def go(node, s):
        if not node:
            return
        s += node.v
        if not node.l and not node.r:
            out.append(s)
        go(node.l, s)
        go(node.r, s)

    go(tb(arr), 0)
    return out


def ps2_gen(rng):
    n = rng.randint(0, 14)
    arr = rand_tree(rng, n, -4, 8) if n else []
    sums = leaf_sums(arr)
    target = rng.choice(sums) if sums and rng.random() < 0.7 else rng.randint(-8, 20)
    return [arr, target]


PATHSUM2 = prob(
    113, "Path Sum II", "Medium", ["tree", "depth-first-search", "backtracking", "binary-tree"], "pathSum", ["root", "targetSum"],
    arg_types=["tree_node", None], compare="unordered",
    desc=["Find every path that starts at the root, ends at a <b>leaf</b> (a node without children) and whose node values add up to <code>targetSum</code>. Return each path as the list of its values from root to leaf. The paths may be returned in any order.",
          TREE_NOTE],
    examples=[
        E(args=[[5, 4, 8, 11, None, 13, 4, 7, 2, None, None, 5, 1], 22], expected=[[5, 4, 11, 2], [5, 8, 4, 5]]),
        E(args=[[1, 2, 3], 5], expected=[]),
        E(args=[[1, 2], 0], expected=[], why="The only leaf is 2 and the path 1 -> 2 sums to 3; the root alone is not a leaf."),
    ],
    constraints=["0 <= number of nodes <= 5000", "-1000 <= Node.val <= 1000", "-1000 <= targetSum <= 1000"],
    hints=["Do a depth-first search from the root while remembering the current path.",
           "Check the sum only at leaves. A node with one child is not a leaf.",
           "Use backtracking: append the value on entry, pop it on exit, and copy the path into the answer when a leaf matches."],
    starter=TN + "class Solution:\n    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> List[List[int]]:\n        pass\n",
    edges=[[[], 0], [[1], 1], [[1], 2], [[1, 2], 1], [[-2, None, -3], -5], [[1, -2, -3, 1, 3, -2, None, -1], -1]],
    oracle=ps2_oracle, gen=ps2_gen, n_random=22,
    solutions=[
        sol("Recursive DFS with backtracking", "O(n^2) worst", "O(h)", "Carry the remaining sum down. At a leaf with remaining value equal to the node value, store a copy of the path. Pop the node when returning.",
            """
class Solution:
    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> List[List[int]]:
        res, path = [], []

        def dfs(node, remain):
            if not node:
                return
            path.append(node.val)
            if not node.left and not node.right and remain == node.val:
                res.append(path[:])
            dfs(node.left, remain - node.val)
            dfs(node.right, remain - node.val)
            path.pop()

        dfs(root, targetSum)
        return res
"""),
        sol("Iterative DFS with an explicit stack", "O(n^2) worst", "O(n)", "Keep (node, path so far, sum so far) on a stack; push the children with their extended paths.",
            """
class Solution:
    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> List[List[int]]:
        res = []
        stack = [(root, [], 0)] if root else []
        while stack:
            node, path, total = stack.pop()
            path = path + [node.val]
            total += node.val
            if not node.left and not node.right:
                if total == targetSum:
                    res.append(path)
                continue
            if node.right:
                stack.append((node.right, path, total))
            if node.left:
                stack.append((node.left, path, total))
        return res
"""),
    ],
)


# ======================================================= 437 Path Sum III
def ps3_oracle(arr, target):
    root = tb(arr)

    def from_node(node, s):
        if not node:
            return 0
        s += node.v
        return (s == target) + from_node(node.l, s) + from_node(node.r, s)

    def all_nodes(node):
        if not node:
            return 0
        return from_node(node, 0) + all_nodes(node.l) + all_nodes(node.r)

    return all_nodes(root)


def ps3_gen(rng):
    n = rng.randint(0, 14)
    arr = rand_tree(rng, n, -4, 8, False, 0.5 if rng.random() < 0.3 else 0.0) if n else []
    return [arr, rng.randint(-6, 12)]


PATHSUM3 = prob(
    437, "Path Sum III", "Medium", ["tree", "depth-first-search", "prefix-sum", "binary-tree"], "pathSum", ["root", "targetSum"],
    arg_types=["tree_node", None],
    desc=["Count the downward paths in a binary tree whose values add up to <code>targetSum</code>. A path may begin and end at any node, but it must always move from a parent to one of its children (no turning back up).",
          TREE_NOTE],
    examples=[
        E(args=[[10, 5, -3, 3, 2, None, 11, 3, -2, None, 1], 8], expected=3, why="The paths are 5->3, 5->2->1 and -3->11."),
        E(args=[[5, 4, 8, 11, None, 13, 4, 7, 2, None, None, 5, 1], 22], expected=3),
    ],
    constraints=["0 <= number of nodes <= 1000", "-10^9 <= Node.val <= 10^9", "-1000 <= targetSum <= 1000"],
    hints=["For one fixed starting node, a DFS that keeps a running sum counts the matching paths. Do that from every node.",
           "That is O(n^2) on a skewed tree. A path sum equals a difference of two root-to-node prefix sums.",
           "Keep a hash map of prefix-sum counts along the current root-to-node path: the number of valid paths ending here is count[prefix - target]. Undo the update when leaving the node."],
    starter=TN + "class Solution:\n    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> int:\n        pass\n",
    edges=[[[], 0], [[0], 0], [[1], 1], [[1, 1, 1], 2], [[0, 0, 0, 0], 0], [[1, None, 1, None, 1, None, 1], 2]],
    oracle=ps3_oracle, gen=ps3_gen, n_random=24,
    solutions=[
        sol("DFS from every node", "O(n^2) worst, O(n log n) balanced", "O(h)", "For each node, count the downward paths starting there with a plain DFS, then recurse into the children to try them as starting points.",
            """
class Solution:
    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> int:
        def from_node(node, total):
            if not node:
                return 0
            total += node.val
            return (total == targetSum) + from_node(node.left, total) + from_node(node.right, total)

        def everywhere(node):
            if not node:
                return 0
            return from_node(node, 0) + everywhere(node.left) + everywhere(node.right)

        return everywhere(root)
"""),
        sol("Prefix sums with a hash map", "O(n)", "O(h)", "A path from ancestor a to node v has sum prefix(v) - prefix(a's parent). Count how many ancestors on the current path have prefix equal to prefix(v) - target.",
            """
class Solution:
    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> int:
        seen = defaultdict(int)
        seen[0] = 1

        def dfs(node, prefix):
            if not node:
                return 0
            prefix += node.val
            found = seen[prefix - targetSum]
            seen[prefix] += 1
            found += dfs(node.left, prefix) + dfs(node.right, prefix)
            seen[prefix] -= 1
            return found

        return dfs(root, 0)
"""),
    ],
)


# ======================================================= 236 Lowest Common Ancestor of a Binary Tree
def lca_oracle(arr, p, q):
    root = tb(arr)
    parent = {root.v: None}
    stack = [root]
    while stack:
        x = stack.pop()
        for c in (x.l, x.r):
            if c:
                parent[c.v] = x.v
                stack.append(c)

    def chain(v):
        out = []
        while v is not None:
            out.append(v)
            v = parent[v]
        return out

    cq = set(chain(q))
    return next(v for v in chain(p) if v in cq)


def lca_gen(rng):
    n = rng.randint(2, 14)
    arr = rand_tree(rng, n, 0, 80, True, 0.3 if rng.random() < 0.4 else 0.0)
    vals = [v for v in arr if v is not None]
    p, q = rng.sample(vals, 2)
    return [arr, p, q]


LCA = prob(
    236, "Lowest Common Ancestor of a Binary Tree", "Medium", ["tree", "depth-first-search", "binary-tree"], "lowestCommonAncestor", ["root", "p", "q"],
    arg_types=["tree_node", None, None],
    desc=["In a binary tree where every value is distinct, <code>p</code> and <code>q</code> are the <b>values</b> of two different nodes that are present in the tree. Return the value of their lowest common ancestor: the deepest node that has both of them in its subtree. A node counts as being in its own subtree, so a node may be its own descendant's ancestor.",
          TREE_NOTE],
    examples=[
        E(args=[[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 1], expected=3),
        E(args=[[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 4], expected=5, why="5 is an ancestor of 4 and counts as an ancestor of itself."),
        E(args=[[1, 2], 1, 2], expected=1),
    ],
    constraints=["2 <= number of nodes <= 10^5", "-10^9 <= Node.val <= 10^9", "All values are unique", "p != q and both exist in the tree"],
    hints=["Think about what the recursion could return for a subtree: 'I found p', 'I found q', 'I found both' or nothing.",
           "If a node's left and right subtrees both report a find, that node is the answer.",
           "Return the node itself if it equals p or q; otherwise return whichever side is non-null."],
    starter=TN + "class Solution:\n    def lowestCommonAncestor(self, root: TreeNode, p: int, q: int) -> int:\n        pass\n",
    edges=[[[1, 2], 1, 2], [[1, 2], 2, 1], [[1, 2, 3], 2, 3], [[1, 2, None, 3, None, 4], 4, 3], [[2, 1, 3, 0, None, None, 4], 0, 4]],
    oracle=lca_oracle, gen=lca_gen, n_random=24,
    solutions=[
        sol("Single recursion", "O(n)", "O(h)", "go(node) returns the node if it is p or q, otherwise combines the two subtree results: both non-null means this node is the LCA.",
            """
class Solution:
    def lowestCommonAncestor(self, root: TreeNode, p: int, q: int) -> int:
        def go(node):
            if not node or node.val == p or node.val == q:
                return node
            left = go(node.left)
            right = go(node.right)
            if left and right:
                return node
            return left or right

        return go(root).val
"""),
        sol("Parent pointers + ancestor set", "O(n)", "O(n)", "Record every node's parent, collect all ancestors of p (including p) in a set, then climb from q until a node in the set is met.",
            """
class Solution:
    def lowestCommonAncestor(self, root: TreeNode, p: int, q: int) -> int:
        parent = {root.val: None}
        stack = [root]
        while stack:
            node = stack.pop()
            for child in (node.left, node.right):
                if child:
                    parent[child.val] = node.val
                    stack.append(child)
        ancestors = set()
        x = p
        while x is not None:
            ancestors.add(x)
            x = parent[x]
        x = q
        while x not in ancestors:
            x = parent[x]
        return x
"""),
    ],
)


# ======================================================= 654 Maximum Binary Tree
def mbt_oracle(nums):
    def build(lo, hi):
        if lo >= hi:
            return None
        i = max(range(lo, hi), key=lambda k: nums[k])
        node = N(nums[i])
        node.l = build(lo, i)
        node.r = build(i + 1, hi)
        return node

    return ts(build(0, len(nums)))


def mbt_gen(rng):
    n = rng.randint(1, 12)
    return [rng.sample(range(0, 40), n)]


MAXBT = prob(
    654, "Maximum Binary Tree", "Medium", ["array", "divide-and-conquer", "stack", "tree", "monotonic-stack", "binary-tree"], "constructMaximumBinaryTree", ["nums"],
    return_type="tree_node",
    desc=["Build a binary tree from an array of distinct integers with this rule: the root is the largest value; its left subtree is built the same way from the part of the array to the left of that value, and its right subtree from the part to the right. Return the root.",
          "The judge compares your tree with the expected one in level-order list form (<code>null</code> for a missing child)."],
    examples=[
        E(args=[[3, 2, 1, 6, 0, 5]], expected=[6, 3, 5, None, 2, 0, None, None, 1], why="6 is the maximum. Left part [3,2,1] gives 3 with right child 2 whose right child is 1; right part [0,5] gives 5 with left child 0."),
        E(args=[[3, 2, 1]], expected=[3, None, 2, None, 1]),
    ],
    constraints=["1 <= nums.length <= 1000", "0 <= nums[i] <= 1000", "All integers in nums are unique."],
    hints=["Follow the definition: find the maximum, split, recurse.",
           "Finding the maximum each time makes it O(n^2) in the worst case (a sorted array). Is there a one-pass method?",
           "Scan left to right with a stack of decreasing values. A new value pops smaller ones and adopts the last popped as its left child, then becomes the right child of the new stack top."],
    starter=TN + "class Solution:\n    def constructMaximumBinaryTree(self, nums: List[int]) -> Optional[TreeNode]:\n        pass\n",
    edges=[[[5]], [[1, 2]], [[2, 1]], [list(range(1, 9))], [list(range(8, 0, -1))], [[1, 5, 2, 4, 3]], [list(range(300, 0, -1))]],
    oracle=mbt_oracle, gen=mbt_gen, n_random=22,
    solutions=[
        sol("Recursive split", "O(n^2) worst, O(n log n) average", "O(n)", "Find the maximum in the current index range, make it the root and recurse on the two sides.",
            """
class Solution:
    def constructMaximumBinaryTree(self, nums: List[int]) -> Optional[TreeNode]:
        def build(lo, hi):
            if lo >= hi:
                return None
            i = lo
            for k in range(lo, hi):
                if nums[k] > nums[i]:
                    i = k
            node = TreeNode(nums[i])
            node.left = build(lo, i)
            node.right = build(i + 1, hi)
            return node

        return build(0, len(nums))
"""),
        sol("Monotonic stack", "O(n)", "O(n)", "Keep a stack of nodes with decreasing values. The popped nodes form the new node's left subtree; the new node becomes the right child of whatever is left on the stack.",
            """
class Solution:
    def constructMaximumBinaryTree(self, nums: List[int]) -> Optional[TreeNode]:
        stack = []
        for x in nums:
            node = TreeNode(x)
            last = None
            while stack and stack[-1].val < x:
                last = stack.pop()
            node.left = last
            if stack:
                stack[-1].right = node
            stack.append(node)
        return stack[0]
"""),
    ],
)


# ======================================================= 662 Maximum Width of Binary Tree
def width_oracle(arr):
    root = tb(arr)
    if not root:
        return 0
    best, cur = 0, [(root, 0)]
    while cur:
        best = max(best, cur[-1][1] - cur[0][1] + 1)
        nxt = []
        for node, i in cur:
            if node.l:
                nxt.append((node.l, 2 * i))
            if node.r:
                nxt.append((node.r, 2 * i + 1))
        cur = nxt
    return best


def width_gen(rng):
    n = rng.randint(1, 16)
    return [rand_tree(rng, n, 1, 9, False, rng.choice([0, 0, 0.5, 0.9]))]


import random as _random  # noqa: E402

_wrng = _random.Random(662)
WIDTH = prob(
    662, "Maximum Width of Binary Tree", "Medium", ["tree", "depth-first-search", "breadth-first-search", "binary-tree"], "widthOfBinaryTree", ["root"],
    arg_types=["tree_node"],
    desc=["The width of one level of a binary tree is the distance between its leftmost and rightmost <b>non-empty</b> nodes, counting the empty positions between them as if the tree were complete (every node having two child slots). Return the largest width over all levels.",
          "The answer fits in a signed 32-bit integer.",
          TREE_NOTE],
    examples=[
        E(args=[[1, 3, 2, 5, 3, None, 9]], expected=4, why="The last level holds 5, 3, (empty), 9 in positions 0..3, so its width is 4."),
        E(args=[[1, 3, 2, 5, None, None, 9, 6, None, 7]], expected=7),
        E(args=[[1, 3, 2, 5]], expected=2),
    ],
    constraints=["1 <= number of nodes <= 3000", "-100 <= Node.val <= 100"],
    hints=["Number the nodes as in a heap: root = 0, children of i are 2i and 2i + 1.",
           "With a BFS, the width of a level is (index of last) - (index of first) + 1.",
           "Indices can grow very large on deep trees; subtracting the first index of the level keeps them small (Python integers do not overflow anyway)."],
    starter=TN + "class Solution:\n    def widthOfBinaryTree(self, root: Optional[TreeNode]) -> int:\n        pass\n",
    edges=[[[1]], [[1, 2]], [[1, None, 2]], [[1, 2, 3, 4, 5, 6, 7]], [rand_tree(_wrng, 30, 1, 9, False, 1.0)], [rand_tree(_wrng, 45, 1, 9, False, 1.0)]],
    oracle=width_oracle, gen=width_gen, n_random=22,
    solutions=[
        sol("BFS with heap-style indices", "O(n)", "O(w)", "Queue entries carry (node, index). At every level subtract the first index to keep numbers small, and take last - first + 1.",
            """
class Solution:
    def widthOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        best = 0
        level = [(root, 0)]
        while level:
            first = level[0][1]
            best = max(best, level[-1][1] - first + 1)
            nxt = []
            for node, i in level:
                i -= first
                if node.left:
                    nxt.append((node.left, 2 * i))
                if node.right:
                    nxt.append((node.right, 2 * i + 1))
            level = nxt
        return best
"""),
        sol("DFS remembering the first index per depth", "O(n)", "O(h)", "Visit left before right; the first time a depth is seen, store its index. Every later node on that depth gives a width of index - first + 1.",
            """
class Solution:
    def widthOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        first = {}
        best = 0

        def dfs(node, depth, idx):
            nonlocal best
            if not node:
                return
            first.setdefault(depth, idx)
            best = max(best, idx - first[depth] + 1)
            dfs(node.left, depth + 1, 2 * idx)
            dfs(node.right, depth + 1, 2 * idx + 1)

        dfs(root, 0, 0)
        return best
"""),
    ],
)


# ======================================================= 297 Serialize and Deserialize Binary Tree
def sd_gen(rng):
    n = rng.randint(0, 15)
    return [rand_tree(rng, n, -50, 50, False, 0.3 if rng.random() < 0.3 else 0.0) if n else []]


SD_STARTER = ("# Definition for a binary tree node (provided by the judge):\n# class TreeNode: val, left, right\n\n"
              "class Codec:\n\n    def serialize(self, root):\n        \"\"\"Encode a tree to a single string.\"\"\"\n        pass\n\n"
              "    def deserialize(self, data):\n        \"\"\"Decode your string back to the tree and return its root.\"\"\"\n        pass\n\n\n"
              "class Solution:\n    # The judge's entry point: do not change it. It serializes the tree and deserializes the result.\n"
              "    def roundTrip(self, root: Optional[TreeNode]) -> Optional[TreeNode]:\n"
              "        codec = Codec()\n        return codec.deserialize(codec.serialize(root))\n")
SD_PRE = "\n\nclass Solution:\n    def roundTrip(self, root: Optional[TreeNode]) -> Optional[TreeNode]:\n        codec = Codec()\n        return codec.deserialize(codec.serialize(root))\n"

SERDE = prob(
    297, "Serialize and Deserialize Binary Tree", "Hard", ["string", "tree", "depth-first-search", "breadth-first-search", "design", "binary-tree"], "roundTrip", ["root"],
    arg_types=["tree_node"], return_type="tree_node",
    check_fn=lambda raw, expected: "isinstance(Codec().serialize(root), str)",
    desc=["Design your own text format for binary trees. Implement <code>Codec.serialize(root)</code>, which turns a tree into a <b>string</b>, and <code>Codec.deserialize(data)</code>, which rebuilds exactly the same tree (same shape, same values) from that string. The format is entirely up to you.",
          "The judge calls <code>Solution.roundTrip(root)</code> from the starter, which runs <code>deserialize(serialize(root))</code> and compares the rebuilt tree with the original. It also checks that <code>serialize</code> returns a <code>str</code>, and the same <code>Codec</code> must work on a fresh instance (do not rely on state kept between the calls).",
          TREE_NOTE],
    examples=[
        E(args=[[1, 2, 3, None, None, 4, 5]], expected=[1, 2, 3, None, None, 4, 5], out="[1,2,3,null,null,4,5]", why="Any format works as long as the round trip restores this tree."),
        E(args=[[]], expected=[], out="[]"),
    ],
    constraints=["0 <= number of nodes <= 10^4", "-1000 <= Node.val <= 1000"],
    hints=["A preorder traversal alone is ambiguous, but it becomes unambiguous once you also write a marker for every missing child.",
           "Write values separated by a delimiter (for example a comma) and use a token such as 'N' for None. Deserialize by consuming tokens in the same preorder.",
           "A level-order (BFS) encoding with 'null' markers works too: deserialize with a queue, attaching two tokens per dequeued node."],
    starter=SD_STARTER,
    edges=[[[]], [[1]], [[1, 2]], [[1, None, 2]], [[-1000, 1000, -1000, None, 0]], [rand_tree(_random.Random(297), 1200, -1000, 1000, False, 1.0)], [rand_tree(_random.Random(298), 600, -1000, 1000)]],
    oracle=ident_oracle, gen=sd_gen, n_random=20,
    solutions=[
        sol("Preorder with null markers", "O(n)", "O(n)", "Preorder: write the value or 'N', comma separated. Rebuild by reading tokens in the same order with a recursive helper.",
            """
class Codec:

    def serialize(self, root):
        out = []
        stack = [root]
        while stack:
            node = stack.pop()
            if node is None:
                out.append("N")
            else:
                out.append(str(node.val))
                stack.append(node.right)
                stack.append(node.left)
        return ",".join(out)

    def deserialize(self, data):
        tokens = iter(data.split(","))

        def build():
            t = next(tokens)
            if t == "N":
                return None
            node = TreeNode(int(t))
            node.left = build()
            node.right = build()
            return node

        return build()
""" + SD_PRE),
        sol("Level-order (BFS) with null markers", "O(n)", "O(n)", "Write nodes level by level with 'N' for gaps. To rebuild, keep a queue of nodes waiting for children and consume two tokens per node.",
            """
class Codec:

    def serialize(self, root):
        out, queue = [], deque([root])
        while queue:
            node = queue.popleft()
            if node is None:
                out.append("N")
            else:
                out.append(str(node.val))
                queue.append(node.left)
                queue.append(node.right)
        return ",".join(out)

    def deserialize(self, data):
        tokens = data.split(",")
        if tokens[0] == "N":
            return None
        root = TreeNode(int(tokens[0]))
        queue, i = deque([root]), 1
        while queue:
            node = queue.popleft()
            if tokens[i] != "N":
                node.left = TreeNode(int(tokens[i]))
                queue.append(node.left)
            i += 1
            if tokens[i] != "N":
                node.right = TreeNode(int(tokens[i]))
                queue.append(node.right)
            i += 1
        return root
""" + SD_PRE),
    ],
)


# ======================================================= 208 Implement Trie (Prefix Tree)
def trie_oracle(ops, args):
    words, out = [], []
    for op, a in zip(ops, args):
        if op == "Trie":
            words = []
            out.append(None)
        elif op == "insert":
            words.append(a[0])
            out.append(None)
        elif op == "search":
            out.append(a[0] in words)
        else:
            out.append(any(w.startswith(a[0]) for w in words))
    return out


def trie_gen(rng):
    alpha = "abc"
    ops, args = ["Trie"], [[]]
    for _ in range(rng.randint(6, 22)):
        op = rng.choice(["insert", "insert", "search", "startsWith", "startsWith"])
        w = "".join(rng.choice(alpha) for _ in range(rng.randint(1, 4)))
        ops.append(op)
        args.append([w])
    return {"ops": ops, "args": args}


TRIE = prob(
    208, "Implement Trie (Prefix Tree)", "Medium", ["hash-table", "string", "design", "trie"], "", [],
    style="design",
    desc=["Build a prefix tree (trie) for lowercase words. Implement <code>Trie()</code> to create an empty trie, <code>insert(word)</code> to add a word, <code>search(word)</code> to report whether that exact word was inserted before, and <code>startsWith(prefix)</code> to report whether any inserted word begins with the prefix.",
          "The tests call the methods in order; the first operation constructs the object."],
    examples=[
        E(ops=["Trie", "insert", "search", "search", "startsWith", "insert", "search"],
          args=[[], ["apple"], ["apple"], ["app"], ["app"], ["app"], ["app"]],
          expected=[None, None, True, False, True, None, True],
          why="\"app\" is only a prefix of \"apple\" until it is inserted itself."),
    ],
    constraints=["1 <= word.length, prefix.length <= 2000", "word and prefix contain only lowercase English letters", "At most 3 * 10^4 calls in total."],
    hints=["Store characters on the path from a root; each node maps a letter to a child node.",
           "Mark the node where an inserted word ends (a boolean flag). search needs the path AND the flag; startsWith needs only the path.",
           "Both operations walk the string character by character, so each costs O(length)."],
    starter=("class Trie:\n\n    def __init__(self):\n        pass\n\n    def insert(self, word: str) -> None:\n        pass\n\n"
             "    def search(self, word: str) -> bool:\n        pass\n\n    def startsWith(self, prefix: str) -> bool:\n        pass\n"),
    edges=[
        {"ops": ["Trie", "search", "startsWith"], "args": [[], ["a"], ["a"]]},
        {"ops": ["Trie", "insert", "insert", "search", "search", "startsWith", "startsWith"], "args": [[], ["ab"], ["abc"], ["ab"], ["abc"], ["abcd"], ["a"]]},
        {"ops": ["Trie", "insert", "insert", "search", "startsWith"], "args": [[], ["a"], ["a"], ["a"], ["b"]]},
    ],
    oracle=trie_oracle, gen=trie_gen, n_random=24,
    solutions=[
        sol("Nested dictionaries", "O(L) per operation", "O(total characters)", "Each node is a dict from character to child dict; a special key marks the end of a word.",
            """
class Trie:

    def __init__(self):
        self.root = {}

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True

    def _walk(self, s):
        node = self.root
        for ch in s:
            if ch not in node:
                return None
            node = node[ch]
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and "$" in node

    def startsWith(self, prefix: str) -> bool:
        return self._walk(prefix) is not None
"""),
        sol("Sets of words and of prefixes", "O(L) per operation", "O(total characters squared) worst", "Skip the tree: keep one set with every inserted word and another with every prefix of every inserted word.",
            """
class Trie:

    def __init__(self):
        self.words = set()
        self.prefixes = set()

    def insert(self, word: str) -> None:
        self.words.add(word)
        for i in range(1, len(word) + 1):
            self.prefixes.add(word[:i])

    def search(self, word: str) -> bool:
        return word in self.words

    def startsWith(self, prefix: str) -> bool:
        return prefix in self.prefixes
"""),
    ],
)


# ======================================================= 16 3Sum Closest
def tsc_oracle(nums, target):
    sums = {nums[i] + nums[j] + nums[k] for i in range(len(nums)) for j in range(i + 1, len(nums)) for k in range(j + 1, len(nums))}
    d = min(abs(s - target) for s in sums)
    closest = {s for s in sums if abs(s - target) == d}
    assert len(closest) == 1, "ambiguous test"
    return closest.pop()


def tsc_gen(rng):
    while True:
        n = rng.randint(3, 9)
        nums = [rng.randint(-12, 12) for _ in range(n)]
        target = rng.randint(-25, 25)
        try:
            tsc_oracle(nums, target)
        except AssertionError:
            continue
        return [nums, target]


TSUMC = prob(
    16, "3Sum Closest", "Medium", ["array", "two-pointers", "sort"], "threeSumClosest", ["nums", "target"],
    desc=["Pick three elements of <code>nums</code> (three different positions) so that their sum is as near as possible to <code>target</code>. Return that sum.",
          "Every test has exactly one best sum, so no tie-breaking is needed."],
    examples=[
        E(args=[[-1, 2, 1, -4], 1], expected=2, why="-1 + 2 + 1 = 2 is the nearest achievable sum to 1."),
        E(args=[[0, 0, 0], 1], expected=0),
    ],
    constraints=["3 <= nums.length <= 500", "-1000 <= nums[i] <= 1000", "-10^4 <= target <= 10^4", "Exactly one sum is closest to the target."],
    hints=["Checking all triples is O(n^3), which is too slow for n = 500 in the worst case.",
           "Sort the array. Fix the first number, then look for the other two with two pointers.",
           "If the current sum is below target move the left pointer right, otherwise move the right pointer left. Track the sum with the smallest |sum - target|; stop early on an exact match."],
    starter="class Solution:\n    def threeSumClosest(self, nums: List[int], target: int) -> int:\n        pass\n",
    edges=[[[1, 1, 1], 5], [[-5, -5, -5], 100], [[1, 2, 3, 4], 6], [[0, 1, 2], 0], [[-1, 0, 1, 1, 55], 3]],
    oracle=tsc_oracle, gen=tsc_gen, n_random=24,
    solutions=[
        sol("Sort + two pointers", "O(n^2)", "O(1) besides sorting", "After sorting, fix index i and move two pointers inward over the rest, updating the best sum seen.",
            """
class Solution:
    def threeSumClosest(self, nums: List[int], target: int) -> int:
        nums = sorted(nums)
        best = nums[0] + nums[1] + nums[2]
        for i in range(len(nums) - 2):
            lo, hi = i + 1, len(nums) - 1
            while lo < hi:
                s = nums[i] + nums[lo] + nums[hi]
                if abs(s - target) < abs(best - target):
                    best = s
                if s == target:
                    return s
                if s < target:
                    lo += 1
                else:
                    hi -= 1
        return best
"""),
        sol("Sort + binary search for the third number", "O(n^2 log n)", "O(1) besides sorting", "For each pair (i, j) binary search the position where target - nums[i] - nums[j] would sit and test its two neighbours.",
            """
class Solution:
    def threeSumClosest(self, nums: List[int], target: int) -> int:
        nums = sorted(nums)
        n = len(nums)
        best = nums[0] + nums[1] + nums[2]
        for i in range(n - 2):
            for j in range(i + 1, n - 1):
                need = target - nums[i] - nums[j]
                k = bisect_left(nums, need, j + 1)
                for c in (k - 1, k):
                    if j < c < n:
                        s = nums[i] + nums[j] + nums[c]
                        if abs(s - target) < abs(best - target):
                            best = s
        return best
"""),
    ],
)


# ======================================================= 713 Subarray Product Less Than K
def sp_oracle(nums, k):
    c = 0
    for i in range(len(nums)):
        p = 1
        for j in range(i, len(nums)):
            p *= nums[j]
            if p < k:
                c += 1
    return c


def sp_gen(rng):
    n = rng.randint(1, 10)
    return [[rng.randint(1, 6) for _ in range(n)], rng.randint(0, 60)]


SUBPROD = prob(
    713, "Subarray Product Less Than K", "Medium", ["array", "sliding-window"], "numSubarrayProductLessThanK", ["nums", "k"],
    desc=["Given an array of positive integers <code>nums</code> and an integer <code>k</code>, count the contiguous subarrays whose elements multiply to a value strictly smaller than <code>k</code>."],
    examples=[
        E(args=[[10, 5, 2, 6], 100], expected=8, why="The valid subarrays are [10], [5], [2], [6], [10,5], [5,2], [2,6], [5,2,6]."),
        E(args=[[1, 2, 3], 0], expected=0),
    ],
    constraints=["1 <= nums.length <= 3 * 10^4", "1 <= nums[i] <= 1000", "0 <= k <= 10^6"],
    hints=["Because every number is at least 1, extending a subarray never lowers its product.",
           "For each right end, the valid left ends form a contiguous range that starts at some pointer `left`.",
           "Keep a running product; while it is >= k divide out nums[left] and advance. Then there are right - left + 1 valid subarrays ending at right. Handle k <= 1 separately."],
    starter="class Solution:\n    def numSubarrayProductLessThanK(self, nums: List[int], k: int) -> int:\n        pass\n",
    edges=[[[1], 1], [[1], 2], [[1, 1, 1], 2], [[5], 5], [[1000, 1000], 999999], [[2, 2, 2, 2], 9], [[1] * 12, 2]],
    oracle=sp_oracle, gen=sp_gen, n_random=22,
    solutions=[
        sol("Brute force with early break", "O(n^2)", "O(1)", "From each start extend while the product stays below k; every extension is one valid subarray. Stop at the first failure since products only grow.",
            """
class Solution:
    def numSubarrayProductLessThanK(self, nums: List[int], k: int) -> int:
        count = 0
        for i in range(len(nums)):
            prod = 1
            for j in range(i, len(nums)):
                prod *= nums[j]
                if prod >= k:
                    break
                count += 1
        return count
"""),
        sol("Sliding window", "O(n)", "O(1)", "Maintain the product of nums[left..right] and shrink from the left while it reaches k. All subarrays ending at right and starting in [left, right] are valid.",
            """
class Solution:
    def numSubarrayProductLessThanK(self, nums: List[int], k: int) -> int:
        if k <= 1:
            return 0
        prod, left, count = 1, 0, 0
        for right, x in enumerate(nums):
            prod *= x
            while prod >= k:
                prod //= nums[left]
                left += 1
            count += right - left + 1
        return count
"""),
    ],
)


# ======================================================= 720 Longest Word in Dictionary
def lw_oracle(words):
    ws = set(words)
    level, best = {""}, ""
    while True:
        nxt = {w for w in ws if w and w[:-1] in level}
        if not nxt:
            return best
        level = nxt
        best = min(level)


def lw_gen(rng):
    n = rng.randint(1, 10)
    alpha = rng.choice(["ab", "abc"])
    return [["".join(rng.choice(alpha) for _ in range(rng.randint(1, 5))) for _ in range(n)]]


LONGWORD = prob(
    720, "Longest Word in Dictionary", "Medium", ["array", "hash-table", "string", "trie", "sort"], "longestWord", ["words"],
    desc=["A word is <i>buildable</i> if it can be assembled one letter at a time, where after each letter the partial word (a prefix of it) is itself in <code>words</code>. A one-letter word is buildable when it is in the list.",
          "Return the longest buildable word. If several have the maximum length, return the one that is smallest in dictionary order. Return the empty string if no word is buildable."],
    examples=[
        E(args=[["w", "wo", "wor", "worl", "world"]], expected="world"),
        E(args=[["a", "banana", "app", "appl", "ap", "apply", "apple"]], expected="apple", why="\"apply\" and \"apple\" are both buildable with length 5; \"apple\" is smaller."),
    ],
    constraints=["1 <= words.length <= 1000", "1 <= words[i].length <= 30", "words[i] consists of lowercase English letters"],
    hints=["Put all words in a set so prefix membership tests are O(1) on average.",
           "A word is buildable iff every proper prefix is in the set.",
           "Sort the words (shorter first, ties alphabetical) and extend a set of buildable words, or insert everything in a trie and DFS only through terminal nodes."],
    starter="class Solution:\n    def longestWord(self, words: List[str]) -> str:\n        pass\n",
    edges=[[["a"]], [["b", "a"]], [["ab", "abc"]], [["a", "ab", "b", "bc", "bcd"]], [["z", "zz", "zzz", "y", "yy", "yyy"]], [["abc", "ab", "a", "bc"]]],
    oracle=lw_oracle, gen=lw_gen, n_random=24,
    solutions=[
        sol("Sort and grow a set", "O(n log n * L)", "O(n * L)", "Process words by (length, alphabetical order). A word is buildable if its prefix without the last letter is buildable (or it has one letter). Track the best so far.",
            """
class Solution:
    def longestWord(self, words: List[str]) -> str:
        built = {""}
        best = ""
        for w in sorted(set(words), key=lambda x: (len(x), x)):
            if w[:-1] in built:
                built.add(w)
                if len(w) > len(best):
                    best = w
        return best
"""),
        sol("Trie + DFS through terminal nodes", "O(n * L)", "O(n * L)", "Insert all words in a trie with end flags and search depth-first, moving only to children that mark the end of a word, keeping the best word.",
            """
class Solution:
    def longestWord(self, words: List[str]) -> str:
        root = {}
        for w in words:
            node = root
            for ch in w:
                node = node.setdefault(ch, {})
            node["$"] = w
        best = ""
        stack = [root]
        while stack:
            node = stack.pop()
            for ch, child in node.items():
                if ch == "$":
                    continue
                if "$" in child:
                    w = child["$"]
                    if len(w) > len(best) or (len(w) == len(best) and w < best):
                        best = w
                    stack.append(child)
        return best
"""),
    ],
)


# ======================================================= 421 Maximum XOR of Two Numbers in an Array
def mx_oracle(nums):
    return max(a ^ b for a in nums for b in nums)


def mx_gen(rng):
    n = rng.randint(1, 8)
    hi = rng.choice([7, 31, 255, 2 ** 31 - 1])
    return [[rng.randint(0, hi) for _ in range(n)]]


MAXXOR = prob(
    421, "Maximum XOR of Two Numbers in an Array", "Medium", ["array", "hash-table", "bit-manipulation", "trie"], "findMaximumXOR", ["nums"],
    desc=["Given an array of non-negative integers, return the largest value of <code>nums[i] XOR nums[j]</code> over all pairs of indices <code>0 &lt;= i &lt;= j &lt; n</code> (a number XORed with itself gives 0, so a single-element array has answer 0)."],
    examples=[
        E(args=[[3, 10, 5, 25, 2, 8]], expected=28, why="5 XOR 25 = 28."),
        E(args=[[14, 70, 53, 83, 49, 91, 36, 80, 92, 51, 66, 70]], expected=127),
    ],
    constraints=["1 <= nums.length <= 2 * 10^5", "0 <= nums[i] <= 2^31 - 1"],
    hints=["Trying all pairs is O(n^2). Think bit by bit from the most significant bit.",
           "Greedy: build the answer one bit at a time. To test whether the answer can have bit b set, look at the prefixes (bits above and including b) of all numbers.",
           "If two prefixes a, c satisfy a XOR c == candidate, the bit can be set. A hash set of prefixes makes the test O(n) per bit, or use a binary trie to find each number's best partner."],
    starter="class Solution:\n    def findMaximumXOR(self, nums: List[int]) -> int:\n        pass\n",
    edges=[[[0]], [[5]], [[0, 0]], [[1, 2]], [[2 ** 31 - 1, 0]], [[8, 10, 2]], [[4, 6, 7]]],
    oracle=mx_oracle, gen=mx_gen, n_random=22,
    solutions=[
        sol("Greedy over bits with a prefix set", "O(32 n)", "O(n)", "For bit b from high to low, collect the prefixes of all numbers and try the answer with bit b set. It is feasible if some pair of prefixes XORs to that candidate.",
            """
class Solution:
    def findMaximumXOR(self, nums: List[int]) -> int:
        ans = 0
        mask = 0
        for b in range(30, -1, -1):
            mask |= 1 << b
            prefixes = {x & mask for x in nums}
            cand = ans | (1 << b)
            if any((cand ^ p) in prefixes for p in prefixes):
                ans = cand
        return ans
"""),
        sol("Binary trie", "O(32 n)", "O(32 n)", "Insert every number into a binary trie. For each number walk the trie preferring the opposite bit at every level; that path gives its best partner.",
            """
class Solution:
    def findMaximumXOR(self, nums: List[int]) -> int:
        root = {}
        for x in nums:
            node = root
            for b in range(30, -1, -1):
                node = node.setdefault((x >> b) & 1, {})
        best = 0
        for x in nums:
            node = root
            cur = 0
            for b in range(30, -1, -1):
                bit = (x >> b) & 1
                if (1 - bit) in node:
                    cur |= 1 << b
                    node = node[1 - bit]
                else:
                    node = node[bit]
            best = max(best, cur)
        return best
"""),
    ],
)


# ======================================================= 1593 Split a String Into the Max Number of Unique Substrings
def us_oracle(s):
    best = 0

    def go(i, used):
        nonlocal best
        if i == len(s):
            best = max(best, len(used))
            return
        for j in range(i + 1, len(s) + 1):
            piece = s[i:j]
            if piece not in used:
                go(j, used | {piece})

    go(0, frozenset())
    return best


def us_gen(rng):
    n = rng.randint(1, 12)
    return ["".join(rng.choice(rng.choice(["ab", "abc"])) for _ in range(n))]


UNIQSPLIT = prob(
    1593, "Split a String Into the Max Number of Unique Substrings", "Medium", ["hash-table", "string", "backtracking"], "maxUniqueSplit", ["s"],
    desc=["Cut the string <code>s</code> into consecutive non-empty pieces (the pieces joined in order give back <code>s</code>) such that no two pieces are equal. Return the largest number of pieces you can obtain."],
    examples=[
        E(args=["ababccc"], expected=5, why="One optimal split is a | b | ab | c | cc."),
        E(args=["aba"], expected=2, why="a | ba works; a | b | a would repeat \"a\"."),
        E(args=["aa"], expected=1),
    ],
    constraints=["1 <= s.length <= 16", "s contains only lowercase English letters"],
    hints=["With length at most 16 there are at most 2^15 ways to place cuts. Exhaustive search is allowed.",
           "Backtrack: choose the next piece s[i:j] not already used, recurse from j, then un-use it.",
           "Prune: if the pieces used so far plus the number of characters left (at most one piece per character) cannot beat the best answer, stop."],
    starter="class Solution:\n    def maxUniqueSplit(self, s: str) -> int:\n        pass\n",
    edges=[["a"], ["ab"], ["aaaa"], ["abcdef"], ["abababab"], ["ababccabcaabcb"], ["aaaaaaaaaaaaaaaa"], ["abcabcabcabc"]],
    oracle=us_oracle, gen=us_gen, n_random=20,
    solutions=[
        sol("Backtracking with pruning", "O(2^n) worst", "O(n)", "Try every next piece that is not used yet. Skip branches that cannot exceed the best count found (used + remaining characters <= best).",
            """
class Solution:
    def maxUniqueSplit(self, s: str) -> int:
        n = len(s)
        best = 0
        used = set()

        def go(i):
            nonlocal best
            if len(used) + (n - i) <= best:
                return
            if i == n:
                best = len(used)
                return
            for j in range(i + 1, n + 1):
                piece = s[i:j]
                if piece not in used:
                    used.add(piece)
                    go(j)
                    used.remove(piece)

        go(0)
        return best
"""),
        sol("Enumerate all cut masks", "O(2^n * n)", "O(n)", "Each of the n - 1 gaps either has a cut or not. For every mask cut the string, and if all pieces are distinct count them.",
            """
class Solution:
    def maxUniqueSplit(self, s: str) -> int:
        n = len(s)
        best = 1
        for mask in range(1 << (n - 1)):
            pieces, start = [], 0
            for i in range(n - 1):
                if mask >> i & 1:
                    pieces.append(s[start:i + 1])
                    start = i + 1
            pieces.append(s[start:])
            if len(set(pieces)) == len(pieces):
                best = max(best, len(pieces))
        return best
"""),
    ],
)


# ======================================================= 1456 Maximum Number of Vowels in a Substring of Given Length
def mv_oracle(s, k):
    return max(sum(c in "aeiou" for c in s[i:i + k]) for i in range(len(s) - k + 1))


def mv_gen(rng):
    n = rng.randint(1, 14)
    return ["".join(rng.choice("aeibcdxyz") for _ in range(n)), rng.randint(1, n)]


VOWELS = prob(
    1456, "Maximum Number of Vowels in a Substring of Given Length", "Medium", ["string", "sliding-window"], "maxVowels", ["s", "k"],
    desc=["Among all substrings of <code>s</code> that have exactly <code>k</code> characters, find the largest number of vowels (<code>a, e, i, o, u</code>) that any one of them contains."],
    examples=[
        E(args=["abciiidef", 3], expected=3, why="\"iii\" has three vowels."),
        E(args=["aeiou", 2], expected=2),
        E(args=["leetcode", 3], expected=2, why="\"lee\", \"eet\" and \"ode\" contain 2 vowels each."),
    ],
    constraints=["1 <= s.length <= 10^5", "s consists of lowercase English letters", "1 <= k <= s.length"],
    hints=["Counting vowels from scratch in every window is O(n * k).",
           "Slide the window one step: add the vowel status of the new character, subtract that of the character that left.",
           "Keep the maximum count seen after each step; stop early if it reaches k."],
    starter="class Solution:\n    def maxVowels(self, s: str, k: int) -> int:\n        pass\n",
    edges=[["a", 1], ["b", 1], ["bbbb", 2], ["aaaa", 4], ["abab", 4], ["rhythms", 3], ["ibpbhixfiouhdljnjfflpapptrxgcomvnb", 33]],
    oracle=mv_oracle, gen=mv_gen, n_random=22,
    solutions=[
        sol("Sliding window count", "O(n)", "O(1)", "Maintain the vowel count of the current k-window by adding the entering character and removing the leaving one.",
            """
class Solution:
    def maxVowels(self, s: str, k: int) -> int:
        vowels = set("aeiou")
        cur = sum(c in vowels for c in s[:k])
        best = cur
        for i in range(k, len(s)):
            cur += s[i] in vowels
            cur -= s[i - k] in vowels
            best = max(best, cur)
        return best
"""),
        sol("Prefix sums", "O(n)", "O(n)", "pre[i] counts vowels in s[:i]; a window ending at i has pre[i] - pre[i - k] vowels.",
            """
class Solution:
    def maxVowels(self, s: str, k: int) -> int:
        pre = [0]
        for c in s:
            pre.append(pre[-1] + (c in "aeiou"))
        return max(pre[i] - pre[i - k] for i in range(k, len(s) + 1))
"""),
    ],
)


# ======================================================= 1004 Max Consecutive Ones III
def ones3_oracle(nums, k):
    best = 0
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            if nums[i:j + 1].count(0) <= k:
                best = max(best, j - i + 1)
    return best


def ones3_gen(rng):
    n = rng.randint(1, 14)
    return [[1 if rng.random() < 0.6 else 0 for _ in range(n)], rng.randint(0, 4)]


ONES3 = prob(
    1004, "Max Consecutive Ones III", "Medium", ["array", "binary-search", "sliding-window", "prefix-sum"], "longestOnes", ["nums", "k"],
    desc=["<code>nums</code> holds only 0s and 1s. You may turn at most <code>k</code> of the 0s into 1s. Return the length of the longest run of consecutive 1s you can obtain."],
    examples=[
        E(args=[[1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], 2], expected=6),
        E(args=[[0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], 3], expected=10),
    ],
    constraints=["1 <= nums.length <= 10^5", "nums[i] is 0 or 1", "0 <= k <= nums.length"],
    hints=["Reformulate: find the longest subarray that contains at most k zeros.",
           "Use two pointers. Extend right; track how many zeros the window holds.",
           "When the zero count exceeds k, advance left until it is back to k."],
    starter="class Solution:\n    def longestOnes(self, nums: List[int], k: int) -> int:\n        pass\n",
    edges=[[[0], 0], [[0], 1], [[1], 0], [[0, 0, 0], 2], [[1, 1, 1], 0], [[1, 0, 1, 0, 1], 0], [[1, 0, 1, 0, 1], 5]],
    oracle=ones3_oracle, gen=ones3_gen, n_random=22,
    solutions=[
        sol("Sliding window that shrinks", "O(n)", "O(1)", "Count zeros in the window; while the count exceeds k, move the left edge (reducing the count when a zero leaves).",
            """
class Solution:
    def longestOnes(self, nums: List[int], k: int) -> int:
        left = zeros = best = 0
        for right, x in enumerate(nums):
            if x == 0:
                zeros += 1
            while zeros > k:
                if nums[left] == 0:
                    zeros -= 1
                left += 1
            best = max(best, right - left + 1)
        return best
"""),
        sol("Non-shrinking window", "O(n)", "O(1)", "The window never gets smaller: when it holds too many zeros, slide it by one. Its final size is the answer.",
            """
class Solution:
    def longestOnes(self, nums: List[int], k: int) -> int:
        left = 0
        for right, x in enumerate(nums):
            k -= 1 - x
            if k < 0:
                k += 1 - nums[left]
                left += 1
        return len(nums) - left
"""),
    ],
)


# ======================================================= 1493 Longest Subarray of 1's After Deleting One Element
def del1_oracle(nums):
    best = 0
    for i in range(len(nums)):
        arr = nums[:i] + nums[i + 1:]
        run = 0
        for x in arr:
            run = run + 1 if x == 1 else 0
            best = max(best, run)
    return best


def del1_gen(rng):
    n = rng.randint(1, 14)
    p = rng.choice([0.4, 0.7, 0.9])
    return [[1 if rng.random() < p else 0 for _ in range(n)]]


DEL1 = prob(
    1493, "Longest Subarray of 1's After Deleting One Element", "Medium", ["array", "dynamic-programming", "sliding-window"], "longestSubarray", ["nums"],
    desc=["You are given a binary array. You <b>must</b> delete exactly one element (the array shrinks by one and the neighbours close up). After that, find the longest subarray consisting only of 1s, and return its length. If no 1s remain, return 0."],
    examples=[
        E(args=[[1, 1, 0, 1]], expected=3, why="Delete the 0 and the array becomes [1,1,1]."),
        E(args=[[0, 1, 1, 1, 0, 1, 1, 0, 1]], expected=5, why="Delete the 0 at index 4 to get 1,1,1,1,1 in the middle."),
        E(args=[[1, 1, 1]], expected=2, why="Deleting is mandatory, so one 1 must go."),
    ],
    constraints=["1 <= nums.length <= 10^5", "nums[i] is 0 or 1"],
    hints=["Deleting a 0 joins the run of 1s on its left with the run on its right.",
           "So the answer is the longest window with at most one zero, minus one (the deleted element).",
           "Alternatively precompute, for every index, the length of the run of 1s ending just before it and starting just after it; the best index maximises their sum."],
    starter="class Solution:\n    def longestSubarray(self, nums: List[int]) -> int:\n        pass\n",
    edges=[[[1]], [[0]], [[0, 0]], [[1, 1]], [[1, 0, 1]], [[1, 0, 0, 1, 1]], [[1] * 8], [[0, 1, 0, 1, 1, 0]]],
    oracle=del1_oracle, gen=del1_gen, n_random=22,
    solutions=[
        sol("Window with at most one zero", "O(n)", "O(1)", "Keep a window containing at most one zero; its length minus one is a candidate (one element, the zero or any 1 if there is no zero, gets deleted).",
            """
class Solution:
    def longestSubarray(self, nums: List[int]) -> int:
        left = zeros = best = 0
        for right, x in enumerate(nums):
            zeros += x == 0
            while zeros > 1:
                zeros -= nums[left] == 0
                left += 1
            best = max(best, right - left)
        return best
"""),
        sol("Runs of ones on both sides", "O(n)", "O(n)", "left[i] is the number of consecutive 1s ending right before i; right[i] the number starting right after i. Delete element i and the two runs join.",
            """
class Solution:
    def longestSubarray(self, nums: List[int]) -> int:
        n = len(nums)
        left = [0] * n
        right = [0] * n
        for i in range(1, n):
            left[i] = left[i - 1] + 1 if nums[i - 1] == 1 else 0
        for i in range(n - 2, -1, -1):
            right[i] = right[i + 1] + 1 if nums[i + 1] == 1 else 0
        return max(left[i] + right[i] for i in range(n))
"""),
    ],
)


# ======================================================= 41 First Missing Positive
def fmp_oracle(nums):
    s = set(nums)
    i = 1
    while i in s:
        i += 1
    return i


def fmp_gen(rng):
    n = rng.randint(1, 10)
    return [[rng.randint(-3, 12) for _ in range(n)]]


FMP = prob(
    41, "First Missing Positive", "Hard", ["array", "hash-table"], "firstMissingPositive", ["nums"],
    desc=["Given an unsorted array of integers, return the smallest positive integer (1, 2, 3, ...) that does not appear in it.",
          "A solution that runs in O(n) time and uses O(1) extra space (you may rearrange the input array) is the goal."],
    examples=[
        E(args=[[1, 2, 0]], expected=3),
        E(args=[[3, 4, -1, 1]], expected=2),
        E(args=[[7, 8, 9, 11, 12]], expected=1),
    ],
    constraints=["1 <= nums.length <= 10^5", "-2^31 <= nums[i] <= 2^31 - 1"],
    hints=["The answer is always in the range 1..n+1, where n is the array length. Why?",
           "Only values in 1..n matter. Use the array itself as a presence table: value v belongs at index v - 1.",
           "Cyclic placement: while nums[i] is in 1..n and nums[nums[i] - 1] != nums[i], swap it to its home slot. Then the first index i with nums[i] != i + 1 gives the answer i + 1."],
    starter="class Solution:\n    def firstMissingPositive(self, nums: List[int]) -> int:\n        pass\n",
    edges=[[[1]], [[2]], [[-1]], [[1, 1]], [[2, 2]], [[1, 2, 3, 4]], [[2, 1]], [[0, 2, 2, 1, 1]], [[2147483647, 1]], [[4, 3, 2, 1]]],
    oracle=fmp_oracle, gen=fmp_gen, n_random=22,
    solutions=[
        sol("Cyclic placement in the array", "O(n)", "O(1)", "Swap each value v in 1..n into slot v - 1. Afterwards the first slot that does not hold index + 1 reveals the answer; if all are right the answer is n + 1.",
            """
class Solution:
    def firstMissingPositive(self, nums: List[int]) -> int:
        n = len(nums)
        for i in range(n):
            while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
                j = nums[i] - 1
                nums[i], nums[j] = nums[j], nums[i]
        for i in range(n):
            if nums[i] != i + 1:
                return i + 1
        return n + 1
"""),
        sol("Hash set", "O(n)", "O(n)", "Put all values in a set and count up from 1 until a number is missing. Simple, but it uses linear extra space.",
            """
class Solution:
    def firstMissingPositive(self, nums: List[int]) -> int:
        seen = set(nums)
        i = 1
        while i in seen:
            i += 1
        return i
"""),
    ],
)


# ======================================================= 37 Sudoku Solver
import json  # noqa: E402
import random as _rnd  # noqa: E402


def G(rows):
    return [list(r) for r in rows]


SUDOKU_PUZZLE = G(["53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1", "7...2...6", ".6....28.", "...419..5", "....8..79"])
SUDOKU_SOLVED = G(["534678912", "672195348", "198342567", "859761423", "426853791", "713924856", "961537284", "287419635", "345286179"])


def sud_solve(board):
    """Independent solver: most-constrained-cell backtracking over candidate sets. Returns the solved board."""
    b = [row[:] for row in board]
    cand = lambda r, c: {str(d) for d in range(1, 10)} - {b[r][k] for k in range(9)} - {b[k][c] for k in range(9)} - \
        {b[i][j] for i in range(r // 3 * 3, r // 3 * 3 + 3) for j in range(c // 3 * 3, c // 3 * 3 + 3)}

    def go():
        best, opts = None, None
        for r in range(9):
            for c in range(9):
                if b[r][c] == ".":
                    o = cand(r, c)
                    if not o:
                        return False
                    if opts is None or len(o) < len(opts):
                        best, opts = (r, c), o
        if best is None:
            return True
        r, c = best
        for d in sorted(opts):
            b[r][c] = d
            if go():
                return True
        b[r][c] = "."
        return False

    assert go()
    return b


def sud_check(raw, expected):
    return ("result is None and (lambda G: all(sorted(row) == list('123456789') for row in board) and "
            "all(sorted(board[r][c] for r in range(9)) == list('123456789') for c in range(9)) and "
            "all(sorted(board[r][c] for r in range(br, br + 3) for c in range(bc, bc + 3)) == list('123456789') "
            "for br in (0, 3, 6) for bc in (0, 3, 6)) and "
            "all(G[r][c] == '.' or G[r][c] == board[r][c] for r in range(9) for c in range(9)))(%s)" % json.dumps(raw[0], separators=(",", ":")))


def sud_puzzle(rng, blanks):
    base = 3
    pattern = lambda r, c: (base * (r % base) + r // base + c) % 9
    shuf = lambda s: rng.sample(list(s), len(s))
    rows = [g * base + r for g in shuf(range(base)) for r in shuf(range(base))]
    cols = [g * base + c for g in shuf(range(base)) for c in shuf(range(base))]
    nums = shuf(range(1, 10))
    full = [[str(nums[pattern(r, c)]) for c in cols] for r in rows]
    cells = rng.sample([(r, c) for r in range(9) for c in range(9)], blanks)
    for r, c in cells:
        full[r][c] = "."
    return full


def sud_gen(rng):
    return [sud_puzzle(rng, rng.randint(25, 48))]


def sud_oracle(board):
    return sud_solve(board)


def sud_edge(seed, blanks):
    return [sud_puzzle(_rnd.Random(seed), blanks)]


SUDOKU = prob(
    37, "Sudoku Solver", "Hard", ["array", "hash-table", "backtracking", "matrix"], "solveSudoku", ["board"],
    check_fn=sud_check, no_expected=True,
    desc=["Fill in a partially completed 9 x 9 Sudoku grid. Each cell holds a digit character <code>'1'</code>..<code>'9'</code> or <code>'.'</code> for an empty cell. When you are done, every row, every column and each of the nine 3 x 3 boxes must contain the digits 1 to 9 exactly once, and the digits that were given at the start must be unchanged.",
          "Modify <code>board</code> <b>in place</b> and return nothing. Every puzzle has at least one solution; the judge accepts any valid completion."],
    examples=[
        E(args=[SUDOKU_PUZZLE], expected=SUDOKU_SOLVED, out="the board is completed in place as\n" + "\n".join("".join(r) for r in SUDOKU_SOLVED),
          why="Every empty cell is filled so that rows, columns and boxes each contain 1-9 once."),
    ],
    constraints=["board.length == 9 and board[i].length == 9", "board[i][j] is a digit '1'-'9' or '.'", "The puzzle has a valid solution."],
    hints=["Treat it as a search: pick an empty cell, try each digit that does not clash, recurse, undo on failure.",
           "To test a digit quickly keep one set (or bitmask) per row, per column and per box instead of rescanning the grid.",
           "Choose the empty cell with the fewest candidates first (or at least scan empties in a fixed order); that prunes most of the search."],
    starter="class Solution:\n    def solveSudoku(self, board: List[List[str]]) -> None:\n        \"\"\"Do not return anything, modify board in-place instead.\"\"\"\n        pass\n",
    edges=[[[row[:] for row in SUDOKU_SOLVED]],
           [[["." if (i, j) == (4, 4) else ch for j, ch in enumerate(row)] for i, row in enumerate(SUDOKU_SOLVED)]],
           sud_edge(37001, 20), sud_edge(37002, 40), sud_edge(37003, 50)],
    oracle=sud_oracle, gen=sud_gen, n_random=18,
    solutions=[
        sol("Backtracking with row/column/box sets", "O(9^k) worst for k empty cells, fast in practice", "O(81)", "Record which digits are used in every row, column and box. Visit the empty cells in order and try each unused digit, undoing the choice when the rest cannot be completed.",
            """
class Solution:
    def solveSudoku(self, board: List[List[str]]) -> None:
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        boxes = [set() for _ in range(9)]
        empties = []
        for r in range(9):
            for c in range(9):
                ch = board[r][c]
                if ch == ".":
                    empties.append((r, c))
                else:
                    rows[r].add(ch)
                    cols[c].add(ch)
                    boxes[r // 3 * 3 + c // 3].add(ch)

        def solve(i):
            if i == len(empties):
                return True
            r, c = empties[i]
            b = r // 3 * 3 + c // 3
            for d in "123456789":
                if d not in rows[r] and d not in cols[c] and d not in boxes[b]:
                    board[r][c] = d
                    rows[r].add(d)
                    cols[c].add(d)
                    boxes[b].add(d)
                    if solve(i + 1):
                        return True
                    rows[r].remove(d)
                    cols[c].remove(d)
                    boxes[b].remove(d)
            board[r][c] = "."
            return False

        solve(0)
"""),
        sol("Bitmasks + most-constrained cell first", "O(9^k) worst, much faster in practice", "O(81)", "Store used digits as 9-bit masks. At each step find the empty cell with the fewest candidate digits (a dead end if zero) and branch only on those.",
            """
class Solution:
    def solveSudoku(self, board: List[List[str]]) -> None:
        rows, cols, boxes = [0] * 9, [0] * 9, [0] * 9
        empties = []
        for r in range(9):
            for c in range(9):
                if board[r][c] == ".":
                    empties.append((r, c))
                else:
                    bit = 1 << (int(board[r][c]) - 1)
                    rows[r] |= bit
                    cols[c] |= bit
                    boxes[r // 3 * 3 + c // 3] |= bit

        def solve():
            best, best_mask, best_cnt = None, 0, 10
            for r, c in empties:
                if board[r][c] != ".":
                    continue
                mask = 511 & ~(rows[r] | cols[c] | boxes[r // 3 * 3 + c // 3])
                cnt = bin(mask).count("1")
                if cnt == 0:
                    return False
                if cnt < best_cnt:
                    best, best_mask, best_cnt = (r, c), mask, cnt
            if best is None:
                return True
            r, c = best
            b = r // 3 * 3 + c // 3
            for d in range(9):
                bit = 1 << d
                if best_mask & bit:
                    board[r][c] = str(d + 1)
                    rows[r] |= bit
                    cols[c] |= bit
                    boxes[b] |= bit
                    if solve():
                        return True
                    rows[r] ^= bit
                    cols[c] ^= bit
                    boxes[b] ^= bit
                    board[r][c] = "."
            return False

        solve()
"""),
    ],
)


# ======================================================= 632 Smallest Range Covering Elements from K Lists
def sr_oracle(nums):
    values = sorted({v for lst in nums for v in lst})
    best = None
    for a in values:
        b = -10 ** 18
        for lst in nums:
            ge = [v for v in lst if v >= a]
            if not ge:
                b = None
                break
            b = max(b, min(ge))
        if b is None:
            continue
        cand = (b - a, a, b)
        if best is None or cand < best:
            best = cand
    return [best[1], best[2]]


def sr_gen(rng):
    k = rng.randint(1, 4)
    return [[sorted(rng.randint(-10, 10) for _ in range(rng.randint(1, 4))) for _ in range(k)]]


SMALLRANGE = prob(
    632, "Smallest Range Covering Elements from K Lists", "Hard", ["array", "hash-table", "greedy", "sliding-window", "sort", "heap"], "smallestRange", ["nums"],
    desc=["You have <code>k</code> lists of integers and each list is sorted in non-decreasing order. Find the narrowest closed interval <code>[a, b]</code> that contains at least one number from every list.",
          "Interval <code>[a, b]</code> is narrower than <code>[c, d]</code> if <code>b - a &lt; d - c</code>, or if the lengths are equal and <code>a &lt; c</code>. Return the best interval as <code>[a, b]</code>."],
    examples=[
        E(args=[[[4, 10, 15, 24, 26], [0, 9, 12, 20], [5, 18, 22, 30]]], expected=[20, 24], why="20 is in list 2, 24 in list 1 and 22 in list 3."),
        E(args=[[[1, 2, 3], [1, 2, 3], [1, 2, 3]]], expected=[1, 1]),
    ],
    constraints=["nums.length == k", "1 <= k <= 3500", "1 <= nums[i].length <= 50", "-10^5 <= nums[i][j] <= 10^5", "nums[i] is sorted in non-decreasing order"],
    hints=["Any valid interval must contain one element of each list; its left end can be taken as the smallest of those chosen elements.",
           "Keep one pointer per list. The current interval is [smallest chosen, largest chosen]. To improve it you must move the pointer of the smallest element forward.",
           "A min-heap of (value, list, index) gives the smallest quickly while you track the running maximum. Stop when some list is exhausted. (Equivalent: merge all values with list ids and slide a window that covers every list.)"],
    starter="class Solution:\n    def smallestRange(self, nums: List[List[int]]) -> List[int]:\n        pass\n",
    edges=[[[[5]]], [[[1], [1]]], [[[1], [5]]], [[[1, 2, 3, 4, 5], [100]]], [[[1, 9], [4, 5], [3, 7]]], [[[-5, -5], [-5], [-5, 0]]]],
    oracle=sr_oracle, gen=sr_gen, n_random=24,
    solutions=[
        sol("Min-heap with a running maximum", "O(N log k)", "O(k)", "Start with the first element of every list. Repeatedly pop the smallest, compare [smallest, current max] with the best interval, and push the next element of the popped list (updating the max). Stop when a list runs out.",
            """
class Solution:
    def smallestRange(self, nums: List[List[int]]) -> List[int]:
        heap = [(lst[0], i, 0) for i, lst in enumerate(nums)]
        heapify(heap)
        cur_max = max(lst[0] for lst in nums)
        best = [heap[0][0], cur_max]
        while True:
            v, i, j = heappop(heap)
            if cur_max - v < best[1] - best[0]:
                best = [v, cur_max]
            if j + 1 == len(nums[i]):
                return best
            nv = nums[i][j + 1]
            cur_max = max(cur_max, nv)
            heappush(heap, (nv, i, j + 1))
"""),
        sol("Sort all values and slide a covering window", "O(N log N)", "O(N)", "Tag every value with its list id, sort, and slide a window that must contain all k ids. Whenever it covers everything, record it and shrink from the left.",
            """
class Solution:
    def smallestRange(self, nums: List[List[int]]) -> List[int]:
        k = len(nums)
        pairs = sorted((v, i) for i, lst in enumerate(nums) for v in lst)
        count = [0] * k
        have = 0
        left = 0
        best = None
        for v, i in pairs:
            if count[i] == 0:
                have += 1
            count[i] += 1
            while have == k:
                a = pairs[left][0]
                if best is None or v - a < best[1] - best[0]:
                    best = [a, v]
                j = pairs[left][1]
                count[j] -= 1
                if count[j] == 0:
                    have -= 1
                left += 1
        return best
"""),
    ],
)


# ======================================================= 327 Count of Range Sum
def crs_oracle(nums, lower, upper):
    c = 0
    for i in range(len(nums)):
        s = 0
        for j in range(i, len(nums)):
            s += nums[j]
            if lower <= s <= upper:
                c += 1
    return c


def crs_gen(rng):
    n = rng.randint(1, 12)
    lo = rng.randint(-8, 6)
    return [[rng.randint(-6, 6) for _ in range(n)], lo, lo + rng.randint(0, 8)]


RANGESUM = prob(
    327, "Count of Range Sum", "Hard", ["array", "binary-search", "divide-and-conquer", "binary-indexed-tree", "segment-tree", "merge-sort", "ordered-set"], "countRangeSum", ["nums", "lower", "upper"],
    desc=["Count the contiguous, non-empty subarrays of <code>nums</code> whose sum lies in the inclusive range <code>[lower, upper]</code>. Subarrays at different positions are counted separately even if they look the same."],
    examples=[
        E(args=[[-2, 5, -1], -2, 2], expected=3, why="The subarrays [-2], [-1] and [-2,5,-1] have sums -2, -1 and 2."),
        E(args=[[0], 0, 0], expected=1),
    ],
    constraints=["1 <= nums.length <= 10^5", "-2^31 <= nums[i] <= 2^31 - 1", "-10^5 <= lower <= upper <= 10^5", "The answer is guaranteed to fit in a 32-bit integer."],
    hints=["Use prefix sums P. The sum of nums[i..j-1] is P[j] - P[i]. You are counting pairs i < j with lower <= P[j] - P[i] <= upper.",
           "Checking all pairs is O(n^2). Counting pairs in a range of values smells like merge sort or a Fenwick tree.",
           "Merge sort the prefix sums: for each element in the left half, two pointers in the (sorted) right half give the number of partners in range. Or sweep j and query a Fenwick tree over compressed prefix values."],
    starter="class Solution:\n    def countRangeSum(self, nums: List[int], lower: int, upper: int) -> int:\n        pass\n",
    edges=[[[0, 0, 0], 0, 0], [[5], 1, 4], [[-1], -1, -1], [[1, 2, 3, 4], 3, 6], [[-2147483647, 0, -2147483647, 2147483647], -564, 3864], [[3, -3, 3, -3], 0, 0]],
    oracle=crs_oracle, gen=crs_gen, n_random=24,
    solutions=[
        sol("Merge sort on prefix sums", "O(n log^2 n) with the simple sort, O(n log n) with a true merge", "O(n)", "Count valid pairs while merge sorting the prefix array: for each left-half prefix, the right-half entries whose difference is in range form a contiguous block located with two moving pointers.",
            """
class Solution:
    def countRangeSum(self, nums: List[int], lower: int, upper: int) -> int:
        pre = [0]
        for x in nums:
            pre.append(pre[-1] + x)

        def sort(lo, hi):
            if hi - lo <= 1:
                return 0
            mid = (lo + hi) // 2
            cnt = sort(lo, mid) + sort(mid, hi)
            a = b = mid
            for i in range(lo, mid):
                while a < hi and pre[a] - pre[i] < lower:
                    a += 1
                while b < hi and pre[b] - pre[i] <= upper:
                    b += 1
                cnt += b - a
            pre[lo:hi] = sorted(pre[lo:hi])
            return cnt

        return sort(0, len(pre))
"""),
        sol("Fenwick tree over compressed prefix sums", "O(n log n)", "O(n)", "Sweep the prefix sums left to right. For each P[j] count earlier prefixes in [P[j] - upper, P[j] - lower] with a Fenwick tree indexed by the rank of the prefix value, then insert P[j].",
            """
class Solution:
    def countRangeSum(self, nums: List[int], lower: int, upper: int) -> int:
        pre = [0]
        for x in nums:
            pre.append(pre[-1] + x)
        vals = sorted(set(pre))
        size = len(vals)
        tree = [0] * (size + 1)

        def update(i):
            while i <= size:
                tree[i] += 1
                i += i & -i

        def query(i):
            total = 0
            while i > 0:
                total += tree[i]
                i -= i & -i
            return total

        ans = 0
        for p in pre:
            lo = bisect_left(vals, p - upper)
            hi = bisect_right(vals, p - lower)
            ans += query(hi) - query(lo)
            update(bisect_left(vals, p) + 1)
        return ans
"""),
    ],
)


# ======================================================= 995 Minimum Number of K Consecutive Bit Flips
def kbf_oracle(nums, k):
    n = len(nums)
    start = sum(b << i for i, b in enumerate(nums))
    goal = (1 << n) - 1
    masks = [((1 << k) - 1) << i for i in range(n - k + 1)]
    dist = {start: 0}
    q = deque([start])
    while q:
        x = q.popleft()
        if x == goal:
            return dist[x]
        for m in masks:
            y = x ^ m
            if y not in dist:
                dist[y] = dist[x] + 1
                q.append(y)
    return -1


def kbf_gen(rng):
    n = rng.randint(1, 10)
    return [[rng.randint(0, 1) for _ in range(n)], rng.randint(1, n)]


KFLIPS = prob(
    995, "Minimum Number of K Consecutive Bit Flips", "Hard", ["array", "bit-manipulation", "queue", "sliding-window", "prefix-sum"], "minKBitFlips", ["nums", "k"],
    desc=["<code>nums</code> is a binary array. One move picks a block of <code>k</code> adjacent positions and flips every bit in it (0 becomes 1, 1 becomes 0). Return the fewest moves needed to make the array contain only 1s, or -1 if that is impossible."],
    examples=[
        E(args=[[0, 1, 0], 1], expected=2),
        E(args=[[1, 1, 0], 2], expected=-1, why="Flipping any pair leaves a 0 somewhere."),
        E(args=[[0, 0, 0, 1, 0, 1, 1, 0], 3], expected=3, why="Flip [0..2], then [4..6], then [5..7]."),
    ],
    constraints=["1 <= nums.length <= 10^5", "1 <= k <= nums.length"],
    hints=["Look at the leftmost 0. Which move can fix it without disturbing positions to its left?",
           "Only the block that starts exactly at that 0. So the process is forced: scan left to right and flip whenever you see a 0 (if the block would run past the end, the answer is -1).",
           "Flipping the block physically costs O(k) each time. Instead remember how many active flips cover the current index (their parity tells you the real bit); remove a flip from the count once its block ends."],
    starter="class Solution:\n    def minKBitFlips(self, nums: List[int], k: int) -> int:\n        pass\n",
    edges=[[[1], 1], [[0], 1], [[0, 0], 2], [[0, 1], 2], [[1, 1, 1], 3], [[0, 0, 0, 0], 3], [[1, 0, 0, 1, 0, 1, 1, 0, 0, 1], 4], [[0, 0, 1, 1, 1, 0, 0], 3]],
    oracle=kbf_oracle, gen=kbf_gen, n_random=22,
    solutions=[
        sol("Greedy with real flips", "O(n * k)", "O(n)", "Scan left to right; at each 0 whose block fits, flip the next k elements for real and count the move. If a 0 is too close to the end, return -1.",
            """
class Solution:
    def minKBitFlips(self, nums: List[int], k: int) -> int:
        a = list(nums)
        n = len(a)
        moves = 0
        for i in range(n):
            if a[i] == 0:
                if i + k > n:
                    return -1
                for j in range(i, i + k):
                    a[j] ^= 1
                moves += 1
        return moves
"""),
        sol("Greedy with a queue of active flips", "O(n)", "O(k)", "Instead of flipping, keep the end positions of active flips in a queue. The effective bit is nums[i] XOR (number of active flips mod 2); when it is 0 start a new flip.",
            """
class Solution:
    def minKBitFlips(self, nums: List[int], k: int) -> int:
        n = len(nums)
        active = deque()
        moves = 0
        for i in range(n):
            if active and active[0] == i:
                active.popleft()
            if nums[i] ^ (len(active) & 1) == 0:
                if i + k > n:
                    return -1
                active.append(i + k)
                moves += 1
        return moves
"""),
    ],
)


# ======================================================= 828 Count Unique Characters of All Substrings
def ucs_oracle(s):
    total = 0
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            sub = s[i:j]
            total += sum(1 for ch in set(sub) if sub.count(ch) == 1)
    return total


def ucs_gen(rng):
    n = rng.randint(1, 11)
    return ["".join(rng.choice("ABCDE"[:rng.randint(1, 5)]) for _ in range(n))]


UNIQCHARS = prob(
    828, "Count Unique Characters of All Substrings of a Given String", "Hard", ["hash-table", "string", "dynamic-programming"], "uniqueLetterString", ["s"],
    desc=["The <i>unique score</i> of a string is the number of distinct characters that occur in it exactly once. For example, \"LEETCODE\" scores 5 (L, T, C, O, D).",
          "Return the sum of the unique scores of <b>all substrings</b> of <code>s</code>. Substrings are counted by position, so equal substrings found at different places each count. The result fits in a 32-bit integer."],
    examples=[
        E(args=["ABC"], expected=10, why="Substrings A, B, C, AB, BC and ABC score 1, 1, 1, 2, 2 and 3."),
        E(args=["ABA"], expected=8, why="ABA scores 1 (only B is unique); the others are A=1, B=1, A=1, AB=2, BA=2."),
        E(args=["LEETCODE"], expected=92),
    ],
    constraints=["1 <= s.length <= 10^5", "s consists of uppercase English letters"],
    hints=["Checking every substring is O(n^2) or worse. Flip the question: for each character occurrence, in how many substrings is it the only copy of that letter?",
           "If the same letter occurs at previous position p and next position q (or -1 and n when missing), the occurrence at i is unique in exactly (i - p) * (q - i) substrings.",
           "Keep the positions of each letter in a list, or the last two occurrences while scanning, and add up (i - p) * (q - i)."],
    starter="class Solution:\n    def uniqueLetterString(self, s: str) -> int:\n        pass\n",
    edges=[["A"], ["AA"], ["AB"], ["AAA"], ["ABAB"], ["ABCDEFG"], ["ZZZZYYYX"]],
    oracle=ucs_oracle, gen=ucs_gen, n_random=22,
    solutions=[
        sol("Contribution of every occurrence", "O(n)", "O(n)", "For an occurrence at index i with previous equal letter at p and next at q, exactly (i - p) * (q - i) substrings contain it as their only copy. Sum over all indices.",
            """
class Solution:
    def uniqueLetterString(self, s: str) -> int:
        n = len(s)
        pos = defaultdict(lambda: [-1])
        for i, ch in enumerate(s):
            pos[ch].append(i)
        total = 0
        for lst in pos.values():
            lst.append(n)
            for t in range(1, len(lst) - 1):
                total += (lst[t] - lst[t - 1]) * (lst[t + 1] - lst[t])
        return total
"""),
        sol("Quadratic scan with running unique count", "O(n^2)", "O(1)", "For every start index extend the end one character at a time, tracking how many letters currently occur once, and add that to the total.",
            """
class Solution:
    def uniqueLetterString(self, s: str) -> int:
        total = 0
        for i in range(len(s)):
            count = {}
            unique = 0
            for j in range(i, len(s)):
                c = count.get(s[j], 0) + 1
                count[s[j]] = c
                if c == 1:
                    unique += 1
                elif c == 2:
                    unique -= 1
                total += unique
        return total
"""),
    ],
)


# ======================================================= 30 Substring with Concatenation of All Words
def sc30_oracle(s, words):
    L, wl = len(words) * len(words[0]), len(words[0])
    target = sorted(words)
    return [i for i in range(len(s) - L + 1) if sorted(s[i + t:i + t + wl] for t in range(0, L, wl)) == target]


def sc30_gen(rng):
    alpha = rng.choice(["ab", "abc"])
    wl = rng.randint(1, 3)
    m = rng.randint(1, 3)
    words = ["".join(rng.choice(alpha) for _ in range(wl)) for _ in range(m)]
    if rng.random() < 0.7:
        pad = lambda: "".join(rng.choice(alpha) for _ in range(rng.randint(0, 3)))
        parts = [pad()]
        for _ in range(rng.randint(1, 2)):
            ws = words[:]
            rng.shuffle(ws)
            parts.append("".join(ws))
            parts.append(pad())
        s = "".join(parts)
    else:
        s = "".join(rng.choice(alpha) for _ in range(rng.randint(1, 14)))
    return [s, words]


CONCAT = prob(
    30, "Substring with Concatenation of All Words", "Hard", ["hash-table", "string", "sliding-window"], "findSubstring", ["s", "words"],
    compare="unordered",
    desc=["All strings in <code>words</code> have the same length (repeats are allowed). A <i>concatenation</i> is what you get by writing all of them next to each other in some order, using every word exactly once.",
          "Return every starting index in <code>s</code> where a substring equal to one such concatenation begins. The indices may be returned in any order."],
    examples=[
        E(args=["barfoothefoobarman", ["foo", "bar"]], expected=[0, 9], why="At 0 we read \"barfoo\" and at 9 \"foobar\"."),
        E(args=["wordgoodgoodgoodbestword", ["word", "good", "best", "word"]], expected=[]),
        E(args=["barfoofoobarthefoobarman", ["bar", "foo", "the"]], expected=[6, 9, 12]),
    ],
    constraints=["1 <= s.length <= 10^4", "1 <= words.length <= 5000", "1 <= words[i].length <= 30", "all words have the same length", "s and words[i] are lowercase English letters"],
    hints=["The concatenation has a known length: len(words) * len(word). For a start index, cut that stretch into word-sized chunks.",
           "Compare the multiset (Counter) of chunks with the multiset of words. That is the brute force: O(n * total length).",
           "Faster: run a sliding window over chunk boundaries separately for each of the wl possible offsets, adding and removing one word at a time while keeping counts."],
    starter="class Solution:\n    def findSubstring(self, s: str, words: List[str]) -> List[int]:\n        pass\n",
    edges=[["a", ["a"]], ["aaaaaa", ["a", "a"]], ["ab", ["ab"]], ["ab", ["ba"]], ["abababab", ["ab", "ba"]], ["aaaaaaaa", ["aa", "aa", "aa"]], ["lingmindraboofooowingdingbarrwingmonkeypoundcake", ["fooo", "barr", "wing", "ding", "wing"]]],
    oracle=sc30_oracle, gen=sc30_gen, n_random=24,
    solutions=[
        sol("Check every start with a Counter", "O(n * m * w)", "O(m * w)", "At each start index split the next m*w characters into words and compare their Counter with the Counter of words.",
            """
class Solution:
    def findSubstring(self, s: str, words: List[str]) -> List[int]:
        wl, m = len(words[0]), len(words)
        need = Counter(words)
        res = []
        for i in range(len(s) - wl * m + 1):
            seen = Counter(s[i + t * wl:i + (t + 1) * wl] for t in range(m))
            if seen == need:
                res.append(i)
        return res
"""),
        sol("Sliding window per offset", "O(n * w)", "O(m * w)", "For each of the wl alignments move a window in steps of one word. Keep a count of window words; shrink from the left when a word is over-used, record a hit when the window holds exactly m words, reset on a non-word.",
            """
class Solution:
    def findSubstring(self, s: str, words: List[str]) -> List[int]:
        wl, m = len(words[0]), len(words)
        need = Counter(words)
        res = []
        for off in range(wl):
            left = off
            cnt = Counter()
            got = 0
            for right in range(off, len(s) - wl + 1, wl):
                w = s[right:right + wl]
                if w in need:
                    cnt[w] += 1
                    got += 1
                    while cnt[w] > need[w]:
                        cnt[s[left:left + wl]] -= 1
                        left += wl
                        got -= 1
                    if got == m:
                        res.append(left)
                        cnt[s[left:left + wl]] -= 1
                        left += wl
                        got -= 1
                else:
                    cnt.clear()
                    got = 0
                    left = right + wl
        return res
"""),
    ],
)


# ======================================================= 630 Course Schedule III
def cs3_oracle(courses):
    n = len(courses)
    best = 0
    for mask in range(1 << n):
        chosen = sorted((courses[i] for i in range(n) if mask >> i & 1), key=lambda c: c[1])
        t, ok = 0, True
        for d, last in chosen:
            t += d
            if t > last:
                ok = False
                break
        if ok:
            best = max(best, len(chosen))
    return best


def cs3_gen(rng):
    n = rng.randint(1, 9)
    cs = []
    for _ in range(n):
        d = rng.randint(1, 6)
        cs.append([d, d + rng.randint(0, 12)])
    return [cs]


COURSES3 = prob(
    630, "Course Schedule III", "Hard", ["array", "greedy", "heap", "dynamic-programming"], "scheduleCourse", ["courses"],
    desc=["There are courses numbered by their position in <code>courses</code>, where <code>courses[i] = [duration, lastDay]</code> means course <code>i</code> takes <code>duration</code> days of continuous study and must be <b>finished</b> on or before day <code>lastDay</code>.",
          "You start on day 1, take one course at a time and cannot overlap courses. Return the maximum number of courses you can complete."],
    examples=[
        E(args=[[[100, 200], [200, 1300], [1000, 1250], [2000, 3200]]], expected=3, why="Take the first, third and second course in that order (finishing on days 100, 1100, 1300); the fourth no longer fits."),
        E(args=[[[1, 2]]], expected=1),
        E(args=[[[3, 2], [4, 3]]], expected=0),
    ],
    constraints=["1 <= courses.length <= 10^4", "1 <= duration, lastDay <= 10^4"],
    hints=["If you decide on a set of courses, doing them in order of deadline is always best.",
           "So sort by lastDay and add courses one by one. When the total time exceeds the current deadline, you must drop something.",
           "Drop the longest course taken so far (a max-heap of durations); that lowers the total time the most while losing just one course."],
    starter="class Solution:\n    def scheduleCourse(self, courses: List[List[int]]) -> int:\n        pass\n",
    edges=[[[[5, 5]]], [[[5, 4]]], [[[2, 2], [2, 2]]], [[[1, 1], [1, 2], [1, 3], [1, 4]]], [[[7, 16], [2, 3], [3, 12], [3, 14], [10, 19], [10, 16], [6, 8], [6, 11], [3, 13], [6, 16]]], [[[5, 15], [3, 19], [6, 7], [2, 10], [5, 16], [8, 14], [10, 11], [2, 19]]]],
    oracle=cs3_oracle, gen=cs3_gen, n_random=22,
    solutions=[
        sol("Greedy with a max-heap", "O(n log n)", "O(n)", "Sort by deadline. Add each course's duration to the running time and push it on a max-heap; if the time passes the deadline, pop the longest duration and subtract it.",
            """
class Solution:
    def scheduleCourse(self, courses: List[List[int]]) -> int:
        heap = []
        total = 0
        for duration, last in sorted(courses, key=lambda c: c[1]):
            heappush(heap, -duration)
            total += duration
            if total > last:
                total += heappop(heap)
        return len(heap)
"""),
        sol("DP over number of courses", "O(n^2)", "O(n)", "After sorting by deadline, dp[j] is the least total time needed to finish exactly j of the courses seen so far. Course (d, last) can extend dp[j-1] if dp[j-1] + d <= last.",
            """
class Solution:
    def scheduleCourse(self, courses: List[List[int]]) -> int:
        courses = sorted(courses, key=lambda c: c[1])
        n = len(courses)
        dp = [0] + [inf] * n
        for d, last in courses:
            for j in range(n, 0, -1):
                if dp[j - 1] + d <= last and dp[j - 1] + d < dp[j]:
                    dp[j] = dp[j - 1] + d
        return max(j for j in range(n + 1) if dp[j] < inf)
"""),
    ],
)


# ======================================================= 895 Maximum Frequency Stack
def fs_oracle(ops, args):
    stack, out = [], []
    for op, a in zip(ops, args):
        if op == "FreqStack":
            stack = []
            out.append(None)
        elif op == "push":
            stack.append(a[0])
            out.append(None)
        else:
            freq = Counter(stack)
            top = max(freq.values())
            for i in range(len(stack) - 1, -1, -1):
                if freq[stack[i]] == top:
                    out.append(stack.pop(i))
                    break
    return out


def fs_gen(rng):
    ops, args, size = ["FreqStack"], [[]], 0
    for _ in range(rng.randint(6, 24)):
        if size and rng.random() < 0.4:
            ops.append("pop")
            args.append([])
            size -= 1
        else:
            ops.append("push")
            args.append([rng.randint(0, 4)])
            size += 1
    return {"ops": ops, "args": args}


FREQSTACK = prob(
    895, "Maximum Frequency Stack", "Hard", ["hash-table", "stack", "design", "ordered-set"], "", [],
    style="design",
    desc=["Design a stack-like container of integers. <code>push(val)</code> adds a value. <code>pop()</code> removes and returns the value that currently occurs <b>most often</b> in the container; if several values tie for the highest count, remove the one whose most recent push is the latest.",
          "<code>FreqStack()</code> creates an empty container. <code>pop</code> is only called when it is not empty. The tests call the methods in order; the first operation constructs the object."],
    examples=[
        E(ops=["FreqStack", "push", "push", "push", "push", "push", "push", "pop", "pop", "pop", "pop"],
          args=[[], [5], [7], [5], [7], [4], [5], [], [], [], []],
          expected=[None, None, None, None, None, None, None, 5, 7, 5, 4],
          why="5 occurs three times, so it pops first. Then 5 and 7 tie at two; 7 was pushed more recently. Then 5 (two), and finally 4 (the latest of the one-count values)."),
    ],
    constraints=["0 <= val <= 10^9", "At most 2 * 10^4 calls to push and pop in total", "pop is never called on an empty stack"],
    hints=["Keep a counter of how many times each value is currently in the stack.",
           "Group the pushes by the frequency level they reached: the k-th copy of a value goes on the stack for level k.",
           "Maintain the highest level. pop takes the top of that level's stack, decrements the counter, and lowers the highest level if its stack becomes empty."],
    starter=("class FreqStack:\n\n    def __init__(self):\n        pass\n\n    def push(self, val: int) -> None:\n        pass\n\n    def pop(self) -> int:\n        pass\n"),
    edges=[
        {"ops": ["FreqStack", "push", "pop"], "args": [[], [1], []]},
        {"ops": ["FreqStack", "push", "push", "push", "pop", "pop", "pop"], "args": [[], [1], [2], [3], [], [], []]},
        {"ops": ["FreqStack", "push", "push", "push", "pop", "push", "pop", "pop", "pop"], "args": [[], [1], [1], [2], [], [2], [], [], []]},
    ],
    oracle=fs_oracle, gen=fs_gen, n_random=24,
    solutions=[
        sol("Stack per frequency level", "O(1) per operation", "O(n)", "count[v] is the number of copies of v. levels[k] is a stack of the values pushed when their count became k+1. Pop from the highest non-empty level.",
            """
class FreqStack:

    def __init__(self):
        self.count = defaultdict(int)
        self.levels = []

    def push(self, val: int) -> None:
        self.count[val] += 1
        c = self.count[val]
        if c > len(self.levels):
            self.levels.append([])
        self.levels[c - 1].append(val)

    def pop(self) -> int:
        val = self.levels[-1].pop()
        if not self.levels[-1]:
            self.levels.pop()
        self.count[val] -= 1
        return val
"""),
        sol("Heap ordered by (frequency, recency)", "O(log n) per operation", "O(n)", "Each push records (-new count, -push time, value) on a max-heap. The top entry is exactly the value with the highest count and, among ties, the latest push.",
            """
class FreqStack:

    def __init__(self):
        self.count = defaultdict(int)
        self.heap = []
        self.time = 0

    def push(self, val: int) -> None:
        self.count[val] += 1
        self.time += 1
        heappush(self.heap, (-self.count[val], -self.time, val))

    def pop(self) -> int:
        _, _, val = heappop(self.heap)
        self.count[val] -= 1
        return val
"""),
    ],
)


# ======================================================= 212 Word Search II
def ws2_oracle(board, words):
    m, n = len(board), len(board[0])

    def exists(word):
        def go(r, c, k, used):
            if board[r][c] != word[k]:
                return False
            if k == len(word) - 1:
                return True
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < m and 0 <= cc < n and (rr, cc) not in used and go(rr, cc, k + 1, used | {(r, c)} | {(rr, cc)}):
                    return True
            return False

        return any(go(r, c, 0, frozenset([(r, c)])) for r in range(m) for c in range(n))

    return [w for w in words if exists(w)]


def ws2_gen(rng):
    m, n = rng.randint(1, 3), rng.randint(1, 4)
    alpha = rng.choice(["ab", "abc", "abcd"])
    board = [[rng.choice(alpha) for _ in range(n)] for _ in range(m)]
    words = {"".join(rng.choice(alpha) for _ in range(rng.randint(1, 5))) for _ in range(rng.randint(1, 8))}
    return [board, sorted(words)]


WORDSEARCH2 = prob(
    212, "Word Search II", "Hard", ["array", "string", "backtracking", "trie", "matrix"], "findWords", ["board", "words"],
    compare="unordered",
    desc=["You get a grid of lowercase letters and a list of distinct words. A word can be traced in the grid by starting at any cell and repeatedly stepping to an orthogonally adjacent cell (up, down, left, right); no cell may be used twice within one word.",
          "Return all the words from the list that can be traced. Report each found word once; the order of the answer does not matter."],
    examples=[
        E(args=[[["o", "a", "a", "n"], ["e", "t", "a", "e"], ["i", "h", "k", "r"], ["i", "f", "l", "v"]], ["oath", "pea", "eat", "rain"]], expected=["eat", "oath"]),
        E(args=[[["a", "b"], ["c", "d"]], ["abcb"]], expected=[], why="b would have to be used twice."),
    ],
    constraints=["1 <= m, n <= 12", "board[i][j] is a lowercase letter", "1 <= words.length <= 3 * 10^4", "1 <= words[i].length <= 10", "all words are distinct"],
    hints=["Running a separate word search for each word is slow when there are many words that share prefixes.",
           "Insert all words into a trie, then do one DFS from each cell, walking the trie and the grid together.",
           "Stop a branch when the current letter has no trie child. When a node ends a word, record it and clear the marker so it is not reported twice; pruning emptied trie branches speeds things up."],
    starter="class Solution:\n    def findWords(self, board: List[List[str]], words: List[str]) -> List[str]:\n        pass\n",
    edges=[[[["a"]], ["a"]], [[["a"]], ["b"]], [[["a", "a"]], ["aaa"]], [[["a", "b"], ["c", "d"]], ["ab", "cb", "abdc", "acdb", "abcd"]], [[["a", "b", "c"], ["a", "e", "d"], ["a", "f", "g"]], ["abcdefg", "gfedcbaaa", "eaabcdgfa", "befa", "dgc", "ade"]]],
    oracle=ws2_oracle, gen=ws2_gen, n_random=24,
    solutions=[
        sol("Trie of all words + one DFS", "O(m * n * 4^L) worst, strongly pruned", "O(total word length)", "Walk the grid and the trie together. A found word is removed from the trie so it appears once, and leaf nodes are pruned away to stop useless exploration.",
            """
class Solution:
    def findWords(self, board: List[List[str]], words: List[str]) -> List[str]:
        root = {}
        for w in words:
            node = root
            for ch in w:
                node = node.setdefault(ch, {})
            node["$"] = w
        m, n = len(board), len(board[0])
        res = []

        def dfs(r, c, node):
            ch = board[r][c]
            nxt = node.get(ch)
            if nxt is None:
                return
            if "$" in nxt:
                res.append(nxt.pop("$"))
            board[r][c] = "#"
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < m and 0 <= cc < n and board[rr][cc] != "#":
                    dfs(rr, cc, nxt)
            board[r][c] = ch
            if not nxt:
                del node[ch]

        for r in range(m):
            for c in range(n):
                dfs(r, c, root)
        return res
"""),
        sol("Separate backtracking search per word", "O(W * m * n * 3^L)", "O(L)", "Run a standard word-search DFS for every word (with a visited set) and keep the words that succeed. Fine for few words, slow when there are many.",
            """
class Solution:
    def findWords(self, board: List[List[str]], words: List[str]) -> List[str]:
        m, n = len(board), len(board[0])

        def exists(word):
            def dfs(r, c, k):
                if board[r][c] != word[k]:
                    return False
                if k == len(word) - 1:
                    return True
                saved = board[r][c]
                board[r][c] = "#"
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < m and 0 <= cc < n and dfs(rr, cc, k + 1):
                        board[r][c] = saved
                        return True
                board[r][c] = saved
                return False

            return any(dfs(r, c, 0) for r in range(m) for c in range(n))

        return [w for w in words if exists(w)]
"""),
    ],
)


# ======================================================= 480 Sliding Window Median
def swm_oracle(nums, k):
    out = []
    for i in range(len(nums) - k + 1):
        w = sorted(nums[i:i + k])
        out.append(float(w[k // 2]) if k % 2 else (w[k // 2 - 1] + w[k // 2]) / 2)
    return out


def swm_gen(rng):
    n = rng.randint(1, 14)
    return [[rng.randint(-10, 10) for _ in range(n)], rng.randint(1, n)]


SLIDEMEDIAN = prob(
    480, "Sliding Window Median", "Hard", ["array", "hash-table", "sliding-window", "heap"], "medianSlidingWindow", ["nums", "k"],
    desc=["A window of size <code>k</code> slides over <code>nums</code> from the left end to the right end, moving one position at a time. For every position of the window report the median of the <code>k</code> numbers inside it. The median of an odd-sized window is its middle value once sorted; for an even size it is the average of the two middle values.",
          "Return the list of medians as floating-point numbers. Answers within 1e-5 of the true value are accepted."],
    examples=[
        E(args=[[1, 3, -1, -3, 5, 3, 6, 7], 3], expected=[1.0, -1.0, -1.0, 3.0, 5.0, 6.0]),
        E(args=[[1, 2, 3, 4, 2, 3, 1, 4, 2], 3], expected=[2.0, 3.0, 3.0, 3.0, 2.0, 3.0, 2.0]),
        E(args=[[1, 4, 2, 3], 4], expected=[2.5]),
    ],
    constraints=["1 <= k <= nums.length <= 10^5", "-2^31 <= nums[i] <= 2^31 - 1"],
    hints=["Sorting every window costs O(k log k) each: too slow for large k.",
           "Keep the current window in a sorted list. When the window moves, delete the outgoing value and insert the incoming one using binary search.",
           "For O(n log k) use two heaps (a max-heap for the lower half, a min-heap for the upper half) with lazy deletion of values that left the window."],
    starter="class Solution:\n    def medianSlidingWindow(self, nums: List[int], k: int) -> List[float]:\n        pass\n",
    edges=[[[5], 1], [[1, 2], 2], [[1, 2], 1], [[2147483647, 2147483647], 2], [[-2147483648, -2147483648, 2147483647], 2], [[1, 1, 1, 1], 3], [[7, 3, 5, 1], 4]],
    oracle=swm_oracle, gen=swm_gen, n_random=24,
    solutions=[
        sol("Sorted list with bisect", "O(n * k) worst (list insert/delete), fast in practice", "O(k)", "Keep the window sorted. Remove the leaving value with bisect_left and insort the entering one; read the middle element(s).",
            """
class Solution:
    def medianSlidingWindow(self, nums: List[int], k: int) -> List[float]:
        window = sorted(nums[:k])
        res = []
        for i in range(k, len(nums) + 1):
            if k % 2:
                res.append(float(window[k // 2]))
            else:
                res.append((window[k // 2 - 1] + window[k // 2]) / 2)
            if i == len(nums):
                break
            del window[bisect_left(window, nums[i - k])]
            insort(window, nums[i])
        return res
"""),
        sol("Two heaps with lazy deletion", "O(n log k)", "O(n)", "A max-heap holds the smaller half and a min-heap the larger half. Removing a value just marks it as delayed; stale tops are discarded when they surface. Sizes are tracked separately from the heaps.",
            """
class Solution:
    def medianSlidingWindow(self, nums: List[int], k: int) -> List[float]:
        small, large = [], []
        delayed = defaultdict(int)
        sizes = [0, 0]

        def prune(heap, neg):
            while heap:
                x = -heap[0] if neg else heap[0]
                if delayed[x] > 0:
                    delayed[x] -= 1
                    heappop(heap)
                else:
                    break

        def balance():
            if sizes[0] > sizes[1] + 1:
                heappush(large, -heappop(small))
                sizes[0] -= 1
                sizes[1] += 1
                prune(small, True)
            elif sizes[0] < sizes[1]:
                heappush(small, -heappop(large))
                sizes[0] += 1
                sizes[1] -= 1
                prune(large, False)

        def add(x):
            if not small or x <= -small[0]:
                heappush(small, -x)
                sizes[0] += 1
            else:
                heappush(large, x)
                sizes[1] += 1
            balance()

        def remove(x):
            delayed[x] += 1
            if x <= -small[0]:
                sizes[0] -= 1
                if x == -small[0]:
                    prune(small, True)
            else:
                sizes[1] -= 1
                if large and x == large[0]:
                    prune(large, False)
            balance()

        def median():
            return float(-small[0]) if k % 2 else (-small[0] + large[0]) / 2

        for x in nums[:k]:
            add(x)
        res = [median()]
        for i in range(k, len(nums)):
            add(nums[i])
            remove(nums[i - k])
            res.append(median())
        return res
"""),
    ],
)


# ======================================================= 472 Concatenated Words
def cw_oracle(words):
    out = []
    for w in words:
        others = set(words) - {w}

        def split(s):
            if not s:
                return True
            return any(s[:i] in others and split(s[i:]) for i in range(1, len(s) + 1))

        if split(w):
            out.append(w)
    return out


def cw_gen(rng):
    alpha = rng.choice(["a", "ab", "ab"])
    words = {"".join(rng.choice(alpha) for _ in range(rng.randint(1, 5))) for _ in range(rng.randint(2, 12))}
    words = sorted(words)
    rng.shuffle(words)
    return [words]


CONCATWORDS = prob(
    472, "Concatenated Words", "Hard", ["array", "string", "dynamic-programming", "depth-first-search", "trie"], "findAllConcatenatedWordsInADict", ["words"],
    compare="unordered",
    desc=["<code>words</code> is a list of distinct non-empty strings. A word is <i>concatenated</i> if it can be written as two or more words from the same list placed one after another (the pieces may repeat, and a word cannot use itself as a piece).",
          "Return every concatenated word in the list, in any order."],
    examples=[
        E(args=[["cat", "cats", "catsdogcats", "dog", "dogcatsdog", "hippopotamuses", "rat", "ratcatdogcat"]], expected=["catsdogcats", "dogcatsdog", "ratcatdogcat"]),
        E(args=[["cat", "dog", "catdog"]], expected=["catdog"]),
    ],
    constraints=["1 <= words.length <= 10^4", "1 <= words[i].length <= 30", "words[i] consists of lowercase English letters", "All strings in words are unique"],
    hints=["For one word, 'can it be split into dictionary words?' is the classic word-break problem.",
           "Only the word itself must be excluded as a piece. With a set of the other words, dp[i] = some j < i with dp[j] true and w[j:i] in the set.",
           "Alternatively sort by length and test each word against the set of shorter words seen so far, then add it to the set."],
    starter="class Solution:\n    def findAllConcatenatedWordsInADict(self, words: List[str]) -> List[str]:\n        pass\n",
    edges=[[["a"]], [["a", "aa"]], [["a", "aa", "aaa", "aaaa"]], [["ab", "ba", "abba", "baab"]], [["x", "y", "xy", "yx", "xyx", "q"]], [["a", "b", "ab", "abc", "c", "abcabc"]]],
    oracle=cw_oracle, gen=cw_gen, n_random=26,
    solutions=[
        sol("Word-break DP per word", "O(total of L^2)", "O(L)", "For each word run the word-break DP against the set of all words, but forbid the single piece that is the whole word. If the full length is reachable the word is concatenated.",
            """
class Solution:
    def findAllConcatenatedWordsInADict(self, words: List[str]) -> List[str]:
        ws = set(words)
        res = []
        for w in words:
            n = len(w)
            dp = [False] * (n + 1)
            dp[0] = True
            for i in range(1, n + 1):
                for j in range(i):
                    if dp[j] and w[j:i] in ws and not (j == 0 and i == n):
                        dp[i] = True
                        break
            if dp[n]:
                res.append(w)
        return res
"""),
        sol("Shortest first against a growing set", "O(total of L^2)", "O(total length)", "Process words from short to long. A concatenated word can only use shorter words, which are already in the set, so run word-break against that set, then insert the word.",
            """
class Solution:
    def findAllConcatenatedWordsInADict(self, words: List[str]) -> List[str]:
        seen = set()
        res = []

        def can(w):
            if not seen:
                return False
            n = len(w)
            dp = [False] * (n + 1)
            dp[0] = True
            for i in range(1, n + 1):
                for j in range(i):
                    if dp[j] and w[j:i] in seen:
                        dp[i] = True
                        break
            return dp[n]

        for w in sorted(words, key=len):
            if can(w):
                res.append(w)
            seen.add(w)
        return res
"""),
    ],
)


# ======================================================= 745 Prefix and Suffix Search
def wf_oracle(ops, args):
    words, out = [], []
    for op, a in zip(ops, args):
        if op == "WordFilter":
            words = a[0]
            out.append(None)
        else:
            pref, suff = a
            out.append(next((i for i in range(len(words) - 1, -1, -1) if words[i].startswith(pref) and words[i].endswith(suff)), -1))
    return out


def wf_gen(rng):
    alpha = rng.choice(["ab", "abc"])
    words = ["".join(rng.choice(alpha) for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 6))]
    ops, args = ["WordFilter"], [[words]]
    for _ in range(rng.randint(4, 14)):
        ops.append("f")
        if rng.random() < 0.5:
            w = rng.choice(words)
            p, s = rng.randint(1, len(w)), rng.randint(1, len(w))
            args.append([w[:p], w[len(w) - s:]])
        else:
            args.append(["".join(rng.choice(alpha) for _ in range(rng.randint(1, 2))), "".join(rng.choice(alpha) for _ in range(rng.randint(1, 2)))])
    return {"ops": ops, "args": args}


WORDFILTER = prob(
    745, "Prefix and Suffix Search", "Hard", ["array", "hash-table", "string", "design", "trie"], "", [],
    style="design",
    desc=["Build a dictionary from a list of words (the same word can appear more than once). <code>WordFilter(words)</code> stores the list. <code>f(pref, suff)</code> returns the <b>largest index</b> <code>i</code> such that <code>words[i]</code> starts with <code>pref</code> and ends with <code>suff</code>, or -1 if no word does.",
          "The tests call the methods in order; the first operation constructs the object. The constructor receives the whole list as its single argument."],
    examples=[
        E(ops=["WordFilter", "f", "f"], args=[[["apple"]], ["a", "e"], ["b", "e"]], expected=[None, 0, -1],
          why="\"apple\" starts with a and ends with e (index 0); nothing starts with b."),
        E(ops=["WordFilter", "f", "f", "f"], args=[[["cabaabaaa", "apple", "abaabaabaa", "apple"]], ["ap", "le"], ["aba", "aa"], ["c", "z"]], expected=[None, 3, 2, -1],
          why="\"apple\" occurs at indices 1 and 3, so the larger index wins."),
    ],
    constraints=["1 <= words.length <= 10^4", "1 <= words[i].length <= 7", "1 <= pref.length, suff.length <= 7", "Words, prefixes and suffixes are lowercase letters", "At most 10^4 calls to f"],
    hints=["A single query could just scan all words from the end; that is simple but slow for many queries.",
           "Words are short (at most 7 letters), so every word has at most 7 * 7 (prefix, suffix) combinations.",
           "Precompute a dictionary keyed by (prefix, suffix) holding the largest word index; later words overwrite earlier ones. Queries become one lookup."],
    starter=("class WordFilter:\n\n    def __init__(self, words: List[str]):\n        pass\n\n    def f(self, pref: str, suff: str) -> int:\n        pass\n"),
    edges=[
        {"ops": ["WordFilter", "f", "f"], "args": [[["a"]], ["a", "a"], ["a", "b"]]},
        {"ops": ["WordFilter", "f", "f", "f"], "args": [[["ab", "ab", "ba"]], ["a", "b"], ["b", "a"], ["ab", "ab"]]},
        {"ops": ["WordFilter", "f", "f"], "args": [[["aaaa", "aaa", "aa"]], ["a", "a"], ["aaa", "aa"]]},
    ],
    oracle=wf_oracle, gen=wf_gen, n_random=24,
    solutions=[
        sol("Precompute every (prefix, suffix) pair", "O(n * L^2) build, O(1) query", "O(n * L^2 * L)", "For each word and each prefix/suffix split store the word index in a dictionary; later indices overwrite earlier ones, so the stored value is already the maximum.",
            """
class WordFilter:

    def __init__(self, words: List[str]):
        self.table = {}
        for i, w in enumerate(words):
            L = len(w)
            for p in range(1, L + 1):
                for s in range(1, L + 1):
                    self.table[(w[:p], w[L - s:])] = i

    def f(self, pref: str, suff: str) -> int:
        return self.table.get((pref, suff), -1)
"""),
        sol("Scan from the last word", "O(1) build, O(n * L) query", "O(n)", "Keep the list and answer each query by scanning backwards for the first word that has the prefix and suffix.",
            """
class WordFilter:

    def __init__(self, words: List[str]):
        self.words = words

    def f(self, pref: str, suff: str) -> int:
        for i in range(len(self.words) - 1, -1, -1):
            w = self.words[i]
            if w.startswith(pref) and w.endswith(suff):
                return i
        return -1
"""),
    ],
)


# ======================================================= 336 Palindrome Pairs
def pp_oracle(words):
    return [[i, j] for i in range(len(words)) for j in range(len(words)) if i != j and (words[i] + words[j]) == (words[i] + words[j])[::-1]]


def pp_gen(rng):
    pool = [""] + ["".join(p) for L in range(1, 5) for p in itertools.product("ab", repeat=L)]
    return [rng.sample(pool, rng.randint(2, 8))]


PALPAIRS = prob(
    336, "Palindrome Pairs", "Hard", ["array", "hash-table", "string", "trie"], "palindromePairs", ["words"],
    compare="unordered",
    desc=["<code>words</code> contains distinct strings (an empty string is allowed). Find all ordered pairs of different indices <code>[i, j]</code> for which the concatenation <code>words[i] + words[j]</code> reads the same forwards and backwards.",
          "Return the pairs in any order. Order inside a pair matters: <code>[i, j]</code> and <code>[j, i]</code> are different pairs."],
    examples=[
        E(args=[["abcd", "dcba", "lls", "s", "sssll"]], expected=[[0, 1], [1, 0], [3, 2], [2, 4]]),
        E(args=[["bat", "tab", "cat"]], expected=[[0, 1], [1, 0]]),
        E(args=[["a", ""]], expected=[[0, 1], [1, 0]], why="\"a\" + \"\" and \"\" + \"a\" are both palindromes."),
    ],
    constraints=["1 <= words.length <= 5000", "0 <= words[i].length <= 300", "words[i] consists of lowercase English letters", "words[i] are distinct"],
    hints=["Checking every ordered pair costs O(n^2 * L). Can you instead generate the partners of a word?",
           "If words[i] + words[j] is a palindrome, split words[i] into prefix and suffix at some point: one of them is a palindrome and the other is the reverse of (part of) words[j].",
           "Put all words in a dictionary. For each word and each split (a, b): if a is a palindrome, look up reverse(b) to put in front; if b is a palindrome, look up reverse(a) to put behind. Take care with the empty string and not to count pairs twice."],
    starter="class Solution:\n    def palindromePairs(self, words: List[str]) -> List[List[int]]:\n        pass\n",
    edges=[[["a", "b"]], [["", "a"]], [["", "aa", "b"]], [["ab", "ba", "abc", "cba", "c"]], [["a", "aa", "aaa"]], [["abc"]], [["ab", "a"]]],
    oracle=pp_oracle, gen=pp_gen, n_random=26,
    solutions=[
        sol("Try every ordered pair", "O(n^2 * L)", "O(L)", "Concatenate every ordered pair of different words and test whether the result is a palindrome. Correct but slow when n is large.",
            """
class Solution:
    def palindromePairs(self, words: List[str]) -> List[List[int]]:
        res = []
        for i in range(len(words)):
            for j in range(len(words)):
                if i != j:
                    t = words[i] + words[j]
                    if t == t[::-1]:
                        res.append([i, j])
        return res
"""),
        sol("Split each word and look up the partner", "O(n * L^2)", "O(n * L)", "For every cut of a word w = a + b: a palindromic a needs reverse(b) in front; a palindromic non-empty b needs reverse(a) behind. A dictionary of words finds partners in O(L).",
            """
class Solution:
    def palindromePairs(self, words: List[str]) -> List[List[int]]:
        index = {w: i for i, w in enumerate(words)}
        res = []
        for i, w in enumerate(words):
            for cut in range(len(w) + 1):
                a, b = w[:cut], w[cut:]
                if a == a[::-1]:
                    j = index.get(b[::-1])
                    if j is not None and j != i:
                        res.append([j, i])
                if b and b == b[::-1]:
                    j = index.get(a[::-1])
                    if j is not None and j != i:
                        res.append([i, j])
        return res
"""),
    ],
)


# ======================================================= 425 Word Squares
def sq_oracle(words):
    L = len(words[0])
    return [list(t) for t in itertools.product(words, repeat=L) if all(t[i][j] == t[j][i] for i in range(L) for j in range(L))]


def sq_gen(rng):
    L = rng.randint(1, 4)
    alpha = rng.choice(["ab", "abc"])
    pool = ["".join(p) for p in itertools.product(alpha, repeat=L)]
    return [rng.sample(pool, rng.randint(1, min(5, len(pool))))]


WORDSQUARES = prob(
    425, "Word Squares", "Hard", ["array", "string", "backtracking", "trie"], "wordSquares", ["words"],
    compare="unordered",
    desc=["All strings in <code>words</code> are distinct and have the same length <code>L</code>. A <i>word square</i> is a list of <code>L</code> words, written as the rows of a grid, such that the <code>k</code>-th row equals the <code>k</code>-th column for every <code>k</code>. The same word may be used more than once in a square.",
          "Return all word squares that can be built, each as the list of its rows from top to bottom; the squares may be listed in any order."],
    examples=[
        E(args=[["area", "lead", "wall", "lady", "ball"]], expected=[["ball", "area", "lead", "lady"], ["wall", "area", "lead", "lady"]]),
        E(args=[["abat", "baba", "atan", "atal"]], expected=[["baba", "abat", "baba", "atal"], ["baba", "abat", "baba", "atan"]]),
    ],
    constraints=["1 <= words.length <= 1000", "1 <= words[i].length <= 4", "all words have the same length", "words[i] consists of lowercase English letters", "all words are unique"],
    hints=["After choosing the first k rows, the (k+1)-th row is forced to start with a known prefix: the (k+1)-th letter of each row so far.",
           "Backtrack row by row; at each step only words with the required prefix are candidates.",
           "Precompute a dictionary from every prefix to the list of words having it (or use a trie) so candidates are found without scanning all words."],
    starter="class Solution:\n    def wordSquares(self, words: List[str]) -> List[List[str]]:\n        pass\n",
    edges=[[["a"]], [["a", "b"]], [["ab", "ba"]], [["aa"]], [["abc", "bca", "cab", "aaa"]], [["ab", "aa", "ba", "bb"]]],
    oracle=sq_oracle, gen=sq_gen, n_random=24,
    solutions=[
        sol("Backtracking with a prefix dictionary", "O(n * 26^L) worst, small in practice", "O(n * L)", "Map every prefix to the words that have it. After placing k rows the next row must start with the k-th column prefix; try only those words.",
            """
class Solution:
    def wordSquares(self, words: List[str]) -> List[List[str]]:
        L = len(words[0])
        by_prefix = defaultdict(list)
        for w in words:
            for i in range(L + 1):
                by_prefix[w[:i]].append(w)
        res = []

        def build(rows):
            k = len(rows)
            if k == L:
                res.append(rows[:])
                return
            prefix = "".join(r[k] for r in rows)
            for w in by_prefix[prefix]:
                rows.append(w)
                build(rows)
                rows.pop()

        for w in words:
            build([w])
        return res
"""),
        sol("Backtracking with a linear scan", "O(n * L * n^(L-1)) worst", "O(L)", "Same backtracking, but find candidates for the next row by scanning every word with startswith. Simple but slower for large inputs.",
            """
class Solution:
    def wordSquares(self, words: List[str]) -> List[List[str]]:
        L = len(words[0])
        res = []

        def build(rows):
            k = len(rows)
            if k == L:
                res.append(rows[:])
                return
            prefix = "".join(r[k] for r in rows)
            for w in words:
                if w.startswith(prefix):
                    rows.append(w)
                    build(rows)
                    rows.pop()

        for w in words:
            build([w])
        return res
"""),
    ],
)


# ======================================================= 1203 Sort Items by Groups Respecting Dependencies
def si_oracle(n, m, group, before):
    """Exhaustive search that places items one by one, keeping every group contiguous. Returns [] if impossible."""
    remaining = Counter(g for g in group if g != -1)
    placed, done = [], [False] * n

    def go(open_g):
        if len(placed) == n:
            return True
        for x in range(n):
            if done[x] or any(not done[b] for b in before[x]):
                continue
            g = group[x]
            if g == -1:
                if open_g is not None:
                    continue
                new_open = None
            else:
                if open_g is not None and open_g != g:
                    continue
                remaining[g] -= 1
                new_open = None if remaining[g] == 0 else g
            done[x] = True
            placed.append(x)
            if go(new_open):
                return True
            placed.pop()
            done[x] = False
            if g != -1:
                remaining[g] += 1
        return False

    return placed[:] if go(None) else []


def si_check(raw, expected):
    if expected == []:
        return "result == []"
    return ("sorted(result) == list(range(n)) and (lambda pos: all(pos[b] < pos[i] for i in range(n) for b in beforeItems[i]) and "
            "all(max(pos[i] for i in range(n) if group[i] == g) - min(pos[i] for i in range(n) if group[i] == g) + 1 == "
            "sum(1 for i in range(n) if group[i] == g) for g in set(group) if g != -1))({x: i for i, x in enumerate(result)})")


def si_gen(rng):
    n = rng.randint(1, 7)
    m = rng.randint(1, 3)
    group = [rng.randint(-1, m - 1) for _ in range(n)]
    order = list(range(n))
    rng.shuffle(order)
    rank = {x: i for i, x in enumerate(order)}
    acyclic = rng.random() < 0.7
    before = []
    for i in range(n):
        deps = []
        for j in range(n):
            if j != i and rng.random() < 0.2 and (not acyclic or rank[j] < rank[i]):
                deps.append(j)
        before.append(deps)
    return [n, m, group, before]


SORTITEMS = prob(
    1203, "Sort Items by Groups Respecting Dependencies", "Hard", ["depth-first-search", "breadth-first-search", "graph", "topological-sort"], "sortItems", ["n", "m", "group", "beforeItems"],
    check_fn=si_check, no_expected=True,
    desc=["There are <code>n</code> items numbered <code>0..n-1</code>. Item <code>i</code> belongs to group <code>group[i]</code> (a number from <code>0</code> to <code>m-1</code>), or to no group at all if <code>group[i] == -1</code>. A group may have no items.",
          "<code>beforeItems[i]</code> lists the items that must appear <b>earlier</b> in the final order than item <code>i</code>. Produce an ordering of all the items such that (1) every item comes after everything in its <code>beforeItems</code> list, and (2) the items of each group stand next to each other, with no foreign items in between.",
          "Return any valid ordering as a list, or an empty list if none exists. The judge verifies the order you return."],
    examples=[
        E(args=[8, 2, [-1, -1, 1, 0, 0, 1, 0, -1], [[], [6], [5], [6], [3, 6], [], [], []]], expected=[0, 5, 2, 6, 3, 4, 1, 7],
          why="Group 1 is items 2 and 5 (adjacent, with 5 before 2); group 0 is items 3, 4, 6 (adjacent with 6 before 3 before 4). Other valid orders are accepted too."),
        E(args=[8, 2, [-1, -1, 1, 0, 0, 1, 0, -1], [[], [6], [5], [6], [3], [], [4], []]], expected=[],
          why="Items 3, 4 and 6 form a dependency cycle, so no order exists."),
    ],
    constraints=["1 <= m <= n <= 3 * 10^4", "group.length == beforeItems.length == n", "-1 <= group[i] <= m - 1", "0 <= beforeItems[i].length <= n - 1", "0 <= beforeItems[i][j] <= n - 1", "i != beforeItems[i][j]", "beforeItems[i] has no duplicates"],
    hints=["There are two layers of ordering: between items, and between whole groups. Items without a group can be treated as groups of their own size one.",
           "A dependency between items of different groups becomes a dependency between those groups. Topologically sort the groups, and separately topologically sort all the items.",
           "If either sort finds a cycle, return []. Otherwise walk the groups in their sorted order and list each group's items in item-sorted order."],
    starter="class Solution:\n    def sortItems(self, n: int, m: int, group: List[int], beforeItems: List[List[int]]) -> List[int]:\n        pass\n",
    edges=[[1, 1, [-1], [[]]], [1, 1, [0], [[]]], [2, 1, [-1, -1], [[1], [0]]], [3, 1, [0, -1, 0], [[], [0], [1]]], [4, 2, [0, 1, 0, 1], [[], [], [1], [0]]], [4, 2, [0, 0, 1, 1], [[], [], [0], [1]]]],
    oracle=si_oracle, gen=si_gen, n_random=26,
    solutions=[
        sol("Two-level topological sort with Kahn's algorithm", "O(n + m + edges)", "O(n + m + edges)", "Give every ungrouped item its own new group id. Build one graph over items and one over groups (an edge between groups for each cross-group dependency). Topologically sort both with in-degree counting, then output group by group, each group's items in the item order.",
            """
class Solution:
    def sortItems(self, n: int, m: int, group: List[int], beforeItems: List[List[int]]) -> List[int]:
        g = list(group)
        for i in range(n):
            if g[i] == -1:
                g[i] = m
                m += 1
        item_adj = [[] for _ in range(n)]
        item_in = [0] * n
        grp_adj = [[] for _ in range(m)]
        grp_in = [0] * m
        for i in range(n):
            for b in beforeItems[i]:
                item_adj[b].append(i)
                item_in[i] += 1
                if g[b] != g[i]:
                    grp_adj[g[b]].append(g[i])
                    grp_in[g[i]] += 1

        def topo(count, adj, indeg):
            queue = deque(x for x in range(count) if indeg[x] == 0)
            out = []
            while queue:
                x = queue.popleft()
                out.append(x)
                for y in adj[x]:
                    indeg[y] -= 1
                    if indeg[y] == 0:
                        queue.append(y)
            return out if len(out) == count else None

        item_order = topo(n, item_adj, item_in)
        grp_order = topo(m, grp_adj, grp_in)
        if item_order is None or grp_order is None:
            return []
        members = defaultdict(list)
        for x in item_order:
            members[g[x]].append(x)
        return [x for gid in grp_order for x in members[gid]]
"""),
        sol("Two-level topological sort with DFS", "O(n + m + edges)", "O(n + m + edges)", "Same two graphs, but topologically sorted with a depth-first search that detects cycles by colouring nodes visiting / done and reverses the finishing order.",
            """
class Solution:
    def sortItems(self, n: int, m: int, group: List[int], beforeItems: List[List[int]]) -> List[int]:
        g = list(group)
        for i in range(n):
            if g[i] == -1:
                g[i] = m
                m += 1
        item_adj = [[] for _ in range(n)]
        grp_adj = [[] for _ in range(m)]
        for i in range(n):
            for b in beforeItems[i]:
                item_adj[b].append(i)
                if g[b] != g[i]:
                    grp_adj[g[b]].append(g[i])

        def topo(count, adj):
            state = [0] * count
            order = []

            def visit(u):
                state[u] = 1
                for v in adj[u]:
                    if state[v] == 1:
                        return False
                    if state[v] == 0 and not visit(v):
                        return False
                state[u] = 2
                order.append(u)
                return True

            for u in range(count):
                if state[u] == 0 and not visit(u):
                    return None
            return order[::-1]

        item_order = topo(n, item_adj)
        grp_order = topo(m, grp_adj)
        if item_order is None or grp_order is None:
            return []
        members = defaultdict(list)
        for x in item_order:
            members[g[x]].append(x)
        return [x for gid in grp_order for x in members[gid]]
"""),
    ],
)


# ======================================================= registry
PROBLEMS = [RS2,SM2,KCLOSE,MSS,FRUIT,SORTFREQ,REORG,MHT,SEQREC,LEVEL2,ZIGZAG,NEXT1,NEXT2,DISTK,PATHSUM2,PATHSUM3,LCA,MAXBT,WIDTH,SERDE,TRIE,TSUMC,SUBPROD,LONGWORD,MAXXOR,UNIQSPLIT,VOWELS,ONES3,DEL1,FMP,SUDOKU,SMALLRANGE,RANGESUM,KFLIPS,UNIQCHARS,CONCAT,COURSES3,FREQSTACK,WORDSEARCH2,SLIDEMEDIAN,CONCATWORDS,WORDFILTER,PALPAIRS,WORDSQUARES,SORTITEMS,]


if __name__ == "__main__":  # build only this pack (never touches other authors' folders)
    for spec in PROBLEMS:
        print("%-62s %3d tests" % (spec["slug"], write_problem(spec)))
    print("wrote %d problems" % len(PROBLEMS))
