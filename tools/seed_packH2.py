"""Seed pack H2: dynamic programming (grids, subsequences, knapsack, stock, game, intervals)."""
import itertools
import random
from functools import lru_cache

from seedlib import E, LEETCODE, sol
from seed_packH1 import mk


def rs(rng, n, alpha="ab"):
    return "".join(rng.choice(alpha) for _ in range(n))


def is_subseq(a, b):
    it = iter(b)
    return all(c in it for c in a)


# ------------------------------------------------------------ 63 Unique Paths II
def o63(grid):
    r, c = len(grid), len(grid[0])

    def go(i, j):
        if i >= r or j >= c or grid[i][j]:
            return 0
        if (i, j) == (r - 1, c - 1):
            return 1
        return go(i + 1, j) + go(i, j + 1)

    return go(0, 0)


def g63(rng):
    r, c = rng.randint(1, 5), rng.randint(1, 5)
    p = rng.choice([0.05, 0.12, 0.25])
    return [[[1 if rng.random() < p else 0 for _ in range(c)] for _ in range(r)]]


P63 = mk(63, "unique-paths-ii", "Unique Paths II", "Medium", ["dynamic-programming", "matrix"],
         "uniquePathsWithObstacles", ["obstacleGrid"], "obstacleGrid: list[list[int]]) -> int",
         desc=["A robot stands on the top-left cell of a grid and wants to reach the bottom-right cell. It can only move one cell <b>right</b> or one cell <b>down</b> per step. A cell holding <code>1</code> is blocked and cannot be entered; <code>0</code> cells are free.",
               "Return how many different routes lead from the top-left to the bottom-right cell. If the start or the end is blocked, the answer is <code>0</code>."],
         examples=[E(args=[[[0, 0, 0], [0, 1, 0], [0, 0, 0]]], expected=2, why="The blocked centre leaves two routes: around the top-right and around the bottom-left."),
                   E(args=[[[0, 1], [0, 0]]], expected=1)],
         constraints=["1 <= rows, columns <= 100", "obstacleGrid[i][j] is 0 or 1", "The answer fits in a 64-bit signed integer"],
         hints=["Let ways[i][j] be the number of routes that end in cell (i, j). A blocked cell has 0.",
                "A free cell can be entered from above or from the left, so ways[i][j] = ways[i - 1][j] + ways[i][j - 1].",
                "Seed ways[0][0] = 1 only if the start is free. Only the previous row is needed, so one array is enough."],
         edges=[[[[0]]], [[[1]]], [[[0, 0]]], [[[0], [1]]], [[[1, 0], [0, 0]]], [[[0, 0, 0], [0, 0, 0], [0, 0, 0]]], [[[0, 1, 0], [1, 0, 0], [0, 0, 0]]]],
         oracle=o63, gen=g63, n_random=24,
         solutions=[
             sol("2D table", "O(rc)", "O(rc)", "ways[i][j] is zero on obstacles, otherwise the sum of the cell above and the cell to the left.",
                 """
class Solution:
    def uniquePathsWithObstacles(self, obstacleGrid: list[list[int]]) -> int:
        r, c = len(obstacleGrid), len(obstacleGrid[0])
        ways = [[0] * c for _ in range(r)]
        for i in range(r):
            for j in range(c):
                if obstacleGrid[i][j]:
                    continue
                if i == 0 and j == 0:
                    ways[i][j] = 1
                else:
                    ways[i][j] = (ways[i - 1][j] if i else 0) + (ways[i][j - 1] if j else 0)
        return ways[r - 1][c - 1]
"""),
             sol("One rolling row", "O(rc)", "O(c)", "Keep only the current row: dp[j] already holds the value from above, and dp[j - 1] holds the value from the left.",
                 """
class Solution:
    def uniquePathsWithObstacles(self, obstacleGrid: list[list[int]]) -> int:
        c = len(obstacleGrid[0])
        dp = [0] * c
        dp[0] = 1
        for row in obstacleGrid:
            for j in range(c):
                if row[j]:
                    dp[j] = 0
                elif j:
                    dp[j] += dp[j - 1]
        return dp[-1]
"""),
         ])


# ------------------------------------------------------------ 115 Distinct Subsequences
def o115(s, t):
    return sum(1 for idx in itertools.combinations(range(len(s)), len(t)) if all(s[i] == ch for i, ch in zip(idx, t)))


def g115(rng):
    return [rs(rng, rng.randint(0, 10), rng.choice(["ab", "abc"])), rs(rng, rng.randint(1, 4), rng.choice(["ab", "abc"]))]


P115 = mk(115, "distinct-subsequences", "Distinct Subsequences", "Hard", ["dynamic-programming", "string"],
          "numDistinct", ["s", "t"], "s: str, t: str) -> int",
          desc=["Given two strings <code>s</code> and <code>t</code>, count in how many different ways <code>t</code> can be formed by deleting some (possibly zero) characters of <code>s</code> without reordering the rest. Two ways are different when they keep different sets of positions of <code>s</code>.",
                "Return that number."],
          examples=[E(args=["rabbbit", "rabbit"], expected=3, why="Keep any two of the three b's: three choices."),
                    E(args=["babgbag", "bag"], expected=5)],
          constraints=["1 <= s.length, t.length <= 1000", "s and t consist of English letters", "The answer fits in a 32-bit signed integer"],
          hints=["Let ways(i, j) be the number of ways the first j characters of t appear in the first i characters of s.",
                 "If s[i - 1] equals t[j - 1] you may either use it (ways(i - 1, j - 1)) or skip it (ways(i - 1, j)); otherwise you can only skip it.",
                 "Base: ways(i, 0) = 1 for every i, because the empty string is made by deleting everything once. Roll the table into one row, going right to left."],
          edges=[["", "a"], ["a", "a"], ["aaa", "a"], ["aaa", "aa"], ["abc", "abcd"], ["aaaa", "aa"], ["abab", "ab"]],
          oracle=o115, gen=g115, n_random=24,
          solutions=[
              sol("2D table", "O(|s| * |t|)", "O(|s| * |t|)", "dp[i][j] counts the ways to build t[:j] from s[:i], adding the 'use this character' and 'skip it' possibilities.",
                  """
class Solution:
    def numDistinct(self, s: str, t: str) -> int:
        dp = [[0] * (len(t) + 1) for _ in range(len(s) + 1)]
        for i in range(len(s) + 1):
            dp[i][0] = 1
        for i in range(1, len(s) + 1):
            for j in range(1, len(t) + 1):
                dp[i][j] = dp[i - 1][j]
                if s[i - 1] == t[j - 1]:
                    dp[i][j] += dp[i - 1][j - 1]
        return dp[len(s)][len(t)]
"""),
              sol("One row, right to left", "O(|s| * |t|)", "O(|t|)", "Walk j from high to low so dp[j - 1] still holds the previous row's value when it is read.",
                  """
class Solution:
    def numDistinct(self, s: str, t: str) -> int:
        dp = [1] + [0] * len(t)
        for ch in s:
            for j in range(len(t), 0, -1):
                if t[j - 1] == ch:
                    dp[j] += dp[j - 1]
        return dp[len(t)]
"""),
          ])


# ------------------------------------------------------------ 120 Triangle
def o120(triangle):
    best = None
    for moves in itertools.product((0, 1), repeat=len(triangle) - 1):
        j, total = 0, triangle[0][0]
        for row, m in zip(triangle[1:], moves):
            j += m
            total += row[j]
        best = total if best is None else min(best, total)
    return best


def g120(rng):
    h = rng.randint(1, 7)
    return [[[rng.randint(-9, 9) for _ in range(i + 1)] for i in range(h)]]


