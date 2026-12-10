"""Pack D seed problems: classic DP, greedy, intervals, matrix, bit manipulation and math.

Every expected value comes from an oracle that is independent of the reference solutions (brute force,
exhaustive search, regex, Dijkstra, exact fractions, ...). Run `python3 tools/seed_packD.py` to write only these
problems; build_seed.py also picks up PROBLEMS from this module.
"""
import itertools
import math
import re
from collections import Counter, deque
from fractions import Fraction
from functools import lru_cache
from heapq import heappop, heappush

from seedlib import E, LEETCODE, sol, write_problem


def P(num, kebab, title, diff, tags, fn, sig, ret, params, desc, examples, constraints, hints, oracle, gen,
      solutions, edges=(), n_random=18, **kw):
    spec = dict(
        slug="%04d-%s" % (num, kebab), number=num, title=title, difficulty=diff, tags=tags,
        url=LEETCODE % kebab, style="solution", function=fn, params=params, desc=desc, examples=examples,
        constraints=constraints, hints=hints, edges=list(edges), oracle=oracle, gen=gen, n_random=n_random,
        solutions=solutions,
        starter="class Solution:\n    def %s(self, %s) -> %s:\n        pass\n" % (fn, sig, ret))
    spec.update(kw)
    return spec


PROBLEMS = []


def add(spec):
    PROBLEMS.append(spec)
    return spec


def rl(rng, n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


# ============================================================ 198 House Robber
def _rob_memo(a):
    @lru_cache(None)
    def go(i):
        if i >= len(a):
            return 0
        return max(go(i + 1), a[i] + go(i + 2))
    return go(0)


def rob_oracle(nums):
    n = len(nums)
    if n > 16:
        return _rob_memo(tuple(nums))
    best = 0
    for mask in range(1 << n):  # every set of houses, keep those with no two neighbours
        if mask & (mask >> 1):
            continue
        best = max(best, sum(nums[i] for i in range(n) if mask >> i & 1))
    return best


def rob_gen(rng):
    n = rng.choice([rng.randint(1, 8), rng.randint(5, 14), rng.randint(15, 60)])
    return [rl(rng, n, 0, rng.choice([5, 30, 400]))]


add(P(198, "house-robber", "House Robber", "Medium", ["array", "dynamic-programming"], "rob", "nums: list[int]", "int", ["nums"],
      ["Houses stand in a row and house <code>i</code> holds <code>nums[i]</code> coins. Two houses next to each other share an alarm: robbing both on the same night triggers it.",
       "Return the largest total you can take without ever robbing two adjacent houses."],
      [E(args=[[3, 9, 4, 8]], expected=17, why="Rob the houses worth 9 and 8."),
       E(args=[[2, 7, 9, 3, 1]], expected=12, why="Rob the houses worth 2, 9 and 1.")],
      ["1 <= nums.length <= 100", "0 <= nums[i] <= 400"],
      ["For one house, you either rob it or you skip it. Think about what you know about the earlier houses in each case.",
       "Let best(i) be the most you can get from houses 0..i. Then best(i) = max(best(i-1), nums[i] + best(i-2)).",
       "Each value depends only on the previous two, so two variables are enough."],
      rob_oracle, rob_gen,
      [sol("Top-down with memo", "O(n)", "O(n)",
           "Define go(i) as the best from houses i onward. Either skip house i (go(i+1)) or take it and jump to i+2. Cache each go(i).",
           """
class Solution:
    def rob(self, nums: list[int]) -> int:
        memo = {}

        def go(i):
            if i >= len(nums):
                return 0
            if i not in memo:
                memo[i] = max(go(i + 1), nums[i] + go(i + 2))
            return memo[i]

        return go(0)
"""),
       sol("Bottom-up, two variables", "O(n)", "O(1)",
           "Keep the best total when the previous house was skipped or allowed. For each house, the new best is max(previous best, this house + the best from two houses back).",
           """
class Solution:
    def rob(self, nums: list[int]) -> int:
        two_back, one_back = 0, 0
        for x in nums:
            two_back, one_back = one_back, max(one_back, two_back + x)
        return one_back
""")],
      edges=[[[0]], [[7]], [[4, 9]], [[0, 0, 0]], [[1, 2, 3, 1]], [[10, 1, 1, 10]], [[5] * 100]]))


# ============================================================ 213 House Robber II
def rob2_oracle(nums):
    n = len(nums)
    if n > 16:  # drop the first or the last house, then it is a plain row
        return max(_rob_memo(tuple(nums[1:])), _rob_memo(tuple(nums[:-1])))
    best = 0
    for mask in range(1 << n):
        if mask & (mask >> 1):
            continue
        if n > 1 and mask & 1 and mask >> (n - 1) & 1:  # first and last are neighbours in the circle
            continue
        best = max(best, sum(nums[i] for i in range(n) if mask >> i & 1))
    return best


add(P(213, "house-robber-ii", "House Robber II", "Medium", ["array", "dynamic-programming"], "rob", "nums: list[int]", "int", ["nums"],
      ["This time the houses form a circle, so the first and the last house are neighbours as well. Robbing two neighbouring houses sets off the alarm.",
       "Given the coins in each house, return the most you can steal without touching two adjacent houses."],
      [E(args=[[4, 1, 2, 7]], expected=8, why="Houses 0 and 3 touch in the circle, so 4 + 7 is not allowed. Rob the houses worth 1 and 7."),
       E(args=[[1, 2, 3, 1]], expected=4, why="Take the houses worth 1 and 3.")],
      ["1 <= nums.length <= 100", "0 <= nums[i] <= 1000"],
      ["With a single house there is nothing to worry about. Otherwise house 0 and the last house can never both be robbed.",
       "So the answer is the better of two plain-row problems: houses 0..n-2, or houses 1..n-1.",
       "Solve the plain-row problem with the two-variable DP and run it twice."],
      rob2_oracle, rob_gen,
      [sol("Two linear runs", "O(n)", "O(1)",
           "Run the straight-line House Robber DP on nums without the last house, and again on nums without the first. The circle forces at least one of them to stay untouched.",
           """
class Solution:
    def rob(self, nums: list[int]) -> int:
        if len(nums) == 1:
            return nums[0]

        def line(arr):
            two_back, one_back = 0, 0
            for x in arr:
                two_back, one_back = one_back, max(one_back, two_back + x)
            return one_back

        return max(line(nums[1:]), line(nums[:-1]))
"""),
       sol("DP with a 'first house taken' flag", "O(n)", "O(1)",
           "Try both cases explicitly: first house robbed (then the last is forbidden and the second is skipped) or first house skipped. Each case is a rolling DP over the allowed range.",
           """
class Solution:
    def rob(self, nums: list[int]) -> int:
        n = len(nums)
        if n == 1:
            return nums[0]
        # case A: rob house 0 (house 1 is then skipped), houses 2..n-2 are free
        a2, a1 = nums[0], nums[0]
        for i in range(2, n - 1):
            a2, a1 = a1, max(a1, a2 + nums[i])
        # case B: skip house 0, houses 1..n-1 are free
        b2, b1 = 0, 0
        for i in range(1, n):
            b2, b1 = b1, max(b1, b2 + nums[i])
        return max(a1, b1)
""")],
      edges=[[[0]], [[9]], [[3, 8]], [[2, 3, 2]], [[5, 1, 1, 5]], [[6, 6, 6]], [[1] * 100]]))


# ============================================================ 5 Longest Palindromic Substring
def lps_oracle(s):
    for length in range(len(s), 0, -1):  # longest first; first hit is a longest palindrome
        for i in range(len(s) - length + 1):
            t = s[i:i + length]
            if t == t[::-1]:
                return t


def lps_check(args, expected):
    return "len(result) == %d and result in s and result == result[::-1]" % len(expected)


def lps_gen(rng):
    n = rng.randint(1, 18)
    return ["".join(rng.choice(rng.choice(["ab", "abc", "abcd", "a"])) for _ in range(n))]


add(P(5, "longest-palindromic-substring", "Longest Palindromic Substring", "Medium", ["string", "dynamic-programming", "two-pointers"],
      "longestPalindrome", "s: str", "str", ["s"],
      ["Find the longest contiguous piece of <code>s</code> that reads the same forwards and backwards, and return it.",
       "If several palindromic substrings tie for the longest length, any one of them is accepted; the judge checks that your answer is a substring, a palindrome, and has the maximum length."],
      [E(args=["xabbay"], expected="abba", out='"abba"'),
       E(args=["qaz"], expected="q", out='"q" ("a" and "z" are also accepted)', why="No two neighbours match, so any single letter is a longest palindrome.")],
      ["1 <= s.length <= 1000", "s consists of digits and English letters."],
      ["A palindrome mirrors around its centre, which is a letter (odd length) or the gap between two letters (even length).",
       "For each of the 2n - 1 centres, walk outward while the two ends match and remember the longest.",
       "A DP table is_pal[i][j] = s[i] == s[j] and is_pal[i+1][j-1] also works but needs O(n^2) memory."],
      lps_oracle, lps_gen,
      [sol("Expand around each centre", "O(n^2)", "O(1)",
           "Treat every letter and every gap between two letters as a possible centre. Grow left and right outward while the characters match, tracking the widest window found.",
           """
class Solution:
    def longestPalindrome(self, s: str) -> str:
        best_lo, best_hi = 0, 0
        for centre in range(2 * len(s) - 1):
            lo = centre // 2
            hi = lo + centre % 2
            while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
                lo -= 1
                hi += 1
            if hi - lo - 1 > best_hi - best_lo:
                best_lo, best_hi = lo + 1, hi
        return s[best_lo:best_hi]
"""),
       sol("Dynamic programming table", "O(n^2)", "O(n^2)",
           "is_pal[i][j] is True when s[i..j] is a palindrome: the ends match and the inside (i+1..j-1) is a palindrome or empty. Fill by increasing length.",
           """
class Solution:
    def longestPalindrome(self, s: str) -> str:
        n = len(s)
        is_pal = [[False] * n for _ in range(n)]
        start, best = 0, 1
        for length in range(1, n + 1):
            for i in range(n - length + 1):
                j = i + length - 1
                if s[i] == s[j] and (length <= 2 or is_pal[i + 1][j - 1]):
                    is_pal[i][j] = True
                    if length > best:
                        start, best = i, length
        return s[start:start + best]
""")],
      edges=[["a"], ["aa"], ["ab"], ["abba"], ["aaaa"], ["abcba"], ["cbbd"], ["a" * 60], ["ab" * 20]],
      check_fn=lps_check, no_expected=True))


# ============================================================ 647 Palindromic Substrings
def pcount_oracle(s):
    n = len(s)
    return sum(1 for i in range(n) for j in range(i + 1, n + 1) if s[i:j] == s[i:j][::-1])


def pcount_gen(rng):
    n = rng.randint(1, 20)
    return ["".join(rng.choice(rng.choice(["ab", "abc", "a", "abcd"])) for _ in range(n))]


add(P(647, "palindromic-substrings", "Palindromic Substrings", "Medium", ["string", "dynamic-programming", "two-pointers"],
      "countSubstrings", "s: str", "int", ["s"],
      ["Count how many substrings of <code>s</code> are palindromes. Substrings at different positions count separately, even when their text is identical."],
      [E(args=["xyz"], expected=3, why="Only the single letters: x, y, z."),
       E(args=["aaaa"], expected=10, why="4 of length 1, 3 of length 2, 2 of length 3, 1 of length 4.")],
      ["1 <= s.length <= 1000", "s consists of lowercase English letters."],
      ["Checking all O(n^2) substrings with an O(n) palindrome test is O(n^3). Can you reuse work?",
       "Every palindrome has a centre. Expanding outward from a centre finds all palindromes with that centre.",
       "For each of the 2n - 1 centres, count how many expansions succeed."],
      pcount_oracle, pcount_gen,
      [sol("Expand around centres", "O(n^2)", "O(1)",
           "For each letter and each gap between letters, expand outward while the two ends are equal. Each successful step is one more palindrome.",
           """
class Solution:
    def countSubstrings(self, s: str) -> int:
        total = 0
        for centre in range(2 * len(s) - 1):
            lo = centre // 2
            hi = lo + centre % 2
            while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
                total += 1
                lo -= 1
                hi += 1
        return total
"""),
       sol("DP table", "O(n^2)", "O(n^2)",
           "dp[i][j] is True if s[i..j] is a palindrome: ends equal and the inside is a palindrome. Count the True cells, filling rows from the bottom up.",
           """
class Solution:
    def countSubstrings(self, s: str) -> int:
        n = len(s)
        dp = [[False] * n for _ in range(n)]
        total = 0
        for i in range(n - 1, -1, -1):
            for j in range(i, n):
                if s[i] == s[j] and (j - i < 2 or dp[i + 1][j - 1]):
                    dp[i][j] = True
                    total += 1
        return total
""")],
      edges=[["a"], ["ab"], ["aa"], ["aba"], ["abab"], ["a" * 30], ["abcdefg"]]))


# ============================================================ 91 Decode Ways
def decode_oracle(s):
    def brute(t):
        if not t:
            return 1
        if t[0] == "0":
            return 0
        r = brute(t[1:])
        if len(t) >= 2 and int(t[:2]) <= 26:
            r += brute(t[2:])
        return r

    if len(s) <= 22:
        return brute(s)

    @lru_cache(None)
    def memo(i):
        if i == len(s):
            return 1
        if s[i] == "0":
            return 0
        r = memo(i + 1)
        if i + 1 < len(s) and int(s[i:i + 2]) <= 26:
            r += memo(i + 2)
        return r

    return memo(0)


def decode_gen(rng):
    n = rng.choice([rng.randint(1, 6), rng.randint(5, 14), rng.randint(15, 45)])
    return ["".join(rng.choice("0112223456789" if rng.random() < .5 else "1212110") for _ in range(n))]


add(P(91, "decode-ways", "Decode Ways", "Medium", ["string", "dynamic-programming"], "numDecodings", "s: str", "int", ["s"],
      ["Letters are encoded as numbers: A = 1, B = 2, ..., Z = 26. A message is written by joining these numbers without separators, which makes a digit string ambiguous.",
       "Given a digit string <code>s</code>, return how many different letter messages encode to exactly <code>s</code>. A group may not start with 0 (so \"06\" is not a valid group), and the answer is 0 if no decoding exists."],
      [E(args=["126"], expected=3, why="1-2-6 (ABF), 12-6 (LF), 1-26 (AZ)."),
       E(args=["303"], expected=0, why="A lone 0 is invalid, and 30 is bigger than 26.")],
      ["1 <= s.length <= 100", "s contains only digits and may start with 0."],
      ["Look at the last one or two digits: they can each form a letter if the group is valid.",
       "ways(i) = (ways(i-1) if s[i-1] is 1..9) + (ways(i-2) if s[i-2:i] is 10..26).",
       "Only the previous two values are needed, so you can use O(1) memory."],
      decode_oracle, decode_gen,
      [sol("Top-down memo", "O(n)", "O(n)",
           "ways(i) counts decodings of s[i:]. A '0' start gives 0; otherwise take one digit, and also two digits if they form 10..26. Cache by i.",
           """
class Solution:
    def numDecodings(self, s: str) -> int:
        n = len(s)
        memo = {n: 1}

        def ways(i):
            if i in memo:
                return memo[i]
            if s[i] == '0':
                memo[i] = 0
            else:
                memo[i] = ways(i + 1)
                if i + 1 < n and int(s[i:i + 2]) <= 26:
                    memo[i] += ways(i + 2)
            return memo[i]

        return ways(0)
"""),
       sol("Bottom-up, rolling", "O(n)", "O(1)",
           "Scan left to right keeping decodings of the prefixes of length i-1 and i-2. A digit 1..9 extends the previous prefix; a pair 10..26 extends the one before.",
           """
class Solution:
    def numDecodings(self, s: str) -> int:
        prev2, prev1 = 1, 1 if s[0] != '0' else 0
        for i in range(1, len(s)):
            cur = 0
            if s[i] != '0':
                cur += prev1
            if 10 <= int(s[i - 1:i + 1]) <= 26:
                cur += prev2
            prev2, prev1 = prev1, cur
        return prev1
""")],
      edges=[["0"], ["1"], ["10"], ["27"], ["06"], ["2101"], ["1111111111"], ["100"], ["2611055971756562"], ["1" * 40]]))


# ============================================================ 152 Maximum Product Subarray
def mps_oracle(nums):
    best = nums[0]
    for i in range(len(nums)):
        p = 1
        for j in range(i, len(nums)):
            p *= nums[j]
            best = max(best, p)
    return best


def mps_gen(rng):
    n = rng.choice([rng.randint(1, 6), rng.randint(5, 14), rng.randint(15, 40)])
    return [rl(rng, n, -4, 4) if rng.random() < .7 else rl(rng, n, -2, 2)]


add(P(152, "maximum-product-subarray", "Maximum Product Subarray", "Medium", ["array", "dynamic-programming"],
      "maxProduct", "nums: list[int]", "int", ["nums"],
      ["Among all non-empty contiguous slices of <code>nums</code>, find the one whose elements have the largest product and return that product."],
      [E(args=[[2, 3, -2, 4]], expected=6, why="The slice [2, 3] has product 6."),
       E(args=[[-3, 0, -4]], expected=0, why="Any slice using -3 or -4 alone is negative, and the zero is the best available.")],
      ["1 <= nums.length <= 2 * 10^4", "-10 <= nums[i] <= 10", "The product of any slice fits in a 32-bit integer."],
      ["Unlike sums, a very negative product can become the largest after multiplying by another negative number.",
       "Track both the largest and the smallest product of a slice ending at the current index.",
       "A zero resets both trackers; a negative number swaps their roles."],
      mps_oracle, mps_gen,
      [sol("Track max and min ending here", "O(n)", "O(1)",
           "At each element the best slice ending there is the largest of: the element alone, element * previous max, element * previous min. Keep the matching minimum as well.",
           """
class Solution:
    def maxProduct(self, nums: list[int]) -> int:
        hi = lo = best = nums[0]
        for x in nums[1:]:
            a, b = hi * x, lo * x
            hi = max(x, a, b)
            lo = min(x, a, b)
            best = max(best, hi)
        return best
"""),
       sol("Prefix and suffix products", "O(n)", "O(1)",
           "In any best slice with no zero, either the negatives pair up or the slice extends to an end of its zero-free block. Scanning products from the left and from the right (restarting after zeros) always covers it.",
           """
class Solution:
    def maxProduct(self, nums: list[int]) -> int:
        best = max(nums)
        left = right = 1
        for i in range(len(nums)):
            left = (left or 1) * nums[i]
            right = (right or 1) * nums[-1 - i]
            best = max(best, left, right)
        return best
""")],
      edges=[[[0]], [[-5]], [[-2, 0, -1]], [[-2, 3, -4]], [[0, 2]], [[2, -5, -2, -4, 3]], [[-1, -1]], [[1] * 25], [[-1] * 25]]))


# ============================================================ 139 Word Break
def wb_oracle(s, wordDict):
    reach, seen = deque([0]), {0}
    words = set(wordDict)
    while reach:
        i = reach.popleft()
        if i == len(s):
            return True
        for w in words:
            if s.startswith(w, i) and i + len(w) not in seen:
                seen.add(i + len(w))
                reach.append(i + len(w))
    return False


def wb_gen(rng):
    k = rng.randint(1, 5)
    words = list({"".join(rng.choice("ab") for _ in range(rng.randint(1, 3))) for _ in range(k)})
    if rng.random() < .55:
        s = "".join(rng.choice(words) for _ in range(rng.randint(1, 7)))
        if rng.random() < .35:
            i = rng.randrange(len(s))
            s = s[:i] + rng.choice("ab") + s[i + 1:]
    else:
        s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 12)))
    return [s, words]


