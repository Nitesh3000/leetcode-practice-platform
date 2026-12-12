"""Seed pack H8: strings, math and bits, greedy and monotonic stacks, sliding window and binary search on the answer."""
import itertools
from collections import Counter

from seedlib import E, sol
from seed_packH1 import mk

MOD = 10 ** 9 + 7


def rs(rng, n, alpha):
    return "".join(rng.choice(alpha) for _ in range(n))


# ------------------------------------------------------------ 28 Find the Index of the First Occurrence in a String
def o28(h, n):
    for i in range(len(h) - len(n) + 1):
        if h[i:i + len(n)] == n:
            return i
    return -1


def g28(rng):
    h = rs(rng, rng.randint(1, 14), "ab")
    if rng.random() < 0.5 and len(h) > 1:
        i = rng.randrange(len(h))
        n = h[i:i + rng.randint(1, 4)]
    else:
        n = rs(rng, rng.randint(1, 4), "ab")
    return [h, n]


P28 = mk(28, "find-the-index-of-the-first-occurrence-in-a-string", "Find the Index of the First Occurrence in a String", "Easy", ["string", "two-pointers", "string-matching"],
         "strStr", ["haystack", "needle"], "haystack: str, needle: str) -> int",
         desc=["Given two strings <code>haystack</code> and <code>needle</code>, return the smallest index at which <code>needle</code> occurs inside <code>haystack</code> as a contiguous substring, or <code>-1</code> if it never occurs.",
               "Try to solve it without a ready-made search method, for example with the Knuth-Morris-Pratt idea."],
         examples=[E(args=["sadbutsad", "sad"], expected=0, why="The first match starts at index 0."), E(args=["leetcode", "leeto"], expected=-1)],
         constraints=["1 <= haystack.length, needle.length <= 10^4", "Both strings consist of lowercase English letters"],
         hints=["The simplest method compares needle with every window of haystack.", "That can take O(n * m). To do better, avoid re-reading characters after a mismatch.",
                "KMP precomputes for each prefix of needle the length of its longest proper prefix that is also a suffix; on a mismatch you jump back by that amount."],
         edges=[["a", "a"], ["a", "b"], ["abc", "abcd"], ["aaaaa", "aab"], ["mississippi", "issip"], ["abab", "ab"]],
         oracle=o28, gen=g28, n_random=24,
         solutions=[
             sol("Knuth-Morris-Pratt", "O(n + m)", "O(m)", "Build the failure table of the needle, then scan the haystack once, never moving backwards in it.", """
class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        m = len(needle)
        fail = [0] * m
        k = 0
        for i in range(1, m):
            while k and needle[i] != needle[k]:
                k = fail[k - 1]
            if needle[i] == needle[k]:
                k += 1
            fail[i] = k
        k = 0
        for i, ch in enumerate(haystack):
            while k and ch != needle[k]:
                k = fail[k - 1]
            if ch == needle[k]:
                k += 1
            if k == m:
                return i - m + 1
        return -1
"""),
             sol("Compare every window", "O(n * m)", "O(1)", "Slide a window of the needle's length over the haystack and compare slices.", """
class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        m = len(needle)
        for i in range(len(haystack) - m + 1):
            if haystack[i:i + m] == needle:
                return i
        return -1
"""),
         ])