P120 = mk(120, "triangle", "Triangle", "Medium", ["dynamic-programming", "array"],
          "minimumTotal", ["triangle"], "triangle: list[list[int]]) -> int",
          desc=["A triangle of numbers is given as a list of rows, where row <code>i</code> has <code>i + 1</code> numbers. You start at the top and walk down to the bottom row. From the number at index <code>j</code> of a row you may step to index <code>j</code> or index <code>j + 1</code> of the next row.",
                "Return the smallest possible sum of the numbers on a path from the top to the bottom."],
          examples=[E(args=[[[2], [3, 4], [6, 5, 7], [4, 1, 8, 3]]], expected=11, why="The path 2 + 3 + 5 + 1 = 11."),
                    E(args=[[[-10]]], expected=-10)],
          constraints=["1 <= triangle.length <= 200", "triangle[i].length == i + 1", "-10^4 <= triangle[i][j] <= 10^4"],
          hints=["Trying every path costs 2^(rows - 1) steps; look for repeated sub-problems.",
                 "The best path from a cell down is the cell's value plus the better of the two cells below it.",
                 "Work bottom-up on a single array holding the best totals of the row below, shrinking it as you go. Its first entry is the answer."],
          edges=[[[[0]]], [[[1], [2, 3]]], [[[1], [-5, 3]]], [[[5], [5, 5], [5, 5, 5]]], [[[1], [1, 1], [1, 1, 100], [100, 1, 1, 1]]]],
          oracle=o120, gen=g120, n_random=24,
          solutions=[
              sol("Top-down with memo", "O(n^2)", "O(n^2)", "best(i, j) is triangle[i][j] plus the smaller of best(i + 1, j) and best(i + 1, j + 1); cache every result.",
                  """
from functools import lru_cache


class Solution:
    def minimumTotal(self, triangle: list[list[int]]) -> int:
        n = len(triangle)

        @lru_cache(None)
        def best(i, j):
            if i == n - 1:
                return triangle[i][j]
            return triangle[i][j] + min(best(i + 1, j), best(i + 1, j + 1))

        return best(0, 0)
"""),
              sol("Bottom-up on one array", "O(n^2)", "O(n)", "Start with the last row as the totals, then fold each higher row into it using min of the two children.",
                  """
class Solution:
    def minimumTotal(self, triangle: list[list[int]]) -> int:
        dp = triangle[-1][:]
        for i in range(len(triangle) - 2, -1, -1):
            for j in range(i + 1):
                dp[j] = triangle[i][j] + min(dp[j], dp[j + 1])
        return dp[0]
"""),
          ])


# ------------------------------------------------------------ 174 Dungeon Game
def o174(d):
    r, c = len(d), len(d[0])

    def survives(hp):
        def go(i, j, h):
            h += d[i][j]
            if h <= 0:
                return False
            if (i, j) == (r - 1, c - 1):
                return True
            return (i + 1 < r and go(i + 1, j, h)) or (j + 1 < c and go(i, j + 1, h))

        return go(0, 0, hp)

    hp = 1
    while not survives(hp):
        hp += 1
    return hp


def g174(rng):
    r, c = rng.randint(1, 3), rng.randint(1, 4)
    return [[[rng.randint(-8, 8) for _ in range(c)] for _ in range(r)]]


P174 = mk(174, "dungeon-game", "Dungeon Game", "Hard", ["dynamic-programming", "matrix", "binary-search"],
          "calculateMinimumHP", ["dungeon"], "dungeon: list[list[int]]) -> int",
          desc=["A knight starts in the top-left room of a grid <code>dungeon</code> and must reach the bottom-right room, moving only right or down. Entering a room changes his health by the number in it: a negative number is damage, a positive number is a potion, and <code>0</code> changes nothing. This also applies to the first and the last room.",
                "His health must stay at <b>1 or more</b> after entering every room, including the first and the last (at 0 or below he dies). Return the smallest initial health that lets him get through along some route."],
          examples=[E(args=[[[-2, -3, 3], [-5, -10, 1], [10, 30, -5]]], expected=7, why="The route right, right, down, down needs 7 health at the start."),
                    E(args=[[[0]]], expected=1)],
          constraints=["1 <= rows, columns <= 200", "-1000 <= dungeon[i][j] <= 1000"],
          hints=["Going forward is awkward: a big potion later does not help if you die earlier. Think backwards from the last room.",
                 "Let need[i][j] be the minimum health required when entering room (i, j). At the end, need = max(1, 1 - dungeon[end]).",
                 "For other cells: need[i][j] = max(1, min(need[i + 1][j], need[i][j + 1]) - dungeon[i][j])."],
          edges=[[[[5]]], [[[-5]]], [[[-3, 5]]], [[[-3], [5]]], [[[1, -3, 3], [0, -2, 0], [-3, -3, -3]]], [[[-1, -1, -1], [-1, -1, -1]]]],
          oracle=o174, gen=g174, n_random=24,
          solutions=[
              sol("Backward DP", "O(rc)", "O(c)", "Compute the minimum health needed on entering each room, going from the bottom-right corner to the top-left. Each room needs just enough health that, after its effect, the better next room is survivable, and at least 1.",
                  """
class Solution:
    def calculateMinimumHP(self, dungeon: list[list[int]]) -> int:
        r, c = len(dungeon), len(dungeon[0])
        INF = float('inf')
        need = [INF] * (c + 1)
        need[c - 1] = 1
        for i in range(r - 1, -1, -1):
            for j in range(c - 1, -1, -1):
                best_next = min(need[j], need[j + 1])
                need[j] = max(1, best_next - dungeon[i][j])
            need[c] = INF
        return need[0]
"""),
              sol("Binary search + forward DP", "O(rc log(range))", "O(c)", "If health h is enough then any larger value is too. For a candidate h compute, with a forward DP, the largest health you can still have in each room (or -infinity if you would die); h works when the last room is reachable alive.",
                  """
class Solution:
    def calculateMinimumHP(self, dungeon: list[list[int]]) -> int:
        r, c = len(dungeon), len(dungeon[0])
        NEG = float('-inf')

        def ok(h):
            best = [NEG] * c
            for i in range(r):
                for j in range(c):
                    if i == 0 and j == 0:
                        prev = h
                    else:
                        prev = max(best[j] if i else NEG, best[j - 1] if j else NEG)
                    cur = prev + dungeon[i][j] if prev != NEG else NEG
                    best[j] = cur if cur > 0 else NEG
            return best[c - 1] != NEG

        lo, hi = 1, 1 + 1000 * (r + c)
        while lo < hi:
            mid = (lo + hi) // 2
            if ok(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo
"""),
          ])


# ------------------------------------------------------------ 188 Best Time to Buy and Sell Stock IV
def o188(k, prices):
    n = len(prices)

    def f(i, left, holding):
        if i == n:
            return 0
        best = f(i + 1, left, holding)
        if holding:
            best = max(best, prices[i] + f(i + 1, left, False))
        elif left:
            best = max(best, -prices[i] + f(i + 1, left - 1, True))
        return best

    return f(0, k, False)


def g188(rng):
    return [rng.randint(1, 3), [rng.randint(0, 9) for _ in range(rng.randint(0, 9))]]


P188 = mk(188, "best-time-to-buy-and-sell-stock-iv", "Best Time to Buy and Sell Stock IV", "Hard", ["dynamic-programming", "array"],
          "maxProfit", ["k", "prices"], "k: int, prices: list[int]) -> int",
          desc=["<code>prices[i]</code> is the price of a stock on day <code>i</code>. You may complete at most <code>k</code> transactions, where one transaction is a buy followed by a later sell. You can hold at most one share at a time, so you must sell before you buy again.",
                "Return the largest total profit you can make (<code>0</code> if no profitable trade exists)."],
          examples=[E(args=[2, [2, 4, 1]], expected=2, why="Buy at 2, sell at 4."),
                    E(args=[2, [3, 2, 6, 5, 0, 3]], expected=7, why="Buy at 2 and sell at 6 (profit 4), then buy at 0 and sell at 3 (profit 3).")],
          constraints=["1 <= k <= 100", "0 <= prices.length <= 1000", "0 <= prices[i] <= 1000"],
          hints=["For each day track three things: transactions used so far, and whether you currently hold a share.",
                 "buy[t] = best balance after buying for the t-th time; sell[t] = best balance after completing t transactions.",
                 "If k >= n / 2, every profitable rise can be taken, so the answer is the sum of all positive day-to-day differences."],
          edges=[[1, []], [1, [5]], [1, [5, 3, 1]], [1, [1, 5]], [2, [1, 5, 2, 8]], [3, [1, 2, 3, 4, 5]], [2, [9, 1, 9, 1, 9]]],
          oracle=o188, gen=g188, n_random=24,
          solutions=[
              sol("Buy/sell arrays", "O(n * k)", "O(k)", "buy[t] is the best balance after buying for the t-th time and sell[t] the best balance after selling the t-th time. Update both for each day.",
                  """
class Solution:
    def maxProfit(self, k: int, prices: list[int]) -> int:
        if not prices:
            return 0
        if k >= len(prices) // 2:
            return sum(max(0, b - a) for a, b in zip(prices, prices[1:]))
        buy = [float('-inf')] * (k + 1)
        sell = [0] * (k + 1)
        for p in prices:
            for t in range(1, k + 1):
                buy[t] = max(buy[t], sell[t - 1] - p)
                sell[t] = max(sell[t], buy[t] + p)
        return sell[k]
"""),
              sol("Day-by-day table with memo", "O(n * k)", "O(n * k)", "f(day, transactions left, holding) is the best future profit. Either do nothing today, or sell (if holding), or buy (if a transaction is left).",
                  """
from functools import lru_cache


class Solution:
    def maxProfit(self, k: int, prices: list[int]) -> int:
        n = len(prices)

        @lru_cache(None)
        def f(i, left, holding):
            if i == n:
                return 0
            best = f(i + 1, left, holding)
            if holding:
                best = max(best, prices[i] + f(i + 1, left, 0))
            elif left:
                best = max(best, -prices[i] + f(i + 1, left - 1, 1))
            return best

        return f(0, k, 0)
"""),
          ])