add(P(139, "word-break", "Word Break", "Medium", ["string", "dynamic-programming", "hash-table"],
      "wordBreak", "s: str, wordDict: list[str]", "bool", ["s", "wordDict"],
      ["You are given a string <code>s</code> and a list of words <code>wordDict</code>. Decide whether <code>s</code> can be cut into pieces so that every piece is a word from the list. Words may be used any number of times, including zero."],
      [E(args=["catsand", ["cat", "sand", "dog"]], expected=True, why="\"cat\" + \"sand\"."),
       E(args=["aaaab", ["a", "aa", "aaa"]], expected=False, why="No word contains a 'b', so the last letter can never be covered.")],
      ["1 <= s.length <= 300", "1 <= wordDict.length <= 1000", "1 <= wordDict[i].length <= 20", "All words are lowercase and distinct."],
      ["Ask which prefixes of s can be built from words. If a prefix ends at i, and a word fits at position i, then a longer prefix is reachable.",
       "Let ok[i] be true when s[:i] can be split. ok[0] = true, and ok[j] = true if some i < j has ok[i] and s[i:j] is a word.",
       "Put the words in a set for O(1) lookups, and limit j - i to the maximum word length."],
      wb_oracle, wb_gen,
      [sol("DP over prefixes", "O(n * L)", "O(n + total word chars)",
           "ok[j] is True when some word ends at j and the position where it starts is also reachable. Only try word lengths up to the longest word.",
           """
class Solution:
    def wordBreak(self, s: str, wordDict: list[str]) -> bool:
        words = set(wordDict)
        longest = max(len(w) for w in words)
        ok = [False] * (len(s) + 1)
        ok[0] = True
        for j in range(1, len(s) + 1):
            for i in range(max(0, j - longest), j):
                if ok[i] and s[i:j] in words:
                    ok[j] = True
                    break
        return ok[len(s)]
"""),
       sol("BFS over cut positions", "O(n * L)", "O(n)",
           "Treat each index as a graph node. From a reachable index, jump to i + len(w) for every word w that matches there. Reaching len(s) means success.",
           """
from collections import deque


class Solution:
    def wordBreak(self, s: str, wordDict: list[str]) -> bool:
        seen = {0}
        queue = deque([0])
        while queue:
            i = queue.popleft()
            if i == len(s):
                return True
            for w in wordDict:
                j = i + len(w)
                if j <= len(s) and j not in seen and s.startswith(w, i):
                    seen.add(j)
                    queue.append(j)
        return False
""")],
      edges=[["a", ["a"]], ["a", ["b"]], ["ab", ["a", "b"]], ["abab", ["ab"]], ["aaaaaaa", ["aaaa", "aaa"]], ["aaaaaab", ["a", "aa"]],
             ["b" * 40, ["b", "bb", "bbb"]], ["ab" * 20 + "a", ["ab"]]]))


# ============================================================ 416 Partition Equal Subset Sum
def partition_oracle(nums):
    total = sum(nums)
    if total % 2:
        return False
    half, n = total // 2, len(nums)
    mid = n // 2

    def sums(part):  # sums of every subset of `part`, built by brute force enumeration
        out = set()
        for mask in range(1 << len(part)):
            out.add(sum(part[i] for i in range(len(part)) if mask >> i & 1))
        return out

    right = sums(nums[mid:])
    return any(half - a in right for a in sums(nums[:mid]))  # meet in the middle


def partition_gen(rng):
    n = rng.randint(1, 20)
    hi = rng.choice([3, 8, 20])
    nums = rl(rng, n, 1, hi)
    if rng.random() < .4 and sum(nums) % 2:
        nums[0] += 1
    return [nums]


add(P(416, "partition-equal-subset-sum", "Partition Equal Subset Sum", "Medium", ["array", "dynamic-programming"],
      "canPartition", "nums: list[int]", "bool", ["nums"],
      ["Can the numbers in <code>nums</code> be divided into two groups whose sums are equal? Every number must go into exactly one of the two groups."],
      [E(args=[[2, 4, 6]], expected=True, why="Groups [2, 4] and [6] both sum to 6."),
       E(args=[[1, 2, 7]], expected=False, why="The total is 10, but no subset adds up to 5.")],
      ["1 <= nums.length <= 200", "1 <= nums[i] <= 100"],
      ["If the total is odd, the answer is immediately no.",
       "Otherwise the question becomes: is there a subset with sum exactly total / 2?",
       "Subset-sum: keep a boolean array reachable[s]; for each number, update sums from high to low so it is used at most once."],
      partition_oracle, partition_gen,
      [sol("0/1 knapsack boolean array", "O(n * sum)", "O(sum)",
           "Let reach[s] mean some subset sums to s. For every number x, iterate s downward so x is not reused: reach[s] |= reach[s - x]. Check reach[total / 2].",
           """
class Solution:
    def canPartition(self, nums: list[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False
        half = total // 2
        reach = [False] * (half + 1)
        reach[0] = True
        for x in nums:
            for s in range(half, x - 1, -1):
                if reach[s - x]:
                    reach[s] = True
        return reach[half]
"""),
       sol("Bitset of reachable sums", "O(n * sum / w)", "O(sum)",
           "Keep all reachable sums as the bits of one Python integer. Adding a number x is a left shift by x ORed with the old set.",
           """
class Solution:
    def canPartition(self, nums: list[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False
        bits = 1
        for x in nums:
            bits |= bits << x
        return bool(bits >> (total // 2) & 1)
""")],
      edges=[[[1]], [[2, 2]], [[1, 1]], [[1, 5]], [[3, 3, 3, 4, 5]], [[1, 2, 5]], [[100, 100, 100, 100, 100, 100]], [[1] * 25], [[1] * 23 + [2]]]))


# ============================================================ 62 Unique Paths
def paths_oracle(m, n):
    return math.comb(m + n - 2, m - 1)  # choose which of the m+n-2 moves go down


def _paths_rec(m, n):
    return 1 if m == 1 or n == 1 else _paths_rec(m - 1, n) + _paths_rec(m, n - 1)


for _m in range(1, 8):  # cross-check the closed form against plain recursion
    for _n in range(1, 8):
        assert paths_oracle(_m, _n) == _paths_rec(_m, _n)


def paths_gen(rng):
    return [rng.randint(1, 20), rng.randint(1, 20)]


add(P(62, "unique-paths", "Unique Paths", "Medium", ["math", "dynamic-programming", "combinatorics"],
      "uniquePaths", "m: int, n: int", "int", ["m", "n"],
      ["A robot stands at the top-left cell of an <code>m x n</code> grid. Each move takes it one cell right or one cell down. How many different routes lead to the bottom-right cell?"],
      [E(args=[2, 3], expected=3, why="Right-Right-Down, Right-Down-Right, Down-Right-Right."),
       E(args=[3, 3], expected=6)],
      ["1 <= m, n <= 100", "The answer fits in a 64-bit integer."],
      ["Any route to a cell must come from the cell above or the cell to the left.",
       "paths[r][c] = paths[r-1][c] + paths[r][c-1], and the first row and column are all 1.",
       "Each route is a sequence of m-1 downs and n-1 rights, so there is also a closed form with binomial coefficients."],
      paths_oracle, paths_gen,
      [sol("Grid DP with one row", "O(m * n)", "O(n)",
           "Row by row, each cell is the sum of the cell above (old value) and the cell to its left (already updated). One array of length n is enough.",
           """
class Solution:
    def uniquePaths(self, m: int, n: int) -> int:
        row = [1] * n
        for _ in range(1, m):
            for c in range(1, n):
                row[c] += row[c - 1]
        return row[-1]
"""),
       sol("Binomial coefficient", "O(min(m, n))", "O(1)",
           "Every route has m-1 down moves and n-1 right moves in some order, so the count is C(m+n-2, m-1). Build the product iteratively to stay in integers.",
           """
class Solution:
    def uniquePaths(self, m: int, n: int) -> int:
        k = min(m, n) - 1
        total = m + n - 2
        result = 1
        for i in range(1, k + 1):
            result = result * (total - k + i) // i
        return result
""")],
      edges=[[1, 1], [1, 7], [7, 1], [2, 2], [3, 7], [10, 10], [23, 12], [30, 30]]))


# ============================================================ 1143 Longest Common Subsequence
def _is_subseq(t, s):
    it = iter(s)
    return all(c in it for c in t)


def lcs_oracle(text1, text2):
    a, b = (text1, text2) if len(text1) <= len(text2) else (text2, text1)
    if len(a) > 13:
        @lru_cache(None)
        def go(i, j):
            if i == len(text1) or j == len(text2):
                return 0
            if text1[i] == text2[j]:
                return 1 + go(i + 1, j + 1)
            return max(go(i + 1, j), go(i, j + 1))
        return go(0, 0)
    best = 0
    for mask in range(1 << len(a)):  # every subsequence of the shorter string
        sub = "".join(a[i] for i in range(len(a)) if mask >> i & 1)
        if len(sub) > best and _is_subseq(sub, b):
            best = len(sub)
    return best


def lcs_gen(rng):
    alpha = rng.choice(["ab", "abc", "abcd", "abcdef"])
    n, m = rng.choice([(rng.randint(1, 8), rng.randint(1, 8)), (rng.randint(1, 12), rng.randint(1, 12)), (rng.randint(14, 30), rng.randint(14, 30))])
    return ["".join(rng.choice(alpha) for _ in range(n)), "".join(rng.choice(alpha) for _ in range(m))]


add(P(1143, "longest-common-subsequence", "Longest Common Subsequence", "Medium", ["string", "dynamic-programming"],
      "longestCommonSubsequence", "text1: str, text2: str", "int", ["text1", "text2"],
      ["A subsequence keeps some of a string's characters in their original order (it may skip characters, and may be empty). Return the length of the longest string that is a subsequence of both <code>text1</code> and <code>text2</code>, or 0 if they share none."],
      [E(args=["abcde", "ace"], expected=3, why="\"ace\" appears in both."),
       E(args=["xyz", "pqr"], expected=0)],
      ["1 <= text1.length, text2.length <= 1000", "Both strings are lowercase English letters."],
      ["Compare the last characters. If they are equal, they can both be part of a common subsequence.",
       "Let dp[i][j] be the answer for the first i and first j characters. Equal ends: 1 + dp[i-1][j-1]. Otherwise max(dp[i-1][j], dp[i][j-1]).",
       "Each row only needs the previous row, so you can store two rows."],
      lcs_oracle, lcs_gen,
      [sol("2D DP table", "O(m * n)", "O(m * n)",
           "dp[i][j] is the LCS length of text1[:i] and text2[:j]. If the last characters match, extend the diagonal; otherwise take the better of dropping one character from either string.",
           """
class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        m, n = len(text1), len(text2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if text1[i - 1] == text2[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1] + 1
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
        return dp[m][n]
"""),
       sol("Two rolling rows", "O(m * n)", "O(min(m, n))",
           "Row i only reads row i-1, so keep a previous and a current row, using the shorter string as the row width.",
           """
class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        if len(text2) > len(text1):
            text1, text2 = text2, text1
        prev = [0] * (len(text2) + 1)
        for ch in text1:
            cur = [0]
            for j, c2 in enumerate(text2, 1):
                cur.append(prev[j - 1] + 1 if ch == c2 else max(prev[j], cur[j - 1]))
            prev = cur
        return prev[-1]
""")],
      edges=[["a", "a"], ["a", "b"], ["abc", "abc"], ["abc", "def"], ["abcba", "abcbcba"], ["aaaa", "aa"], ["bsbininm", "jmjkbkjkv"],
             ["ab" * 15, "ba" * 15]]))


# ============================================================ 309 Stock with cooldown
def cooldown_oracle(prices):
    n = len(prices)

    def brute(i, holding, cool):  # exhaustive: every legal sequence of buy / sell / rest
        if i >= n:
            return 0
        best = brute(i + 1, holding, False)  # rest
        if holding:
            best = max(best, prices[i] + brute(i + 1, False, True))  # sell, forced rest tomorrow
        elif not cool:
            best = max(best, -prices[i] + brute(i + 1, True, False))
        return best

    if n <= 12:
        return brute(0, False, False)

    @lru_cache(None)
    def memo(i, holding, cool):
        if i >= n:
            return 0
        best = memo(i + 1, holding, False)
        if holding:
            best = max(best, prices[i] + memo(i + 1, False, True))
        elif not cool:
            best = max(best, -prices[i] + memo(i + 1, True, False))
        return best

    return memo(0, False, False)


def cooldown_gen(rng):
    n = rng.choice([rng.randint(1, 8), rng.randint(5, 12), rng.randint(13, 40)])
    return [rl(rng, n, 0, rng.choice([5, 12, 100]))]