# ------------------------------------------------------------ 459 Repeated Substring Pattern
def o459(s):
    n = len(s)
    return any(s == s[:k] * (n // k) for k in range(1, n) if n % k == 0)


def g459(rng):
    if rng.random() < 0.5:
        return [rs(rng, rng.randint(1, 3), "ab") * rng.randint(2, 4)]
    s = rs(rng, rng.randint(1, 9), "ab")
    return [s]


P459 = mk(459, "repeated-substring-pattern", "Repeated Substring Pattern", "Easy", ["string", "string-matching"], "repeatedSubstringPattern", ["s"], "s: str) -> bool",
          desc=["Decide whether a string can be built by taking one of its own substrings and writing it two or more times in a row. For example <code>abab</code> is <code>ab</code> twice, while <code>aba</code> is not a repetition of anything shorter.",
                "Return <code>True</code> if such a substring exists, otherwise <code>False</code>."],
          examples=[E(args=["abab"], expected=True, why="'ab' repeated twice."), E(args=["aba"], expected=False), E(args=["abcabcabcabc"], expected=True, why="'abc' four times, or 'abcabc' twice.")],
          constraints=["1 <= s.length <= 10^4", "s consists of lowercase English letters"],
          hints=["The repeating block must have a length that divides len(s) and is smaller than len(s).", "For each such length k test whether s equals s[:k] repeated len(s)/k times.",
                 "Neat trick: s is a repetition exactly when s occurs inside (s + s) with the first and last characters removed."],
          edges=[["a"], ["aa"], ["ab"], ["aaaa"], ["abaababaab"], ["abcabcabc"], ["abac"]],
          oracle=o459, gen=g459, n_random=26,
          solutions=[
              sol("Try every divisor length", "O(n * d(n))", "O(n)", "Test each proper divisor k of n as the block length.", """
class Solution:
    def repeatedSubstringPattern(self, s: str) -> bool:
        n = len(s)
        for k in range(1, n // 2 + 1):
            if n % k == 0 and s[:k] * (n // k) == s:
                return True
        return False
"""),
              sol("Search inside the doubled string", "O(n)", "O(n)", "If s is a repetition, rotating it by the block length gives s again, so s appears in s + s at a non-trivial position.", """
class Solution:
    def repeatedSubstringPattern(self, s: str) -> bool:
        return s in (s + s)[1:-1]
"""),
          ])


# ------------------------------------------------------------ 214 Shortest Palindrome
def o214(s):
    # brute force: try prepending the reverse of the last j characters for increasing j
    n = len(s)
    for j in range(n + 1):
        cand = s[::-1][:j] if False else s[n - j:][::-1] + s
        if cand == cand[::-1]:
            return cand


def g214(rng):
    if rng.random() < 0.3:
        h = rs(rng, rng.randint(1, 4), "ab")
        return [h + h[::-1][rng.randint(0, 1):] + rs(rng, rng.randint(0, 3), "ab")]
    return [rs(rng, rng.randint(1, 9), "ab")]


P214 = mk(214, "shortest-palindrome", "Shortest Palindrome", "Hard", ["string", "string-matching", "rolling-hash"], "shortestPalindrome", ["s"], "s: str) -> str",
          desc=["You may add characters <b>only in front</b> of a string <code>s</code>. Return the shortest palindrome you can obtain this way.",
                "A palindrome reads the same forwards and backwards. Adding nothing is allowed when <code>s</code> is already a palindrome."],
          examples=[E(args=["aacecaaa"], expected="aaacecaaa"), E(args=["abcd"], expected="dcbabcd", why="Prepend the reverse of 'bcd'.")],
          constraints=["0 <= s.length <= 5 * 10^4", "s consists of lowercase English letters"],
          hints=["Whatever you add in front must mirror the end of s. Find the longest prefix of s that is already a palindrome.",
                 "If that prefix has length p, prepend the reverse of s[p:].", "Finding p fast: compute the prefix function (KMP failure table) of s + '#' + reverse(s); its last value is p."],
          edges=[[""], ["a"], ["aa"], ["ab"], ["abb"], ["aba"], ["abcba"], ["aabba"]],
          oracle=o214, gen=g214, n_random=26,
          solutions=[
              sol("KMP on s + '#' + reverse(s)", "O(n)", "O(n)", "The last value of the failure table is the length of the longest palindromic prefix.", """
class Solution:
    def shortestPalindrome(self, s: str) -> str:
        t = s + '#' + s[::-1]
        fail = [0] * len(t)
        k = 0
        for i in range(1, len(t)):
            while k and t[i] != t[k]:
                k = fail[k - 1]
            if t[i] == t[k]:
                k += 1
            fail[i] = k
        return s[fail[-1]:][::-1] + s
"""),
              sol("Longest palindromic prefix by checking", "O(n^2)", "O(n)", "Try prefix lengths from longest to shortest and test each for being a palindrome.", """
class Solution:
    def shortestPalindrome(self, s: str) -> str:
        for p in range(len(s), -1, -1):
            pre = s[:p]
            if pre == pre[::-1]:
                return s[p:][::-1] + s
        return s
"""),
          ])


# ------------------------------------------------------------ 316 Remove Duplicate Letters
def o316(s):
    n, best = len(s), None
    letters = set(s)
    for mask in range(1 << n):
        sub = [s[i] for i in range(n) if mask >> i & 1]
        if len(sub) == len(letters) and set(sub) == letters:
            t = "".join(sub)
            if best is None or t < best:
                best = t
    return best if best is not None else ""


def g316(rng):
    return [rs(rng, rng.randint(1, 11), rng.choice(["abc", "abcd", "ab", "bcad"]))]


P316 = mk(316, "remove-duplicate-letters", "Remove Duplicate Letters", "Medium", ["string", "stack", "greedy", "monotonic-stack"], "removeDuplicateLetters", ["s"], "s: str) -> str",
          desc=["Remove letters from <code>s</code> so that every distinct letter appears <b>exactly once</b>, keeping the remaining letters in their original relative order. Among all results, return the one that is smallest in dictionary order."],
          examples=[E(args=["bcabc"], expected="abc"), E(args=["cbacdcbc"], expected="acdb")],
          constraints=["1 <= s.length <= 10^4", "s consists of lowercase English letters"],
          hints=["Build the answer left to right and keep it as small as possible. A larger letter on top can be dropped if it will appear again later.",
                 "Record the last position of every letter. Use a stack and a set of letters already in the stack.",
                 "For each letter c not yet in the stack: while the stack's top is greater than c and that top occurs again later, pop it. Then push c."],
          edges=[["a"], ["aa"], ["ba"], ["abab"], ["cba"], ["abacb"], ["ecbacba"]],
          oracle=o316, gen=g316, n_random=26,
          solutions=[
              sol("Monotonic stack with last occurrences", "O(n)", "O(1)", "Keep the stack increasing where possible; pop a larger top only when it appears again later.", """
class Solution:
    def removeDuplicateLetters(self, s: str) -> str:
        last = {c: i for i, c in enumerate(s)}
        stack, seen = [], set()
        for i, c in enumerate(s):
            if c in seen:
                continue
            while stack and stack[-1] > c and last[stack[-1]] > i:
                seen.discard(stack.pop())
            stack.append(c)
            seen.add(c)
        return ''.join(stack)
"""),
              sol("Recursive smallest-letter choice", "O(26 * n)", "O(n)", "Pick the smallest letter whose suffix still contains every remaining letter; recurse on the rest of the string after removing that letter.", """
class Solution:
    def removeDuplicateLetters(self, s: str) -> str:
        if not s:
            return ''
        letters = set(s)
        for c in sorted(letters):
            i = s.index(c)
            if set(s[i:]) == letters:
                return c + self.removeDuplicateLetters(s[i + 1:].replace(c, ''))
        return ''
"""),
          ])


# ------------------------------------------------------------ 402 Remove K Digits
def o402(num, k):
    n = len(num)
    best = None
    for keep in itertools.combinations(range(n), n - k):
        v = int("".join(num[i] for i in keep)) if keep else 0
        if best is None or v < best:
            best = v
    return str(best)


def g402(rng):
    n = rng.randint(1, 9)
    return [rs(rng, n, rng.choice(["0123456789", "019", "0123"])).lstrip("0") or "0", 0][:1] + [0] if False else _g402(rng)


def _g402(rng):
    n = rng.randint(1, 9)
    num = str(rng.randint(1, 9)) + rs(rng, n - 1, rng.choice(["0123456789", "019", "0123"]))
    return [num, rng.randint(0, n)]


P402 = mk(402, "remove-k-digits", "Remove K Digits", "Medium", ["string", "stack", "greedy", "monotonic-stack"], "removeKdigits", ["num", "k"], "num: str, k: int) -> str",
          desc=["A non-negative integer is written as the string <code>num</code> without leading zeros. Delete exactly <code>k</code> digits so that the number that remains is as small as possible, and return it as a string.",
                "The result must not contain leading zeros (remove them), and if nothing is left or only zeros remain, return <code>\"0\"</code>."],
          examples=[E(args=["1432219", 3], expected="1219", why="Remove 4, 3 and 2."), E(args=["10200", 1], expected="200", why="Remove the 1; the leading zero then disappears."), E(args=["10", 2], expected="0")],
          constraints=["1 <= num.length <= 10^5", "0 <= k <= num.length", "num contains only digits and has no leading zero"],
          hints=["A digit that is larger than the digit right after it should be removed first: it makes the number smaller.",
                 "Scan left to right with a stack; while the top is bigger than the current digit and you can still delete, pop.", "At the end drop leftover deletions from the tail, strip leading zeros and handle the empty result."],
          edges=[["9", 1], ["9", 0], ["10", 1], ["112", 1], ["1234567", 3], ["7654321", 3], ["100", 1], ["1000", 2]],
          oracle=o402, gen=_g402, n_random=26,
          solutions=[
              sol("Monotonic stack", "O(n)", "O(n)", "Keep the stack of digits non-decreasing while deletions remain.", """
class Solution:
    def removeKdigits(self, num: str, k: int) -> str:
        stack = []
        for d in num:
            while k and stack and stack[-1] > d:
                stack.pop()
                k -= 1
            stack.append(d)
        if k:
            stack = stack[:-k]
        return ''.join(stack).lstrip('0') or '0'
"""),
              sol("Delete the first peak, k times", "O(n * k)", "O(n)", "Each round removes the first digit that is larger than its right neighbour (or the last digit if there is none).", """
class Solution:
    def removeKdigits(self, num: str, k: int) -> str:
        s = num
        for _ in range(k):
            i = 0
            while i + 1 < len(s) and s[i] <= s[i + 1]:
                i += 1
            s = s[:i] + s[i + 1:]
        return s.lstrip('0') or '0'
"""),
          ])


# ------------------------------------------------------------ 204 Count Primes
def o204(n):
    def prime(x):
        return x > 1 and all(x % d for d in range(2, int(x ** 0.5) + 1))
    return sum(1 for x in range(2, n) if prime(x))


P204 = mk(204, "count-primes", "Count Primes", "Medium", ["math", "number-theory", "sieve"], "countPrimes", ["n"], "n: int) -> int",
          desc=["Return the number of prime numbers that are <b>strictly less than</b> <code>n</code>."],
          examples=[E(args=[10], expected=4, why="2, 3, 5 and 7."), E(args=[0], expected=0), E(args=[1], expected=0)],
          constraints=["0 <= n <= 5 * 10^6"],
          hints=["Testing every number separately is too slow for large n.", "Use a Boolean array: start with all numbers from 2 assumed prime and cross out the multiples of each prime.",
                 "Start crossing at p * p and only loop p up to sqrt(n)."],
          edges=[[0], [1], [2], [3], [4], [5], [100], [499979]][:7] + [[100]],
          oracle=o204, gen=lambda rng: [rng.randint(0, 400)], n_random=30,
          solutions=[
              sol("Sieve of Eratosthenes", "O(n log log n)", "O(n)", "Cross out multiples of every prime up to sqrt(n); the survivors are primes.", """
class Solution:
    def countPrimes(self, n: int) -> int:
        if n < 3:
            return 0
        sieve = bytearray([1]) * n
        sieve[0] = sieve[1] = 0
        for p in range(2, int(n ** 0.5) + 1):
            if sieve[p]:
                sieve[p * p::p] = bytearray(len(range(p * p, n, p)))
        return sum(sieve)
"""),
              sol("Trial division by smaller primes", "O(n sqrt(n) / log n)", "O(pi(n))", "Keep the list of primes found so far and test each new number against primes up to its square root. Slower, fine for small n.", """
class Solution:
    def countPrimes(self, n: int) -> int:
        primes = []
        for x in range(2, n):
            if all(x % p for p in primes if p * p <= x):
                primes.append(x)
        return len(primes)
"""),
          ])


# ------------------------------------------------------------ 372 Super Pow
def o372(a, b):
    return pow(a, int("".join(map(str, b))), 1337)


def g372(rng):
    return [rng.randint(1, 3000), [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(rng.randint(0, 6))]]


P372 = mk(372, "super-pow", "Super Pow", "Medium", ["math", "divide-and-conquer", "modular-arithmetic"], "superPow", ["a", "b"], "a: int, b: list[int]) -> int",
          desc=["Compute <code>a</code> raised to a huge power, modulo 1337. The exponent is too large for a normal integer, so it is given as a list <code>b</code> of its decimal digits, most significant digit first (for example <code>[1, 0, 2]</code> means 102)."],
          examples=[E(args=[2, [3]], expected=8), E(args=[2, [1, 0]], expected=1024 % 1337), E(args=[1, [4, 3, 3, 8, 5, 2]], expected=1)],
          constraints=["1 <= a <= 2^31 - 1", "1 <= b.length <= 2000", "0 <= b[i] <= 9, and b has no leading zero"],
          hints=["Use a^(10x + d) = (a^x)^10 * a^d (mod 1337): process the digits one at a time.", "Raising to the 10th power and multiplying by a^d only needs small modular exponentiations.", "Always reduce a modulo 1337 first."],
          edges=[[1, [1]], [1337, [5]], [2, [1, 0, 0]], [7, [9, 9, 9]], [1336, [2]], [2, [1, 0, 2, 4]]],
          oracle=o372, gen=g372, n_random=26,
          solutions=[
              sol("Digit by digit", "O(len(b) log 10)", "O(1)", "Maintain r = a^(prefix of b). Appending digit d turns it into r^10 * a^d.", """
class Solution:
    def superPow(self, a: int, b: list[int]) -> int:
        MOD = 1337
        a %= MOD
        r = 1
        for d in b:
            r = pow(r, 10, MOD) * pow(a, d, MOD) % MOD
        return r
"""),
              sol("Peel off the last digit recursively", "O(len(b) log 10)", "O(len(b))", "a^b = (a^(b without last digit))^10 * a^(last digit).", """
class Solution:
    def superPow(self, a: int, b: list[int]) -> int:
        MOD = 1337
        if not b:
            return 1
        last = b.pop()
        return pow(self.superPow(a, b), 10, MOD) * pow(a, last, MOD) % MOD
"""),
          ])


# ------------------------------------------------------------ 137 Single Number II
def o137(nums):
    return [v for v, c in Counter(nums).items() if c == 1][0]


def g137(rng):
    vals = rng.sample(range(-20, 40), rng.randint(1, 4))
    nums = [vals[0]] + [v for v in vals[1:] for _ in range(3)]
    rng.shuffle(nums)
    return [nums]


P137 = mk(137, "single-number-ii", "Single Number II", "Medium", ["array", "bit-manipulation"], "singleNumber", ["nums"], "nums: list[int]) -> int",
          desc=["In an integer array every value appears exactly <b>three times</b> except one value that appears <b>once</b>. Return the value that appears once.",
                "A solution with linear time and constant extra space is expected."],
          examples=[E(args=[[2, 2, 3, 2]], expected=3), E(args=[[0, 1, 0, 1, 0, 1, 99]], expected=99)],
          constraints=["1 <= nums.length <= 3 * 10^4", "-2^31 <= nums[i] <= 2^31 - 1", "Exactly one element appears once, all others appear three times"],
          hints=["Count, for each bit position, how many numbers have that bit set. Bits of the triplets contribute multiples of 3.", "The bit counts modulo 3 are exactly the bits of the single number.",
                 "Negative numbers: use 32-bit arithmetic and convert back at the end, or track two accumulators (ones, twos) that implement a base-3 counter."],
          edges=[[[7]], [[-1, -1, -1, 5]], [[-3, 4, 4, 4]], [[1, 1, 1, 2, 2, 2, -9]], [[0, 0, 0, 6]]],
          oracle=o137, gen=g137, n_random=26,
          solutions=[
              sol("Bit counts modulo 3", "O(32 n)", "O(1)", "For every bit, the count of set bits modulo 3 is the bit of the answer; sign-extend at the end.", """
class Solution:
    def singleNumber(self, nums: list[int]) -> int:
        ans = 0
        for bit in range(32):
            cnt = sum((x >> bit) & 1 for x in nums)
            if cnt % 3:
                ans |= 1 << bit
        return ans - (1 << 32) if ans >= (1 << 31) else ans
"""),
              sol("Two accumulators (ones, twos)", "O(n)", "O(1)", "ones holds bits seen once (mod 3), twos holds bits seen twice; a third appearance clears both.", """
class Solution:
    def singleNumber(self, nums: list[int]) -> int:
        ones = twos = 0
        for x in nums:
            ones = (ones ^ x) & ~twos
            twos = (twos ^ x) & ~ones
        return ones - (1 << 32) if ones >= (1 << 31) else ones
"""),
          ])


# ------------------------------------------------------------ 260 Single Number III
def o260(nums):
    return sorted(v for v, c in Counter(nums).items() if c == 1)


def g260(rng):
    vals = rng.sample(range(-15, 30), rng.randint(2, 6))
    nums = list(vals[:2]) + [v for v in vals[2:] for _ in range(2)]
    rng.shuffle(nums)
    return [nums]


P260 = mk(260, "single-number-iii", "Single Number III", "Medium", ["array", "bit-manipulation"], "singleNumber", ["nums"], "nums: list[int]) -> list[int]",
          desc=["In an integer array exactly two values appear <b>once</b> and every other value appears <b>twice</b>. Return the two values that appear once, in any order.",
                "Linear time and constant extra space are expected."],
          examples=[E(args=[[1, 2, 1, 3, 2, 5]], expected=[3, 5], why="3 and 5 are the only values without a partner; [5, 3] is also accepted."), E(args=[[-1, 0]], expected=[-1, 0])],
          constraints=["2 <= nums.length <= 3 * 10^4", "-2^31 <= nums[i] <= 2^31 - 1", "Exactly two elements appear once, all others twice"],
          hints=["XOR of all numbers equals a ^ b, where a and b are the two answers. It is non-zero because a != b.", "Pick any set bit of a ^ b; a and b differ in that bit.",
                 "Split the numbers by that bit and XOR each group separately: pairs cancel inside each group, leaving a and b."],
          edges=[[[0, 1]], [[1, 1, 2, 3]], [[-5, 7, -5, 8, 9, 9]], [[4, 4, 6, 6, 1, 2]]],
          oracle=o260, gen=g260, n_random=26, compare="unordered",
          solutions=[
              sol("XOR and split on a differing bit", "O(n)", "O(1)", "XOR everything, isolate the lowest set bit of the result, and XOR the two groups separately.", """
class Solution:
    def singleNumber(self, nums: list[int]) -> list[int]:
        x = 0
        for v in nums:
            x ^= v
        low = x & -x
        a = b = 0
        for v in nums:
            if v & low:
                a ^= v
            else:
                b ^= v
        return [a, b]
"""),
              sol("Counting", "O(n)", "O(n)", "Count occurrences and return the values seen once.", """
from collections import Counter


class Solution:
    def singleNumber(self, nums: list[int]) -> list[int]:
        return [v for v, c in Counter(nums).items() if c == 1]
"""),
          ])


# ------------------------------------------------------------ 201 Bitwise AND of Numbers Range
def o201(left, right):
    r = left
    for x in range(left + 1, right + 1):
        r &= x
        if r == 0:
            break
    return r


def g201(rng):
    left = rng.randint(0, 3000)
    return [left, left + rng.choice([0, 1, 2, 5, 17, 100, 700])]


P201 = mk(201, "bitwise-and-of-numbers-range", "Bitwise AND of Numbers Range", "Medium", ["bit-manipulation"], "rangeBitwiseAnd", ["left", "right"], "left: int, right: int) -> int",
          desc=["Given two integers <code>left</code> and <code>right</code> with <code>left &lt;= right</code>, return the bitwise AND of every integer in the inclusive range <code>[left, right]</code>."],
          examples=[E(args=[5, 7], expected=4, why="5 & 6 & 7 = 4."), E(args=[0, 0], expected=0), E(args=[1, 2147483647], expected=0)],
          constraints=["0 <= left <= right <= 2^31 - 1"],
          hints=["Looping over the whole range is too slow for ranges as large as 2^31.", "A bit survives the AND only if it is 1 in every number of the range. Counting up flips low bits many times.",
                 "The answer is the common binary prefix of left and right, followed by zeros."],
          edges=[[0, 0], [5, 5], [5, 7], [8, 15], [8, 16], [0, 1], [1, 3], [2147483646, 2147483647]],
          oracle=o201, gen=g201, n_random=26,
          solutions=[
              sol("Shift out the differing suffix", "O(log n)", "O(1)", "Shift both numbers right until they are equal, then shift the common prefix back.", """
class Solution:
    def rangeBitwiseAnd(self, left: int, right: int) -> int:
        shift = 0
        while left != right:
            left >>= 1
            right >>= 1
            shift += 1
        return left << shift
"""),
              sol("Clear the lowest set bit of right", "O(log n)", "O(1)", "While right is larger than left, drop its lowest set bit; the result is the common prefix.", """
class Solution:
    def rangeBitwiseAnd(self, left: int, right: int) -> int:
        while right > left:
            right &= right - 1
        return right
"""),
          ])


# ------------------------------------------------------------ 166 Fraction to Recurring Decimal
def o166(num, den):
    from fractions import Fraction
    f = Fraction(num, den)
    sign = "-" if f < 0 else ""
    f = abs(f)
    ip = f.numerator // f.denominator
    r = f - ip
    if r == 0:
        return sign + str(ip)
    digits = []
    x = r
    for _ in range(300):
        x *= 10
        d = x.numerator // x.denominator
        digits.append(str(d))
        x -= d
    s = "".join(digits)
    # smallest pre-period a, then smallest period p, such that the tail of the digit string repeats
    for a in range(0, 100):
        for p in range(1, 100):
            if all(s[i] == s[i + p] for i in range(a, 200)):
                if p == 1 and s[a] == "0":
                    return sign + str(ip) + "." + s[:a]
                return sign + str(ip) + "." + s[:a] + "(" + s[a:a + p] + ")"
    raise AssertionError


def g166(rng):
    return [rng.randint(-60, 60), rng.choice([1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 15, 16, 17, 22, 25, 28, 30, 37, 41]) * rng.choice([1, 1, -1])]


P166 = mk(166, "fraction-to-recurring-decimal", "Fraction to Recurring Decimal", "Medium", ["math", "hash-table", "string"], "fractionToDecimal", ["numerator", "denominator"], "numerator: int, denominator: int) -> str",
          desc=["Write the fraction <code>numerator / denominator</code> as a decimal string. If the decimal part repeats forever, enclose the repeating digits in parentheses, for example <code>1/3</code> is <code>0.(3)</code> and <code>1/6</code> is <code>0.1(6)</code>.",
                "A whole result has no decimal point. A negative result starts with a minus sign. The tests have a unique shortest representation: use the shortest repeating block, started as early as possible."],
          examples=[E(args=[1, 2], expected="0.5"), E(args=[2, 1], expected="2"), E(args=[4, 333], expected="0.(012)"), E(args=[-1, 6], expected="-0.1(6)")],
          constraints=["-2^31 <= numerator, denominator <= 2^31 - 1", "denominator != 0", "The length of the answer is below 10^4"],
          hints=["Do long division. Every step the remainder times 10 gives the next digit.", "If the same remainder shows up twice, the digits between its two occurrences repeat.",
                 "Remember it with a dictionary remainder -> position in the output, then insert '(' there. Handle the sign separately and use absolute values."],
          edges=[[0, 5], [1, 3], [-50, 8], [7, -12], [1, 7], [-1, -3], [22, 7], [1, 90], [10, 5]],
          oracle=o166, gen=g166, n_random=26,
          solutions=[
              sol("Long division with a remainder map", "O(period)", "O(period)", "Store at which output index each remainder was first seen; a repeat marks where the parenthesis opens.", """
class Solution:
    def fractionToDecimal(self, numerator: int, denominator: int) -> str:
        if numerator == 0:
            return '0'
        sign = '-' if (numerator < 0) != (denominator < 0) else ''
        n, d = abs(numerator), abs(denominator)
        out = [sign + str(n // d)]
        r = n % d
        if r == 0:
            return out[0]
        out.append('.')
        seen = {}
        while r:
            if r in seen:
                out.insert(seen[r], '(')
                out.append(')')
                break
            seen[r] = len(out)
            r *= 10
            out.append(str(r // d))
            r %= d
        return ''.join(out)
"""),
              sol("Digits first, then find the cycle", "O(period)", "O(period)", "Generate the remainders until one repeats using a list, then slice the digits.", """
class Solution:
    def fractionToDecimal(self, numerator: int, denominator: int) -> str:
        sign = '-' if numerator * denominator < 0 else ''
        n, d = abs(numerator), abs(denominator)
        whole, r = divmod(n, d)
        if r == 0:
            return sign + str(whole) if whole or not sign else str(whole)
        digits, rems = [], []
        while r and r not in rems:
            rems.append(r)
            q, r = divmod(r * 10, d)
            digits.append(str(q))
        if r == 0:
            return sign + str(whole) + '.' + ''.join(digits)
        i = rems.index(r)
        return sign + str(whole) + '.' + ''.join(digits[:i]) + '(' + ''.join(digits[i:]) + ')'
"""),
          ])


# ------------------------------------------------------------ 738 Monotone Increasing Digits
def o738(n):
    while True:
        s = str(n)
        if all(s[i] <= s[i + 1] for i in range(len(s) - 1)):
            return n
        n -= 1


def g738(rng):
    return [rng.choice([rng.randint(0, 300), rng.randint(0, 5000), rng.randint(900, 3000)])]


P738 = mk(738, "monotone-increasing-digits", "Monotone Increasing Digits", "Medium", ["math", "greedy"], "monotoneIncreasingDigits", ["n"], "n: int) -> int",
          desc=["A non-negative integer has <i>monotone increasing digits</i> if, read from left to right, its digits never decrease (for example 1223 and 899 qualify; 321 and 100 do not).",
                "Given <code>n</code>, return the largest integer that is <b>at most</b> <code>n</code> and has monotone increasing digits."],
          examples=[E(args=[10], expected=9), E(args=[1234], expected=1234), E(args=[332], expected=299)],
          constraints=["0 <= n <= 10^9"],
          hints=["Counting down from n works but is far too slow for large n.", "Find the first position where a digit is larger than the next one. That digit must be lowered by 1, and everything after it becomes 9.",
                 "Lowering a digit can break the order with the digit before it; scan from right to left and remember the position from which all digits must become 9."],
          edges=[[0], [9], [10], [100], [101], [332], [1000000000], [123454321], [99999]],
          oracle=o738, gen=g738, n_random=30,
          solutions=[
              sol("Right-to-left greedy", "O(digits)", "O(digits)", "Walk from the right; when a digit is smaller than its left neighbour, decrement the neighbour and mark the cut-off after which all digits become 9.", """
class Solution:
    def monotoneIncreasingDigits(self, n: int) -> int:
        d = list(str(n))
        cut = len(d)
        for i in range(len(d) - 1, 0, -1):
            if d[i - 1] > d[i]:
                d[i - 1] = str(int(d[i - 1]) - 1)
                cut = i
        for i in range(cut, len(d)):
            d[i] = '9'
        return int(''.join(d))
"""),
              sol("Left-to-right with backtracking", "O(digits)", "O(digits)", "Find the first descent, step back over equal digits, lower that digit and fill the rest with nines.", """
class Solution:
    def monotoneIncreasingDigits(self, n: int) -> int:
        d = [int(c) for c in str(n)]
        i = 0
        while i + 1 < len(d) and d[i] <= d[i + 1]:
            i += 1
        if i + 1 == len(d):
            return n
        while i > 0 and d[i - 1] == d[i]:
            i -= 1
        d[i] -= 1
        for j in range(i + 1, len(d)):
            d[j] = 9
        return int(''.join(map(str, d)))
"""),
          ])


# ------------------------------------------------------------ 455 Assign Cookies
def o455(g, s):
    best = 0

    def go(i, used, got):
        nonlocal best
        best = max(best, got)
        if i == len(g):
            return
        go(i + 1, used, got)
        for j in range(len(s)):
            if not used >> j & 1 and s[j] >= g[i]:
                go(i + 1, used | 1 << j, got + 1)

    go(0, 0, 0)
    return best


def g455(rng):
    return [[rng.randint(1, 6) for _ in range(rng.randint(0, 6))], [rng.randint(1, 6) for _ in range(rng.randint(0, 6))]]


P455 = mk(455, "assign-cookies", "Assign Cookies", "Easy", ["array", "greedy", "sorting", "two-pointers"], "findContentChildren", ["g", "s"], "g: list[int], s: list[int]) -> int",
          desc=["Each child <code>i</code> has a <i>greed</i> <code>g[i]</code>: the minimum cookie size that satisfies them. Each cookie <code>j</code> has a size <code>s[j]</code>. A cookie can be given to at most one child, and each child gets at most one cookie; the child is content when the cookie size is at least their greed.",
                "Return the maximum number of content children."],
          examples=[E(args=[[1, 2, 3], [1, 1]], expected=1), E(args=[[1, 2], [1, 2, 3]], expected=2)],
          constraints=["0 <= g.length, s.length <= 3 * 10^4", "1 <= g[i], s[j] <= 2^31 - 1"],
          hints=["Satisfy the least greedy children first using the smallest cookie that works.", "Sort both lists.", "Use two pointers: if the current cookie satisfies the current child, count one and move both; otherwise move to the next cookie."],
          edges=[[[], []], [[1], []], [[], [3]], [[5], [4]], [[2, 2, 2], [2, 2, 2]], [[1, 5, 9], [10]], [[3, 1], [1, 3]]],
          oracle=o455, gen=g455, n_random=26,
          solutions=[
              sol("Sort and two pointers", "O(n log n + m log m)", "O(1)", "Match the smallest cookie that can satisfy the least greedy remaining child.", """
class Solution:
    def findContentChildren(self, g: list[int], s: list[int]) -> int:
        g = sorted(g)
        s = sorted(s)
        i = 0
        for cookie in s:
            if i < len(g) and cookie >= g[i]:
                i += 1
        return i
"""),
              sol("Greedy from the biggest", "O(n log n + m log m)", "O(1)", "Give the largest cookie to the greediest child it can satisfy; skip children that are too greedy.", """
class Solution:
    def findContentChildren(self, g: list[int], s: list[int]) -> int:
        g = sorted(g, reverse=True)
        s = sorted(s, reverse=True)
        j = count = 0
        for greed in g:
            if j < len(s) and s[j] >= greed:
                count += 1
                j += 1
        return count
"""),
          ])


# ------------------------------------------------------------ 678 Valid Parenthesis String
def o678(s):
    stars = [i for i, c in enumerate(s) if c == "*"]
    for combo in itertools.product("()_", repeat=len(stars)):
        t = list(s)
        for i, c in zip(stars, combo):
            t[i] = c
        bal, ok = 0, True
        for c in t:
            if c == "(":
                bal += 1
            elif c == ")":
                bal -= 1
                if bal < 0:
                    ok = False
                    break
        if ok and bal == 0:
            return True
    return False


def g678(rng):
    if rng.random() < 0.55:
        t, bal = [], 0
        for _ in range(rng.randint(1, 5)):
            if bal and rng.random() < 0.5:
                t.append(")")
                bal -= 1
            else:
                t.append("(")
                bal += 1
        t += [")"] * bal
        t = [rng.choice("*" + c * 2) for c in t]
        return ["".join(t)]
    return [rs(rng, rng.randint(1, 10), rng.choice(["()*", "(*", ")*", "()*()"]))]


P678 = mk(678, "valid-parenthesis-string", "Valid Parenthesis String", "Medium", ["string", "greedy", "dynamic-programming"], "checkValidString", ["s"], "s: str) -> bool",
          desc=["A string contains only the characters <code>(</code>, <code>)</code> and <code>*</code>. The star can stand for <code>(</code>, for <code>)</code> or for an empty string. Return <code>True</code> if the stars can be chosen so that the parentheses are balanced (every <code>(</code> is closed by a later <code>)</code> and nothing is closed that was not opened)."],
          examples=[E(args=["()"], expected=True), E(args=["(*)"], expected=True), E(args=["(*))"], expected=True), E(args=[")("], expected=False)],
          constraints=["1 <= s.length <= 100", "s contains only '(', ')' and '*'"],
          hints=["Track the set of possible open-bracket counts after each character. The set is always an interval [lo, hi].", "'(' adds 1 to both ends, ')' subtracts 1 from both, '*' does lo - 1 and hi + 1.",
                 "Keep lo at least 0. If hi becomes negative the string is invalid; at the end it must be possible to have lo == 0."],
          edges=[["*"], ["("], [")"], ["(*"], ["*)"], ["*("], [")*"], ["((*)"], ["(((*)"], ["**(("]],
          oracle=o678, gen=g678, n_random=30,
          solutions=[
              sol("Range of possible open counts", "O(n)", "O(1)", "Maintain the smallest and largest possible number of unmatched '('.", """
class Solution:
    def checkValidString(self, s: str) -> bool:
        lo = hi = 0
        for c in s:
            if c == '(':
                lo += 1
                hi += 1
            elif c == ')':
                lo -= 1
                hi -= 1
            else:
                lo -= 1
                hi += 1
            if hi < 0:
                return False
            lo = max(lo, 0)
        return lo == 0
"""),
              sol("Two stacks of positions", "O(n)", "O(n)", "Match each ')' with a '(' if possible, otherwise with a '*'; leftover '(' must be matched with a later '*'.", """
class Solution:
    def checkValidString(self, s: str) -> bool:
        opens, stars = [], []
        for i, c in enumerate(s):
            if c == '(':
                opens.append(i)
            elif c == '*':
                stars.append(i)
            else:
                if opens:
                    opens.pop()
                elif stars:
                    stars.pop()
                else:
                    return False
        while opens and stars:
            if opens.pop() > stars.pop():
                return False
        return not opens
"""),
          ])


# ------------------------------------------------------------ 881 Boats to Save People
def o881(people, limit):
    n = len(people)

    def go(rem):
        if not rem:
            return 0
        first, rest = rem[0], rem[1:]
        best = 1 + go(rest)
        for j in range(len(rest)):
            if first + rest[j] <= limit:
                best = min(best, 1 + go(rest[:j] + rest[j + 1:]))
        return best

    return go(tuple(people))


def g881(rng):
    limit = rng.randint(4, 12)
    return [[rng.randint(1, limit) for _ in range(rng.randint(1, 7))], limit]


P881 = mk(881, "boats-to-save-people", "Boats to Save People", "Medium", ["array", "greedy", "two-pointers", "sorting"], "numRescueBoats", ["people", "limit"], "people: list[int], limit: int) -> int",
          desc=["People with weights <code>people[i]</code> must cross a river in boats. Every boat carries <b>at most two people</b> and a total weight of at most <code>limit</code>. Each person weighs at most <code>limit</code>, so everyone can travel at least alone.",
                "Return the minimum number of boats needed."],
          examples=[E(args=[[1, 2], 3], expected=1), E(args=[[3, 2, 2, 1], 3], expected=3), E(args=[[3, 5, 3, 4], 5], expected=4)],
          constraints=["1 <= people.length <= 5 * 10^4", "1 <= people[i] <= limit <= 3 * 10^4"],
          hints=["The heaviest person needs a boat anyway. Can the lightest person share it?", "Sort the weights and keep two pointers, one at the lightest and one at the heaviest.",
                 "If light + heavy <= limit, they share a boat and both pointers move; otherwise the heavy person goes alone."],
          edges=[[[5], 5], [[1, 1], 2], [[5, 5], 5], [[1, 2, 3, 4], 5], [[2, 2, 2, 2], 4], [[1, 1, 1, 9], 10]],
          oracle=o881, gen=g881, n_random=26,
          solutions=[
              sol("Sort and pair lightest with heaviest", "O(n log n)", "O(1)", "Always try to put the lightest remaining person with the heaviest one.", """
class Solution:
    def numRescueBoats(self, people: list[int], limit: int) -> int:
        people = sorted(people)
        i, j, boats = 0, len(people) - 1, 0
        while i <= j:
            if people[i] + people[j] <= limit:
                i += 1
            j -= 1
            boats += 1
        return boats
"""),
              sol("Counting sort over weights", "O(n + limit)", "O(limit)", "Count people per weight, then pair from both ends over the weight values.", """
class Solution:
    def numRescueBoats(self, people: list[int], limit: int) -> int:
        cnt = [0] * (limit + 1)
        for p in people:
            cnt[p] += 1
        lo, hi, boats = 1, limit, 0
        while lo <= hi:
            while lo <= hi and cnt[lo] == 0:
                lo += 1
            while lo <= hi and cnt[hi] == 0:
                hi -= 1
            if lo > hi:
                break
            if lo == hi:
                boats += (cnt[lo] + 1) // 2 if 2 * lo <= limit else cnt[lo]
                break
            boats += 1
            cnt[hi] -= 1
            if lo + hi <= limit:
                cnt[lo] -= 1
        return boats
"""),
          ])


# ------------------------------------------------------------ 496 Next Greater Element I
def o496(nums1, nums2):
    res = []
    for x in nums1:
        i = nums2.index(x)
        res.append(next((y for y in nums2[i + 1:] if y > x), -1))
    return res


def g496(rng):
    nums2 = rng.sample(range(1, 15), rng.randint(1, 8))
    nums1 = rng.sample(nums2, rng.randint(1, len(nums2)))
    return [nums1, nums2]


P496 = mk(496, "next-greater-element-i", "Next Greater Element I", "Easy", ["array", "stack", "monotonic-stack", "hash-table"], "nextGreaterElement", ["nums1", "nums2"], "nums1: list[int], nums2: list[int]) -> list[int]",
          desc=["For a value <code>x</code> in an array, its <i>next greater element</i> is the first value to its right that is larger than <code>x</code>.",
                "All numbers are distinct. <code>nums1</code> is a subset of <code>nums2</code>. For every <code>x</code> in <code>nums1</code>, find <code>x</code> inside <code>nums2</code> and report its next greater element there, or <code>-1</code> if none exists. Return the answers in the order of <code>nums1</code>."],
          examples=[E(args=[[4, 1, 2], [1, 3, 4, 2]], expected=[-1, 3, -1]), E(args=[[2, 4], [1, 2, 3, 4]], expected=[3, -1])],
          constraints=["1 <= nums1.length <= nums2.length <= 1000", "0 <= nums1[i], nums2[i] <= 10^4", "All values are distinct and nums1 is a subset of nums2"],
          hints=["Scanning to the right for each query costs O(n) each.", "Compute the next greater element of every value of nums2 once, with a stack that holds a decreasing run.", "Store results in a dictionary and answer nums1 by lookup."],
          edges=[[[1], [1]], [[2], [1, 2]], [[1, 2, 3], [3, 2, 1]], [[1, 2, 3], [1, 2, 3]], [[5, 1], [5, 4, 3, 2, 1]]],
          oracle=o496, gen=g496, n_random=26,
          solutions=[
              sol("Monotonic stack over nums2", "O(n + m)", "O(n)", "A decreasing stack: when a larger value arrives, it is the next greater element of every smaller value on the stack.", """
class Solution:
    def nextGreaterElement(self, nums1: list[int], nums2: list[int]) -> list[int]:
        nxt = {}
        stack = []
        for x in nums2:
            while stack and stack[-1] < x:
                nxt[stack.pop()] = x
            stack.append(x)
        return [nxt.get(x, -1) for x in nums1]
"""),
              sol("Scan right for each query", "O(n * m)", "O(1)", "Locate x in nums2 and walk to the right until a larger value is found.", """
class Solution:
    def nextGreaterElement(self, nums1: list[int], nums2: list[int]) -> list[int]:
        res = []
        for x in nums1:
            i = nums2.index(x) + 1
            while i < len(nums2) and nums2[i] < x:
                i += 1
            res.append(nums2[i] if i < len(nums2) else -1)
        return res
"""),
          ])


# ------------------------------------------------------------ 503 Next Greater Element II
def o503(nums):
    n = len(nums)
    res = []
    for i in range(n):
        res.append(next((nums[(i + k) % n] for k in range(1, n) if nums[(i + k) % n] > nums[i]), -1))
    return res


P503 = mk(503, "next-greater-element-ii", "Next Greater Element II", "Medium", ["array", "stack", "monotonic-stack"], "nextGreaterElements", ["nums"], "nums: list[int]) -> list[int]",
          desc=["The array <code>nums</code> is <b>circular</b>: after the last element comes the first one again. For each element, find the first larger value you meet when walking forward (wrapping around at most once, never passing the element itself twice); output <code>-1</code> if there is none.",
                "Return the answers in the order of the array."],
          examples=[E(args=[[1, 2, 1]], expected=[2, -1, 2]), E(args=[[1, 2, 3, 4, 3]], expected=[2, 3, 4, -1, 4])],
          constraints=["1 <= nums.length <= 10^4", "-10^9 <= nums[i] <= 10^9"],
          hints=["Imagine the array written twice and look for the next greater element in the doubled array.", "Use a stack of indices with decreasing values and iterate i over 0 .. 2n - 1, reading nums[i % n].",
                 "Assign an answer only on the first pass (i < n)."],
          edges=[[[5]], [[2, 2]], [[1, 2]], [[2, 1]], [[3, 3, 3]], [[5, 4, 3, 2, 1]], [[1, 5, 1, 5]]],
          oracle=o503, gen=lambda rng: [[rng.randint(-4, 6) for _ in range(rng.randint(1, 9))]], n_random=26,
          solutions=[
              sol("Monotonic stack over two laps", "O(n)", "O(n)", "Walk the array twice; pop smaller values off an index stack and give them the current value.", """
class Solution:
    def nextGreaterElements(self, nums: list[int]) -> list[int]:
        n = len(nums)
        res = [-1] * n
        stack = []
        for i in range(2 * n):
            x = nums[i % n]
            while stack and nums[stack[-1]] < x:
                res[stack.pop()] = x
            if i < n:
                stack.append(i)
        return res
"""),
              sol("Backward scan with a stack", "O(n)", "O(n)", "Process the doubled array from the right, keeping a stack of candidate values greater than the current one.", """
class Solution:
    def nextGreaterElements(self, nums: list[int]) -> list[int]:
        n = len(nums)
        res = [-1] * n
        stack = []
        for i in range(2 * n - 1, -1, -1):
            x = nums[i % n]
            while stack and stack[-1] <= x:
                stack.pop()
            if i < n and stack:
                res[i] = stack[-1]
            stack.append(x)
        return res
"""),
          ])


# ------------------------------------------------------------ 907 Sum of Subarray Minimums
def o907(arr):
    return sum(min(arr[i:j + 1]) for i in range(len(arr)) for j in range(i, len(arr))) % MOD


P907 = mk(907, "sum-of-subarray-minimums", "Sum of Subarray Minimums", "Medium", ["array", "stack", "monotonic-stack", "dynamic-programming"], "sumSubarrayMins", ["arr"], "arr: list[int]) -> int",
          desc=["Take every contiguous non-empty subarray of <code>arr</code>, find its minimum, and add all those minimums. Return the sum modulo <code>10^9 + 7</code>."],
          examples=[E(args=[[3, 1, 2, 4]], expected=17, why="Subarray minimums: 3,1,2,4,1,1,2,1,1,1."), E(args=[[11, 81, 94, 43, 3]], expected=444)],
          constraints=["1 <= arr.length <= 3 * 10^4", "1 <= arr[i] <= 3 * 10^4"],
          hints=["Count, for each element, in how many subarrays it is the minimum.", "If the nearest smaller element to the left is i - L steps away and the nearest smaller-or-equal to the right is R - i steps away, it is the minimum of (i - L) * (R - i) subarrays.",
                 "Use strict on one side and non-strict on the other so equal values are not double counted. A monotonic stack finds both boundaries in one pass."],
          edges=[[[1]], [[5, 5]], [[2, 2, 2]], [[1, 2, 3]], [[3, 2, 1]], [[30000] * 6]],
          oracle=o907, gen=lambda rng: [[rng.randint(1, 9) for _ in range(rng.randint(1, 10))]], n_random=26,
          solutions=[
              sol("Contribution of each element (monotonic stack)", "O(n)", "O(n)", "Find previous strictly smaller and next smaller-or-equal elements, then add value * left span * right span.", """
class Solution:
    def sumSubarrayMins(self, arr: list[int]) -> int:
        n = len(arr)
        left = [0] * n
        right = [0] * n
        stack = []
        for i in range(n):
            while stack and arr[stack[-1]] >= arr[i]:
                stack.pop()
            left[i] = i - (stack[-1] if stack else -1)
            stack.append(i)
        stack = []
        for i in range(n - 1, -1, -1):
            while stack and arr[stack[-1]] > arr[i]:
                stack.pop()
            right[i] = (stack[-1] if stack else n) - i
            stack.append(i)
        return sum(a * l * r for a, l, r in zip(arr, left, right)) % (10 ** 9 + 7)
"""),
              sol("DP over subarrays ending at each index", "O(n)", "O(n)", "dp[i] is the sum of minimums of all subarrays ending at i; it extends dp[j] where j is the previous smaller element.", """
class Solution:
    def sumSubarrayMins(self, arr: list[int]) -> int:
        n = len(arr)
        dp = [0] * n
        stack = []
        total = 0
        for i in range(n):
            while stack and arr[stack[-1]] >= arr[i]:
                stack.pop()
            j = stack[-1] if stack else -1
            dp[i] = (dp[j] if j >= 0 else 0) + arr[i] * (i - j)
            stack.append(i)
            total += dp[i]
        return total % (10 ** 9 + 7)
"""),
          ])


# ------------------------------------------------------------ 992 Subarrays with K Different Integers
def o992(nums, k):
    return sum(1 for i in range(len(nums)) for j in range(i, len(nums)) if len(set(nums[i:j + 1])) == k)


P992 = mk(992, "subarrays-with-k-different-integers", "Subarrays with K Different Integers", "Hard", ["array", "sliding-window", "counting"], "subarraysWithKDistinct", ["nums", "k"], "nums: list[int], k: int) -> int",
          desc=["Count the contiguous subarrays of <code>nums</code> that contain <b>exactly</b> <code>k</code> distinct values."],
          examples=[E(args=[[1, 2, 1, 2, 3], 2], expected=7), E(args=[[1, 2, 1, 3, 4], 3], expected=3)],
          constraints=["1 <= nums.length <= 2 * 10^4", "1 <= nums[i], k <= nums.length"],
          hints=["'Exactly k' is hard for a sliding window directly, because the window condition is not monotone.", "'At most k distinct' is monotone: shrinking a window can only reduce the number of distinct values.",
                 "Answer = atMost(k) - atMost(k - 1), where atMost counts windows with a two-pointer technique."],
          edges=[[[1], 1], [[1, 1, 1], 1], [[1, 2, 3], 4], [[1, 2, 3], 3], [[1, 1, 2, 2], 2], [[2, 1, 2, 1, 2], 2]],
          oracle=o992, gen=lambda rng: (lambda n: [[rng.randint(1, min(n, 4)) for _ in range(n)], rng.randint(1, min(n, 4))])(rng.randint(1, 10)), n_random=28,
          solutions=[
              sol("At most k minus at most k - 1", "O(n)", "O(k)", "A window-counting helper adds right - left + 1 valid subarrays per right end.", """
from collections import defaultdict


class Solution:
    def subarraysWithKDistinct(self, nums: list[int], k: int) -> int:
        def at_most(m):
            if m == 0:
                return 0
            cnt = defaultdict(int)
            left = total = 0
            for right, x in enumerate(nums):
                cnt[x] += 1
                while len(cnt) > m:
                    cnt[nums[left]] -= 1
                    if cnt[nums[left]] == 0:
                        del cnt[nums[left]]
                    left += 1
                total += right - left + 1
            return total
        return at_most(k) - at_most(k - 1)
"""),
              sol("Two left boundaries in one pass", "O(n)", "O(n)", "For each right end keep the leftmost start where the window has k distinct and the leftmost start where it has k - 1 distinct; their difference is the number of valid starts.", """
class Solution:
    def subarraysWithKDistinct(self, nums: list[int], k: int) -> int:
        n = len(nums)
        c1, c2 = {}, {}
        l1 = l2 = 0
        ans = 0
        for r, x in enumerate(nums):
            c1[x] = c1.get(x, 0) + 1
            c2[x] = c2.get(x, 0) + 1
            while len(c1) > k:
                y = nums[l1]
                c1[y] -= 1
                if not c1[y]:
                    del c1[y]
                l1 += 1
            while len(c2) > k - 1:
                y = nums[l2]
                c2[y] -= 1
                if not c2[y]:
                    del c2[y]
                l2 += 1
            ans += l2 - l1
        return ans
"""),
          ])


# ------------------------------------------------------------ 1052 Grumpy Bookstore Owner
def o1052(customers, grumpy, minutes):
    base = sum(c for c, g in zip(customers, grumpy) if not g)
    best = 0
    for i in range(len(customers) - minutes + 1):
        best = max(best, sum(customers[j] for j in range(i, i + minutes) if grumpy[j]))
    return base + best


def g1052(rng):
    n = rng.randint(1, 10)
    return [[rng.randint(0, 9) for _ in range(n)], [rng.randint(0, 1) for _ in range(n)], rng.randint(1, n)]


P1052 = mk(1052, "grumpy-bookstore-owner", "Grumpy Bookstore Owner", "Medium", ["array", "sliding-window"], "maxSatisfied", ["customers", "grumpy", "minutes"], "customers: list[int], grumpy: list[int], minutes: int) -> int",
           desc=["A bookstore is open for <code>n</code> minutes. During minute <code>i</code>, <code>customers[i]</code> customers walk in. The owner is grumpy during minute <code>i</code> when <code>grumpy[i] == 1</code>, and customers who arrive in a grumpy minute leave unsatisfied; in the other minutes they are satisfied.",
                 "The owner has a secret technique that keeps them calm for <b>one</b> block of <code>minutes</code> consecutive minutes (used once). Return the maximum number of satisfied customers over the whole day."],
           examples=[E(args=[[1, 0, 1, 2, 1, 1, 7, 5], [0, 1, 0, 1, 0, 1, 0, 1], 3], expected=16)],
           constraints=["1 <= minutes <= n <= 2 * 10^4", "0 <= customers[i] <= 1000", "grumpy[i] is 0 or 1"],
           hints=["Customers in calm minutes are satisfied no matter what; sum them first.", "The technique adds the customers of grumpy minutes inside its window.", "Slide a window of length minutes and keep the largest sum of customers[j] over grumpy minutes."],
           edges=[[[5], [1], 1], [[5], [0], 1], [[3, 4], [1, 1], 2], [[3, 4], [0, 0], 1], [[1, 2, 3], [1, 0, 1], 2]],
           oracle=o1052, gen=g1052, n_random=26,
           solutions=[
               sol("Sliding window of extra customers", "O(n)", "O(1)", "Base = satisfied without help; the window adds grumpy-minute customers, updated incrementally.", """
class Solution:
    def maxSatisfied(self, customers: list[int], grumpy: list[int], minutes: int) -> int:
        base = sum(c for c, g in zip(customers, grumpy) if not g)
        extra = best = 0
        for i, (c, g) in enumerate(zip(customers, grumpy)):
            if g:
                extra += c
            if i >= minutes and grumpy[i - minutes]:
                extra -= customers[i - minutes]
            best = max(best, extra)
        return base + best
"""),
               sol("Prefix sums", "O(n)", "O(n)", "Prefix sums of lost customers let you read any window sum in O(1).", """
class Solution:
    def maxSatisfied(self, customers: list[int], grumpy: list[int], minutes: int) -> int:
        n = len(customers)
        lost = [0]
        for c, g in zip(customers, grumpy):
            lost.append(lost[-1] + (c if g else 0))
        best = max(lost[i + minutes] - lost[i] for i in range(n - minutes + 1))
        return sum(customers) - lost[n] + best
"""),
           ])


# ------------------------------------------------------------ 1011 Capacity To Ship Packages Within D Days
def o1011(weights, days):
    cap = max(weights)
    while True:
        d, cur = 1, 0
        for w in weights:
            if cur + w > cap:
                d += 1
                cur = 0
            cur += w
        if d <= days:
            return cap
        cap += 1


def g1011(rng):
    n = rng.randint(1, 9)
    return [[rng.randint(1, 12) for _ in range(n)], rng.randint(1, n)]


P1011 = mk(1011, "capacity-to-ship-packages-within-d-days", "Capacity To Ship Packages Within D Days", "Medium", ["array", "binary-search", "binary-search-on-answer"], "shipWithinDays", ["weights", "days"], "weights: list[int], days: int) -> int",
           desc=["Packages with the given <code>weights</code> must be shipped, <b>in the given order</b>, from one port to another within <code>days</code> days. Each day the ship is loaded with consecutive packages from the conveyor belt, never exceeding its weight capacity.",
                 "Return the smallest ship capacity that makes it possible to ship everything within <code>days</code> days."],
           examples=[E(args=[[1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5], expected=15), E(args=[[3, 2, 2, 4, 1, 4], 3], expected=6), E(args=[[1, 2, 3, 1, 1], 4], expected=3)],
           constraints=["1 <= days <= weights.length <= 5 * 10^4", "1 <= weights[i] <= 500"],
           hints=["Given a capacity, a greedy simulation tells how many days are needed: load packages until the next would overflow.", "More capacity never needs more days, so feasibility is monotone in the capacity.",
                  "Binary search the capacity between max(weights) and sum(weights)."],
           edges=[[[5], 1], [[1, 1, 1], 1], [[1, 1, 1], 3], [[10, 1, 1], 2], [[7, 2, 5, 10, 8], 2]],
           oracle=o1011, gen=g1011, n_random=26,
           solutions=[
               sol("Binary search on the capacity", "O(n log(sum))", "O(1)", "Test a capacity by greedy loading; narrow the range with binary search.", """
class Solution:
    def shipWithinDays(self, weights: list[int], days: int) -> int:
        def need(cap):
            d, cur = 1, 0
            for w in weights:
                if cur + w > cap:
                    d += 1
                    cur = 0
                cur += w
            return d
        lo, hi = max(weights), sum(weights)
        while lo < hi:
            mid = (lo + hi) // 2
            if need(mid) <= days:
                hi = mid
            else:
                lo = mid + 1
        return lo
"""),
               sol("Linear scan over capacities", "O(n * range)", "O(1)", "Try capacities upwards from the heaviest package until the schedule fits. Correct but slow for big inputs.", """
class Solution:
    def shipWithinDays(self, weights: list[int], days: int) -> int:
        cap = max(weights)
        while True:
            d, cur = 1, 0
            for w in weights:
                if cur + w > cap:
                    d += 1
                    cur = 0
                cur += w
            if d <= days:
                return cap
            cap += 1
"""),
           ])


# ------------------------------------------------------------ 1283 Find the Smallest Divisor Given a Threshold
def o1283(nums, threshold):
    d = 1
    while sum(-(-x // d) for x in nums) > threshold:
        d += 1
    return d


def g1283(rng):
    nums = [rng.randint(1, 30) for _ in range(rng.randint(1, 7))]
    return [nums, rng.randint(len(nums), len(nums) * 12)]


P1283 = mk(1283, "find-the-smallest-divisor-given-a-threshold", "Find the Smallest Divisor Given a Threshold", "Medium", ["array", "binary-search", "binary-search-on-answer"], "smallestDivisor", ["nums", "threshold"], "nums: list[int], threshold: int) -> int",
           desc=["Choose a positive integer divisor, divide every number of <code>nums</code> by it and round each result <b>up</b> to the next integer (for example 7 / 3 becomes 3). Add the rounded results.",
                 "Return the smallest divisor for which this sum is at most <code>threshold</code>. A valid divisor is guaranteed to exist."],
           examples=[E(args=[[1, 2, 5, 9], 6], expected=5, why="With divisor 5 the sum is 1 + 1 + 1 + 2 = 5; with 4 it is 1 + 1 + 2 + 3 = 7."), E(args=[[44, 22, 33, 11, 1], 5], expected=44)],
           constraints=["1 <= nums.length <= 5 * 10^4", "1 <= nums[i] <= 10^6", "nums.length <= threshold <= 10^6"],
           hints=["A bigger divisor makes the sum smaller or equal, so the condition is monotone.", "The answer is between 1 and max(nums).", "Binary search on the divisor and compute the sum of ceilings with (x + d - 1) // d."],
           edges=[[[1], 1], [[5], 1], [[5, 5], 2], [[10, 10, 10], 30], [[1000000, 1], 2]],
           oracle=o1283, gen=g1283, n_random=26,
           solutions=[
               sol("Binary search on the divisor", "O(n log max)", "O(1)", "Check a divisor with the sum of ceilings; shrink the range.", """
class Solution:
    def smallestDivisor(self, nums: list[int], threshold: int) -> int:
        lo, hi = 1, max(nums)
        while lo < hi:
            mid = (lo + hi) // 2
            if sum((x + mid - 1) // mid for x in nums) <= threshold:
                hi = mid
            else:
                lo = mid + 1
        return lo
"""),
               sol("Linear search", "O(n * max)", "O(1)", "Try divisors 1, 2, 3, ... until the sum fits.", """
class Solution:
    def smallestDivisor(self, nums: list[int], threshold: int) -> int:
        d = 1
        while sum(-(-x // d) for x in nums) > threshold:
            d += 1
        return d
"""),
           ])


# ------------------------------------------------------------ 410 Split Array Largest Sum
def o410(nums, k):
    n = len(nums)
    best = None
    for cuts in itertools.combinations(range(1, n), k - 1):
        bounds = (0,) + cuts + (n,)
        m = max(sum(nums[bounds[i]:bounds[i + 1]]) for i in range(k))
        if best is None or m < best:
            best = m
    return best


def g410(rng):
    n = rng.randint(1, 9)
    return [[rng.randint(0, 15) for _ in range(n)], rng.randint(1, n)]


P410 = mk(410, "split-array-largest-sum", "Split Array Largest Sum", "Hard", ["array", "binary-search", "dynamic-programming", "binary-search-on-answer"], "splitArray", ["nums", "k"], "nums: list[int], k: int) -> int",
          desc=["Split <code>nums</code> into exactly <code>k</code> non-empty contiguous parts. The <i>cost</i> of a split is the largest sum among its parts.",
                "Return the smallest possible cost."],
          examples=[E(args=[[7, 2, 5, 10, 8], 2], expected=18, why="[7, 2, 5] and [10, 8]."), E(args=[[1, 2, 3, 4, 5], 2], expected=9)],
          constraints=["1 <= nums.length <= 1000", "0 <= nums[i] <= 10^6", "1 <= k <= nums.length"],
          hints=["If you fix a limit L, a greedy pass tells how many parts are needed when each part sum must be at most L.", "That number shrinks as L grows, so binary search L between max(nums) and sum(nums).",
                 "The answer is the smallest L that needs at most k parts (extra parts can always be created by splitting further, since all numbers are non-negative)."],
          edges=[[[5], 1], [[1, 1, 1], 3], [[1, 1, 1], 1], [[0, 0, 0], 2], [[10, 1, 1, 10], 2], [[2, 3, 1, 2, 4, 3], 5]],
          oracle=o410, gen=g410, n_random=26,
          solutions=[
              sol("Binary search on the largest sum", "O(n log(sum))", "O(1)", "Greedy count of parts for a limit, then binary search.", """
class Solution:
    def splitArray(self, nums: list[int], k: int) -> int:
        def parts(limit):
            cnt, cur = 1, 0
            for x in nums:
                if cur + x > limit:
                    cnt += 1
                    cur = 0
                cur += x
            return cnt
        lo, hi = max(nums), sum(nums)
        while lo < hi:
            mid = (lo + hi) // 2
            if parts(mid) <= k:
                hi = mid
            else:
                lo = mid + 1
        return lo
"""),
              sol("Dynamic programming over prefixes", "O(k * n^2)", "O(k * n)", "dp[j][i] is the best cost of splitting the first i numbers into j parts: choose where the last part begins.", """
class Solution:
    def splitArray(self, nums: list[int], k: int) -> int:
        n = len(nums)
        pre = [0]
        for x in nums:
            pre.append(pre[-1] + x)
        INF = float('inf')
        dp = [[INF] * (n + 1) for _ in range(k + 1)]
        dp[0][0] = 0
        for j in range(1, k + 1):
            for i in range(j, n + 1):
                for p in range(j - 1, i):
                    dp[j][i] = min(dp[j][i], max(dp[j - 1][p], pre[i] - pre[p]))
        return dp[k][n]
"""),
          ])


# ------------------------------------------------------------ 223 Rectangle Area
def o223(ax1, ay1, ax2, ay2, bx1, by1, bx2, by2):
    cells = set()
    for x1, y1, x2, y2 in ((ax1, ay1, ax2, ay2), (bx1, by1, bx2, by2)):
        for x in range(x1, x2):
            for y in range(y1, y2):
                cells.add((x, y))
    return len(cells)


def g223(rng):
    def rect():
        x1, y1 = rng.randint(-6, 4), rng.randint(-6, 4)
        return [x1, y1, x1 + rng.randint(1, 6), y1 + rng.randint(1, 6)]
    return rect() + rect()


P223 = mk(223, "rectangle-area", "Rectangle Area", "Medium", ["math", "geometry"], "computeArea", ["ax1", "ay1", "ax2", "ay2", "bx1", "by1", "bx2", "by2"],
          "ax1: int, ay1: int, ax2: int, ay2: int, bx1: int, by1: int, bx2: int, by2: int) -> int",
          desc=["Two axis-aligned rectangles are given by the coordinates of their bottom-left corner <code>(ax1, ay1)</code>, <code>(bx1, by1)</code> and top-right corner <code>(ax2, ay2)</code>, <code>(bx2, by2)</code>. Return the total area covered by <b>the union</b> of the two rectangles (overlapping regions are counted once)."],
          examples=[E(args=[-3, 0, 3, 4, 0, -1, 9, 2], expected=45), E(args=[-2, -2, 2, 2, -2, -2, 2, 2], expected=16)],
          constraints=["-10^4 <= ax1 < ax2 <= 10^4", "-10^4 <= ay1 < ay2 <= 10^4", "-10^4 <= bx1 < bx2 <= 10^4", "-10^4 <= by1 < by2 <= 10^4"],
          hints=["Union = area A + area B - area of the overlap.", "The overlap is a rectangle whose width is max(0, min(ax2, bx2) - max(ax1, bx1)).", "Compute the height the same way and multiply."],
          edges=[[0, 0, 1, 1, 0, 0, 1, 1], [0, 0, 2, 2, 2, 0, 4, 2], [0, 0, 4, 4, 1, 1, 2, 2], [0, 0, 2, 2, 3, 3, 5, 5], [-10000, -10000, 10000, 10000, -10000, -10000, 10000, 10000][:0] or [0, 0, 3, 3, 1, 1, 4, 4]],
          oracle=o223, gen=g223, n_random=26,
          solutions=[
              sol("Inclusion-exclusion with the overlap rectangle", "O(1)", "O(1)", "Add both areas and subtract the intersection area, clamped at zero.", """
class Solution:
    def computeArea(self, ax1: int, ay1: int, ax2: int, ay2: int, bx1: int, by1: int, bx2: int, by2: int) -> int:
        area = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1)
        w = max(0, min(ax2, bx2) - max(ax1, bx1))
        h = max(0, min(ay2, by2) - max(ay1, by1))
        return area - w * h
"""),
              sol("Case analysis on the overlap", "O(1)", "O(1)", "Check explicitly whether the rectangles are disjoint along x or y; otherwise compute the overlap from the middle two sorted coordinates.", """
class Solution:
    def computeArea(self, ax1: int, ay1: int, ax2: int, ay2: int, bx1: int, by1: int, bx2: int, by2: int) -> int:
        total = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1)
        if ax2 <= bx1 or bx2 <= ax1 or ay2 <= by1 or by2 <= ay1:
            return total
        xs = sorted([ax1, ax2, bx1, bx2])
        ys = sorted([ay1, ay2, by1, by2])
        return total - (xs[2] - xs[1]) * (ys[2] - ys[1])
"""),
          ])


PROBLEMS = [v for k, v in list(globals().items()) if k.isupper() and isinstance(v, dict) and "slug" in v]