# ------------------------------------------------------------ 264 Ugly Number II
def _ugly(x):
    for p in (2, 3, 5):
        while x % p == 0:
            x //= p
    return x == 1


def o264(n):
    x = 0
    while n:
        x += 1
        if _ugly(x):
            n -= 1
    return x


def g264(rng):
    return [rng.randint(1, 400)]


P264 = mk(264, "ugly-number-ii", "Ugly Number II", "Medium", ["dynamic-programming", "heap", "math", "hash-table"],
          "nthUglyNumber", ["n"], "n: int) -> int",
          desc=["An <i>ugly number</i> is a positive integer whose only prime factors are <code>2</code>, <code>3</code> and <code>5</code>. The number <code>1</code> counts as ugly. The ugly numbers in order are 1, 2, 3, 4, 5, 6, 8, 9, 10, 12, ...",
                "Return the <code>n</code>-th ugly number (counting from 1)."],
          examples=[E(args=[10], expected=12, why="The first ten are 1, 2, 3, 4, 5, 6, 8, 9, 10, 12."),
                    E(args=[1], expected=1)],
          constraints=["1 <= n <= 1690"],
          hints=["Checking every integer works but wastes time on numbers with other prime factors.",
                 "Every ugly number after 1 is a smaller ugly number multiplied by 2, 3 or 5.",
                 "Keep three pointers into the list built so far: the next candidates are ugly[p2] * 2, ugly[p3] * 3 and ugly[p5] * 5. Append the smallest and advance every pointer that produced it."],
          edges=[[1], [2], [6], [7], [11], [15], [20], [50], [100], [399]],
          oracle=o264, gen=g264, n_random=24,
          solutions=[
              sol("Three pointers", "O(n)", "O(n)", "Build the sequence in order. Each new term is the smallest of the next multiples by 2, 3 and 5 of terms already built; advance every pointer whose product equals it to avoid duplicates.",
                  """
class Solution:
    def nthUglyNumber(self, n: int) -> int:
        ugly = [1]
        i2 = i3 = i5 = 0
        while len(ugly) < n:
            a, b, c = ugly[i2] * 2, ugly[i3] * 3, ugly[i5] * 5
            nxt = min(a, b, c)
            ugly.append(nxt)
            if nxt == a:
                i2 += 1
            if nxt == b:
                i3 += 1
            if nxt == c:
                i5 += 1
        return ugly[n - 1]
"""),
              sol("Min-heap with a seen set", "O(n log n)", "O(n)", "Pop the smallest ugly number n times; each popped value x pushes 2x, 3x and 5x unless already seen.",
                  """
import heapq


class Solution:
    def nthUglyNumber(self, n: int) -> int:
        heap = [1]
        seen = {1}
        x = 1
        for _ in range(n):
            x = heapq.heappop(heap)
            for p in (2, 3, 5):
                if x * p not in seen:
                    seen.add(x * p)
                    heapq.heappush(heap, x * p)
        return x
"""),
          ])


# ------------------------------------------------------------ 279 Perfect Squares
def o279(n):
    squares = [i * i for i in range(1, int(n ** 0.5) + 2) if i * i <= n]
    reach, k = {0}, 0
    while n not in reach:
        reach = {a + s for a in reach for s in squares}
        k += 1
    return k


def g279(rng):
    return [rng.randint(1, 300)]


P279 = mk(279, "perfect-squares", "Perfect Squares", "Medium", ["dynamic-programming", "math", "bfs"],
          "numSquares", ["n"], "n: int) -> int",
          desc=["Given a positive integer <code>n</code>, return the smallest number of perfect squares (1, 4, 9, 16, ...) that add up to <code>n</code>. The same square may be used several times."],
          examples=[E(args=[12], expected=3, why="12 = 4 + 4 + 4."), E(args=[13], expected=2, why="13 = 4 + 9.")],
          constraints=["1 <= n <= 10^4"],
          hints=["Any n can be written as a sum of n ones, so an answer always exists. Can fewer squares do it?",
                 "best[x] = 1 + min(best[x - s]) over all squares s <= x, with best[0] = 0.",
                 "Alternatively think of numbers as graph nodes and subtracting a square as an edge: a BFS from n to 0 finds the answer."],
          edges=[[1], [2], [4], [7], [9], [15], [25], [28], [100], [99], [300]],
          oracle=o279, gen=g279, n_random=24,
          solutions=[
              sol("Bottom-up DP", "O(n sqrt n)", "O(n)", "best[x] is the fewest squares summing to x, built from smaller values by trying every square that fits.",
                  """
class Solution:
    def numSquares(self, n: int) -> int:
        best = [0] + [float('inf')] * n
        squares = [i * i for i in range(1, int(n ** 0.5) + 1)]
        for x in range(1, n + 1):
            for s in squares:
                if s > x:
                    break
                best[x] = min(best[x], best[x - s] + 1)
        return best[n]
"""),
              sol("BFS by levels", "O(n sqrt n)", "O(n)", "Level k holds every value reachable by subtracting k squares from n. The first level that contains 0 gives the answer.",
                  """
class Solution:
    def numSquares(self, n: int) -> int:
        squares = [i * i for i in range(1, int(n ** 0.5) + 1)]
        level = {n}
        steps = 0
        while level:
            steps += 1
            nxt = set()
            for x in level:
                for s in squares:
                    if s == x:
                        return steps
                    if s > x:
                        break
                    nxt.add(x - s)
            level = nxt
        return steps
"""),
          ])


# ------------------------------------------------------------ 343 Integer Break
def o343(n):
    best = 0

    def go(rem, lo, prod, parts):
        nonlocal best
        if rem == 0:
            if parts >= 2:
                best = max(best, prod)
            return
        for x in range(lo, rem + 1):
            go(rem - x, x, prod * x, parts + 1)

    go(n, 1, 1, 0)
    return best


def g343(rng):
    return [rng.randint(2, 38)]


P343 = mk(343, "integer-break", "Integer Break", "Medium", ["dynamic-programming", "math"],
          "integerBreak", ["n"], "n: int) -> int",
          desc=["Split the integer <code>n</code> into the sum of <b>at least two</b> positive integers. Return the largest product that the parts can have."],
          examples=[E(args=[2], expected=1, why="2 = 1 + 1 and 1 * 1 = 1."), E(args=[10], expected=36, why="10 = 3 + 3 + 4 and 3 * 3 * 4 = 36.")],
          constraints=["2 <= n <= 58"],
          hints=["For small n write the best answers down by hand and look for the pattern.",
                 "best[x] = max over a split x = a + (x - a) of a * max(x - a, best[x - a]): the second part may stay whole or be broken further.",
                 "Mathematically, the product is largest with as many 3s as possible (never leave a part of size 1; two 2s beat a 3 plus a 1)."],
          edges=[[2], [3], [4], [5], [6], [7], [8], [9], [11], [38]],
          oracle=o343, gen=g343, n_random=24,
          solutions=[
              sol("DP over the first part", "O(n^2)", "O(n)", "For each total x try every first part a; the rest can either stay as one number or be split with the best known product.",
                  """
class Solution:
    def integerBreak(self, n: int) -> int:
        best = [0] * (n + 1)
        best[1] = 1
        for x in range(2, n + 1):
            for a in range(1, x):
                best[x] = max(best[x], a * max(x - a, best[x - a]))
        return best[n]
"""),
              sol("Use as many 3s as possible", "O(1)", "O(1)", "Parts of size 3 give the best growth. Handle n = 2, 3 separately, then take 3s and fix the remainder: remainder 1 turns the last 3 + 1 into 2 + 2, remainder 2 stays as a factor 2.",
                  """
class Solution:
    def integerBreak(self, n: int) -> int:
        if n <= 3:
            return n - 1
        q, r = divmod(n, 3)
        if r == 0:
            return 3 ** q
        if r == 1:
            return 3 ** (q - 1) * 4
        return 3 ** q * 2
"""),
          ])