add(P(309, "best-time-to-buy-and-sell-stock-with-cooldown", "Best Time to Buy and Sell Stock with Cooldown", "Medium",
      ["array", "dynamic-programming"], "maxProfit", "prices: list[int]", "int", ["prices"],
      ["<code>prices[i]</code> is a stock's price on day <code>i</code>. You may trade as often as you like, with two rules: you can hold at most one share at a time (sell before buying again), and after a sale you must wait one full day before buying.",
       "Return the maximum total profit."],
      [E(args=[[2, 6, 8, 1, 4]], expected=7, why="Buy at 2, sell at 6 (+4); rest on the day priced 8; buy at 1, sell at 4 (+3)."),
       E(args=[[6]], expected=0)],
      ["1 <= prices.length <= 5000", "0 <= prices[i] <= 1000"],
      ["On any day you are in one of three situations: holding a share, just sold (cooldown), or free to buy.",
       "hold[i] = max(hold[i-1], free[i-1] - price), sold[i] = hold[i-1] + price, free[i] = max(free[i-1], sold[i-1]).",
       "The answer is max(sold, free) on the last day. Only yesterday's three values are needed."],
      cooldown_oracle, cooldown_gen,
      [sol("Three-state DP", "O(n)", "O(1)",
           "Track the best profit while holding a share, right after selling, and while free to buy. Each day's states are derived from yesterday's: buying needs to come from 'free', selling from 'hold', and a sale makes tomorrow 'sold'.",
           """
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        hold, sold, free = float('-inf'), 0, 0
        for p in prices:
            hold, sold, free = max(hold, free - p), hold + p, max(free, sold)
        return max(sold, free)
"""),
       sol("Memoised recursion over (day, holding)", "O(n)", "O(n)",
           "best(i, holding) is the best profit from day i on. When holding you may sell and jump to day i + 2 (the cooldown), or rest; when not holding you may buy or rest.",
           """
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        n = len(prices)
        memo = {}

        def best(i, holding):
            if i >= n:
                return 0
            if (i, holding) not in memo:
                rest = best(i + 1, holding)
                if holding:
                    act = prices[i] + best(i + 2, False)
                else:
                    act = -prices[i] + best(i + 1, True)
                memo[(i, holding)] = max(rest, act)
            return memo[(i, holding)]

        return best(0, False)
""")],
      edges=[[[1]], [[1, 2]], [[2, 1]], [[1, 2, 3, 0, 2]], [[5, 4, 3, 2, 1]], [[1, 2, 3, 4, 5]], [[1, 4, 2]], [[3, 3, 3, 3]],
             [[0, 100, 0, 100, 0, 100]]]))


# ============================================================ 518 Coin Change II
def cc2_oracle(amount, coins):
    cs = sorted(coins)
    if amount <= 14:
        def brute(rem, k):  # enumerate every multiset of coins (non-decreasing index order)
            if rem == 0:
                return 1
            return sum(brute(rem - cs[i], i) for i in range(k, len(cs)) if cs[i] <= rem)
        return brute(amount, 0)
    poly = [1] + [0] * amount  # generating function: product of 1 / (1 - x^c), truncated
    for c in cs:
        series = [0] * (amount + 1)
        for p, coef in enumerate(poly):
            for t in range(0, amount - p + 1, c):
                series[p + t] += coef
        poly = series
    return poly[amount]


def cc2_gen(rng):
    k = rng.randint(1, 5)
    coins = sorted(rng.sample(range(1, rng.choice([6, 12, 30])), min(k, 5)))
    return [rng.choice([rng.randint(0, 14), rng.randint(15, 60)]), coins]


add(P(518, "coin-change-ii", "Coin Change II", "Medium", ["array", "dynamic-programming"],
      "change", "amount: int, coins: list[int]", "int", ["amount", "coins"],
      ["You have unlimited coins of each denomination listed in <code>coins</code>. Count the distinct combinations of coins that add up exactly to <code>amount</code>. Two combinations are the same if they use each denomination the same number of times, regardless of order.",
       "If no combination works, return 0. The empty combination counts as the one way to make 0."],
      [E(args=[5, [1, 2, 5]], expected=4, why="5; 2+2+1; 2+1+1+1; 1+1+1+1+1."),
       E(args=[3, [2]], expected=0)],
      ["1 <= coins.length <= 300", "1 <= coins[i] <= 5000", "All denominations are distinct.", "0 <= amount <= 5000", "The answer fits in a 32-bit integer."],
      ["Counting orderings (2+1 and 1+2 as different) would be a different problem. To count combinations, decide coin types one at a time.",
       "ways[s] = number of ways to make s using the coin types processed so far.",
       "For each coin c, loop s upward from c: ways[s] += ways[s - c]. The outer loop must be over coins."],
      cc2_oracle, cc2_gen,
      [sol("Unbounded knapsack, 1D array", "O(n * amount)", "O(amount)",
           "Process coins one by one. After handling coin c, ways[s] counts combinations that use only the coins seen so far; the upward loop lets a coin be reused.",
           """
class Solution:
    def change(self, amount: int, coins: list[int]) -> int:
        ways = [1] + [0] * amount
        for c in coins:
            for s in range(c, amount + 1):
                ways[s] += ways[s - c]
        return ways[amount]
"""),
       sol("Memoised recursion (index, remaining)", "O(n * amount)", "O(n * amount)",
           "count(i, rem) uses coins from index i onward. Either use coin i again (rem - coins[i], same i) or move to the next coin type; the index ordering prevents counting permutations.",
           """
class Solution:
    def change(self, amount: int, coins: list[int]) -> int:
        import sys
        sys.setrecursionlimit(20000)
        memo = {}

        def count(i, rem):
            if rem == 0:
                return 1
            if i == len(coins) or rem < 0:
                return 0
            if (i, rem) not in memo:
                memo[(i, rem)] = count(i, rem - coins[i]) + count(i + 1, rem)
            return memo[(i, rem)]

        return count(0, amount)
""")],
      edges=[[0, [7]], [10, [10]], [10, [3]], [7, [1]], [11, [1, 2, 5]], [12, [2, 3, 5]], [14, [1, 2, 3, 5, 8]], [40, [1, 5, 10, 25]],
             [100, [1, 2, 5, 10, 20, 50]]]))


# ============================================================ 494 Target Sum
def target_oracle(nums, target):
    if len(nums) <= 14:
        return sum(1 for signs in itertools.product((1, -1), repeat=len(nums))
                   if sum(s * x for s, x in zip(signs, nums)) == target)
    counts = Counter({0: 1})  # dictionary of reachable totals and how many sign choices give each
    for x in nums:
        nxt = Counter()
        for t, c in counts.items():
            nxt[t + x] += c
            nxt[t - x] += c
        counts = nxt
    return counts[target]


def target_gen(rng):
    n = rng.choice([rng.randint(1, 6), rng.randint(5, 12), rng.randint(15, 20)])
    nums = rl(rng, n, 0, rng.choice([1, 3, 9]))
    if rng.random() < .7:  # choose a reachable-ish target
        target = sum(x * rng.choice((1, -1)) for x in nums)
    else:
        target = rng.randint(-sum(nums) - 2, sum(nums) + 2)
    return [nums, target]


add(P(494, "target-sum", "Target Sum", "Medium", ["array", "dynamic-programming", "backtracking"],
      "findTargetSumWays", "nums: list[int], target: int", "int", ["nums", "target"],
      ["Put a '+' or a '-' in front of every number in <code>nums</code> and evaluate the resulting sum. Return how many different sign assignments make the total equal <code>target</code>.",
       "Two assignments are different if some position gets a different sign, even when the numbers are equal (so zeros double the count)."],
      [E(args=[[1, 1, 1], 1], expected=3, why="+1+1-1, +1-1+1, -1+1+1."),
       E(args=[[5], 3], expected=0)],
      ["1 <= nums.length <= 20", "0 <= nums[i] <= 1000", "0 <= sum(nums) <= 1000", "-1000 <= target <= 1000"],
      ["Brute force tries 2^n sign patterns, which is already fine for n = 20 but wasteful. Look for repeated sub-problems: (index, running total).",
       "If P is the sum of numbers marked '+' and S the total, then P - (S - P) = target, so P = (S + target) / 2.",
       "That turns it into: count subsets of nums with sum exactly P (return 0 if (S + target) is odd or out of range)."],
      target_oracle, target_gen,
      [sol("Subset-sum counting", "O(n * sum)", "O(sum)",
           "Numbers with '+' sum to P and the rest to S - P, so P - (S - P) = target. Count subsets summing to P = (S + target) / 2 with a 0/1 knapsack, iterating sums downward.",
           """
class Solution:
    def findTargetSumWays(self, nums: list[int], target: int) -> int:
        total = sum(nums)
        if abs(target) > total or (total + target) % 2:
            return 0
        goal = (total + target) // 2
        ways = [1] + [0] * goal
        for x in nums:
            for s in range(goal, x - 1, -1):
                ways[s] += ways[s - x]
        return ways[goal]
"""),
       sol("Dictionary of running totals", "O(n * sum)", "O(sum)",
           "Walk through the numbers keeping a map from each reachable running total to the number of sign choices producing it. Every number splits each entry into +x and -x.",
           """
from collections import defaultdict


class Solution:
    def findTargetSumWays(self, nums: list[int], target: int) -> int:
        counts = {0: 1}
        for x in nums:
            nxt = defaultdict(int)
            for t, c in counts.items():
                nxt[t + x] += c
                nxt[t - x] += c
            counts = nxt
        return counts.get(target, 0)
""")],
      edges=[[[0], 0], [[0, 0, 0], 0], [[1], 1], [[1], -1], [[1], 2], [[2, 2], 0], [[1, 0], 1], [[0] * 10 + [1], 1], [[1, 2, 3, 4, 5], 3],
             [[1] * 20, 0], [[1000], -1000]]))


# ============================================================ 97 Interleaving String
def _all_interleavings(a, b):
    if not a:
        return {b}
    if not b:
        return {a}
    return {a[0] + t for t in _all_interleavings(a[1:], b)} | {b[0] + t for t in _all_interleavings(a, b[1:])}


def inter_oracle(s1, s2, s3):
    if len(s1) + len(s2) != len(s3):
        return False
    if len(s3) <= 12:
        return s3 in _all_interleavings(s1, s2)
    states = {0}  # set of possible counts i of characters taken from s1
    for k, ch in enumerate(s3):
        nxt = set()
        for i in states:
            j = k - i
            if i < len(s1) and s1[i] == ch:
                nxt.add(i + 1)
            if j < len(s2) and s2[j] == ch:
                nxt.add(i)
        states = nxt
    return bool(states)


def inter_gen(rng):
    alpha = rng.choice(["ab", "abc", "a"])
    a = "".join(rng.choice(alpha) for _ in range(rng.randint(0, 10)))
    b = "".join(rng.choice(alpha) for _ in range(rng.randint(0, 10)))
    ia, ib, out = 0, 0, []
    while ia < len(a) or ib < len(b):  # a genuine random interleaving
        if ib >= len(b) or (ia < len(a) and rng.random() < .5):
            out.append(a[ia]); ia += 1
        else:
            out.append(b[ib]); ib += 1
    c = "".join(out)
    r = rng.random()
    if r < .4 and c:
        i = rng.randrange(len(c))
        c = c[:i] + rng.choice(alpha) + c[i + 1:]
    elif r < .5 and c:
        c = c[::-1]
    elif r < .6:
        c += rng.choice(alpha)
    return [a, b, c]


add(P(97, "interleaving-string", "Interleaving String", "Medium", ["string", "dynamic-programming"],
      "isInterleave", "s1: str, s2: str, s3: str", "bool", ["s1", "s2", "s3"],
      ["<code>s3</code> is an interleaving of <code>s1</code> and <code>s2</code> if you can obtain it by merging the characters of the two strings: every character of both is used exactly once, characters from the same string keep their relative order, but you may switch between the strings as often as you like.",
       "Return whether <code>s3</code> is such an interleaving."],
      [E(args=["abc", "xy", "axbyc"], expected=True, why="a (from s1), x (s2), b (s1), y (s2), c (s1)."),
       E(args=["abc", "xy", "abcyx"], expected=False, why="x must come before y, but here y comes first.")],
      ["0 <= s1.length, s2.length <= 100", "0 <= s3.length <= 200", "All strings are lowercase English letters."],
      ["First check the lengths: len(s1) + len(s2) must equal len(s3).",
       "After reading k characters of s3, the state is just i, how many came from s1 (then k - i came from s2).",
       "dp[i][j] is true if s3[:i+j] is an interleaving of s1[:i] and s2[:j]. Extend from dp[i-1][j] if s1[i-1] matches, or dp[i][j-1] if s2[j-1] matches."],
      inter_oracle, inter_gen,
      [sol("2D DP", "O(m * n)", "O(m * n)",
           "dp[i][j] is true when the first i letters of s1 and j letters of s2 can form the first i + j letters of s3. The last letter of s3 prefix must come from s1 or from s2.",
           """
class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        m, n = len(s1), len(s2)
        if m + n != len(s3):
            return False
        dp = [[False] * (n + 1) for _ in range(m + 1)]
        dp[0][0] = True
        for i in range(m + 1):
            for j in range(n + 1):
                if i and dp[i - 1][j] and s1[i - 1] == s3[i + j - 1]:
                    dp[i][j] = True
                if j and dp[i][j - 1] and s2[j - 1] == s3[i + j - 1]:
                    dp[i][j] = True
        return dp[m][n]
"""),
       sol("Row-compressed DP", "O(m * n)", "O(n)",
           "The same table, but row i only needs row i - 1, so a single array indexed by j is updated in place.",
           """
class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        m, n = len(s1), len(s2)
        if m + n != len(s3):
            return False
        dp = [False] * (n + 1)
        for i in range(m + 1):
            for j in range(n + 1):
                if i == 0 and j == 0:
                    dp[0] = True
                    continue
                ok = False
                if i and dp[j] and s1[i - 1] == s3[i + j - 1]:
                    ok = True
                if j and dp[j - 1] and s2[j - 1] == s3[i + j - 1]:
                    ok = True
                dp[j] = ok
        return dp[n]
""")],
      edges=[["", "", ""], ["a", "", "a"], ["", "b", "b"], ["a", "b", "ba"], ["a", "b", "c"], ["aa", "ab", "aaba"], ["aa", "ab", "abaa"],
             ["aabcc", "dbbca", "aadbbcbcac"], ["aabcc", "dbbca", "aadbbbaccc"], ["a" * 20, "a" * 20, "a" * 40]]))


# ============================================================ 72 Edit Distance
def edit_oracle(word1, word2):
    if max(len(word1), len(word2)) <= 7:
        def brute(a, b):  # plain recursion over all choices
            if not a:
                return len(b)
            if not b:
                return len(a)
            if a[0] == b[0]:
                return brute(a[1:], b[1:])
            return 1 + min(brute(a[1:], b), brute(a, b[1:]), brute(a[1:], b[1:]))
        return brute(word1, word2)

    @lru_cache(None)
    def memo(a, b):
        if not a:
            return len(b)
        if not b:
            return len(a)
        if a[0] == b[0]:
            return memo(a[1:], b[1:])
        return 1 + min(memo(a[1:], b), memo(a, b[1:]), memo(a[1:], b[1:]))

    return memo(word1, word2)


def edit_gen(rng):
    alpha = rng.choice(["ab", "abc", "abcd"])
    n, m = rng.choice([(rng.randint(0, 6), rng.randint(0, 6)), (rng.randint(5, 14), rng.randint(5, 14))])
    return ["".join(rng.choice(alpha) for _ in range(n)), "".join(rng.choice(alpha) for _ in range(m))]


add(P(72, "edit-distance", "Edit Distance", "Hard", ["string", "dynamic-programming"],
      "minDistance", "word1: str, word2: str", "int", ["word1", "word2"],
      ["Find the smallest number of single-character edits that turn <code>word1</code> into <code>word2</code>. One edit is one of: insert a character, delete a character, or replace a character with another."],
      [E(args=["cat", "cut"], expected=1, why="Replace 'a' with 'u'."),
       E(args=["sunday", "saturday"], expected=3, why="Insert 'a', insert 't', and replace 'n' with 'r'.")],
      ["0 <= word1.length, word2.length <= 500", "Both words consist of lowercase English letters."],
      ["Look at the first (or last) characters of both words. If they match, no edit is needed for them.",
       "If they differ you must pay 1 for an insert, a delete or a replace, which leaves a smaller sub-problem each time.",
       "dp[i][j] = dp[i-1][j-1] if the letters match, else 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1]). Base rows: dp[i][0] = i, dp[0][j] = j."],
      edit_oracle, edit_gen,
      [sol("2D DP table", "O(m * n)", "O(m * n)",
           "dp[i][j] is the distance between the first i letters of word1 and the first j of word2. A match copies the diagonal; otherwise one edit is added to the best of delete (up), insert (left) or replace (diagonal).",
           """
class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        m, n = len(word1), len(word2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m + 1):
            dp[i][0] = i
        for j in range(n + 1):
            dp[0][j] = j
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if word1[i - 1] == word2[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1]
                else:
                    dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
        return dp[m][n]
"""),
       sol("Two rolling rows", "O(m * n)", "O(n)",
           "Each row depends only on the one above, so keep the previous row and build the next row from it.",
           """
class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        n = len(word2)
        prev = list(range(n + 1))
        for i in range(1, len(word1) + 1):
            cur = [i] + [0] * n
            for j in range(1, n + 1):
                if word1[i - 1] == word2[j - 1]:
                    cur[j] = prev[j - 1]
                else:
                    cur[j] = 1 + min(prev[j], cur[j - 1], prev[j - 1])
            prev = cur
        return prev[n]
""")],
      edges=[["", ""], ["", "abc"], ["abc", ""], ["a", "a"], ["a", "b"], ["abc", "abc"], ["kitten", "sitting"], ["intention", "execution"],
             ["abcdef", "azced"], ["a" * 12, "b" * 12]]))


