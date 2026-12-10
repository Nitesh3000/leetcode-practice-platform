"""Seed problems: DP, search, backtracking, graphs, parsing."""
from math import comb

from seedlib import E, LEETCODE, sol


# ------------------------------------------------------------ 70 Climbing Stairs
def stairs_oracle(n):
    # number of ways = sum over the count k of 2-steps of C(n - k, k)   (independent of the DP recurrence)
    return sum(comb(n - k, k) for k in range(n // 2 + 1))


def _stairs_brute(n):
    return 1 if n <= 1 else _stairs_brute(n - 1) + _stairs_brute(n - 2)


for _n in range(1, 19):  # cross-check the formula against plain recursion
    assert stairs_oracle(_n) == _stairs_brute(_n)


def stairs_gen(rng):
    return [rng.randint(1, 45)]


STAIRS = dict(
    slug="0070-climbing-stairs", number=70, title="Climbing Stairs", difficulty="Easy", tags=["math", "dynamic-programming", "memoization"],
    url=LEETCODE % "climbing-stairs", style="solution", function="climbStairs", params=["n"],
    desc=["A staircase has <code>n</code> steps. Each move you climb either 1 or 2 steps. Return the number of distinct sequences of moves that take you exactly to the top."],
    examples=[
        E(args=[2], expected=2, why="1+1 or 2."),
        E(args=[3], expected=3, why="1+1+1, 1+2, 2+1."),
    ],
    constraints=["1 <= n <= 45"],
    hints=["Think about the very last move: you arrived from step n-1 or from step n-2.",
           "So ways(n) = ways(n-1) + ways(n-2). Recomputing this recursively repeats a lot of work.",
           "Cache results (memoization) or build from the bottom keeping just the last two values."],
    starter="class Solution:\n    def climbStairs(self, n: int) -> int:\n        pass\n",
    edges=[[1], [4], [10], [45]],
    oracle=stairs_oracle, gen=stairs_gen, n_random=20,
    solutions=[
        sol("Top-down recursion with memo", "O(n)", "O(n)",
            "ways(n) = ways(n - 1) + ways(n - 2) with ways(1) = 1 and ways(2) = 2. A dictionary stores answers so each n is solved once.",
            """
class Solution:
    def climbStairs(self, n: int) -> int:
        memo = {1: 1, 2: 2}

        def ways(k):
            if k not in memo:
                memo[k] = ways(k - 1) + ways(k - 2)
            return memo[k]

        return ways(n)
"""),
        sol("Bottom-up with two variables", "O(n)", "O(1)",
            "Only the previous two values matter, so roll them forward instead of storing the whole table. This is the Fibonacci sequence.",
            """
class Solution:
    def climbStairs(self, n: int) -> int:
        prev, curr = 1, 1
        for _ in range(n - 1):
            prev, curr = curr, prev + curr
        return curr
"""),
    ],
)


# ------------------------------------------------------------------- 78 Subsets
def subsets_oracle(nums):
    n = len(nums)
    return [[nums[i] for i in range(n) if mask >> i & 1] for mask in range(1 << n)]


def subsets_gen(rng):
    n = rng.randint(1, 6)
    return [rng.sample(range(-10, 11), n)]


SUBSETS = dict(
    slug="0078-subsets", number=78, title="Subsets", difficulty="Medium", tags=["array", "backtracking", "bit-manipulation"],
    url=LEETCODE % "subsets", style="solution", function="subsets", params=["nums"], compare="unordered_nested",
    desc=["Given a list of <b>distinct</b> integers <code>nums</code>, return all possible subsets (the power set), including the empty subset and the full set. No subset may repeat; the order of subsets does not matter."],
    examples=[
        E(args=[[1, 2, 3]], expected=[[], [1], [2], [1, 2], [3], [1, 3], [2, 3], [1, 2, 3]]),
        E(args=[[0]], expected=[[], [0]]),
    ],
    constraints=["1 <= nums.length <= 10", "-10 <= nums[i] <= 10", "All numbers of nums are unique."],
    hints=["Each element is either in a subset or not: that is 2^n subsets.",
           "Build subsets one element at a time; for every existing subset you can create a copy that also contains the new element.",
           "Alternatively use backtracking: at index i choose to skip nums[i] or include it, and record the path at the end."],
    starter="class Solution:\n    def subsets(self, nums: list[int]) -> list[list[int]]:\n        pass\n",
    edges=[[[5]], [[-1, 1]], [[1, 2, 3, 4]]],
    oracle=subsets_oracle, gen=subsets_gen, n_random=18,
    solutions=[
        sol("Backtracking", "O(n * 2^n)", "O(n)",
            "At each index decide to include or skip the element. When all indices have been decided, the current path is one subset.",
            """
class Solution:
    def subsets(self, nums: list[int]) -> list[list[int]]:
        result = []
        path = []

        def backtrack(i):
            if i == len(nums):
                result.append(path[:])
                return
            backtrack(i + 1)          # skip nums[i]
            path.append(nums[i])      # take nums[i]
            backtrack(i + 1)
            path.pop()

        backtrack(0)
        return result
"""),
        sol("Iterative doubling", "O(n * 2^n)", "O(n * 2^n)",
            "Start with [[]]. For each number, add a copy of every existing subset with that number appended; the count of subsets doubles each round.",
            """
class Solution:
    def subsets(self, nums: list[int]) -> list[list[int]]:
        result = [[]]
        for x in nums:
            result += [subset + [x] for subset in result]
        return result
"""),
    ],
)


# ------------------------------------------------------------ 200 Number of Islands
def islands_oracle(grid):
    rows, cols = len(grid), len(grid[0])
    parent = list(range(rows * cols))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1":
                for dr, dc in ((1, 0), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if nr < rows and nc < cols and grid[nr][nc] == "1":
                        parent[find(r * cols + c)] = find(nr * cols + nc)
    return len({find(r * cols + c) for r in range(rows) for c in range(cols) if grid[r][c] == "1"})


def islands_gen(rng):
    rows, cols = rng.randint(1, 6), rng.randint(1, 6)
    return [[["1" if rng.random() < 0.5 else "0" for _ in range(cols)] for _ in range(rows)]]


ISLANDS = dict(
    slug="0200-number-of-islands", number=200, title="Number of Islands", difficulty="Medium",
    tags=["array", "depth-first-search", "breadth-first-search", "union-find", "matrix"],
    url=LEETCODE % "number-of-islands", style="solution", function="numIslands", params=["grid"],
    desc=["<code>grid</code> is a map made of <code>\"1\"</code> (land) and <code>\"0\"</code> (water) characters. An island is a group of land cells connected horizontally or vertically. Everything outside the grid is water.",
          "Return how many islands the grid contains."],
    examples=[
        E(args=[[["1", "1", "1", "1", "0"], ["1", "1", "0", "1", "0"], ["1", "1", "0", "0", "0"], ["0", "0", "0", "0", "0"]]], expected=1,
          why="All land is connected."),
        E(args=[[["1", "1", "0", "0", "0"], ["1", "1", "0", "0", "0"], ["0", "0", "1", "0", "0"], ["0", "0", "0", "1", "1"]]], expected=3,
          why="Three separate land groups."),
    ],
    constraints=["m == grid.length, n == grid[i].length", "1 <= m, n <= 300", 'grid[i][j] is "0" or "1".'],
    hints=["Scan the grid; every time you meet a land cell you have not visited yet, you have found a new island.",
           "When you find one, explore the whole island (DFS or BFS) so its cells are not counted again.",
           "Mark visited land by turning it into \"0\" (or use a visited set) while exploring the 4 neighbours."],
    starter="class Solution:\n    def numIslands(self, grid: list[list[str]]) -> int:\n        pass\n",
    edges=[[[["0"]]], [[["1"]]], [[["1", "0", "1", "0", "1"]]], [[["1", "0", "1"], ["0", "1", "0"], ["1", "0", "1"]]],
           [[["1"], ["0"], ["1"]]]],
    oracle=islands_oracle, gen=islands_gen, n_random=25,
    solutions=[
        sol("DFS flood fill", "O(m * n)", "O(m * n)",
            "For each unvisited land cell, increment the count and recursively sink (turn to water) every connected land cell.",
            """
class Solution:
    def numIslands(self, grid: list[list[str]]) -> int:
        if not grid:
            return 0
        rows, cols = len(grid), len(grid[0])

        def sink(r, c):
            if r < 0 or c < 0 or r >= rows or c >= cols or grid[r][c] != "1":
                return
            grid[r][c] = "0"
            sink(r + 1, c)
            sink(r - 1, c)
            sink(r, c + 1)
            sink(r, c - 1)

        count = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == "1":
                    count += 1
                    sink(r, c)
        return count
"""),
        sol("BFS with a queue", "O(m * n)", "O(min(m, n))",
            "Same idea without recursion: when you find land, push it on a queue and keep sinking neighbouring land cells as you pop them.",
            """
from collections import deque


class Solution:
    def numIslands(self, grid: list[list[str]]) -> int:
        rows, cols = len(grid), len(grid[0])
        count = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != "1":
                    continue
                count += 1
                grid[r][c] = "0"
                queue = deque([(r, c)])
                while queue:
                    cr, cc = queue.popleft()
                    for nr, nc in ((cr + 1, cc), (cr - 1, cc), (cr, cc + 1), (cr, cc - 1)):
                        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1":
                            grid[nr][nc] = "0"
                            queue.append((nr, nc))
        return count
"""),
    ],
)


# ------------------------------------------------ 300 Longest Increasing Subsequence
def lis_oracle(nums):
    n, best = len(nums), 0
    for mask in range(1 << n):
        picked = [nums[i] for i in range(n) if mask >> i & 1]
        if all(picked[i] < picked[i + 1] for i in range(len(picked) - 1)):
            best = max(best, len(picked))
    return best


def lis_gen(rng):
    return [[rng.randint(-5, 10) for _ in range(rng.randint(1, 10))]]


LIS = dict(
    slug="0300-longest-increasing-subsequence", number=300, title="Longest Increasing Subsequence", difficulty="Medium",
    tags=["array", "binary-search", "dynamic-programming"], url=LEETCODE % "longest-increasing-subsequence", style="solution",
    function="lengthOfLIS", params=["nums"],
    desc=["Return the length of the longest <b>strictly increasing subsequence</b> of <code>nums</code>. A subsequence keeps the original order but may skip elements; they do not need to be adjacent."],
    examples=[
        E(args=[[10, 9, 2, 5, 3, 7, 101, 18]], expected=4, why="One longest choice is [2, 3, 7, 101]."),
        E(args=[[0, 1, 0, 3, 2, 3]], expected=4),
        E(args=[[7, 7, 7, 7, 7, 7, 7]], expected=1, why="Strictly increasing: equal values do not count."),
    ],
    constraints=["1 <= nums.length <= 2500", "-10^4 <= nums[i] <= 10^4"],
    hints=["Let dp[i] be the length of the best increasing subsequence that ends at index i.",
           "dp[i] = 1 + max(dp[j]) over all j < i with nums[j] < nums[i]. That is O(n^2).",
           "For O(n log n) keep a list tails where tails[k] is the smallest possible last value of an increasing subsequence of length k+1; place each number with binary search (bisect_left)."],
    starter="class Solution:\n    def lengthOfLIS(self, nums: list[int]) -> int:\n        pass\n",
    edges=[[[5]], [[1, 2, 3, 4, 5]], [[5, 4, 3, 2, 1]], [[1, 3, 2, 4, 3, 5]]],
    oracle=lis_oracle, gen=lis_gen, n_random=22,
    solutions=[
        sol("Dynamic programming", "O(n^2)", "O(n)",
            "dp[i] = best length ending at i. For each i look back at all smaller earlier values and extend the best one.",
            """
class Solution:
    def lengthOfLIS(self, nums: list[int]) -> int:
        dp = [1] * len(nums)
        for i in range(len(nums)):
            for j in range(i):
                if nums[j] < nums[i]:
                    dp[i] = max(dp[i], dp[j] + 1)
        return max(dp)
"""),
        sol("Patience sorting with binary search", "O(n log n)", "O(n)",
            "tails[k] holds the smallest tail of any increasing subsequence of length k + 1. For each number find its slot with bisect_left: replace the tail, or append if it extends the longest one.",
            """
from bisect import bisect_left


class Solution:
    def lengthOfLIS(self, nums: list[int]) -> int:
        tails = []
        for x in nums:
            i = bisect_left(tails, x)
            if i == len(tails):
                tails.append(x)
            else:
                tails[i] = x
        return len(tails)
"""),
    ],
)


# ------------------------------------------------------------------ 322 Coin Change
def coin_oracle(coins, amount):
    if amount == 0:
        return 0
    seen, frontier, steps = {0}, [0], 0
    while frontier:
        steps += 1
        nxt = []
        for a in frontier:
            for c in coins:
                b = a + c
                if b == amount:
                    return steps
                if b < amount and b not in seen:
                    seen.add(b)
                    nxt.append(b)
        frontier = nxt
    return -1


def coin_gen(rng):
    return [rng.sample(range(1, 10), rng.randint(1, 4)), rng.randint(0, 30)]


COIN_CHANGE = dict(
    slug="0322-coin-change", number=322, title="Coin Change", difficulty="Medium", tags=["array", "dynamic-programming", "breadth-first-search"],
    url=LEETCODE % "coin-change", style="solution", function="coinChange", params=["coins", "amount"],
    desc=["You have unlimited coins of each denomination in <code>coins</code>. Return the <b>fewest coins</b> needed to make exactly <code>amount</code>, or <code>-1</code> if it cannot be done."],
    examples=[
        E(args=[[1, 2, 5], 11], expected=3, why="11 = 5 + 5 + 1."),
        E(args=[[2], 3], expected=-1),
        E(args=[[1], 0], expected=0, why="Zero coins make amount 0."),
    ],
    constraints=["1 <= coins.length <= 12", "1 <= coins[i] <= 2^31 - 1", "0 <= amount <= 10^4"],
    hints=["Greedy (always take the biggest coin) fails, e.g. coins [1,3,4] and amount 6 is best as 3 + 3.",
           "Let dp[a] be the fewest coins for amount a. dp[a] = 1 + min(dp[a - c]) over the coins c <= a.",
           "Fill dp from 0 up to amount with 'infinity' as the starting value; the answer is -1 if dp[amount] is still infinity."],
    starter="class Solution:\n    def coinChange(self, coins: list[int], amount: int) -> int:\n        pass\n",
    edges=[[[1, 3, 4], 6], [[5], 5], [[2, 5], 1], [[3, 7], 11], [[186, 419, 83, 408], 6249 % 40]],
    oracle=coin_oracle, gen=coin_gen, n_random=25,
    solutions=[
        sol("Bottom-up DP", "O(amount * coins)", "O(amount)",
            "dp[a] = minimum coins to make a. Try each coin as the last coin used and take the best of dp[a - coin] + 1.",
            """
class Solution:
    def coinChange(self, coins: list[int], amount: int) -> int:
        INF = float("inf")
        dp = [0] + [INF] * amount
        for a in range(1, amount + 1):
            for c in coins:
                if c <= a and dp[a - c] + 1 < dp[a]:
                    dp[a] = dp[a - c] + 1
        return dp[amount] if dp[amount] != INF else -1
"""),
        sol("Top-down recursion with memo", "O(amount * coins)", "O(amount)",
            "best(rem) returns the fewest coins for the remaining amount, or infinity if impossible. Results are cached per remaining amount.",
            """
class Solution:
    def coinChange(self, coins: list[int], amount: int) -> int:
        INF = float("inf")
        memo = {0: 0}

        def best(rem):
            if rem in memo:
                return memo[rem]
            answer = INF
            for c in coins:
                if c <= rem:
                    answer = min(answer, best(rem - c) + 1)
            memo[rem] = answer
            return answer

        result = best(amount)
        return result if result != INF else -1
"""),
    ],
)


# ------------------------------------------------------------- 704 Binary Search
def bs_oracle(nums, target):
    return nums.index(target) if target in nums else -1


def bs_gen(rng):
    nums = sorted(rng.sample(range(-20, 21), rng.randint(1, 15)))
    target = rng.choice(nums) if rng.random() < 0.6 else rng.randint(-22, 22)
    return [nums, target]


BINARY_SEARCH = dict(
    slug="0704-binary-search", number=704, title="Binary Search", difficulty="Easy", tags=["array", "binary-search"],
    url=LEETCODE % "binary-search", style="solution", function="search", params=["nums", "target"],
    desc=["<code>nums</code> is sorted in ascending order and has no duplicates. Return the index of <code>target</code>, or <code>-1</code> if it is not present. Your solution must run in O(log n) time."],
    examples=[
        E(args=[[-1, 0, 3, 5, 9, 12], 9], expected=4, why="9 is at index 4."),
        E(args=[[-1, 0, 3, 5, 9, 12], 2], expected=-1, why="2 is not in the list."),
    ],
    constraints=["1 <= nums.length <= 10^4", "-10^4 < nums[i], target < 10^4", "All values in nums are unique and sorted ascending."],
    hints=["A linear scan works but ignores that the list is sorted.",
           "Look at the middle element: if it is too small, the target can only be to its right.",
           "Keep lo and hi; while lo <= hi compare nums[mid] with target and discard half of the range each time."],
    starter="class Solution:\n    def search(self, nums: list[int], target: int) -> int:\n        pass\n",
    edges=[[[5], 5], [[5], -5], [[1, 2], 2], [[1, 2], 1], [[1, 3, 5, 7], 4]],
    oracle=bs_oracle, gen=bs_gen, n_random=25,
    solutions=[
        sol("Iterative binary search", "O(log n)", "O(1)",
            "Maintain the inclusive range [lo, hi]. Compare the middle element with the target and throw away the half that cannot contain it.",
            """
class Solution:
    def search(self, nums: list[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return -1
"""),
        sol("bisect from the standard library", "O(log n)", "O(1)",
            "bisect_left finds where target would be inserted. If that slot holds the target, it is the answer.",
            """
from bisect import bisect_left


class Solution:
    def search(self, nums: list[int], target: int) -> int:
        i = bisect_left(nums, target)
        return i if i < len(nums) and nums[i] == target else -1
"""),
    ],
)


# ------------------------------------------------------------ 9 Palindrome Number
def pn_oracle(x):
    return x >= 0 and str(x) == str(x)[::-1]


def pn_gen(rng):
    if rng.random() < 0.5:
        half = str(rng.randint(1, 999))
        return [int(half + half[::-1][rng.randint(0, 1):])]
    return [rng.randint(-50, 1500)]


PALINDROME_NUMBER = dict(
    slug="0009-palindrome-number", number=9, title="Palindrome Number", difficulty="Easy", tags=["math"],
    url=LEETCODE % "palindrome-number", style="solution", function="isPalindrome", params=["x"],
    desc=["Return <code>true</code> if the integer <code>x</code> reads the same forwards and backwards, otherwise <code>false</code>. Negative numbers are never palindromes because of the minus sign.",
          "Challenge: solve it without converting the integer to a string."],
    examples=[
        E(args=[121], expected=True),
        E(args=[-121], expected=False, why="Read backwards it is 121-, which is not the same."),
        E(args=[10], expected=False, why="Read backwards it is 01."),
    ],
    constraints=["-2^31 <= x <= 2^31 - 1"],
    hints=["Negative numbers and numbers ending in 0 (except 0 itself) cannot be palindromes.",
           "A string comparison works. To avoid strings, reverse the number digit by digit with % 10 and // 10.",
           "You only need to reverse half of the digits: stop when the reversed half is >= what is left."],
    starter="class Solution:\n    def isPalindrome(self, x: int) -> bool:\n        pass\n",
    edges=[[0], [7], [11], [1221], [2147447412], [-2147483648], [2147483647], [100], [12321]],
    oracle=pn_oracle, gen=pn_gen, n_random=22,
    solutions=[
        sol("Convert to string", "O(log10 x)", "O(log10 x)", "Compare the decimal string with its reverse.",
            """
class Solution:
    def isPalindrome(self, x: int) -> bool:
        s = str(x)
        return x >= 0 and s == s[::-1]
"""),
        sol("Reverse half of the number", "O(log10 x)", "O(1)",
            "Peel digits off x and push them onto rev until rev is at least as large as the remaining x. Then the two halves should match (ignoring a middle digit when the length is odd).",
            """
class Solution:
    def isPalindrome(self, x: int) -> bool:
        if x < 0 or (x % 10 == 0 and x != 0):
            return False
        rev = 0
        while x > rev:
            rev = rev * 10 + x % 10
            x //= 10
        return x == rev or x == rev // 10
"""),
    ],
)


# ---------------------------------------------------------- 20 Valid Parentheses
def vpar_oracle(s):
    prev = None
    while prev != s:
        prev = s
        s = s.replace("()", "").replace("[]", "").replace("{}", "")
    return s == ""


def _valid_string(rng, pairs):
    if pairs == 0:
        return ""
    open_, close = rng.choice(["()", "[]", "{}"])
    inside = rng.randint(0, pairs - 1)
    return open_ + _valid_string(rng, inside) + close + _valid_string(rng, pairs - 1 - inside)


def vpar_gen(rng):
    if rng.random() < 0.5:
        s = _valid_string(rng, rng.randint(1, 6))
        if rng.random() < 0.3 and len(s) > 1:  # corrupt one character
            i = rng.randrange(len(s))
            s = s[:i] + rng.choice("()[]{}") + s[i + 1:]
        return [s]
    return ["".join(rng.choice("()[]{}") for _ in range(rng.randint(1, 12)))]


VALID_PARENS = dict(
    slug="0020-valid-parentheses", number=20, title="Valid Parentheses", difficulty="Easy", tags=["string", "stack"],
    url=LEETCODE % "valid-parentheses", style="solution", function="isValid", params=["s"],
    desc=["The string <code>s</code> contains only the characters <code>()[]{}</code>. It is valid when every opening bracket is closed by the same type of bracket, in the correct order, and every closing bracket has a matching opener."],
    examples=[
        E(args=["()"], expected=True),
        E(args=["()[]{}"], expected=True),
        E(args=["(]"], expected=False),
        E(args=["([])"], expected=True),
    ],
    constraints=["1 <= s.length <= 10^4", "s consists only of '()[]{}'."],
    hints=["The most recently opened bracket must be closed first. Which data structure behaves that way?",
           "Push each opening bracket. On a closing bracket, the top of the stack must be its matching opener.",
           "Return false on a mismatch or when the stack is empty at a closer; at the end the stack must be empty."],
    starter="class Solution:\n    def isValid(self, s: str) -> bool:\n        pass\n",
    edges=[["("], [")"], ["(("], ["{[]}"], ["([)]"], ["]["], ["((()))"]],
    oracle=vpar_oracle, gen=vpar_gen, n_random=30,
    solutions=[
        sol("Stack", "O(n)", "O(n)",
            "Push openers. When you meet a closer, pop and check it matches. A leftover opener or an unmatched closer makes the string invalid.",
            """
class Solution:
    def isValid(self, s: str) -> bool:
        pairs = {")": "(", "]": "[", "}": "{"}
        stack = []
        for ch in s:
            if ch in pairs:
                if not stack or stack.pop() != pairs[ch]:
                    return False
            else:
                stack.append(ch)
        return not stack
"""),
        sol("Repeatedly remove matched pairs", "O(n^2)", "O(n)",
            "Delete the adjacent pairs '()', '[]' and '{}' over and over. If the whole string disappears the brackets were balanced.",
            """
class Solution:
    def isValid(self, s: str) -> bool:
        previous = None
        while previous != s:
            previous = s
            s = s.replace("()", "").replace("[]", "").replace("{}", "")
        return s == ""
"""),
    ],
)


PROBLEMS = [STAIRS, SUBSETS, ISLANDS, LIS, COIN_CHANGE, BINARY_SEARCH, PALINDROME_NUMBER, VALID_PARENS]