# ------------------------------------------------------------ 376 Wiggle Subsequence
def o376(nums):
    best = 1 if nums else 0
    for mask in range(1, 1 << len(nums)):
        sub = [nums[i] for i in range(len(nums)) if mask >> i & 1]
        if len(sub) <= best:
            continue
        diffs = [b - a for a, b in zip(sub, sub[1:])]
        if all(d != 0 for d in diffs) and all(diffs[i] * diffs[i + 1] < 0 for i in range(len(diffs) - 1)):
            best = len(sub)
    return best


def g376(rng):
    return [[rng.randint(0, rng.choice([3, 9])) for _ in range(rng.randint(1, 11))]]


P376 = mk(376, "wiggle-subsequence", "Wiggle Subsequence", "Medium", ["dynamic-programming", "greedy", "array"],
          "wiggleMaxLength", ["nums"], "nums: list[int]) -> int",
          desc=["A sequence is a <i>wiggle</i> if the differences between neighbouring elements are non-zero and strictly alternate between positive and negative. A sequence with one element, or with two different elements, is a wiggle too.",
                "Return the length of the longest subsequence of <code>nums</code> (obtained by deleting elements, keeping order) that is a wiggle."],
          examples=[E(args=[[1, 7, 4, 9, 2, 5]], expected=6, why="The differences 6, -3, 5, -7, 3 alternate."),
                    E(args=[[1, 17, 5, 10, 13, 15, 10, 5, 16, 8]], expected=7),
                    E(args=[[1, 2, 3, 4, 5, 6, 7, 8, 9]], expected=2)],
          constraints=["1 <= nums.length <= 1000", "0 <= nums[i] <= 1000"],
          hints=["Track the best wiggle length that currently ends going up, and the best that ends going down.",
                 "A rise (nums[i] > nums[i - 1]) can extend any wiggle that ended going down: up = down + 1. A fall does the symmetric thing.",
                 "In the end this just counts the turning points of the sequence, so one pass with two counters is enough."],
          edges=[[[5]], [[3, 3, 3]], [[1, 2]], [[2, 1]], [[1, 2, 2, 2, 1]], [[1, 3, 2, 4, 3, 5]], [[3, 2, 1, 2, 3]]],
          oracle=o376, gen=g376, n_random=24,
          solutions=[
              sol("Up/down counters", "O(n)", "O(1)", "up is the longest wiggle ending with a rise and down the longest ending with a fall. A rise sets up = down + 1, a fall sets down = up + 1.",
                  """
class Solution:
    def wiggleMaxLength(self, nums: list[int]) -> int:
        up = down = 1
        for a, b in zip(nums, nums[1:]):
            if b > a:
                up = down + 1
            elif b < a:
                down = up + 1
        return max(up, down)
"""),
              sol("O(n^2) dynamic programming", "O(n^2)", "O(n)", "up[i] / down[i] is the longest wiggle ending at i with a rise / a fall; extend from every earlier index j that makes the right kind of step.",
                  """
class Solution:
    def wiggleMaxLength(self, nums: list[int]) -> int:
        n = len(nums)
        up = [1] * n
        down = [1] * n
        for i in range(n):
            for j in range(i):
                if nums[i] > nums[j]:
                    up[i] = max(up[i], down[j] + 1)
                elif nums[i] < nums[j]:
                    down[i] = max(down[i], up[j] + 1)
        return max(max(up), max(down))
"""),
          ])


# ------------------------------------------------------------ 474 Ones and Zeroes
def o474(strs, m, n):
    best = 0
    for mask in range(1 << len(strs)):
        chosen = [strs[i] for i in range(len(strs)) if mask >> i & 1]
        if sum(s.count("0") for s in chosen) <= m and sum(s.count("1") for s in chosen) <= n:
            best = max(best, len(chosen))
    return best


def g474(rng):
    strs = [rs(rng, rng.randint(1, 5), "01") for _ in range(rng.randint(1, 9))]
    return [strs, rng.randint(0, 6), rng.randint(0, 6)]


P474 = mk(474, "ones-and-zeroes", "Ones and Zeroes", "Medium", ["dynamic-programming", "knapsack", "string"],
          "findMaxForm", ["strs", "m", "n"], "strs: list[str], m: int, n: int) -> int",
          desc=["You are given a list <code>strs</code> of binary strings and two budgets: at most <code>m</code> zeros and at most <code>n</code> ones may be used in total. Choose a subset of the strings whose combined number of <code>0</code> characters is at most <code>m</code> and combined number of <code>1</code> characters is at most <code>n</code>.",
                "Return the largest possible size of such a subset."],
          examples=[E(args=[["10", "0001", "111001", "1", "0"], 5, 3], expected=4, why="Take \"10\", \"0001\", \"1\" and \"0\": five zeros and three ones."),
                    E(args=[["10", "0", "1"], 1, 1], expected=2)],
          constraints=["1 <= strs.length <= 600", "1 <= strs[i].length <= 100", "strs[i] consists of '0' and '1'", "1 <= m, n <= 100"],
          hints=["This is a 0/1 knapsack where every item costs two different resources (zeros and ones) and has value 1.",
                 "Let dp[z][o] be the most strings you can pick with at most z zeros and o ones.",
                 "For each string with (a zeros, b ones), update dp[z][o] = max(dp[z][o], dp[z - a][o - b] + 1) going down in z and o so each string is used once."],
          edges=[[["0"], 0, 0], [["0"], 1, 0], [["1", "1"], 0, 1], [["00", "11", "01"], 2, 2], [["0", "0", "0"], 2, 5], [["10", "01", "1100"], 2, 2]],
          oracle=o474, gen=g474, n_random=24,
          solutions=[
              sol("2D knapsack", "O(L * m * n)", "O(m * n)", "Treat each string as an item with weights (zeros, ones) and value 1; iterate the capacities downwards so no string is counted twice.",
                  """
class Solution:
    def findMaxForm(self, strs: list[str], m: int, n: int) -> int:
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for s in strs:
            a, b = s.count('0'), s.count('1')
            for z in range(m, a - 1, -1):
                for o in range(n, b - 1, -1):
                    dp[z][o] = max(dp[z][o], dp[z - a][o - b] + 1)
        return dp[m][n]
"""),
              sol("Top-down with memo", "O(L * m * n)", "O(L * m * n)", "f(i, z, o) is the best from strings i.. with z zeros and o ones left: skip string i or, when it fits, take it.",
                  """
from functools import lru_cache


class Solution:
    def findMaxForm(self, strs: list[str], m: int, n: int) -> int:
        counts = [(s.count('0'), s.count('1')) for s in strs]

        @lru_cache(None)
        def f(i, z, o):
            if i == len(counts):
                return 0
            best = f(i + 1, z, o)
            a, b = counts[i]
            if a <= z and b <= o:
                best = max(best, 1 + f(i + 1, z - a, o - b))
            return best

        return f(0, m, n)
"""),
          ])


# ------------------------------------------------------------ 486 Predict the Winner
def o486(nums):
    def diff(l, r):  # best (mine - theirs) for the player to move
        if l == r:
            return nums[l]
        return max(nums[l] - diff(l + 1, r), nums[r] - diff(l, r - 1))

    return diff(0, len(nums) - 1) >= 0


def g486(rng):
    n = rng.choice([1, 3, 3, 3, 5, 5, 7, 2, 4])
    return [[rng.randint(0, 9) for _ in range(n)]]