# ============================================================ 312 Burst Balloons
def burst_oracle(nums):
    n = len(nums)
    if n <= 7:
        best = 0
        for order in itertools.permutations(range(n)):  # every possible bursting order
            alive = list(range(n))
            total = 0
            for k in order:
                p = alive.index(k)
                left = nums[alive[p - 1]] if p > 0 else 1
                right = nums[alive[p + 1]] if p + 1 < len(alive) else 1
                total += left * nums[k] * right
                alive.pop(p)
            best = max(best, total)
        return best

    @lru_cache(None)
    def go(mask):  # best total from the balloons still present in `mask`
        idx = [i for i in range(n) if mask >> i & 1]
        if not idx:
            return 0
        best = 0
        for p, k in enumerate(idx):
            left = nums[idx[p - 1]] if p > 0 else 1
            right = nums[idx[p + 1]] if p + 1 < len(idx) else 1
            best = max(best, left * nums[k] * right + go(mask & ~(1 << k)))
        return best

    return go((1 << n) - 1)


def burst_gen(rng):
    n = rng.choice([rng.randint(1, 6), rng.randint(6, 10), rng.randint(9, 12)])
    return [rl(rng, n, 0, rng.choice([3, 9, 30]))]


add(P(312, "burst-balloons", "Burst Balloons", "Hard", ["array", "dynamic-programming"],
      "maxCoins", "nums: list[int]", "int", ["nums"],
      ["There are <code>n</code> balloons in a row, balloon <code>i</code> carrying the number <code>nums[i]</code>. Bursting balloon <code>i</code> earns <code>left * nums[i] * right</code> coins, where <code>left</code> and <code>right</code> are the numbers on its current neighbours (after earlier bursts have closed up the row).",
       "Past either end of the row, imagine a balloon numbered 1 (it cannot be burst). Burst every balloon in the best possible order and return the maximum coins."],
      [E(args=[[2, 5]], expected=15, why="Burst 2 first: 1*2*5 = 10, then 5: 1*5*1 = 5."),
       E(args=[[3, 1, 5, 8]], expected=167, why="Burst 1 (3*1*5=15), 5 (3*5*8=120), 3 (1*3*8=24), 8 (1*8*1=8).")],
      ["1 <= nums.length <= 300", "0 <= nums[i] <= 100"],
      ["Thinking about which balloon to burst first is hard, because neighbours keep changing.",
       "Flip it: for the range (l, r) of balloons, pick the balloon k that is burst LAST in that range. Its neighbours are then fixed: nums[l] and nums[r] (the boundaries).",
       "dp[l][r] = max over k in (l, r) of dp[l][k] + dp[k][r] + nums[l] * nums[k] * nums[r]. Pad nums with 1 at both ends and fill by increasing range length."],
      burst_oracle, burst_gen,
      [sol("Interval DP (last balloon to burst)", "O(n^3)", "O(n^2)",
           "Pad with 1 on both sides. dp[l][r] is the best score for the balloons strictly between l and r. If k is burst last among them, its neighbours are l and r, and the two sides are independent sub-problems.",
           """
class Solution:
    def maxCoins(self, nums: list[int]) -> int:
        a = [1] + nums + [1]
        n = len(a)
        dp = [[0] * n for _ in range(n)]
        for length in range(2, n):
            for l in range(n - length):
                r = l + length
                dp[l][r] = max(dp[l][k] + dp[k][r] + a[l] * a[k] * a[r] for k in range(l + 1, r))
        return dp[0][n - 1]
"""),
       sol("Memoised recursion", "O(n^3)", "O(n^2)",
           "Same recurrence written top-down: best(l, r) tries each balloon k in (l, r) as the last one and caches results.",
           """
class Solution:
    def maxCoins(self, nums: list[int]) -> int:
        a = [1] + nums + [1]
        memo = {}

        def best(l, r):
            if r - l < 2:
                return 0
            if (l, r) not in memo:
                memo[(l, r)] = max(best(l, k) + best(k, r) + a[l] * a[k] * a[r] for k in range(l + 1, r))
            return memo[(l, r)]

        return best(0, len(a) - 1)
""")],
      edges=[[[7]], [[0]], [[1, 1]], [[0, 0, 0]], [[9, 76, 64, 21]], [[1, 5]], [[4, 3, 2, 1]], [[1] * 10], [[3, 1, 5, 8, 2, 6, 4, 7]]]))


# ============================================================ 10 Regular Expression Matching
def regex_oracle(s, p):
    return re.fullmatch(p, s) is not None  # '.' and 'x*' mean the same thing in Python's regex dialect


def regex_gen(rng):
    alpha = rng.choice(["ab", "abc", "a"])
    parts = []
    for _ in range(rng.randint(1, 6)):
        c = rng.choice(alpha + "." * 1)
        parts.append(c + ("*" if rng.random() < .4 else ""))
    p = "".join(parts)
    if rng.random() < .6:  # derive a string from the pattern so matches are common
        s = ""
        for part in parts:
            c = part[0] if part[0] != "." else rng.choice(alpha)
            s += c * (rng.randint(0, 3) if part.endswith("*") else 1)
        if rng.random() < .3 and s:
            i = rng.randrange(len(s))
            s = s[:i] + rng.choice(alpha) + s[i + 1:]
    else:
        s = "".join(rng.choice(alpha) for _ in range(rng.randint(0, 8)))
    return [s, p]


add(P(10, "regular-expression-matching", "Regular Expression Matching", "Hard", ["string", "dynamic-programming", "recursion"],
      "isMatch", "s: str, p: str", "bool", ["s", "p"],
      ["Implement a tiny pattern matcher. The pattern <code>p</code> may contain lowercase letters, <code>.</code> (matches any single character) and <code>*</code> (matches zero or more copies of the character that comes right before it).",
       "Return whether the pattern matches the <b>entire</b> string <code>s</code>, not just a part of it."],
      [E(args=["aab", "a*b"], expected=True, why="'a*' covers 'aa', then 'b' matches 'b'."),
       E(args=["abc", "ab"], expected=False, why="The pattern ends before the string does."),
       E(args=["xyz", ".*"], expected=True, why="'.*' can stand for any string.")],
      ["0 <= s.length <= 20", "1 <= p.length <= 20", "s contains only lowercase letters.", "p contains lowercase letters, '.' and '*'.", "Every '*' has a valid character in front of it (never at the start, never after another '*')."],
      ["Look at the first character of p and whether the next one is '*'. Without a star it is a simple single-character match.",
       "With a star you have two choices: use the starred item zero times (skip two pattern characters), or use it once (if it matches the current character) and stay on the same pattern position.",
       "State (i, j) = how much of s and p are consumed. dp[i][j] is true when s[i:] matches p[j:]; memoise it or fill the table from the end."],
      regex_oracle, regex_gen,
      [sol("Top-down memo", "O(m * n)", "O(m * n)",
           "match(i, j) asks whether s[i:] fits p[j:]. If p[j+1] is '*', either skip the starred item or consume one matching character and stay at j. Otherwise both must match the head character.",
           """
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        memo = {}

        def match(i, j):
            if j == len(p):
                return i == len(s)
            if (i, j) in memo:
                return memo[(i, j)]
            first = i < len(s) and p[j] in (s[i], '.')
            if j + 1 < len(p) and p[j + 1] == '*':
                res = match(i, j + 2) or (first and match(i + 1, j))
            else:
                res = first and match(i + 1, j + 1)
            memo[(i, j)] = res
            return res

        return match(0, 0)
"""),
       sol("Bottom-up DP", "O(m * n)", "O(m * n)",
           "dp[i][j] means s[:i] matches p[:j]. A '*' at p[j-1] either drops the pair (dp[i][j-2]) or absorbs one more character when the one before the star matches s[i-1] (dp[i-1][j]).",
           """
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        m, n = len(s), len(p)
        dp = [[False] * (n + 1) for _ in range(m + 1)]
        dp[0][0] = True
        for i in range(m + 1):
            for j in range(1, n + 1):
                if p[j - 1] == '*':
                    dp[i][j] = dp[i][j - 2]
                    if i and p[j - 2] in (s[i - 1], '.'):
                        dp[i][j] = dp[i][j] or dp[i - 1][j]
                elif i and p[j - 1] in (s[i - 1], '.'):
                    dp[i][j] = dp[i - 1][j - 1]
        return dp[m][n]
""")],
      edges=[["", "a*"], ["", "."], ["a", ""], ["a", "."], ["a", "a*a"], ["aaa", "a*a"], ["aaa", "ab*a*c*a"], ["mississippi", "mis*is*ip*."],
             ["mississippi", "mis*is*p*."], ["ab", ".*c"], ["aaaaaaaaaaaaaaaaaaaa", "a*a*a*a*a*a*b"], ["abcd", "d*"]]))


# ============================================================ 55 Jump Game
def jump_reach_oracle(nums):
    seen, queue = {0}, deque([0])
    while queue:
        i = queue.popleft()
        if i == len(nums) - 1:
            return True
        for j in range(i + 1, min(len(nums) - 1, i + nums[i]) + 1):
            if j not in seen:
                seen.add(j)
                queue.append(j)
    return False


def jump_gen(rng):
    n = rng.randint(1, 16)
    return [rl(rng, n, 0, rng.choice([1, 2, 4]))]


add(P(55, "jump-game", "Jump Game", "Medium", ["array", "greedy", "dynamic-programming"],
      "canJump", "nums: list[int]", "bool", ["nums"],
      ["You start on index 0 of <code>nums</code>. Standing on index <code>i</code>, you can jump forward any distance from 0 up to <code>nums[i]</code>. Can you reach the last index?"],
      [E(args=[[2, 3, 1, 1, 4]], expected=True, why="Jump 1 step to index 1, then 3 steps to the end."),
       E(args=[[3, 2, 1, 0, 4]], expected=False, why="Every route lands on index 3, where the jump length is 0.")],
      ["1 <= nums.length <= 10^4", "0 <= nums[i] <= 10^5"],
      ["If you can reach index i, you can also reach everything before it, so reachability is a prefix.",
       "Track the farthest index reachable so far, as you scan left to right.",
       "If the scan arrives at an index beyond the farthest reach, you are stuck: return False."],
      jump_reach_oracle, jump_gen,
      [sol("Greedy farthest reach", "O(n)", "O(1)",
           "Scan indices keeping the farthest position any earlier index can reach. If the current index is past that, it is unreachable; if the farthest reaches the end, done.",
           """
class Solution:
    def canJump(self, nums: list[int]) -> bool:
        far = 0
        for i, x in enumerate(nums):
            if i > far:
                return False
            far = max(far, i + x)
        return True
"""),
       sol("Work backwards from the goal", "O(n)", "O(1)",
           "Maintain the leftmost index known to reach the end. Walking left, any index that can jump to that goal becomes the new goal. Success if the goal reaches index 0.",
           """
class Solution:
    def canJump(self, nums: list[int]) -> bool:
        goal = len(nums) - 1
        for i in range(len(nums) - 2, -1, -1):
            if i + nums[i] >= goal:
                goal = i
        return goal == 0
""")],
      edges=[[[0]], [[1]], [[0, 1]], [[1, 0]], [[2, 0, 0]], [[1, 1, 0, 1]], [[4, 0, 0, 0, 0]], [[1] * 50], [[1] * 20 + [0, 1]]]))


# ============================================================ 45 Jump Game II
def jump2_oracle(nums):
    dist = {0: 0}
    queue = deque([0])
    while queue:  # shortest path on the graph of indices
        i = queue.popleft()
        if i == len(nums) - 1:
            return dist[i]
        for j in range(i + 1, min(len(nums) - 1, i + nums[i]) + 1):
            if j not in dist:
                dist[j] = dist[i] + 1
                queue.append(j)
    raise AssertionError("unreachable input")


def jump2_gen(rng):
    for _ in range(100):
        n = rng.choice([rng.randint(1, 8), rng.randint(5, 16), rng.randint(15, 40)])
        nums = rl(rng, n, 0, rng.choice([2, 3, 6]))
        if jump_reach_oracle(nums):
            return [nums]
    return [[1] * 5]


add(P(45, "jump-game-ii", "Jump Game II", "Medium", ["array", "greedy", "dynamic-programming"],
      "jump", "nums: list[int]", "int", ["nums"],
      ["The rules are the same as before: from index <code>i</code> you may jump forward by any distance between 0 and <code>nums[i]</code>, starting at index 0. Now the last index is guaranteed to be reachable.",
       "Return the smallest number of jumps needed to land on the last index."],
      [E(args=[[2, 3, 1, 1, 4]], expected=2, why="0 -> 1 -> 4."),
       E(args=[[1, 1, 1]], expected=2)],
      ["1 <= nums.length <= 10^4", "0 <= nums[i] <= 1000", "The last index can always be reached."],
      ["Think of it as a shortest path where every index links to the next nums[i] indices. BFS gives the answer but can be simplified.",
       "The indices reachable with k jumps always form a contiguous block; the next block ends at the farthest reach of the current block.",
       "Scan once, keep the end of the current block and the farthest reach; when you pass the block end, count one more jump."],
      jump2_oracle, jump2_gen,
      [sol("Greedy window (implicit BFS)", "O(n)", "O(1)",
           "Each jump extends a window of reachable indices. While scanning the current window, record the farthest reach; reaching the window end means taking one more jump and moving the end to that farthest point.",
           """
class Solution:
    def jump(self, nums: list[int]) -> int:
        jumps = 0
        window_end = 0
        farthest = 0
        for i in range(len(nums) - 1):
            farthest = max(farthest, i + nums[i])
            if i == window_end:
                jumps += 1
                window_end = farthest
        return jumps
"""),
       sol("DP from the end", "O(n^2)", "O(n)",
           "best[i] is the minimum jumps from i to the end. For each i going right to left, take 1 + the smallest best[j] among the indices it can jump to.",
           """
class Solution:
    def jump(self, nums: list[int]) -> int:
        n = len(nums)
        INF = float('inf')
        best = [INF] * n
        best[n - 1] = 0
        for i in range(n - 2, -1, -1):
            reach = min(n - 1, i + nums[i])
            if reach > i:
                best[i] = 1 + min(best[i + 1:reach + 1])
        return best[0]
""")],
      edges=[[[0]], [[5]], [[1, 2]], [[2, 1]], [[1, 2, 3]], [[10, 1, 1, 1, 1]], [[2, 3, 0, 1, 4]], [[1] * 30], [[3, 2, 1, 1, 1, 1, 1]]]))


# ============================================================ 134 Gas Station
def gas_oracle(gas, cost):
    n = len(gas)
    starts = []
    for s in range(n):  # try every starting station and simulate the lap
        tank, ok = 0, True
        for k in range(n):
            i = (s + k) % n
            tank += gas[i] - cost[i]
            if tank < 0:
                ok = False
                break
        if ok:
            starts.append(s)
    assert len(starts) <= 1, "answer must be unique"
    return starts[0] if starts else -1


def gas_gen(rng):
    for _ in range(200):
        n = rng.randint(1, 9)
        gas = rl(rng, n, 0, 6)
        cost = rl(rng, n, 0, 6)
        if sum(gas) < sum(cost) and rng.random() < .5:
            return [gas, cost]
        try:
            gas_oracle(gas, cost)
        except AssertionError:
            continue
        return [gas, cost]
    return [[1], [1]]