P486 = mk(486, "predict-the-winner", "Predict the Winner", "Medium", ["dynamic-programming", "game-theory", "recursion"],
          "predictTheWinner", ["nums"], "nums: list[int]) -> bool",
          desc=["Two players take turns picking a number from either end of the list <code>nums</code>; the picked number is added to the picker's score and removed from the list. Player 1 moves first. The game ends when the list is empty and the player with the higher total wins. If the totals are equal, player 1 wins.",
                "Assuming both players play to maximise their own advantage, return <code>True</code> if player 1 wins."],
          examples=[E(args=[[1, 5, 2]], expected=False, why="Player 1 takes 1 or 2; player 2 then takes the 5 and finishes ahead either way."),
                    E(args=[[1, 5, 233, 7]], expected=True, why="Player 1 takes 1, then whatever player 2 does, player 1 can take 233.")],
          constraints=["1 <= nums.length <= 20", "0 <= nums[i] <= 10^7"],
          hints=["Let best(l, r) be how much the player to move can lead by on the sub-list nums[l..r].",
                 "Taking the left end gives nums[l] - best(l + 1, r); taking the right end gives nums[r] - best(l, r - 1). Choose the larger.",
                 "Player 1 wins when best(0, n - 1) >= 0. Memoise on (l, r) or fill an interval table."],
          edges=[[[5]], [[0]], [[1, 1]], [[1, 2]], [[2, 1, 1]], [[1, 100, 1]], [[2, 9, 3, 1, 8]], [[3, 9, 1, 2]], [[1, 2, 3, 4, 5, 6]]],
          oracle=o486, gen=g486, n_random=24,
          solutions=[
              sol("Memoised score difference", "O(n^2)", "O(n^2)", "best(l, r) is the maximum lead the mover can get; the opponent then faces the smaller list, so subtract their best lead.",
                  """
from functools import lru_cache


class Solution:
    def predictTheWinner(self, nums: list[int]) -> bool:
        @lru_cache(None)
        def best(l, r):
            if l == r:
                return nums[l]
            return max(nums[l] - best(l + 1, r), nums[r] - best(l, r - 1))

        return best(0, len(nums) - 1) >= 0
"""),
              sol("Interval table, bottom-up", "O(n^2)", "O(n)", "Fill dp[l] = best lead on nums[l..r] for increasing r using a single array.",
                  """
class Solution:
    def predictTheWinner(self, nums: list[int]) -> bool:
        n = len(nums)
        dp = nums[:]
        for length in range(2, n + 1):
            for l in range(n - length + 1):
                r = l + length - 1
                dp[l] = max(nums[l] - dp[l + 1], nums[r] - dp[l])
        return dp[0] >= 0
"""),
          ])


# ------------------------------------------------------------ 516 Longest Palindromic Subsequence
def lps_brute(s):
    best = 0
    for mask in range(1 << len(s)):
        sub = [s[i] for i in range(len(s)) if mask >> i & 1]
        if len(sub) > best and sub == sub[::-1]:
            best = len(sub)
    return best


def g516(rng):
    return [rs(rng, rng.randint(1, 11), rng.choice(["ab", "abc", "abcd"]))]


P516 = mk(516, "longest-palindromic-subsequence", "Longest Palindromic Subsequence", "Medium", ["dynamic-programming", "string"],
          "longestPalindromeSubseq", ["s"], "s: str) -> int",
          desc=["Return the length of the longest palindromic <i>subsequence</i> of <code>s</code>. A subsequence keeps the original order of its characters but need not be contiguous."],
          examples=[E(args=["bbbab"], expected=4, why="\"bbbb\" is a palindromic subsequence."), E(args=["cbbd"], expected=2, why="\"bb\".")],
          constraints=["1 <= s.length <= 1000", "s consists of lowercase English letters"],
          hints=["Look at both ends of a window s[i..j]. If they match, they can both be part of the palindrome.",
                 "dp[i][j] = dp[i + 1][j - 1] + 2 when s[i] == s[j], otherwise max(dp[i + 1][j], dp[i][j - 1]). Single characters give 1.",
                 "Alternative: the answer equals the longest common subsequence of s and its reverse."],
          edges=[["a"], ["aa"], ["ab"], ["abcba"], ["abcd"], ["aaaa"], ["agbdba"]],
          oracle=lps_brute, gen=g516, n_random=24,
          solutions=[
              sol("Interval DP", "O(n^2)", "O(n^2)", "dp[i][j] is the answer for s[i..j]; matching ends add 2 to the inner answer, otherwise drop one end.",
                  """
class Solution:
    def longestPalindromeSubseq(self, s: str) -> int:
        n = len(s)
        dp = [[0] * n for _ in range(n)]
        for i in range(n - 1, -1, -1):
            dp[i][i] = 1
            for j in range(i + 1, n):
                if s[i] == s[j]:
                    dp[i][j] = dp[i + 1][j - 1] + 2
                else:
                    dp[i][j] = max(dp[i + 1][j], dp[i][j - 1])
        return dp[0][n - 1]
"""),
              sol("LCS with the reversed string", "O(n^2)", "O(n)", "A palindromic subsequence reads the same backwards, so it is a common subsequence of s and reversed s; take the longest one.",
                  """
class Solution:
    def longestPalindromeSubseq(self, s: str) -> int:
        t = s[::-1]
        prev = [0] * (len(s) + 1)
        for a in s:
            cur = [0]
            for j, b in enumerate(t):
                cur.append(prev[j] + 1 if a == b else max(prev[j + 1], cur[j]))
            prev = cur
        return prev[-1]
"""),
          ])


# ------------------------------------------------------------ 583 Delete Operation for Two Strings
def o583(a, b):
    best = 0
    for mask in range(1 << len(a)):
        sub = "".join(a[i] for i in range(len(a)) if mask >> i & 1)
        if len(sub) > best and is_subseq(sub, b):
            best = len(sub)
    return len(a) + len(b) - 2 * best


def g583(rng):
    al = rng.choice(["ab", "abc"])
    return [rs(rng, rng.randint(1, 9), al), rs(rng, rng.randint(1, 9), al)]


P583 = mk(583, "delete-operation-for-two-strings", "Delete Operation for Two Strings", "Medium", ["dynamic-programming", "string"],
          "minDistance", ["word1", "word2"], "word1: str, word2: str) -> int",
          desc=["In one step you may delete a single character from either <code>word1</code> or <code>word2</code>. Return the smallest number of steps needed to make the two strings identical."],
          examples=[E(args=["sea", "eat"], expected=2, why="Delete 's' from \"sea\" and 't' from \"eat\" to reach \"ea\"."), E(args=["leetcode", "etco"], expected=4)],
          constraints=["1 <= word1.length, word2.length <= 500", "Both strings use lowercase letters"],
          hints=["Whatever remains after the deletions is a common subsequence of both words.",
                 "To delete as little as possible, keep the longest common subsequence (LCS).",
                 "Answer = len(word1) + len(word2) - 2 * LCS. Compute the LCS with the standard 2D table."],
          edges=[["a", "a"], ["a", "b"], ["abc", "abc"], ["abc", "cba"], ["aaaa", "aa"], ["abcd", "xyz"]],
          oracle=o583, gen=g583, n_random=24,
          solutions=[
              sol("Via longest common subsequence", "O(mn)", "O(mn)", "Keep the LCS; delete everything else from both strings.",
                  """
class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        m, n = len(word1), len(word2)
        lcs = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m):
            for j in range(n):
                if word1[i] == word2[j]:
                    lcs[i + 1][j + 1] = lcs[i][j] + 1
                else:
                    lcs[i + 1][j + 1] = max(lcs[i][j + 1], lcs[i + 1][j])
        return m + n - 2 * lcs[m][n]
"""),
              sol("Direct edit-distance style DP", "O(mn)", "O(n)", "dp[j] is the fewest deletions to equalise the prefixes: equal characters cost nothing extra, otherwise delete one of the two last characters.",
                  """
class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        n = len(word2)
        prev = list(range(n + 1))
        for i, a in enumerate(word1, 1):
            cur = [i]
            for j, b in enumerate(word2, 1):
                if a == b:
                    cur.append(prev[j - 1])
                else:
                    cur.append(1 + min(prev[j], cur[j - 1]))
            prev = cur
        return prev[n]
"""),
          ])


# ------------------------------------------------------------ 646 Maximum Length of Pair Chain
def o646(pairs):
    best = 0
    for mask in range(1 << len(pairs)):
        sub = sorted(pairs[i] for i in range(len(pairs)) if mask >> i & 1)
        if len(sub) > best and all(a[1] < b[0] for a, b in zip(sub, sub[1:])):
            best = len(sub)
    return best


def g646(rng):
    ps = []
    for _ in range(rng.randint(1, 9)):
        a = rng.randint(-6, 8)
        ps.append([a, a + rng.randint(1, 8)])
    return [ps]


P646 = mk(646, "maximum-length-of-pair-chain", "Maximum Length of Pair Chain", "Medium", ["dynamic-programming", "greedy", "sorting"],
          "findLongestChain", ["pairs"], "pairs: list[list[int]]) -> int",
          desc=["Each element of <code>pairs</code> is <code>[left, right]</code> with <code>left &lt; right</code>. A pair <code>[c, d]</code> can follow a pair <code>[a, b]</code> in a chain only if <code>b &lt; c</code>. Pairs may be picked in any order and you do not have to use all of them.",
                "Return the length of the longest chain you can build."],
          examples=[E(args=[[[1, 2], [2, 3], [3, 4]]], expected=2, why="[1, 2] then [3, 4]."), E(args=[[[1, 2], [7, 8], [4, 5]]], expected=3)],
          constraints=["1 <= pairs.length <= 1000", "-1000 <= left < right <= 1000"],
          hints=["Chains are naturally ordered by their right ends. Sort the pairs.",
                 "DP: after sorting by left end, chain[i] = 1 + max(chain[j]) for j < i with pairs[j][1] < pairs[i][0].",
                 "Greedy is simpler: sort by right end and take every pair that starts after the previous chosen pair ended (like interval scheduling)."],
          edges=[[[[1, 2]]], [[[1, 5], [2, 3], [4, 6]]], [[[1, 3], [2, 4], [3, 5]]], [[[-5, -3], [-2, 0], [1, 2]]], [[[1, 10], [2, 3], [4, 5], [6, 7]]]],
          oracle=o646, gen=g646, n_random=24,
          solutions=[
              sol("Greedy by right end", "O(n log n)", "O(1)", "Sorting by right end and always taking the pair that finishes first leaves the most room for later pairs.",
                  """
class Solution:
    def findLongestChain(self, pairs: list[list[int]]) -> int:
        count = 0
        end = float('-inf')
        for a, b in sorted(pairs, key=lambda p: p[1]):
            if a > end:
                count += 1
                end = b
        return count
"""),
              sol("DP after sorting", "O(n^2)", "O(n)", "Sort by left end. chain[i] is the longest chain ending with pair i, extending any earlier pair whose right end is smaller than pair i's left end.",
                  """
class Solution:
    def findLongestChain(self, pairs: list[list[int]]) -> int:
        pairs = sorted(pairs)
        chain = [1] * len(pairs)
        for i in range(len(pairs)):
            for j in range(i):
                if pairs[j][1] < pairs[i][0]:
                    chain[i] = max(chain[i], chain[j] + 1)
        return max(chain)
"""),
          ])


# ------------------------------------------------------------ 712 Minimum ASCII Delete Sum for Two Strings
def o712(a, b):
    best = 0
    for mask in range(1 << len(a)):
        sub = "".join(a[i] for i in range(len(a)) if mask >> i & 1)
        if is_subseq(sub, b):
            best = max(best, sum(map(ord, sub)))
    return sum(map(ord, a)) + sum(map(ord, b)) - 2 * best


def g712(rng):
    al = rng.choice(["abc", "xyz", "az"])
    return [rs(rng, rng.randint(1, 8), al), rs(rng, rng.randint(1, 8), al)]


P712 = mk(712, "minimum-ascii-delete-sum-for-two-strings", "Minimum ASCII Delete Sum for Two Strings", "Medium", ["dynamic-programming", "string"],
          "minimumDeleteSum", ["s1", "s2"], "s1: str, s2: str) -> int",
          desc=["You may delete characters from <code>s1</code> and <code>s2</code> until the two strings are equal. Deleting a character costs its ASCII code (for example <code>'a'</code> costs 97, <code>'e'</code> costs 101).",
                "Return the smallest total cost that makes the strings equal."],
          examples=[E(args=["sea", "eat"], expected=231, why="Delete 's' (115) from the first string and 't' (116) from the second: 231."),
                    E(args=["delete", "leet"], expected=403)],
          constraints=["1 <= s1.length, s2.length <= 1000", "Both strings use lowercase English letters"],
          hints=["The surviving characters form a common subsequence. Keep the common subsequence with the largest total ASCII value.",
                 "Let best[i][j] be the largest ASCII sum of a common subsequence of s1[:i] and s2[:j]. When the characters match add their code.",
                 "Answer = total ASCII of both strings - 2 * best[m][n]. A direct DP on the deletion cost gives the same result."],
          edges=[["a", "a"], ["a", "b"], ["ab", "ba"], ["aaa", "a"], ["abc", "xyz"], ["zz", "zz"]],
          oracle=o712, gen=g712, n_random=24,
          solutions=[
              sol("Maximise the kept ASCII sum", "O(mn)", "O(mn)", "Like LCS but each matched character is worth its code. Subtract twice the kept sum from the total.",
                  """
class Solution:
    def minimumDeleteSum(self, s1: str, s2: str) -> int:
        m, n = len(s1), len(s2)
        best = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m):
            for j in range(n):
                if s1[i] == s2[j]:
                    best[i + 1][j + 1] = best[i][j] + ord(s1[i])
                else:
                    best[i + 1][j + 1] = max(best[i][j + 1], best[i + 1][j])
        return sum(map(ord, s1)) + sum(map(ord, s2)) - 2 * best[m][n]
"""),
              sol("Minimise the deletion cost directly", "O(mn)", "O(mn)", "cost[i][j] is the cheapest way to equalise s1[:i] and s2[:j]: if the last characters match it is cost[i - 1][j - 1], otherwise delete one of them and pay its ASCII code.",
                  """
class Solution:
    def minimumDeleteSum(self, s1: str, s2: str) -> int:
        m, n = len(s1), len(s2)
        cost = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(1, m + 1):
            cost[i][0] = cost[i - 1][0] + ord(s1[i - 1])
        for j in range(1, n + 1):
            cost[0][j] = cost[0][j - 1] + ord(s2[j - 1])
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if s1[i - 1] == s2[j - 1]:
                    cost[i][j] = cost[i - 1][j - 1]
                else:
                    cost[i][j] = min(cost[i - 1][j] + ord(s1[i - 1]), cost[i][j - 1] + ord(s2[j - 1]))
        return cost[m][n]
"""),
          ])


# ------------------------------------------------------------ 714 Best Time to Buy and Sell Stock with Transaction Fee
def o714(prices, fee):
    n = len(prices)

    def f(i, holding):
        if i == n:
            return 0
        best = f(i + 1, holding)
        if holding:
            best = max(best, prices[i] - fee + f(i + 1, False))
        else:
            best = max(best, -prices[i] + f(i + 1, True))
        return best

    return f(0, False)


def g714(rng):
    return [[rng.randint(1, 12) for _ in range(rng.randint(1, 9))], rng.randint(0, 4)]


P714 = mk(714, "best-time-to-buy-and-sell-stock-with-transaction-fee", "Best Time to Buy and Sell Stock with Transaction Fee", "Medium", ["dynamic-programming", "greedy", "array"],
          "maxProfit", ["prices", "fee"], "prices: list[int], fee: int) -> int",
          desc=["<code>prices[i]</code> is a stock price on day <code>i</code>. You may trade as often as you like but can hold at most one share, and every completed transaction (buy then sell) costs a fixed <code>fee</code>, paid once when you sell.",
                "Return the maximum profit you can earn."],
          examples=[E(args=[[1, 3, 2, 8, 4, 9], 2], expected=8, why="Buy at 1, sell at 8 (profit 7 - 2 = 5), buy at 4, sell at 9 (profit 5 - 2 = 3)."),
                    E(args=[[1, 3, 7, 5, 10, 3], 3], expected=6)],
          constraints=["1 <= prices.length <= 5 * 10^4", "1 <= prices[i] < 5 * 10^4", "0 <= fee < 5 * 10^4"],
          hints=["On each day you are either holding a share or not. Track the best profit for each of the two situations.",
                 "free = max(free, hold + price - fee) and hold = max(hold, free - price), where both use the previous day's values.",
                 "Start with free = 0 and hold = -prices[0]. The answer is free on the last day."],
          edges=[[[5], 0], [[5, 5, 5], 0], [[1, 2, 3, 4, 5], 1], [[5, 4, 3, 2, 1], 0], [[1, 10, 1, 10], 100], [[1, 4, 1, 4], 0]],
          oracle=o714, gen=g714, n_random=24,
          solutions=[
              sol("Two states", "O(n)", "O(1)", "Maintain the best profit when not holding (free) and when holding (hold) after each day; pay the fee when selling.",
                  """
class Solution:
    def maxProfit(self, prices: list[int], fee: int) -> int:
        free, hold = 0, -prices[0]
        for p in prices[1:]:
            free, hold = max(free, hold + p - fee), max(hold, free - p)
        return free
"""),
              sol("Memoised recursion", "O(n)", "O(n)", "f(day, holding) is the best profit from day on: skip the day, or sell (paying the fee) when holding, or buy when not.",
                  """
from functools import lru_cache


class Solution:
    def maxProfit(self, prices: list[int], fee: int) -> int:
        n = len(prices)

        @lru_cache(None)
        def f(i, holding):
            if i == n:
                return 0
            best = f(i + 1, holding)
            if holding:
                best = max(best, prices[i] - fee + f(i + 1, 0))
            else:
                best = max(best, -prices[i] + f(i + 1, 1))
            return best

        return f(0, 0)
"""),
          ])