add(P(134, "gas-station", "Gas Station", "Medium", ["array", "greedy"],
      "canCompleteCircuit", "gas: list[int], cost: list[int]", "int", ["gas", "cost"],
      ["There are <code>n</code> gas stations on a circular road. Station <code>i</code> sells <code>gas[i]</code> units of fuel, and driving from station <code>i</code> to station <code>i + 1</code> (wrapping around) burns <code>cost[i]</code> units.",
       "You start with an empty tank at a station of your choice, fill up there, and drive clockwise. Return the index of a starting station that lets you complete one full lap, or -1 if none exists. Inputs are chosen so that the answer, when it exists, is unique."],
      [E(args=[[1, 2, 3, 4, 5], [3, 4, 5, 1, 2]], expected=3, why="Starting at index 3, the tank stays non-negative through the whole lap (it ends at exactly 0 after the last leg)."),
       E(args=[[2, 3, 4], [3, 4, 3]], expected=-1, why="Total fuel is 9 but total cost is 10, so no start works.")],
      ["n == gas.length == cost.length", "1 <= n <= 10^5", "0 <= gas[i], cost[i] <= 10^4", "If a valid start exists, it is unique."],
      ["If total gas < total cost, a lap is impossible no matter where you start.",
       "Simulate from station 0. If the tank goes negative at station i, no start in 0..i can work: restart from i + 1.",
       "If total gas >= total cost, the last restart point is the answer, so one pass is enough."],
      gas_oracle, gas_gen,
      [sol("One-pass greedy", "O(n)", "O(1)",
           "Track total surplus and the tank since the current candidate start. Whenever the tank becomes negative, the stations so far cannot be starts, so move the candidate past this station. If total surplus is non-negative the final candidate works.",
           """
class Solution:
    def canCompleteCircuit(self, gas: list[int], cost: list[int]) -> int:
        total = tank = start = 0
        for i in range(len(gas)):
            diff = gas[i] - cost[i]
            total += diff
            tank += diff
            if tank < 0:
                start = i + 1
                tank = 0
        return start if total >= 0 else -1
"""),
       sol("Try every start (brute force)", "O(n^2)", "O(1)",
           "Simulate a lap from every station; the first one that never runs out of fuel is the answer. Simple, but quadratic in the number of stations.",
           """
class Solution:
    def canCompleteCircuit(self, gas: list[int], cost: list[int]) -> int:
        n = len(gas)
        for start in range(n):
            tank = 0
            for k in range(n):
                i = (start + k) % n
                tank += gas[i] - cost[i]
                if tank < 0:
                    break
            else:
                return start
        return -1
""")],
      edges=[[[5], [4]], [[4], [5]], [[0], [0]], [[1, 2], [2, 1]], [[3, 1, 1], [1, 2, 2]], [[5, 1, 2, 3, 4], [4, 4, 1, 5, 1]],
             [[2, 0, 0], [1, 1, 1]], [[0, 0, 5], [1, 1, 1]], [[1, 1, 1, 1], [1, 1, 1, 2]]]))


# ============================================================ 846 Hand of Straights
def straights_oracle(hand, groupSize):
    if len(hand) % groupSize:
        return False
    pool = sorted(hand)
    while pool:  # the smallest card must start a group, so the group is forced
        start = pool[0]
        for v in range(start, start + groupSize):
            if v not in pool:
                return False
            pool.remove(v)
    return True


def straights_gen(rng):
    g = rng.randint(1, 4)
    groups = rng.randint(1, 4)
    hand = []
    for _ in range(groups):
        s = rng.randint(0, 6)
        hand += list(range(s, s + g))
    r = rng.random()
    if r < .3:
        hand[rng.randrange(len(hand))] += rng.choice([-1, 1, 3])
        hand = [max(0, v) for v in hand]
    elif r < .4:
        hand.append(rng.randint(0, 6))
    rng.shuffle(hand)
    return [hand, g]


add(P(846, "hand-of-straights", "Hand of Straights", "Medium", ["array", "hash-table", "greedy", "sorting"],
      "isNStraightHand", "hand: list[int], groupSize: int", "bool", ["hand", "groupSize"],
      ["<code>hand[i]</code> is the number written on the i-th card. Decide whether all the cards can be dealt into groups of exactly <code>groupSize</code> cards, where each group consists of consecutive numbers (like 4, 5, 6)."],
      [E(args=[[5, 2, 3, 4, 3, 4], 3], expected=True, why="Groups [2, 3, 4] and [3, 4, 5]."),
       E(args=[[1, 2, 3, 6, 7, 9], 3], expected=False, why="After [1, 2, 3], the cards 6, 7, 9 cannot form a run of three.")],
      ["1 <= hand.length <= 10^4", "0 <= hand[i] <= 10^9", "1 <= groupSize <= hand.length"],
      ["If the number of cards is not a multiple of groupSize, the answer is no right away.",
       "Look at the smallest remaining card: it cannot be in the middle of a run, so it must start one.",
       "Count cards with a Counter. Repeatedly take the smallest value v and remove v, v+1, ..., v+groupSize-1 (failing if one is missing)."],
      straights_oracle, straights_gen,
      [sol("Greedy with a counter and sorted keys", "O(n log n)", "O(n)",
           "Sort the distinct values. For each value that still has cards, it must start c groups, so subtract c from each of the next groupSize - 1 consecutive values; fail if any has fewer than c.",
           """
from collections import Counter


class Solution:
    def isNStraightHand(self, hand: list[int], groupSize: int) -> bool:
        if len(hand) % groupSize:
            return False
        count = Counter(hand)
        for v in sorted(count):
            c = count[v]
            if c:
                for k in range(v, v + groupSize):
                    if count[k] < c:
                        return False
                    count[k] -= c
        return True
"""),
       sol("Min-heap of values", "O(n log n)", "O(n)",
           "Keep a heap of distinct values. Peek the smallest one with remaining cards and consume one card of each value in the run; pop values whose count reaches zero (it must be the heap top).",
           """
import heapq
from collections import Counter


class Solution:
    def isNStraightHand(self, hand: list[int], groupSize: int) -> bool:
        if len(hand) % groupSize:
            return False
        count = Counter(hand)
        heap = list(count)
        heapq.heapify(heap)
        while heap:
            first = heap[0]
            for v in range(first, first + groupSize):
                if count[v] == 0:
                    return False
                count[v] -= 1
                if count[v] == 0:
                    if v != heap[0]:
                        return False
                    heapq.heappop(heap)
        return True
""")],
      edges=[[[1], 1], [[1, 1], 1], [[1, 2], 2], [[1, 3], 2], [[1, 2, 3], 2], [[3, 3, 3], 3], [[0, 1, 2, 3, 4, 5], 6], [[1, 2, 3, 3, 4, 5, 6, 7, 8], 3],
             [[8, 10, 12], 3], [[1000000000, 999999999], 2]]))


# ============================================================ 763 Partition Labels
def labels_oracle(s):
    sizes, start = [], 0
    for i in range(len(s)):  # cut after i only when no letter appears on both sides
        if not (set(s[:i + 1]) & set(s[i + 1:])):
            sizes.append(i + 1 - start)
            start = i + 1
    return sizes


def labels_gen(rng):
    n = rng.randint(1, 25)
    alpha = "abcdefghij"[:rng.randint(1, 8)]
    return ["".join(rng.choice(alpha) for _ in range(n))]


add(P(763, "partition-labels", "Partition Labels", "Medium", ["string", "greedy", "two-pointers"],
      "partitionLabels", "s: str", "list[int]", ["s"],
      ["Cut the string <code>s</code> into as many contiguous pieces as possible so that every letter shows up in at most one piece. Pasting the pieces back in order must give <code>s</code> again.",
       "Return the lengths of the pieces, from left to right."],
      [E(args=["abcabdeffe"], expected=[5, 1, 4], why="\"abcab\", then \"d\", then \"effe\": no letter is shared between pieces."),
       E(args=["xyz"], expected=[1, 1, 1])],
      ["1 <= s.length <= 500", "s consists of lowercase English letters."],
      ["If a piece contains the letter 'a', it must contain every 'a' in the string, up to the last one.",
       "Record the last index of each letter. While scanning, extend the current piece's end to the farthest last-index seen.",
       "When the scan index reaches the piece's end, close the piece and start a new one."],
      labels_oracle, labels_gen,
      [sol("Last-occurrence greedy", "O(n)", "O(1)",
           "Precompute the last position of each letter. Scan, pushing the piece boundary out to the last occurrence of every letter met. When the index equals the boundary, the piece is closed.",
           """
class Solution:
    def partitionLabels(self, s: str) -> list[int]:
        last = {c: i for i, c in enumerate(s)}
        sizes = []
        start = end = 0
        for i, c in enumerate(s):
            end = max(end, last[c])
            if i == end:
                sizes.append(end - start + 1)
                start = i + 1
        return sizes
"""),
       sol("Merge letter intervals", "O(n)", "O(1)",
           "Each letter spans from its first to its last index. Sort those spans and merge overlapping ones; each merged span is a piece.",
           """
class Solution:
    def partitionLabels(self, s: str) -> list[int]:
        spans = {}
        for i, c in enumerate(s):
            if c in spans:
                spans[c][1] = i
            else:
                spans[c] = [i, i]
        sizes = []
        cur_lo, cur_hi = None, None
        for lo, hi in sorted(spans.values()):
            if cur_hi is None or lo > cur_hi:
                if cur_hi is not None:
                    sizes.append(cur_hi - cur_lo + 1)
                cur_lo, cur_hi = lo, hi
            else:
                cur_hi = max(cur_hi, hi)
        sizes.append(cur_hi - cur_lo + 1)
        return sizes
""")],
      edges=[["a"], ["aa"], ["ab"], ["aba"], ["abab"], ["abcabc"], ["eccbbbbdec"], ["caedbdedda"], ["a" * 30], ["abcdefghijklmnopqrstuvwxyz"]]))


# ============================================================ 435 Non-overlapping Intervals
def erase_oracle(intervals):
    n = len(intervals)
    best = 0
    for mask in range(1 << n):  # largest subset with no two overlapping intervals
        chosen = [intervals[i] for i in range(n) if mask >> i & 1]
        if len(chosen) > best and all(a[1] <= b[0] or b[1] <= a[0] for a, b in itertools.combinations(chosen, 2)):
            best = len(chosen)
    return n - best


def erase_gen(rng):
    n = rng.randint(1, 10)
    out = []
    for _ in range(n):
        a = rng.randint(-8, 8)
        out.append([a, a + rng.randint(1, 6)])
    return [out]


add(P(435, "non-overlapping-intervals", "Non-overlapping Intervals", "Medium", ["array", "greedy", "sorting", "dynamic-programming"],
      "eraseOverlapIntervals", "intervals: list[list[int]]", "int", ["intervals"],
      ["Each entry of <code>intervals</code> is a pair <code>[start, end]</code>. Remove as few intervals as you can so that no two of the remaining ones overlap. Intervals that merely touch at an endpoint (one ends exactly where another begins) do not overlap.",
       "Return how many intervals must be removed."],
      [E(args=[[[1, 2], [2, 3], [3, 4], [1, 3]]], expected=1, why="Remove [1, 3]; the other three only touch."),
       E(args=[[[5, 6], [5, 6], [5, 6]]], expected=2, why="Keep one copy, remove the two others.")],
      ["1 <= intervals.length <= 10^5", "intervals[i].length == 2", "-5 * 10^4 <= start < end <= 5 * 10^4"],
      ["Removing the fewest is the same as keeping the most. So: pick the largest set of mutually non-overlapping intervals.",
       "Greedy by end time: always keep the interval that finishes earliest, because it leaves the most room for the rest.",
       "Sort by end. Keep an interval when its start is >= the end of the last kept one; otherwise count a removal."],
      erase_oracle, erase_gen,
      [sol("Sort by end, greedy", "O(n log n)", "O(1)",
           "Sort by end time. Walk through, keeping an interval if it starts no earlier than the last kept end; otherwise it overlaps and must be removed.",
           """
class Solution:
    def eraseOverlapIntervals(self, intervals: list[list[int]]) -> int:
        intervals = sorted(intervals, key=lambda iv: iv[1])
        removed = 0
        last_end = float('-inf')
        for start, end in intervals:
            if start >= last_end:
                last_end = end
            else:
                removed += 1
        return removed
"""),
       sol("Sort by start, drop the longer reach", "O(n log n)", "O(1)",
           "Sort by start. When two neighbours overlap, remove the one that ends later (keep the smaller end), since it blocks fewer later intervals.",
           """
class Solution:
    def eraseOverlapIntervals(self, intervals: list[list[int]]) -> int:
        intervals = sorted(intervals)
        removed = 0
        prev_end = intervals[0][1]
        for start, end in intervals[1:]:
            if start < prev_end:
                removed += 1
                prev_end = min(prev_end, end)
            else:
                prev_end = end
        return removed
""")],
      edges=[[[[0, 1]]], [[[0, 1], [0, 1]]], [[[0, 1], [1, 2]]], [[[0, 5], [1, 2], [3, 4]]], [[[1, 100], [11, 22], [1, 11], [2, 12]]],
             [[[0, 2], [1, 3], [2, 4], [3, 5], [4, 6]]], [[[-5, 5], [-4, -3], [-2, -1], [0, 1]]], [[[1, 2]] * 8]]))