# ------------------------------------------------------------ 740 Delete and Earn
def o740(nums):
    @lru_cache(None)
    def go(state):
        best = 0
        for x in set(state):
            rest = tuple(v for v in state if v not in (x - 1, x + 1))
            rest = list(rest)
            rest.remove(x)  # the chosen copy is used up; the other copies stay
            best = max(best, x + go(tuple(rest)))
        return best

    return go(tuple(sorted(nums)))


def g740(rng):
    return [[rng.randint(1, rng.choice([4, 8])) for _ in range(rng.randint(1, 8))]]


P740 = mk(740, "delete-and-earn", "Delete and Earn", "Medium", ["dynamic-programming", "array", "hash-table"],
          "deleteAndEarn", ["nums"], "nums: list[int]) -> int",
          desc=["In one operation you pick any element <code>x</code> of <code>nums</code>, earn <code>x</code> points, and then delete <b>every</b> element equal to <code>x - 1</code> or <code>x + 1</code> from the list. The picked element itself is also used up, but other copies of <code>x</code> stay, so you can pick them in later operations.",
                "Return the largest number of points you can earn by repeating the operation as often as you like."],
          examples=[E(args=[[3, 4, 2]], expected=6, why="Pick 4 (deletes 3), then pick 2: 4 + 2 = 6."),
                    E(args=[[2, 2, 3, 3, 3, 4]], expected=9, why="Pick a 3 (deletes the 2s and the 4), then the other two 3s: 9 points.")],
          constraints=["1 <= nums.length <= 2 * 10^4", "1 <= nums[i] <= 10^4"],
          hints=["Picking one copy of a value leaves all its copies free to pick, so decide per distinct value: take all copies or none.",
                 "Taking value v forbids v - 1 and v + 1, which is the House Robber rule on the line of values.",
                 "Compute total[v] = v * count(v) for each v and run take/skip DP over the values in increasing order."],
          edges=[[[1]], [[1, 1, 1]], [[1, 2]], [[1, 3]], [[1, 2, 3]], [[5, 5, 6, 7, 7]], [[10, 8, 4, 9, 1, 3, 6, 9, 4]]],
          oracle=o740, gen=g740, n_random=24,
          solutions=[
              sol("House-robber over values", "O(n + maxValue)", "O(maxValue)", "Total points for value v is v times its count. Choosing v blocks v - 1 and v + 1, so walk the values with the usual take/skip recurrence.",
                  """
from collections import Counter


class Solution:
    def deleteAndEarn(self, nums: list[int]) -> int:
        count = Counter(nums)
        take = skip = 0
        for v in range(1, max(nums) + 1):
            take, skip = skip + v * count[v], max(skip, take)
        return max(take, skip)
"""),
              sol("DP over sorted distinct values", "O(n log n)", "O(n)", "Sort the distinct values. For value v, if the previous distinct value is v - 1 you cannot combine them; otherwise you can add the best before it.",
                  """
from collections import Counter


class Solution:
    def deleteAndEarn(self, nums: list[int]) -> int:
        count = Counter(nums)
        best_prev2 = best_prev = 0
        prev_value = None
        for v in sorted(count):
            gain = v * count[v]
            if prev_value is not None and prev_value == v - 1:
                cur = max(best_prev, best_prev2 + gain)
            else:
                cur = best_prev + gain
            best_prev2, best_prev = best_prev, cur
            prev_value = v
        return best_prev
"""),
          ])


# ------------------------------------------------------------ 931 Minimum Falling Path Sum
def o931(matrix):
    n = len(matrix)

    def go(i, j):
        if i == n - 1:
            return matrix[i][j]
        return matrix[i][j] + min(go(i + 1, k) for k in (j - 1, j, j + 1) if 0 <= k < n)

    return min(go(0, j) for j in range(n))


def g931(rng):
    n = rng.randint(1, 5)
    return [[[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)]]


P931 = mk(931, "minimum-falling-path-sum", "Minimum Falling Path Sum", "Medium", ["dynamic-programming", "matrix"],
          "minFallingPathSum", ["matrix"], "matrix: list[list[int]]) -> int",
          desc=["A falling path starts at any cell of the top row of a square grid and moves down one row at a time. From the cell in column <code>c</code> you may go to column <code>c - 1</code>, <code>c</code> or <code>c + 1</code> of the next row (staying inside the grid).",
                "Return the smallest possible sum of the cells on a falling path."],
          examples=[E(args=[[[2, 1, 3], [6, 5, 4], [7, 8, 9]]], expected=13, why="1 + 4 + 8 = 13."),
                    E(args=[[[-19, 57], [-40, -5]]], expected=-59)],
          constraints=["n == matrix.length == matrix[i].length", "1 <= n <= 100", "-100 <= matrix[i][j] <= 100"],
          hints=["The best path ending in a cell depends only on the best paths ending in the up to three cells above it.",
                 "dp[i][j] = matrix[i][j] + min(dp[i - 1][j - 1], dp[i - 1][j], dp[i - 1][j + 1]) over those that exist.",
                 "The answer is the minimum of the last row. One row of storage is enough."],
          edges=[[[[5]]], [[[1, 2], [3, 4]]], [[[1, 1, 1], [1, 1, 1], [1, 1, 1]]], [[[0, 9, 0], [9, 0, 9], [0, 9, 0]]], [[[-1, -2, -3], [-3, -2, -1], [5, 5, 5]]]],
          oracle=o931, gen=g931, n_random=24,
          solutions=[
              sol("Row-by-row DP", "O(n^2)", "O(n)", "Keep the best path sums of the previous row and combine each cell with the smallest of the (up to) three above it.",
                  """
class Solution:
    def minFallingPathSum(self, matrix: list[list[int]]) -> int:
        n = len(matrix)
        dp = matrix[0][:]
        for i in range(1, n):
            dp = [matrix[i][j] + min(dp[max(0, j - 1):j + 2]) for j in range(n)]
        return min(dp)
"""),
              sol("Top-down with memo", "O(n^2)", "O(n^2)", "go(i, j) is the cheapest path from cell (i, j) to the bottom; cache it per cell.",
                  """
from functools import lru_cache


class Solution:
    def minFallingPathSum(self, matrix: list[list[int]]) -> int:
        n = len(matrix)

        @lru_cache(None)
        def go(i, j):
            if i == n - 1:
                return matrix[i][j]
            return matrix[i][j] + min(go(i + 1, k) for k in (j - 1, j, j + 1) if 0 <= k < n)

        return min(go(0, j) for j in range(n))
"""),
          ])


# ------------------------------------------------------------ 1048 Longest String Chain
def _pred(a, b):
    """True if inserting exactly one letter into a can give b."""
    return len(b) == len(a) + 1 and any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def o1048(words):
    def chain_end(w):
        return 1 + max([chain_end(u) for u in words if _pred(u, w)], default=0)

    return max(chain_end(w) for w in words)


def g1048(rng):
    words = {rs(rng, rng.randint(1, 3), "abc")}
    for _ in range(rng.randint(0, 7)):
        w = rng.choice(sorted(words)) if rng.random() < 0.8 else rs(rng, rng.randint(1, 5), "abc")
        i = rng.randint(0, len(w))
        words.add(w[:i] + rng.choice("abc") + w[i:])
    ws = sorted(words)
    rng.shuffle(ws)
    return [ws]


P1048 = mk(1048, "longest-string-chain", "Longest String Chain", "Medium", ["dynamic-programming", "hash-table", "string", "sorting"],
           "longestStrChain", ["words"], "words: list[str]) -> int",
           desc=["Word <code>a</code> is a <i>predecessor</i> of word <code>b</code> if you can insert exactly one letter anywhere in <code>a</code> (without reordering the other letters) to get <code>b</code>. A <i>word chain</i> is a sequence of words where each word is a predecessor of the next. A single word is a chain of length 1.",
                 "Return the length of the longest chain that can be built using words from the list (each at most once)."],
           examples=[E(args=[["a", "b", "ba", "bca", "bda", "bdca"]], expected=4, why="a -> ba -> bda -> bdca."),
                     E(args=[["xbc", "pcxbcf", "xb", "cxbc", "pcxbc"]], expected=5),
                     E(args=[["abcd", "dbqca"]], expected=1)],
           constraints=["1 <= words.length <= 1000", "1 <= words[i].length <= 16", "words are lowercase and distinct"],
           hints=["A predecessor is exactly one character shorter, so order the words by length.",
                  "For a word w, try deleting each character; if the shorter word is in the list, w can extend that word's chain.",
                  "best[w] = 1 + max(best[w with one char removed]). Use a dictionary and process words from shortest to longest."],
           edges=[[["a"]], [["a", "ab", "abc"]], [["a", "b", "c"]], [["abc", "ab", "a", "b"]], [["ab", "ba"]], [["a", "aa", "aaa", "aaaa", "b"]]],
           oracle=o1048, gen=g1048, n_random=24,
           solutions=[
               sol("Sort by length, delete one letter", "O(n * L^2)", "O(n * L)", "Process words by increasing length. For each word try removing every character, and extend the stored chain length of the shorter word if present.",
                   """
class Solution:
    def longestStrChain(self, words: list[str]) -> int:
        best = {}
        ans = 1
        for w in sorted(words, key=len):
            best[w] = 1
            for i in range(len(w)):
                shorter = w[:i] + w[i + 1:]
                if shorter in best:
                    best[w] = max(best[w], best[shorter] + 1)
            ans = max(ans, best[w])
        return ans
"""),
               sol("Pairwise predecessor check", "O(n^2 * L)", "O(n)", "Sort by length and test every earlier word as a possible predecessor with a two-pointer comparison.",
                   """
class Solution:
    def longestStrChain(self, words: list[str]) -> int:
        words = sorted(words, key=len)

        def pred(a, b):
            if len(b) != len(a) + 1:
                return False
            i = 0
            for ch in b:
                if i < len(a) and a[i] == ch:
                    i += 1
            return i == len(a)

        chain = [1] * len(words)
        for i in range(len(words)):
            for j in range(i):
                if pred(words[j], words[i]):
                    chain[i] = max(chain[i], chain[j] + 1)
        return max(chain)
"""),
           ])


# ------------------------------------------------------------ 1218 Longest Arithmetic Subsequence of Given Difference
def o1218(arr, difference):
    best = 0
    for mask in range(1, 1 << len(arr)):
        sub = [arr[i] for i in range(len(arr)) if mask >> i & 1]
        if len(sub) > best and all(b - a == difference for a, b in zip(sub, sub[1:])):
            best = len(sub)
    return best


def g1218(rng):
    return [[rng.randint(-4, 6) for _ in range(rng.randint(1, 11))], rng.randint(-3, 3)]


P1218 = mk(1218, "longest-arithmetic-subsequence-of-given-difference", "Longest Arithmetic Subsequence of Given Difference", "Medium", ["dynamic-programming", "hash-table", "array"],
           "longestSubsequence", ["arr", "difference"], "arr: list[int], difference: int) -> int",
           desc=["Find the length of the longest subsequence of <code>arr</code> (elements kept in order, not necessarily adjacent) in which every pair of consecutive chosen elements differs by exactly <code>difference</code>, that is, <code>next - previous == difference</code>."],
           examples=[E(args=[[1, 2, 3, 4], 1], expected=4), E(args=[[1, 3, 5, 7], 1], expected=1, why="No two elements differ by exactly 1."),
                     E(args=[[1, 5, 7, 8, 5, 3, 4, 2, 1], -2], expected=4, why="7, 5, 3, 1.")],
           constraints=["1 <= arr.length <= 10^5", "-10^4 <= arr[i], difference <= 10^4"],
           hints=["Let best[v] be the longest valid subsequence seen so far that ends with the value v.",
                  "When you read x, it can extend a subsequence that ends with x - difference.",
                  "Keep a dictionary: best[x] = best.get(x - difference, 0) + 1. The answer is the largest value stored."],
           edges=[[[5], 0], [[1, 1, 1, 1], 0], [[1, 1, 1], 1], [[3, 2, 1], -1], [[1, 2, 3, 2, 1], 1], [[1, 3, 2, 4, 3, 5], 2]],
           oracle=o1218, gen=g1218, n_random=24,
           solutions=[
               sol("Hash map of best lengths", "O(n)", "O(n)", "For each element x, the longest subsequence ending in x is one more than the longest ending in x - difference.",
                   """
class Solution:
    def longestSubsequence(self, arr: list[int], difference: int) -> int:
        best = {}
        for x in arr:
            best[x] = best.get(x - difference, 0) + 1
        return max(best.values())
"""),
               sol("Quadratic DP", "O(n^2)", "O(n)", "dp[i] is the longest valid subsequence ending at index i; extend from every earlier index j with arr[i] - arr[j] == difference.",
                   """
class Solution:
    def longestSubsequence(self, arr: list[int], difference: int) -> int:
        dp = [1] * len(arr)
        for i in range(len(arr)):
            for j in range(i):
                if arr[i] - arr[j] == difference:
                    dp[i] = max(dp[i], dp[j] + 1)
        return max(dp)
"""),
           ])


# ------------------------------------------------------------ 1312 Minimum Insertion Steps to Make a String Palindrome
def o1312(s):
    return len(s) - lps_brute(s)


def g1312(rng):
    return [rs(rng, rng.randint(1, 10), rng.choice(["ab", "abc", "abcd"]))]


P1312 = mk(1312, "minimum-insertion-steps-to-make-a-string-palindrome", "Minimum Insertion Steps to Make a String Palindrome", "Hard", ["dynamic-programming", "string"],
           "minInsertions", ["s"], "s: str) -> int",
           desc=["In one step you may insert any character at any position of <code>s</code>. Return the smallest number of insertions that turns <code>s</code> into a palindrome."],
           examples=[E(args=["zzazz"], expected=0, why="Already a palindrome."), E(args=["mbadm"], expected=2, why="\"mbdadbm\" or \"mdbabdm\"."), E(args=["leetcode"], expected=5)],
           constraints=["1 <= s.length <= 500", "s consists of lowercase English letters"],
           hints=["Characters that already form a palindromic subsequence need no partner; every other character needs one inserted mirror.",
                  "So the answer is len(s) minus the length of the longest palindromic subsequence.",
                  "Compute that with interval DP, or as the LCS of s and its reverse."],
           edges=[["a"], ["ab"], ["aba"], ["abc"], ["abcd"], ["aab"], ["abcba"]],
           oracle=o1312, gen=g1312, n_random=24,
           solutions=[
               sol("Length minus longest palindromic subsequence", "O(n^2)", "O(n^2)", "Every character outside a longest palindromic subsequence must be mirrored by one inserted character.",
                   """
class Solution:
    def minInsertions(self, s: str) -> int:
        n = len(s)
        dp = [[0] * n for _ in range(n)]
        for i in range(n - 1, -1, -1):
            dp[i][i] = 1
            for j in range(i + 1, n):
                if s[i] == s[j]:
                    dp[i][j] = dp[i + 1][j - 1] + 2
                else:
                    dp[i][j] = max(dp[i + 1][j], dp[i][j - 1])
        return n - dp[0][n - 1]
"""),
               sol("Direct interval DP on insertions", "O(n^2)", "O(n^2)", "cost[i][j] is the number of insertions to make s[i..j] a palindrome: free when the ends match (inner cost), otherwise one insertion plus the cheaper of dropping either end.",
                   """
class Solution:
    def minInsertions(self, s: str) -> int:
        n = len(s)
        cost = [[0] * n for _ in range(n)]
        for length in range(2, n + 1):
            for i in range(n - length + 1):
                j = i + length - 1
                if s[i] == s[j]:
                    cost[i][j] = cost[i + 1][j - 1] if length > 2 else 0
                else:
                    cost[i][j] = 1 + min(cost[i + 1][j], cost[i][j - 1])
        return cost[0][n - 1]
"""),
           ])


PROBLEMS = [v for k, v in list(globals().items()) if k.isupper() and isinstance(v, dict) and "slug" in v]