# ============================================================ 57 Insert Interval
def insert_oracle(intervals, newInterval):
    allv = intervals + [newInterval]
    covered = set()
    for s, e in allv:  # doubled coordinates: touching closed intervals share a point, separate ones leave a gap
        covered.update(range(2 * s, 2 * e + 1))
    out, pts = [], sorted(covered)
    i = 0
    while i < len(pts):
        j = i
        while j + 1 < len(pts) and pts[j + 1] == pts[j] + 1:
            j += 1
        out.append([pts[i] // 2, pts[j] // 2])
        i = j + 1
    return out


def insert_gen(rng):
    n = rng.randint(0, 7)
    cur, ivs = rng.randint(-5, 3), []
    for _ in range(n):
        length = rng.randint(0, 4)
        ivs.append([cur, cur + length])
        cur += length + rng.randint(1, 4)
    a = rng.randint(-8, cur + 2)
    return [ivs, [a, a + rng.randint(0, 8)]]


add(P(57, "insert-interval", "Insert Interval", "Medium", ["array"],
      "insert", "intervals: list[list[int]], newInterval: list[int]", "list[list[int]]", ["intervals", "newInterval"],
      ["<code>intervals</code> holds closed intervals <code>[start, end]</code>, sorted by start and with no two overlapping. Add <code>newInterval</code> to the collection and merge anything that now overlaps (intervals that share an endpoint count as overlapping).",
       "Return the resulting list of disjoint intervals, still sorted by start."],
      [E(args=[[[1, 2], [4, 5], [8, 9]], [3, 6]], expected=[[1, 2], [3, 6], [8, 9]], why="[3, 6] swallows [4, 5], and does not touch [1, 2] or [8, 9]."),
       E(args=[[[1, 2], [3, 4]], [2, 3]], expected=[[1, 4]], why="They all touch at endpoints, so everything merges.")],
      ["0 <= intervals.length <= 10^4", "intervals[i].length == 2", "-10^5 <= start <= end <= 10^5", "intervals is sorted by start and has no overlaps.", "newInterval.length == 2"],
      ["Because the list is already sorted, the intervals fall into three groups relative to the new one: entirely before, overlapping, entirely after.",
       "Copy the 'before' ones (end < new start). Merge the overlapping ones (start <= new end) by taking min start and max end.",
       "Then append the merged interval and copy the remaining ones."],
      insert_oracle, insert_gen,
      [sol("Three-phase linear scan", "O(n)", "O(n)",
           "Add intervals that end before the new one starts, then keep widening the new interval over everything that overlaps it, then add the new interval and the intervals that start after it ends.",
           """
class Solution:
    def insert(self, intervals: list[list[int]], newInterval: list[int]) -> list[list[int]]:
        result = []
        i, n = 0, len(intervals)
        lo, hi = newInterval
        while i < n and intervals[i][1] < lo:
            result.append(intervals[i])
            i += 1
        while i < n and intervals[i][0] <= hi:
            lo = min(lo, intervals[i][0])
            hi = max(hi, intervals[i][1])
            i += 1
        result.append([lo, hi])
        result.extend(intervals[i:])
        return result
"""),
       sol("Append then merge", "O(n log n)", "O(n)",
           "Put the new interval in the list, sort by start, and run the standard merge: start a new output interval when the next start is beyond the current end.",
           """
class Solution:
    def insert(self, intervals: list[list[int]], newInterval: list[int]) -> list[list[int]]:
        merged = []
        for start, end in sorted(intervals + [newInterval]):
            if merged and start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])
        return merged
""")],
      edges=[[[], [2, 3]], [[[1, 5]], [2, 3]], [[[1, 5]], [6, 8]], [[[1, 5]], [0, 0]], [[[1, 5]], [5, 7]], [[[1, 5]], [-3, 0]],
             [[[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]], [[[1, 2], [4, 5]], [0, 10]], [[[3, 3], [5, 5]], [4, 4]]]))


# ============================================================ 48 Rotate Image
def rotate_oracle(matrix):
    return None  # in place: the judge compares the mutated matrix via `check`


def rotate_expected(m):
    n = len(m)
    return [[m[n - 1 - j][i] for j in range(n)] for i in range(n)]  # new[i][j] = old[n-1-j][i]


def rotate_check(args, expected):
    return "matrix == %r" % (rotate_expected(args[0]),)


def rotate_gen(rng):
    n = rng.randint(1, 6)
    return [[rl(rng, n, -20, 20) for _ in range(n)]]


add(P(48, "rotate-image", "Rotate Image", "Medium", ["array", "math", "matrix"],
      "rotate", "matrix: list[list[int]]", "None", ["matrix"],
      ["<code>matrix</code> is an <code>n x n</code> grid of integers. Rotate it 90 degrees clockwise <b>in place</b>: change the given grid itself, do not build and return a second one.",
       "The judge inspects <code>matrix</code> after your function returns."],
      [E(args=[[[1, 2], [3, 4]]], expected=None, out="matrix = [[3,1],[4,2]]"),
       E(args=[[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], expected=None, out="matrix = [[7,4,1],[8,5,2],[9,6,3]]")],
      ["n == matrix.length == matrix[i].length", "1 <= n <= 20", "-1000 <= matrix[i][j] <= 1000"],
      ["After a clockwise turn, the first row becomes the last column, read top to bottom.",
       "A turn equals two simpler moves: transpose the matrix (swap [i][j] with [j][i]) and then reverse every row.",
       "Or rotate four cells at a time: for each cell in the top-left quadrant, cycle it through its four rotated positions."],
      rotate_oracle, rotate_gen,
      [sol("Transpose then reverse rows", "O(n^2)", "O(1)",
           "Swapping across the main diagonal turns rows into columns; reversing each row then gives a clockwise rotation. Both steps edit the matrix in place.",
           """
class Solution:
    def rotate(self, matrix: list[list[int]]) -> None:
        n = len(matrix)
        for i in range(n):
            for j in range(i + 1, n):
                matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
        for row in matrix:
            row.reverse()
"""),
       sol("Rotate four cells at a time", "O(n^2)", "O(1)",
           "Process the matrix ring by ring. For each cell in a ring's top edge, move the four cells that map onto each other: left -> top -> right -> bottom -> left.",
           """
class Solution:
    def rotate(self, matrix: list[list[int]]) -> None:
        n = len(matrix)
        for i in range(n // 2):
            for j in range(i, n - 1 - i):
                top = matrix[i][j]
                matrix[i][j] = matrix[n - 1 - j][i]
                matrix[n - 1 - j][i] = matrix[n - 1 - i][n - 1 - j]
                matrix[n - 1 - i][n - 1 - j] = matrix[j][n - 1 - i]
                matrix[j][n - 1 - i] = top
""")],
      edges=[[[[5]]], [[[0, 0], [0, 0]]], [[[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]]], [[[-1, 2], [3, -4]]],
             [[[1, 2, 3, 4, 5], [6, 7, 8, 9, 10], [11, 12, 13, 14, 15], [16, 17, 18, 19, 20], [21, 22, 23, 24, 25]]]],
      check_fn=rotate_check))


# ============================================================ 54 Spiral Matrix
def spiral_oracle(matrix):
    m, n = len(matrix), len(matrix[0])
    seen = [[False] * n for _ in range(m)]
    r = c = d = 0
    dr, dc = (0, 1, 0, -1), (1, 0, -1, 0)
    out = []
    for _ in range(m * n):  # walk, turning right whenever the next cell is off-grid or already used
        out.append(matrix[r][c])
        seen[r][c] = True
        nr, nc = r + dr[d], c + dc[d]
        if not (0 <= nr < m and 0 <= nc < n) or seen[nr][nc]:
            d = (d + 1) % 4
            nr, nc = r + dr[d], c + dc[d]
        r, c = nr, nc
    return out


def spiral_gen(rng):
    m, n = rng.randint(1, 7), rng.randint(1, 7)
    return [[rl(rng, n, -30, 30) for _ in range(m)]]


add(P(54, "spiral-matrix", "Spiral Matrix", "Medium", ["array", "matrix", "simulation"],
      "spiralOrder", "matrix: list[list[int]]", "list[int]", ["matrix"],
      ["Read an <code>m x n</code> grid in a clockwise spiral that starts at the top-left cell: along the top row to the right, down the last column, back along the bottom row to the left, up the first column, and then inward again.",
       "Return the values in the order they are visited."],
      [E(args=[[[1, 2, 3], [4, 5, 6]]], expected=[1, 2, 3, 6, 5, 4]),
       E(args=[[[1, 2], [3, 4], [5, 6]]], expected=[1, 2, 4, 6, 5, 3])],
      ["m == matrix.length", "n == matrix[i].length", "1 <= m, n <= 10", "-100 <= matrix[i][j] <= 100"],
      ["Keep four boundaries: top, bottom, left, right. Each edge you walk shrinks one boundary.",
       "Walk the top row, then the right column, then the bottom row, then the left column; after each, move the boundary inward.",
       "Be careful with a single remaining row or column: check that top <= bottom (or left <= right) before walking the return edges."],
      spiral_oracle, spiral_gen,
      [sol("Shrinking boundaries", "O(m * n)", "O(1)",
           "Maintain top, bottom, left, right. Emit the top row and right column; if rows and columns remain, emit the bottom row and left column in reverse; then tighten the four boundaries.",
           """
class Solution:
    def spiralOrder(self, matrix: list[list[int]]) -> list[int]:
        top, bottom = 0, len(matrix) - 1
        left, right = 0, len(matrix[0]) - 1
        out = []
        while top <= bottom and left <= right:
            for c in range(left, right + 1):
                out.append(matrix[top][c])
            for r in range(top + 1, bottom + 1):
                out.append(matrix[r][right])
            if top < bottom and left < right:
                for c in range(right - 1, left - 1, -1):
                    out.append(matrix[bottom][c])
                for r in range(bottom - 1, top, -1):
                    out.append(matrix[r][left])
            top, bottom, left, right = top + 1, bottom - 1, left + 1, right - 1
        return out
"""),
       sol("Direction walk with visited marks", "O(m * n)", "O(m * n)",
           "Keep a position and a direction (right, down, left, up). Step forward; if the next cell is outside or already visited, turn clockwise first.",
           """
class Solution:
    def spiralOrder(self, matrix: list[list[int]]) -> list[int]:
        m, n = len(matrix), len(matrix[0])
        seen = [[False] * n for _ in range(m)]
        moves = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        r = c = d = 0
        out = []
        for _ in range(m * n):
            out.append(matrix[r][c])
            seen[r][c] = True
            nr, nc = r + moves[d][0], c + moves[d][1]
            if not (0 <= nr < m and 0 <= nc < n) or seen[nr][nc]:
                d = (d + 1) % 4
                nr, nc = r + moves[d][0], c + moves[d][1]
            r, c = nr, nc
        return out
""")],
      edges=[[[[7]]], [[[1, 2, 3, 4]]], [[[1], [2], [3], [4]]], [[[1, 2], [3, 4]]], [[[1, 2, 3], [4, 5, 6], [7, 8, 9]]],
             [[[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]], [[[1, 2], [3, 4], [5, 6], [7, 8]]]]))


# ============================================================ 73 Set Matrix Zeroes
def zeroes_expected(m):
    rows = {i for i, row in enumerate(m) for v in row if v == 0}
    cols = {j for row in m for j, v in enumerate(row) if v == 0}
    return [[0 if i in rows or j in cols else v for j, v in enumerate(row)] for i, row in enumerate(m)]


def zeroes_check(args, expected):
    return "matrix == %r" % (zeroes_expected(args[0]),)


def zeroes_gen(rng):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    p = rng.choice([0.05, 0.15, 0.3])
    return [[[0 if rng.random() < p else rng.randint(1, 9) for _ in range(n)] for _ in range(m)]]


add(P(73, "set-matrix-zeroes", "Set Matrix Zeroes", "Medium", ["array", "hash-table", "matrix"],
      "setZeroes", "matrix: list[list[int]]", "None", ["matrix"],
      ["Whenever a cell of <code>matrix</code> holds 0, set its whole row and whole column to 0. Do it <b>in place</b>: modify the given grid and return nothing.",
       "Only the zeros present in the original grid cause row/column wipes, not the zeros you create along the way."],
      [E(args=[[[1, 2, 3], [4, 0, 6], [7, 8, 9]]], expected=None, out="matrix = [[1,0,3],[0,0,0],[7,0,9]]"),
       E(args=[[[0, 5], [6, 7]]], expected=None, out="matrix = [[0,0],[0,7]]")],
      ["m == matrix.length", "n == matrix[0].length", "1 <= m, n <= 200", "-2^31 <= matrix[i][j] <= 2^31 - 1"],
      ["If you zero things as you scan, the new zeros will cause more wiping. First find out which rows and columns need zeroing.",
       "Store the set of rows and set of columns that contain a zero, then do a second pass to write the zeros. That uses O(m + n) memory.",
       "To use O(1) extra space, use the first row and first column of the matrix itself as the markers (remember separately whether they had zeros)."],
      rotate_oracle, zeroes_gen,
      [sol("Row and column sets", "O(m * n)", "O(m + n)",
           "First pass: record each row and column that holds a zero. Second pass: any cell in a recorded row or column becomes 0.",
           """
class Solution:
    def setZeroes(self, matrix: list[list[int]]) -> None:
        rows, cols = set(), set()
        for i, row in enumerate(matrix):
            for j, v in enumerate(row):
                if v == 0:
                    rows.add(i)
                    cols.add(j)
        for i in range(len(matrix)):
            for j in range(len(matrix[0])):
                if i in rows or j in cols:
                    matrix[i][j] = 0
"""),
       sol("Use first row/column as markers", "O(m * n)", "O(1)",
           "Remember whether the first row and column originally had a zero. Then use matrix[i][0] and matrix[0][j] as flags for inner cells, zero the inner area using those flags, and finally clear the first row/column if needed.",
           """
class Solution:
    def setZeroes(self, matrix: list[list[int]]) -> None:
        m, n = len(matrix), len(matrix[0])
        first_row = any(matrix[0][j] == 0 for j in range(n))
        first_col = any(matrix[i][0] == 0 for i in range(m))
        for i in range(1, m):
            for j in range(1, n):
                if matrix[i][j] == 0:
                    matrix[i][0] = 0
                    matrix[0][j] = 0
        for i in range(1, m):
            for j in range(1, n):
                if matrix[i][0] == 0 or matrix[0][j] == 0:
                    matrix[i][j] = 0
        if first_row:
            for j in range(n):
                matrix[0][j] = 0
        if first_col:
            for i in range(m):
                matrix[i][0] = 0
""")],
      edges=[[[[0]]], [[[5]]], [[[1, 0, 3]]], [[[1], [0], [3]]], [[[0, 0], [0, 0]]], [[[1, 2], [3, 4]]], [[[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]],
             [[[1, 1, 1], [1, 0, 1], [1, 1, 1]]], [[[1, 2, 3], [4, 5, 0], [7, 0, 9]]]],
      check_fn=zeroes_check))


# ============================================================ 202 Happy Number
def happy_oracle(n):
    for _ in range(2000):  # a happy number reaches 1 quickly; every unhappy one cycles forever
        if n == 1:
            return True
        n = sum(int(d) ** 2 for d in str(n))
    return False


def happy_gen(rng):
    return [rng.choice([rng.randint(1, 100), rng.randint(100, 5000), rng.randint(1, 2 ** 31 - 1)])]


add(P(202, "happy-number", "Happy Number", "Easy", ["math", "hash-table", "two-pointers"],
      "isHappy", "n: int", "bool", ["n"],
      ["Start with a positive integer and repeatedly replace it by the sum of the squares of its decimal digits. If this process eventually reaches 1, the starting number is <i>happy</i>. Otherwise the numbers loop forever in a cycle that never contains 1.",
       "Return whether <code>n</code> is happy."],
      [E(args=[19], expected=True, why="1 + 81 = 82, 64 + 4 = 68, 36 + 64 = 100, 1 + 0 + 0 = 1."),
       E(args=[2], expected=False, why="2, 4, 16, 37, 58, 89, 145, 42, 20, 4, ... it falls into a cycle.")],
      ["1 <= n <= 2^31 - 1"],
      ["Write a helper that returns the sum of squared digits. Then think about what can happen to the sequence.",
       "The sequence either reaches 1 or repeats a value (a cycle). A set of seen numbers detects a repeat.",
       "No set needed: use slow/fast pointers (Floyd) on the sequence, as in a linked-list cycle."],
      happy_oracle, happy_gen,
      [sol("Hash set of seen values", "O(log n)", "O(log n)",
           "Keep applying the digit-square step. If 1 appears it is happy; if a value repeats we are inside a cycle that does not include 1.",
           """
class Solution:
    def isHappy(self, n: int) -> bool:
        def step(x):
            total = 0
            while x:
                x, d = divmod(x, 10)
                total += d * d
            return total

        seen = set()
        while n != 1 and n not in seen:
            seen.add(n)
            n = step(n)
        return n == 1
"""),
       sol("Floyd slow and fast pointers", "O(log n)", "O(1)",
           "Treat the sequence like a linked list: slow moves one step, fast moves two. They meet inside a cycle; the number is happy if that meeting point is 1.",
           """
class Solution:
    def isHappy(self, n: int) -> bool:
        def step(x):
            total = 0
            while x:
                x, d = divmod(x, 10)
                total += d * d
            return total

        slow, fast = n, step(n)
        while fast != 1 and slow != fast:
            slow = step(slow)
            fast = step(step(fast))
        return fast == 1
""")],
      edges=[[1], [7], [4], [10], [100], [999], [2147483647], [1111111], [8]]))


# ============================================================ 50 Pow(x, n)
def pow_oracle(x, n):
    if abs(n) <= 60:
        r = Fraction(str(x)) ** abs(n)  # exact rational arithmetic on the decimal value of x
        return float(r if n >= 0 else 1 / r)
    return float(x) ** n  # only used for hand-picked huge exponents with trivially safe results


def pow_gen(rng):
    x = round(rng.uniform(-3, 3), rng.choice([1, 2, 3]))
    if x == 0:
        x = 1.5
    n = rng.randint(-8, 8)
    return [x, n]


add(P(50, "powx-n", "Pow(x, n)", "Medium", ["math", "recursion"],
      "myPow", "x: float, n: int", "float", ["x", "n"],
      ["Compute <code>x</code> raised to the integer power <code>n</code> without using the built-in power operator or <code>math.pow</code>. The exponent may be negative, in which case the result is 1 / x^|n|.",
       "Answers are accepted if they are within 1e-5 of the true value."],
      [E(args=[2.0, 10], expected=1024.0),
       E(args=[2.0, -2], expected=0.25, why="2^-2 = 1 / 4.")],
      ["-100.0 < x < 100.0", "-2^31 <= n <= 2^31 - 1", "n is an integer.", "Either x is not 0, or n is positive.", "-10^4 <= x^n <= 10^4"],
      ["Multiplying x by itself n times is too slow when n is around 2 billion.",
       "Use squaring: x^n = (x^(n/2))^2 when n is even, and x * x^(n-1) when it is odd. That needs only about log2(n) multiplications.",
       "Handle negative n by computing x^|n| and inverting at the end (or invert x first). Beware of n = -2^31, whose absolute value is not representable in 32 bits in other languages."],
      pow_oracle, pow_gen,
      [sol("Recursive fast power", "O(log n)", "O(log n)",
           "power(x, k) squares the result for k // 2 and multiplies one extra x for odd k. A negative exponent flips x to 1 / x.",
           """
class Solution:
    def myPow(self, x: float, n: int) -> float:
        if n < 0:
            x, n = 1 / x, -n

        def power(base, k):
            if k == 0:
                return 1.0
            half = power(base, k // 2)
            return half * half * (base if k % 2 else 1.0)

        return power(x, n)
"""),
       sol("Iterative binary exponentiation", "O(log n)", "O(1)",
           "Look at the bits of n from low to high. Whenever a bit is set, multiply the answer by the current base; square the base after every bit.",
           """
class Solution:
    def myPow(self, x: float, n: int) -> float:
        if n < 0:
            x, n = 1 / x, -n
        result = 1.0
        while n:
            if n & 1:
                result *= x
            x *= x
            n >>= 1
        return result
""")],
      edges=[[1.0, 0], [5.5, 0], [-2.0, 3], [-2.0, 4], [-2.0, -3], [0.5, 8], [1.0, 2147483647], [-1.0, 2147483647], [-1.0, -2147483648], [2.0, -2147483648],
             [0.0, 5], [0.5, 2147483647], [1.00001, 10]]))


# ============================================================ 43 Multiply Strings
def mulstr_oracle(num1, num2):
    return str(int(num1) * int(num2))


def mulstr_gen(rng):
    def num():
        n = rng.choice([rng.randint(1, 4), rng.randint(4, 12), rng.randint(15, 60)])
        if n == 1:
            return str(rng.randint(0, 9))
        return str(rng.randint(1, 9)) + "".join(rng.choice("0123456789") for _ in range(n - 1))
    return [num(), num()]


add(P(43, "multiply-strings", "Multiply Strings", "Medium", ["math", "string", "simulation"],
      "multiply", "num1: str, num2: str", "str", ["num1", "num2"],
      ["Two non-negative integers arrive as digit strings, too long to rely on fixed-size integers. Return their product, also as a string.",
       "Do the arithmetic yourself, digit by digit; do not convert the whole strings to integers."],
      [E(args=["12", "12"], expected="144", out='"144"'),
       E(args=["99", "0"], expected="0", out='"0"')],
      ["1 <= num1.length, num2.length <= 200", "Digits only, with no leading zeros except for the number 0 itself."],
      ["Do it the way you learned in school: multiply every digit pair and add into the right column.",
       "The product of digit i of num1 and digit j of num2 contributes to position i + j + 1 (and its carry to i + j) of an array of length m + n.",
       "After all pairs are added, sweep from right to left to carry, then strip leading zeros (keep a single 0 if the product is 0)."],
      mulstr_oracle, mulstr_gen,
      [sol("Digit-pair accumulation", "O(m * n)", "O(m + n)",
           "Use an array of m + n cells. Add d1 * d2 into cell i + j + 1, immediately propagate the carry into cell i + j. Convert the cells to a string and strip leading zeros.",
           """
class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        if num1 == "0" or num2 == "0":
            return "0"
        m, n = len(num1), len(num2)
        cells = [0] * (m + n)
        for i in range(m - 1, -1, -1):
            for j in range(n - 1, -1, -1):
                total = (ord(num1[i]) - 48) * (ord(num2[j]) - 48) + cells[i + j + 1]
                cells[i + j + 1] = total % 10
                cells[i + j] += total // 10
        text = "".join(map(str, cells)).lstrip("0")
        return text or "0"
"""),
       sol("Convolution then single carry sweep", "O(m * n)", "O(m + n)",
           "First accumulate raw column sums with no carrying, then do one right-to-left pass carrying into the left neighbour.",
           """
class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        a = [ord(c) - 48 for c in reversed(num1)]
        b = [ord(c) - 48 for c in reversed(num2)]
        cols = [0] * (len(a) + len(b))
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                cols[i + j] += x * y
        carry = 0
        for k in range(len(cols)):
            carry, cols[k] = divmod(cols[k] + carry, 10)
        digits = "".join(str(d) for d in reversed(cols)).lstrip("0")
        return digits or "0"
""")],
      edges=[["0", "0"], ["1", "1"], ["9", "9"], ["10", "10"], ["999", "999"], ["123456789", "987654321"], ["0", "98765432109876543210"],
             ["1" + "0" * 30, "1" + "0" * 30], ["9" * 50, "9" * 50], ["2", "3"]]))


# ============================================================ 191 Number of 1 Bits
def popcount_oracle(n):
    return sum(1 for k in range(40) if n >> k & 1)


def popcount_gen(rng):
    return [rng.choice([rng.randint(1, 100), rng.randint(1, 2 ** 31 - 1), (1 << rng.randint(0, 30)) - 1, 1 << rng.randint(0, 30)])]


add(P(191, "number-of-1-bits", "Number of 1 Bits", "Easy", ["bit-manipulation", "divide-and-conquer"],
      "hammingWeight", "n: int", "int", ["n"],
      ["Given a positive integer <code>n</code>, return how many bits equal to 1 appear in its binary representation (this count is called the Hamming weight)."],
      [E(args=[11], expected=3, why="11 is 1011 in binary: three 1s."),
       E(args=[128], expected=1, why="128 is 10000000.")],
      ["1 <= n <= 2^31 - 1"],
      ["Look at the lowest bit with n & 1, then shift right and repeat until n is 0.",
       "There is a trick that removes the lowest set bit: n & (n - 1).",
       "Repeat that trick and count how many times it takes to reach 0; the loop runs once per set bit."],
      popcount_oracle, popcount_gen,
      [sol("Shift and test the low bit", "O(log n)", "O(1)",
           "Add (n & 1) to the count, shift n right by one, until n is zero.",
           """
class Solution:
    def hammingWeight(self, n: int) -> int:
        count = 0
        while n:
            count += n & 1
            n >>= 1
        return count
"""),
       sol("Clear the lowest set bit", "O(number of 1 bits)", "O(1)",
           "n & (n - 1) clears the lowest set bit. Count how many times you can do that before n becomes 0.",
           """
class Solution:
    def hammingWeight(self, n: int) -> int:
        count = 0
        while n:
            n &= n - 1
            count += 1
        return count
""")],
      edges=[[1], [2], [3], [7], [8], [255], [256], [2 ** 31 - 1], [2 ** 30], [0b1010101010101010]]))


# ============================================================ 338 Counting Bits
def bits_oracle(n):
    return [bin(i).count("1") for i in range(n + 1)]


def bits_gen(rng):
    return [rng.choice([rng.randint(0, 20), rng.randint(20, 300)])]


add(P(338, "counting-bits", "Counting Bits", "Easy", ["dynamic-programming", "bit-manipulation"],
      "countBits", "n: int", "list[int]", ["n"],
      ["Return a list <code>ans</code> of length <code>n + 1</code> where <code>ans[i]</code> is the number of 1 bits in the binary form of <code>i</code>, for every i from 0 to n.",
       "A single pass that reuses earlier answers (about O(n) total) is the goal; counting bits separately for every i costs O(n log n)."],
      [E(args=[3], expected=[0, 1, 1, 2], why="0 = 0, 1 = 1, 2 = 10, 3 = 11."),
       E(args=[6], expected=[0, 1, 1, 2, 1, 2, 2])],
      ["0 <= n <= 10^5"],
      ["Counting the bits of every number from scratch works, but look for a pattern between neighbours.",
       "i >> 1 is i without its last bit, and it is smaller than i, so its answer is already known: ans[i] = ans[i >> 1] + (i & 1).",
       "Another view: i & (i - 1) removes the lowest set bit, so ans[i] = ans[i & (i - 1)] + 1."],
      bits_oracle, bits_gen,
      [sol("DP with right shift", "O(n)", "O(1) extra", "ans[i] equals the count for i // 2 plus the last bit of i.",
           """
class Solution:
    def countBits(self, n: int) -> list[int]:
        ans = [0] * (n + 1)
        for i in range(1, n + 1):
            ans[i] = ans[i >> 1] + (i & 1)
        return ans
"""),
       sol("DP with lowest-set-bit removal", "O(n)", "O(1) extra",
           "i & (i - 1) is i with its lowest 1 removed, which is smaller, so ans[i] = ans[i & (i - 1)] + 1.",
           """
class Solution:
    def countBits(self, n: int) -> list[int]:
        ans = [0] * (n + 1)
        for i in range(1, n + 1):
            ans[i] = ans[i & (i - 1)] + 1
        return ans
""")],
      edges=[[0], [1], [2], [7], [8], [15], [16], [63], [64], [1000]]))


# ============================================================ 190 Reverse Bits
def revbits_oracle(n):
    return int(format(n, "032b")[::-1], 2)


def revbits_gen(rng):
    return [rng.choice([rng.randint(0, 2 ** 32 - 1), rng.randint(0, 255), 1 << rng.randint(0, 31), (1 << rng.randint(1, 32)) - 1])]


add(P(190, "reverse-bits", "Reverse Bits", "Easy", ["bit-manipulation", "divide-and-conquer"],
      "reverseBits", "n: int", "int", ["n"],
      ["Treat <code>n</code> as an unsigned 32-bit number, written with exactly 32 bits (leading zeros included). Reverse the order of those 32 bits and return the result as an integer.",
       "Here the number is given as a plain decimal integer instead of a bit string."],
      [E(args=[1], expected=2147483648, why="00000000000000000000000000000001 reversed is 10000000000000000000000000000000."),
       E(args=[6], expected=1610612736, why="...0110 reversed is 0110... followed by zeros, i.e. 2^30 + 2^29.")],
      ["0 <= n < 2^32"],
      ["Build the answer one bit at a time: take the lowest bit of n and push it onto the right of result, 32 times.",
       "result = (result << 1) | (n & 1); n >>= 1.",
       "For a faster divide-and-conquer version, swap the two 16-bit halves, then the bytes inside each half, then nibbles, pairs and single bits using masks."],
      revbits_oracle, revbits_gen,
      [sol("Bit by bit", "O(32)", "O(1)",
           "Repeat 32 times: shift the result left, OR in the lowest bit of n, shift n right.",
           """
class Solution:
    def reverseBits(self, n: int) -> int:
        result = 0
        for _ in range(32):
            result = (result << 1) | (n & 1)
            n >>= 1
        return result
"""),
       sol("Swap halves with masks", "O(log 32)", "O(1)",
           "Swap the two 16-bit halves, then neighbouring bytes, nibbles, 2-bit pairs and finally single bits. Five mask-and-shift steps reverse all 32 bits.",
           """
class Solution:
    def reverseBits(self, n: int) -> int:
        n = ((n >> 16) | (n << 16)) & 0xFFFFFFFF
        n = (((n & 0xFF00FF00) >> 8) | ((n & 0x00FF00FF) << 8))
        n = (((n & 0xF0F0F0F0) >> 4) | ((n & 0x0F0F0F0F) << 4))
        n = (((n & 0xCCCCCCCC) >> 2) | ((n & 0x33333333) << 2))
        n = (((n & 0xAAAAAAAA) >> 1) | ((n & 0x55555555) << 1))
        return n
""")],
      edges=[[0], [1], [2], [2 ** 32 - 1], [2 ** 31], [43261596], [4294967293], [255], [65536], [0xF0F0F0F0]]))


# ============================================================ 268 Missing Number
def missing_oracle(nums):
    return (set(range(len(nums) + 1)) - set(nums)).pop()


def missing_gen(rng):
    n = rng.choice([rng.randint(1, 8), rng.randint(8, 60)])
    vals = list(range(n + 1))
    vals.remove(rng.randint(0, n))
    rng.shuffle(vals)
    return [vals]


add(P(268, "missing-number", "Missing Number", "Easy", ["array", "math", "bit-manipulation", "hash-table"],
      "missingNumber", "nums: list[int]", "int", ["nums"],
      ["<code>nums</code> contains <code>n</code> different integers, all taken from the range 0 to n inclusive (that range has n + 1 values). Exactly one value of the range is absent. Return it."],
      [E(args=[[3, 0, 1]], expected=2, why="n = 3, so the range is 0..3 and 2 is absent."),
       E(args=[[0, 1]], expected=2, why="The range is 0..2, and 2 is absent.")],
      ["n == nums.length", "1 <= n <= 10^4", "0 <= nums[i] <= n", "All values are distinct."],
      ["The expected sum of 0..n is known without looking at the array.",
       "The missing number is n(n+1)/2 minus the sum of the array.",
       "Alternatively XOR all indices 0..n with all values: pairs cancel and only the missing number remains."],
      missing_oracle, missing_gen,
      [sol("Gauss sum difference", "O(n)", "O(1)", "Subtract the array sum from n(n+1)/2.",
           """
class Solution:
    def missingNumber(self, nums: list[int]) -> int:
        n = len(nums)
        return n * (n + 1) // 2 - sum(nums)
"""),
       sol("XOR of indices and values", "O(n)", "O(1)",
           "x ^ x = 0, so XOR-ing every number in 0..n with every array element leaves the one number that appears only once.",
           """
class Solution:
    def missingNumber(self, nums: list[int]) -> int:
        result = len(nums)
        for i, x in enumerate(nums):
            result ^= i ^ x
        return result
""")],
      edges=[[[0]], [[1]], [[1, 0]], [[0, 2]], [[2, 0, 1]], [[1, 2, 3, 4, 5]], [[0, 1, 2, 3, 4, 5, 6, 7, 8]], [[9, 6, 4, 2, 3, 5, 7, 0, 1]], [[8, 7, 6, 5, 4, 3, 2, 1, 0, 10, 9]][:1]]))


# ============================================================ 371 Sum of Two Integers
def sum2_oracle(a, b):
    return a + b


def sum2_gen(rng):
    return [rng.randint(-1000, 1000), rng.randint(-1000, 1000)]


add(P(371, "sum-of-two-integers", "Sum of Two Integers", "Medium", ["math", "bit-manipulation"],
      "getSum", "a: int, b: int", "int", ["a", "b"],
      ["Return <code>a + b</code> without using the operators <code>+</code> and <code>-</code>. (Bitwise operators are fine.)"],
      [E(args=[3, 4], expected=7),
       E(args=[-5, 2], expected=-3)],
      ["-1000 <= a, b <= 1000"],
      ["Adding two bits: the sum bit is XOR, and the carry is AND shifted left by one.",
       "So a + b = (a ^ b) + ((a & b) << 1). Repeat with the new pair until the carry is 0.",
       "Python integers are unbounded, so mask to 32 bits during the loop and convert back to a negative number at the end if bit 31 is set."],
      sum2_oracle, sum2_gen,
      [sol("XOR / carry loop with 32-bit mask", "O(1)", "O(1)",
           "Repeat: partial = a ^ b, carry = (a & b) << 1, until carry vanishes. A 32-bit mask emulates two's complement; if the final value has bit 31 set it represents a negative number.",
           """
class Solution:
    def getSum(self, a: int, b: int) -> int:
        mask = 0xFFFFFFFF
        a &= mask
        b &= mask
        while b:
            a, b = (a ^ b) & mask, ((a & b) << 1) & mask
        return a if a <= 0x7FFFFFFF else ~(a ^ mask)
"""),
       sol("Explicit full adder per bit", "O(32)", "O(1)",
           "Go through the 32 bit positions, adding the two bits and the carry in with XOR and majority logic, building the result bit by bit. Interpret bit 31 as the sign.",
           """
class Solution:
    def getSum(self, a: int, b: int) -> int:
        result = 0
        carry = 0
        for k in range(32):
            x = (a >> k) & 1
            y = (b >> k) & 1
            result |= (x ^ y ^ carry) << k
            carry = (x & y) | (x & carry) | (y & carry)
        if result >> 31:
            result = ~(result ^ 0xFFFFFFFF)
        return result
""")],
      edges=[[0, 0], [1, 1], [-1, 1], [-1, -1], [1000, 1000], [-1000, -1000], [1000, -1000], [0, -7], [123, 0], [-1, 0]]))


# ============================================================ 7 Reverse Integer
def revint_oracle(x):
    sign = -1 if x < 0 else 1
    r = sign * int(str(abs(x))[::-1])
    return r if -2 ** 31 <= r <= 2 ** 31 - 1 else 0


def revint_gen(rng):
    n = rng.choice([rng.randint(1, 4), rng.randint(5, 9), rng.randint(9, 10), 10])
    x = rng.randint(10 ** (n - 1), 10 ** n - 1)
    if rng.random() < .25:
        x = x // 10 ** rng.randint(0, 2) * 10 ** rng.randint(0, 2)
    x = max(-2 ** 31, min(2 ** 31 - 1, x))
    return [-x if rng.random() < .4 else x]


add(P(7, "reverse-integer", "Reverse Integer", "Medium", ["math"],
      "reverse", "x: int", "int", ["x"],
      ["Reverse the decimal digits of the signed integer <code>x</code>, keeping its sign. If the reversed value does not fit in a signed 32-bit integer (below -2^31 or above 2^31 - 1), return 0 instead.",
       "Pretend your environment cannot store 64-bit integers."],
      [E(args=[1234], expected=4321),
       E(args=[-560], expected=-65, why="Trailing zeros disappear: 560 reversed is 065 = 65.")],
      ["-2^31 <= x <= 2^31 - 1"],
      ["Peel off digits with x % 10 and x // 10, and append them to a result with result * 10 + digit.",
       "Handle the sign by working with abs(x) and restoring it at the end (careful with how % and // treat negatives).",
       "Check the range of the result before returning it; 1534236469 reversed is 9646324351, which overflows."],
      revint_oracle, revint_gen,
      [sol("Digit popping", "O(log x)", "O(1)",
           "Work on abs(x): repeatedly move its last digit onto the end of the result. Restore the sign, and return 0 when the value leaves the 32-bit range.",
           """
class Solution:
    def reverse(self, x: int) -> int:
        sign = -1 if x < 0 else 1
        x = abs(x)
        result = 0
        while x:
            x, d = divmod(x, 10)
            result = result * 10 + d
        result *= sign
        if result < -2 ** 31 or result > 2 ** 31 - 1:
            return 0
        return result
"""),
       sol("String reversal", "O(log x)", "O(log x)",
           "Reverse the digits of abs(x) as text, convert back, re-apply the sign, and range-check.",
           """
class Solution:
    def reverse(self, x: int) -> int:
        r = int(str(abs(x))[::-1])
        if x < 0:
            r = -r
        return r if -2 ** 31 <= r <= 2 ** 31 - 1 else 0
""")],
      edges=[[0], [7], [-7], [10], [120], [-120], [1534236469], [-1534236469], [2147483647], [-2147483648], [1463847412], [1000000003]]))


# ============================================================ 746 Min Cost Climbing Stairs
def stairs_cost_oracle(cost):
    n = len(cost)

    def brute(i):  # cheapest way to finish when standing on step i (not yet paid), unmemoised for short inputs
        if i >= n:
            return 0
        return cost[i] + min(brute(i + 1), brute(i + 2))

    if n <= 16:
        return min(brute(0), brute(1))

    @lru_cache(None)
    def memo(i):
        if i >= n:
            return 0
        return cost[i] + min(memo(i + 1), memo(i + 2))

    return min(memo(0), memo(1))


def stairs_cost_gen(rng):
    n = rng.choice([rng.randint(2, 8), rng.randint(5, 14), rng.randint(15, 50)])
    return [rl(rng, n, 0, rng.choice([5, 20, 999]))]


add(P(746, "min-cost-climbing-stairs", "Min Cost Climbing Stairs", "Easy", ["array", "dynamic-programming"],
      "minCostClimbingStairs", "cost: list[int]", "int", ["cost"],
      ["Step <code>i</code> of a staircase has a toll of <code>cost[i]</code>, paid whenever you leave that step, climbing either one or two steps. You may begin on step 0 or on step 1 for free (the toll is only due when you move on from it).",
       "The top of the stairs is one position past the last step. Return the least total toll needed to get there."],
      [E(args=[[4, 9, 3]], expected=7, why="Start on step 0: pay 4, jump to step 2, pay 3, step to the top. Total 7."),
       E(args=[[2, 2, 9, 2, 2, 2]], expected=6, why="Pay 2 at steps 0, 1... a cheaper plan: steps 1, 3, 5 cost 2 + 2 + 2 = 6.")],
      ["2 <= cost.length <= 1000", "0 <= cost[i] <= 999"],
      ["To stand on step i you came from i-1 or i-2 and paid that step's toll.",
       "Let best[i] be the cheapest cost to arrive at position i (best[0] = best[1] = 0). Then best[i] = min(best[i-1] + cost[i-1], best[i-2] + cost[i-2]).",
       "The answer is best[n], and only the last two values are needed."],
      stairs_cost_oracle, stairs_cost_gen,
      [sol("Bottom-up, two variables", "O(n)", "O(1)",
           "Keep the cheapest cost to reach the previous two positions. Reaching the next position means paying the toll of one of them.",
           """
class Solution:
    def minCostClimbingStairs(self, cost: list[int]) -> int:
        two_back, one_back = 0, 0
        for i in range(2, len(cost) + 1):
            two_back, one_back = one_back, min(one_back + cost[i - 1], two_back + cost[i - 2])
        return one_back
"""),
       sol("Top-down memo", "O(n)", "O(n)",
           "go(i) is the cheapest way to finish from step i (toll not yet paid): pay cost[i], then take the cheaper of the next two options. Start from step 0 or 1.",
           """
class Solution:
    def minCostClimbingStairs(self, cost: list[int]) -> int:
        n = len(cost)
        memo = {}

        def go(i):
            if i >= n:
                return 0
            if i not in memo:
                memo[i] = cost[i] + min(go(i + 1), go(i + 2))
            return memo[i]

        return min(go(0), go(1))
""")],
      edges=[[[0, 0]], [[5, 1]], [[1, 100]], [[1, 100, 1]], [[10, 15, 20]], [[1, 100, 1, 1, 1, 100, 1, 1, 100, 1]], [[0, 0, 0, 0]], [[999] * 20],
             [[3, 2, 1]]]))


# ============================================================ 64 Minimum Path Sum
def minpath_oracle(grid):
    m, n = len(grid), len(grid[0])
    dist = {(0, 0): grid[0][0]}
    heap = [(grid[0][0], 0, 0)]
    while heap:  # Dijkstra over the grid graph, moves right or down only
        d, r, c = heappop(heap)
        if d > dist[(r, c)]:
            continue
        if (r, c) == (m - 1, n - 1):
            return d
        for nr, nc in ((r + 1, c), (r, c + 1)):
            if nr < m and nc < n and d + grid[nr][nc] < dist.get((nr, nc), 10 ** 18):
                dist[(nr, nc)] = d + grid[nr][nc]
                heappush(heap, (dist[(nr, nc)], nr, nc))


def minpath_gen(rng):
    m, n = rng.randint(1, 7), rng.randint(1, 7)
    hi = rng.choice([3, 9, 100])
    return [[rl(rng, n, 0, hi) for _ in range(m)]]


add(P(64, "minimum-path-sum", "Minimum Path Sum", "Medium", ["array", "dynamic-programming", "matrix"],
      "minPathSum", "grid: list[list[int]]", "int", ["grid"],
      ["<code>grid</code> is an <code>m x n</code> board of non-negative numbers. Walk from the top-left cell to the bottom-right cell, moving only right or down, adding up the number in every cell you step on (including both ends).",
       "Return the smallest possible total."],
      [E(args=[[[1, 3, 1], [1, 5, 1], [4, 2, 1]]], expected=7, why="Path 1 -> 3 -> 1 -> 1 -> 1."),
       E(args=[[[2, 1], [1, 4]]], expected=7, why="Either route costs 2 + 1 + 4 = 7.")],
      ["m == grid.length", "n == grid[i].length", "1 <= m, n <= 200", "0 <= grid[i][j] <= 200"],
      ["Each cell can only be entered from above or from the left.",
       "cost[r][c] = grid[r][c] + min(cost[r-1][c], cost[r][c-1]). The first row and column have only one possible predecessor.",
       "Update the grid in place, or keep a single row, to save memory."],
      minpath_oracle, minpath_gen,
      [sol("DP table in place", "O(m * n)", "O(1)",
           "Overwrite each cell with the cheapest cost to reach it: its own value plus the smaller of the cell above and the cell to the left.",
           """
class Solution:
    def minPathSum(self, grid: list[list[int]]) -> int:
        m, n = len(grid), len(grid[0])
        g = [row[:] for row in grid]
        for r in range(m):
            for c in range(n):
                if r == 0 and c == 0:
                    continue
                up = g[r - 1][c] if r else float('inf')
                left = g[r][c - 1] if c else float('inf')
                g[r][c] += min(up, left)
        return g[m - 1][n - 1]
"""),
       sol("Single rolling row", "O(m * n)", "O(n)",
           "Keep one array with the best costs for the current row. Entry c becomes grid value plus the smaller of itself (from above) and the entry to its left.",
           """
class Solution:
    def minPathSum(self, grid: list[list[int]]) -> int:
        n = len(grid[0])
        row = [float('inf')] * n
        row[0] = 0
        for r in range(len(grid)):
            row[0] += grid[r][0]
            for c in range(1, n):
                row[c] = grid[r][c] + min(row[c], row[c - 1])
        return row[-1]
""")],
      edges=[[[[0]]], [[[7]]], [[[1, 2, 3]]], [[[1], [2], [3]]], [[[0, 0], [0, 0]]], [[[5, 1], [1, 5]]], [[[1, 2, 5], [3, 2, 1]]],
             [[[9, 1, 4, 8]]], [[[200] * 6] * 6]]))


# ============================================================ 221 Maximal Square
def maxsq_oracle(matrix):
    m, n = len(matrix), len(matrix[0])
    best = 0
    for r in range(m):  # check every top-left corner and every side length directly
        for c in range(n):
            side = 1
            while r + side <= m and c + side <= n:
                if all(matrix[i][j] == "1" for i in range(r, r + side) for j in range(c, c + side)):
                    best = max(best, side)
                    side += 1
                else:
                    break
    return best * best


def maxsq_gen(rng):
    m, n = rng.randint(1, 8), rng.randint(1, 8)
    p = rng.choice([0.4, 0.7, 0.9])
    return [[["1" if rng.random() < p else "0" for _ in range(n)] for _ in range(m)]]


add(P(221, "maximal-square", "Maximal Square", "Medium", ["array", "dynamic-programming", "matrix"],
      "maximalSquare", "matrix: list[list[str]]", "int", ["matrix"],
      ["<code>matrix</code> is a grid of the characters <code>\"0\"</code> and <code>\"1\"</code>. Find the largest square made up only of <code>\"1\"</code> cells and return its <b>area</b>."],
      [E(args=[[["1", "1", "0"], ["1", "1", "1"], ["0", "1", "1"]]], expected=4, why="The top-left 2 x 2 block of ones."),
       E(args=[[["0", "1"], ["0", "0"]]], expected=1)],
      ["m == matrix.length", "n == matrix[i].length", "1 <= m, n <= 300", "matrix[i][j] is \"0\" or \"1\"."],
      ["A cell can be the bottom-right corner of a square only if it is a \"1\".",
       "Let side[r][c] be the biggest all-ones square ending at (r, c). It is limited by its three neighbours: up, left and up-left.",
       "side[r][c] = 1 + min(side[r-1][c], side[r][c-1], side[r-1][c-1]) when the cell is \"1\", else 0. The answer is the max side squared."],
      maxsq_oracle, maxsq_gen,
      [sol("DP on largest square ending at a cell", "O(m * n)", "O(m * n)",
           "side[r][c] is 0 for a '0' cell and otherwise 1 plus the minimum of the three neighbours above, left and diagonal. Track the maximum side.",
           """
class Solution:
    def maximalSquare(self, matrix: list[list[str]]) -> int:
        m, n = len(matrix), len(matrix[0])
        side = [[0] * (n + 1) for _ in range(m + 1)]
        best = 0
        for r in range(1, m + 1):
            for c in range(1, n + 1):
                if matrix[r - 1][c - 1] == "1":
                    side[r][c] = 1 + min(side[r - 1][c], side[r][c - 1], side[r - 1][c - 1])
                    best = max(best, side[r][c])
        return best * best
"""),
       sol("2D prefix sums and checking sizes", "O(m * n * min(m, n))", "O(m * n)",
           "Build prefix sums of ones. For every top-left corner, grow the side while the block sum equals side * side. Simpler to reason about, but slower.",
           """
class Solution:
    def maximalSquare(self, matrix: list[list[str]]) -> int:
        m, n = len(matrix), len(matrix[0])
        pre = [[0] * (n + 1) for _ in range(m + 1)]
        for r in range(m):
            for c in range(n):
                pre[r + 1][c + 1] = pre[r][c + 1] + pre[r + 1][c] - pre[r][c] + (matrix[r][c] == "1")
        best = 0
        for r in range(m):
            for c in range(n):
                side = best + 1
                while r + side <= m and c + side <= n:
                    total = pre[r + side][c + side] - pre[r][c + side] - pre[r + side][c] + pre[r][c]
                    if total == side * side:
                        best = side
                        side += 1
                    else:
                        break
        return best * best
""")],
      edges=[[[["0"]]], [[["1"]]], [[["1", "1", "1"]]], [[["1"], ["1"], ["1"]]], [[["0", "0"], ["0", "0"]]], [[["1", "1"], ["1", "1"]]],
             [[["1", "0", "1", "0", "0"], ["1", "0", "1", "1", "1"], ["1", "1", "1", "1", "1"], ["1", "0", "0", "1", "0"]]],
             [[["1"] * 6] * 6], [[["1", "1", "1"], ["1", "0", "1"], ["1", "1", "1"]]]]))


# ============================================================ 122 Best Time to Buy and Sell Stock II
def stock2_oracle(prices):
    n = len(prices)

    def brute(i, holding):  # try every legal buy / sell / wait sequence
        if i == n:
            return 0
        best = brute(i + 1, holding)
        if holding:
            best = max(best, prices[i] + brute(i + 1, False))
        else:
            best = max(best, -prices[i] + brute(i + 1, True))
        return best

    if n <= 14:
        return brute(0, False)

    @lru_cache(None)
    def memo(i, holding):
        if i == n:
            return 0
        best = memo(i + 1, holding)
        best = max(best, prices[i] + memo(i + 1, False)) if holding else max(best, -prices[i] + memo(i + 1, True))
        return best

    return memo(0, False)


def stock2_gen(rng):
    n = rng.choice([rng.randint(1, 8), rng.randint(5, 14), rng.randint(15, 40)])
    return [rl(rng, n, 0, rng.choice([5, 20, 10000]))]


add(P(122, "best-time-to-buy-and-sell-stock-ii", "Best Time to Buy and Sell Stock II", "Medium", ["array", "dynamic-programming", "greedy"],
      "maxProfit", "prices: list[int]", "int", ["prices"],
      ["<code>prices[i]</code> is a stock's price on day <code>i</code>. You may buy and sell as many times as you like, but you can hold at most one share, so you must sell before you buy again (selling and buying on the same day is allowed).",
       "Return the largest profit you can make in total."],
      [E(args=[[2, 5, 1, 4]], expected=6, why="Buy at 2, sell at 5 (+3); buy at 1, sell at 4 (+3)."),
       E(args=[[9, 7, 4, 2]], expected=0, why="Prices only fall, so never trade.")],
      ["1 <= prices.length <= 3 * 10^4", "0 <= prices[i] <= 10^4"],
      ["Because you may trade every day, a long rise is the same as the sum of its day-to-day rises.",
       "So you can collect every single upward step: whenever prices[i] > prices[i-1], gain the difference.",
       "Sum all positive differences between consecutive days."],
      stock2_oracle, stock2_gen,
      [sol("Sum of positive daily gains", "O(n)", "O(1)",
           "Any profitable climb from a valley to a peak equals the sum of the daily increases along the way, so add every positive day-to-day difference.",
           """
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        return sum(max(0, prices[i] - prices[i - 1]) for i in range(1, len(prices)))
"""),
       sol("Two-state DP (hold / free)", "O(n)", "O(1)",
           "Keep the best profit when holding a share and when not. Each day either buy (from free), sell (from hold), or do nothing.",
           """
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        free, hold = 0, float('-inf')
        for p in prices:
            free, hold = max(free, hold + p), max(hold, free - p)
        return free
""")],
      edges=[[[5]], [[1, 2]], [[2, 1]], [[1, 2, 3, 4, 5]], [[5, 4, 3, 2, 1]], [[7, 1, 5, 3, 6, 4]], [[3, 3, 3]], [[0, 10000, 0, 10000]], [[1, 5, 2, 8, 3, 9]]]))


# ============================================================ 977 Squares of a Sorted Array
def sqsorted_oracle(nums):
    return sorted(x * x for x in nums)


def sqsorted_gen(rng):
    n = rng.choice([rng.randint(1, 5), rng.randint(5, 14), rng.randint(15, 40)])
    hi = rng.choice([3, 10, 10000])
    return [sorted(rl(rng, n, -hi, hi))]


add(P(977, "squares-of-a-sorted-array", "Squares of a Sorted Array", "Easy", ["array", "two-pointers", "sorting"],
      "sortedSquares", "nums: list[int]", "list[int]", ["nums"],
      ["<code>nums</code> is sorted in non-decreasing order and may contain negative numbers. Return a new list of the squares of its elements, also sorted in non-decreasing order.",
       "Sorting the squares is simple; try to do it in linear time using the fact that the input is already ordered."],
      [E(args=[[-3, -1, 0, 2]], expected=[0, 1, 4, 9]),
       E(args=[[1, 2, 3]], expected=[1, 4, 9])],
      ["1 <= nums.length <= 10^4", "-10^4 <= nums[i] <= 10^4", "nums is sorted in non-decreasing order."],
      ["The squares are not sorted because large negatives become large positives. But the largest square is always at one of the two ends.",
       "Use two pointers at the left and right ends and compare absolute values.",
       "Fill the output from the back: put the larger square in the last free slot and move that pointer inwards."],
      sqsorted_oracle, sqsorted_gen,
      [sol("Two pointers, fill from the end", "O(n)", "O(n)",
           "Compare |nums[left]| and |nums[right]|. The larger one gives the next-largest square, written at the end of the result; move that pointer inward.",
           """
class Solution:
    def sortedSquares(self, nums: list[int]) -> list[int]:
        n = len(nums)
        result = [0] * n
        left, right = 0, n - 1
        for pos in range(n - 1, -1, -1):
            if abs(nums[left]) > abs(nums[right]):
                result[pos] = nums[left] ** 2
                left += 1
            else:
                result[pos] = nums[right] ** 2
                right -= 1
        return result
"""),
       sol("Square and sort", "O(n log n)", "O(n)",
           "Square every element and sort the new list. Easy and fast in practice, but it ignores the existing order.",
           """
class Solution:
    def sortedSquares(self, nums: list[int]) -> list[int]:
        return sorted(x * x for x in nums)
""")],
      edges=[[[0]], [[-5]], [[-2, -2]], [[-4, -1, 0, 3, 10]], [[-7, -3, 2, 3, 11]], [[-5, -4, -3, -2, -1]], [[0, 0, 0]], [[-10000, 10000]], [[-1, 0, 1]]]))


if __name__ == "__main__":
    import sys
    only = sys.argv[1:]
    slugs = [s["slug"] for s in PROBLEMS]
    assert len(slugs) == len(set(slugs)), "duplicate slugs in pack D"
    for spec in PROBLEMS:
        if only and not any(o in spec["slug"] for o in only):
            continue
        print("%-55s %3d tests" % (spec["slug"], write_problem(spec)))
    print("pack D: %d problems" % len(PROBLEMS))
