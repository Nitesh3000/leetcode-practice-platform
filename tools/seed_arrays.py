"""Seed problems: arrays and strings."""
from collections import Counter

from seedlib import E, LEETCODE, sol


# ------------------------------------------------------------------ 1 Two Sum
def two_sum_oracle(nums, target):
    res = [[i, j] for i in range(len(nums)) for j in range(i + 1, len(nums)) if nums[i] + nums[j] == target]
    assert len(res) == 1, "two sum needs exactly one answer: %r %r" % (nums, target)
    return res[0]


def two_sum_gen(rng):
    while True:
        n = rng.randint(2, 10)
        nums = [rng.randint(-15, 15) for _ in range(n)]
        i, j = rng.sample(range(n), 2)
        target = nums[i] + nums[j]
        if sum(1 for a in range(n) for b in range(a + 1, n) if nums[a] + nums[b] == target) == 1:
            return [nums, target]


TWO_SUM = dict(
    slug="0001-two-sum", number=1, title="Two Sum", difficulty="Easy", tags=["array", "hash-table"],
    url=LEETCODE % "two-sum", style="solution", function="twoSum", params=["nums", "target"],
    compare="unordered",
    desc=["You get a list of integers <code>nums</code> and an integer <code>target</code>. Find the two <b>different positions</b> whose values add up to <code>target</code> and return those two indices (in any order).",
          "The input always has exactly one valid pair, and you may not use the same element twice."],
    examples=[
        E(args=[[2, 7, 11, 15], 9], expected=[0, 1], why="nums[0] + nums[1] = 2 + 7 = 9."),
        E(args=[[3, 2, 4], 6], expected=[1, 2], why="2 + 4 = 6. The 3 at index 0 cannot pair with itself."),
        E(args=[[3, 3], 6], expected=[0, 1]),
    ],
    constraints=["2 <= nums.length <= 10^4", "-10^9 <= nums[i] <= 10^9", "-10^9 <= target <= 10^9", "Exactly one valid answer exists."],
    hints=["Checking every pair works, but it is O(n^2). What do you need to know about a number's partner?",
           "For the current value x the partner must be target - x. Could you remember values you have already seen?",
           "Keep a dictionary value -> index. For each x, look up target - x first, then store x."],
    starter="class Solution:\n    def twoSum(self, nums: list[int], target: int) -> list[int]:\n        pass\n",
    edges=[[[3, 3], 6], [[-1, -2, -3, -4, -5], -8], [[0, 4, 3, 0], 0], [[1000000000, -1000000000, 5, 7], 12]],
    oracle=two_sum_oracle, gen=two_sum_gen, n_random=20,
    solutions=[
        sol("Brute force", "O(n^2)", "O(1)",
            "Try every pair of indices (i, j) with i < j and return the first pair whose values sum to the target.",
            """
class Solution:
    def twoSum(self, nums: list[int], target: int) -> list[int]:
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    return [i, j]
        return []
"""),
        sol("Hash map (one pass)", "O(n)", "O(n)",
            "Walk through the list once. For each value x, check whether target - x was seen earlier; if so you are done, otherwise remember x with its index.",
            """
class Solution:
    def twoSum(self, nums: list[int], target: int) -> list[int]:
        seen = {}
        for i, x in enumerate(nums):
            need = target - x
            if need in seen:
                return [seen[need], i]
            seen[x] = i
        return []
"""),
    ],
)


# ------------------------------------------------ 3 Longest Substring Without Repeating
def lsw_oracle(s):
    best = 0
    for i in range(len(s)):
        for j in range(i, len(s)):
            sub = s[i:j + 1]
            if len(set(sub)) == len(sub):
                best = max(best, len(sub))
    return best


def lsw_gen(rng):
    return ["".join(rng.choice("abcde ") for _ in range(rng.randint(0, 14)))]


LSW = dict(
    slug="0003-longest-substring-without-repeating-characters", number=3,
    title="Longest Substring Without Repeating Characters", difficulty="Medium", tags=["string", "sliding-window", "hash-table"],
    url=LEETCODE % "longest-substring-without-repeating-characters", style="solution", function="lengthOfLongestSubstring",
    params=["s"],
    desc=["Given a string <code>s</code>, return the length of the longest <b>substring</b> (a contiguous piece) in which no character appears twice."],
    examples=[
        E(args=["abcabcbb"], expected=3, why='The longest such substring is "abc".'),
        E(args=["bbbbb"], expected=1, why='Only "b" is possible.'),
        E(args=["pwwkew"], expected=3, why='"wke" has length 3. Note "pwke" is a subsequence, not a substring.'),
    ],
    constraints=["0 <= s.length <= 5 * 10^4", "s consists of letters, digits, symbols and spaces."],
    hints=["Every substring is a candidate, but checking all of them is far too slow for 50,000 characters.",
           "Keep a window [left, right]. When s[right] already sits inside the window, the window has to shrink.",
           "Store the last index of each character. On a repeat inside the window, jump left to last_index + 1."],
    starter="class Solution:\n    def lengthOfLongestSubstring(self, s: str) -> int:\n        pass\n",
    edges=[[""], [" "], ["au"], ["dvdf"], ["abba"], ["tmmzuxt"]],
    oracle=lsw_oracle, gen=lsw_gen, n_random=25,
    solutions=[
        sol("Brute force with a set", "O(n^2)", "O(min(n, alphabet))",
            "Start a window at every index and extend it to the right until a character repeats, tracking the longest window seen.",
            """
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        best = 0
        for start in range(len(s)):
            seen = set()
            for end in range(start, len(s)):
                if s[end] in seen:
                    break
                seen.add(s[end])
            best = max(best, len(seen))
        return best
"""),
        sol("Sliding window with last-seen index", "O(n)", "O(min(n, alphabet))",
            "Move right through the string. If the character was seen at an index inside the current window, move left just past it. The window never contains a repeat, so its size is always a valid answer.",
            """
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        last = {}
        left = best = 0
        for right, ch in enumerate(s):
            if ch in last and last[ch] >= left:
                left = last[ch] + 1
            last[ch] = right
            best = max(best, right - left + 1)
        return best
"""),
    ],
)


# ------------------------------------------------------ 11 Container With Most Water
def cwmw_oracle(height):
    return max((j - i) * min(height[i], height[j]) for i in range(len(height)) for j in range(i + 1, len(height)))


def cwmw_gen(rng):
    return [[rng.randint(0, 20) for _ in range(rng.randint(2, 12))]]


CWMW = dict(
    slug="0011-container-with-most-water", number=11, title="Container With Most Water", difficulty="Medium",
    tags=["array", "two-pointers", "greedy"], url=LEETCODE % "container-with-most-water", style="solution",
    function="maxArea", params=["height"],
    desc=["The list <code>height</code> describes vertical lines standing at x = 0, 1, 2, ... Pick two lines. Together with the x-axis they form a container; its water level is limited by the shorter line.",
          "Return the largest amount of water (area) any pair of lines can hold. The container may not be tilted."],
    examples=[
        E(args=[[1, 8, 6, 2, 5, 4, 8, 3, 7]], expected=49, why="Lines at index 1 (height 8) and 8 (height 7): width 7 x height 7 = 49."),
        E(args=[[1, 1]], expected=1),
    ],
    constraints=["2 <= height.length <= 10^5", "0 <= height[i] <= 10^4"],
    hints=["Area of lines i < j is (j - i) * min(height[i], height[j]). Trying all pairs is O(n^2).",
           "Start with the widest container (first and last line). What happens to the width when you move one pointer inward?",
           "Moving the taller line can never help (width shrinks, height is still capped by the short one). Always move the shorter line."],
    starter="class Solution:\n    def maxArea(self, height: list[int]) -> int:\n        pass\n",
    edges=[[[0, 0]], [[4, 3, 2, 1, 4]], [[1, 2, 1]], [[5, 5, 5, 5]]],
    oracle=cwmw_oracle, gen=cwmw_gen, n_random=22,
    solutions=[
        sol("Brute force", "O(n^2)", "O(1)", "Check the area of every pair of lines and keep the maximum.",
            """
class Solution:
    def maxArea(self, height: list[int]) -> int:
        best = 0
        for i in range(len(height)):
            for j in range(i + 1, len(height)):
                best = max(best, (j - i) * min(height[i], height[j]))
        return best
"""),
        sol("Two pointers", "O(n)", "O(1)",
            "Start with the outermost lines. Record the area, then move the pointer at the shorter line inward: keeping it can only give a smaller or equal area, while moving it might find a taller line.",
            """
class Solution:
    def maxArea(self, height: list[int]) -> int:
        left, right = 0, len(height) - 1
        best = 0
        while left < right:
            best = max(best, (right - left) * min(height[left], height[right]))
            if height[left] < height[right]:
                left += 1
            else:
                right -= 1
        return best
"""),
    ],
)


# ------------------------------------------------------------------------- 15 3Sum
def three_sum_oracle(nums):
    found = set()
    n = len(nums)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                if nums[i] + nums[j] + nums[k] == 0:
                    found.add(tuple(sorted((nums[i], nums[j], nums[k]))))
    return [list(t) for t in sorted(found)]


def three_sum_gen(rng):
    return [[rng.randint(-4, 4) for _ in range(rng.randint(3, 10))]]


THREE_SUM = dict(
    slug="0015-3sum", number=15, title="3Sum", difficulty="Medium", tags=["array", "two-pointers", "sorting"],
    url=LEETCODE % "3sum", style="solution", function="threeSum", params=["nums"], compare="unordered_nested",
    desc=["Return every <b>unique</b> triplet <code>[a, b, c]</code> taken from three different positions of <code>nums</code> such that <code>a + b + c = 0</code>.",
          "The answer must not contain duplicate triplets. Order of the triplets, and of numbers inside a triplet, does not matter."],
    examples=[
        E(args=[[-1, 0, 1, 2, -1, -4]], expected=[[-1, -1, 2], [-1, 0, 1]], why="Both triplets sum to 0, and each distinct combination is reported once."),
        E(args=[[0, 1, 1]], expected=[], why="The only triple sums to 2."),
        E(args=[[0, 0, 0]], expected=[[0, 0, 0]]),
    ],
    constraints=["3 <= nums.length <= 3000", "-10^5 <= nums[i] <= 10^5"],
    hints=["Three nested loops are O(n^3) and produce duplicates. Sorting the array makes duplicates easy to spot.",
           "Sort, then fix the first number nums[i] and look for two numbers to its right that sum to -nums[i], using two pointers.",
           "Skip repeated values for i, and after finding a triplet skip repeated values for both pointers."],
    starter="class Solution:\n    def threeSum(self, nums: list[int]) -> list[list[int]]:\n        pass\n",
    edges=[[[0, 0, 0, 0]], [[1, 2, -2, -1]], [[-2, 0, 1, 1, 2]], [[-1, -1, -1, 2, 2]]],
    oracle=three_sum_oracle, gen=three_sum_gen, n_random=25,
    solutions=[
        sol("Brute force with a set", "O(n^3)", "O(k)",
            "Try all index triples, keep those summing to zero, and use a set of sorted tuples so duplicates collapse.",
            """
class Solution:
    def threeSum(self, nums: list[int]) -> list[list[int]]:
        found = set()
        n = len(nums)
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n):
                    if nums[i] + nums[j] + nums[k] == 0:
                        found.add(tuple(sorted((nums[i], nums[j], nums[k]))))
        return [list(t) for t in found]
"""),
        sol("Sort + two pointers", "O(n^2)", "O(1) extra",
            "After sorting, fix nums[i] and sweep two pointers (lo, hi) over the rest. If the sum is too small move lo up, too big move hi down. Skip equal neighbours so each triplet appears once.",
            """
class Solution:
    def threeSum(self, nums: list[int]) -> list[list[int]]:
        nums = sorted(nums)
        result = []
        for i in range(len(nums) - 2):
            if i > 0 and nums[i] == nums[i - 1]:
                continue
            lo, hi = i + 1, len(nums) - 1
            while lo < hi:
                total = nums[i] + nums[lo] + nums[hi]
                if total < 0:
                    lo += 1
                elif total > 0:
                    hi -= 1
                else:
                    result.append([nums[i], nums[lo], nums[hi]])
                    lo += 1
                    hi -= 1
                    while lo < hi and nums[lo] == nums[lo - 1]:
                        lo += 1
                    while lo < hi and nums[hi] == nums[hi + 1]:
                        hi -= 1
        return result
"""),
    ],
)


# ------------------------------------------ 26 Remove Duplicates from Sorted Array
def rd_oracle(nums):
    return len(set(nums))


def rd_check(args, expected):
    return "nums[:result] == %s" % sorted(set(args[0]))


def rd_gen(rng):
    return [sorted(rng.randint(-6, 6) for _ in range(rng.randint(1, 15)))]


REMOVE_DUP = dict(
    slug="0026-remove-duplicates-from-sorted-array", number=26, title="Remove Duplicates from Sorted Array",
    difficulty="Easy", tags=["array", "two-pointers"], url=LEETCODE % "remove-duplicates-from-sorted-array",
    style="solution", function="removeDuplicates", params=["nums"], check_fn=rd_check,
    desc=["<code>nums</code> is sorted in non-decreasing order. Remove the duplicates <b>in place</b> so each distinct value appears once, keeping the original order.",
          "Let <code>k</code> be the number of distinct values. Place those values in the first <code>k</code> slots of <code>nums</code> and return <code>k</code>. What lies after the first <code>k</code> slots does not matter.",
          "The judge checks both the returned <code>k</code> and that <code>nums[:k]</code> holds the distinct values in order."],
    examples=[
        E(args=[[1, 1, 2]], expected=2, out="2, nums = [1,2,_]", why="The two distinct values are 1 and 2."),
        E(args=[[0, 0, 1, 1, 1, 2, 2, 3, 3, 4]], expected=5, out="5, nums = [0,1,2,3,4,_,_,_,_,_]"),
    ],
    constraints=["1 <= nums.length <= 3 * 10^4", "-100 <= nums[i] <= 100", "nums is sorted in non-decreasing order."],
    hints=["Because the array is sorted, equal values sit next to each other.",
           "Keep a write position. Copy an element there only when it differs from the element before it.",
           "Start with write = 1 (the first element is always kept) and scan from index 1."],
    starter="class Solution:\n    def removeDuplicates(self, nums: list[int]) -> int:\n        pass\n",
    edges=[[[1]], [[2, 2, 2, 2]], [[1, 2, 3]], [[-3, -3, -1, 0, 0, 5]]],
    oracle=rd_oracle, gen=rd_gen, n_random=20,
    solutions=[
        sol("Collect uniques, copy back", "O(n log n)", "O(n)",
            "Build the sorted list of distinct values with a set, then write it over the front of nums. Simple, but uses extra memory.",
            """
class Solution:
    def removeDuplicates(self, nums: list[int]) -> int:
        unique = sorted(set(nums))
        nums[:len(unique)] = unique
        return len(unique)
"""),
        sol("Two pointers", "O(n)", "O(1)",
            "unique marks the next free slot. Scan i from 1; whenever nums[i] differs from nums[i - 1] it is a new value, so write it at nums[unique] and advance unique.",
            """
class Solution:
    def removeDuplicates(self, nums: list[int]) -> int:
        unique = 1
        for i in range(1, len(nums)):
            if nums[i] != nums[i - 1]:
                nums[unique] = nums[i]
                unique += 1
        return unique
"""),
    ],
)


# ------------------------------------------------------------- 49 Group Anagrams
def ga_oracle(strs):
    groups = []
    for s in strs:
        for g in groups:
            if Counter(g[0]) == Counter(s):
                g.append(s)
                break
        else:
            groups.append([s])
    return groups


def ga_gen(rng):
    return [["".join(rng.choice("abc") for _ in range(rng.randint(0, 4))) for _ in range(rng.randint(1, 8))]]


GROUP_ANAGRAMS = dict(
    slug="0049-group-anagrams", number=49, title="Group Anagrams", difficulty="Medium",
    tags=["array", "hash-table", "string", "sorting"], url=LEETCODE % "group-anagrams", style="solution",
    function="groupAnagrams", params=["strs"], compare="unordered_nested",
    desc=["Group the strings in <code>strs</code> so that words which are anagrams of each other (same letters, any order) end up in the same group. Return the groups in any order."],
    examples=[
        E(args=[["eat", "tea", "tan", "ate", "nat", "bat"]], expected=[["bat"], ["nat", "tan"], ["ate", "eat", "tea"]]),
        E(args=[[""]], expected=[[""]]),
        E(args=[["a"]], expected=[["a"]]),
    ],
    constraints=["1 <= strs.length <= 10^4", "0 <= strs[i].length <= 100", "strs[i] consists of lowercase English letters."],
    hints=["Two words are anagrams exactly when their letters match once sorted.",
           "Use a dictionary whose key identifies the anagram family and whose value is the list of words in it.",
           "Key by sorted(word) as a string, or by a 26-slot letter-count tuple to avoid sorting."],
    starter="class Solution:\n    def groupAnagrams(self, strs: list[str]) -> list[list[str]]:\n        pass\n",
    edges=[[["", ""]], [["ab", "ba", "ab"]], [["abc", "bca", "cab", "abd"]], [["a", "b", "c"]]],
    oracle=ga_oracle, gen=ga_gen, n_random=25,
    solutions=[
        sol("Sorted word as key", "O(n * k log k)", "O(n * k)",
            "Sort the letters of each word; all anagrams share the same sorted string, so use it as the dictionary key.",
            """
class Solution:
    def groupAnagrams(self, strs: list[str]) -> list[list[str]]:
        groups = {}
        for word in strs:
            groups.setdefault("".join(sorted(word)), []).append(word)
        return list(groups.values())
"""),
        sol("Letter counts as key", "O(n * k)", "O(n * k)",
            "Count how many times each of the 26 letters occurs and use that tuple of counts as the key. Avoids the sort, so each word costs O(k).",
            """
class Solution:
    def groupAnagrams(self, strs: list[str]) -> list[list[str]]:
        groups = {}
        for word in strs:
            count = [0] * 26
            for ch in word:
                count[ord(ch) - ord("a")] += 1
            groups.setdefault(tuple(count), []).append(word)
        return list(groups.values())
"""),
    ],
)


# --------------------------------------------------------- 53 Maximum Subarray
def ms_oracle(nums):
    return max(sum(nums[i:j + 1]) for i in range(len(nums)) for j in range(i, len(nums)))


def ms_gen(rng):
    return [[rng.randint(-10, 10) for _ in range(rng.randint(1, 12))]]


MAX_SUBARRAY = dict(
    slug="0053-maximum-subarray", number=53, title="Maximum Subarray", difficulty="Medium",
    tags=["array", "dynamic-programming", "divide-and-conquer"], url=LEETCODE % "maximum-subarray", style="solution",
    function="maxSubArray", params=["nums"],
    desc=["Find the contiguous, non-empty stretch of <code>nums</code> with the largest sum and return that sum."],
    examples=[
        E(args=[[-2, 1, -3, 4, -1, 2, 1, -5, 4]], expected=6, why="The subarray [4, -1, 2, 1] sums to 6."),
        E(args=[[1]], expected=1),
        E(args=[[5, 4, -1, 7, 8]], expected=23, why="The whole array."),
    ],
    constraints=["1 <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4"],
    hints=["Try every start and end: that is O(n^2) with running sums. Can you decide in one pass?",
           "For each position, the best subarray ending here either extends the previous best or starts fresh at this element.",
           "best_ending_here = max(x, best_ending_here + x); keep the largest value seen. (Kadane's algorithm)"],
    starter="class Solution:\n    def maxSubArray(self, nums: list[int]) -> int:\n        pass\n",
    edges=[[[-1]], [[-3, -2, -1]], [[0, 0]], [[2, -5, 3]]],
    oracle=ms_oracle, gen=ms_gen, n_random=22,
    solutions=[
        sol("Brute force with running sums", "O(n^2)", "O(1)",
            "For every start index extend the end index one step at a time while keeping a running total; record the maximum total.",
            """
class Solution:
    def maxSubArray(self, nums: list[int]) -> int:
        best = nums[0]
        for i in range(len(nums)):
            total = 0
            for j in range(i, len(nums)):
                total += nums[j]
                best = max(best, total)
        return best
"""),
        sol("Kadane's algorithm", "O(n)", "O(1)",
            "current is the best sum of a subarray ending at the current element. A negative running prefix only hurts, so restart whenever starting fresh is better.",
            """
class Solution:
    def maxSubArray(self, nums: list[int]) -> int:
        current = best = nums[0]
        for x in nums[1:]:
            current = max(x, current + x)
            best = max(best, current)
        return best
"""),
    ],
)


# ---------------------------------------------------------- 56 Merge Intervals
def mi_oracle(intervals):
    covered = set()
    for a, b in intervals:
        covered.update(range(2 * a, 2 * b + 1))  # doubled coordinates: touching intervals share a point
    out, start, prev = [], None, None
    for p in sorted(covered):
        if start is None:
            start = prev = p
        elif p == prev + 1:
            prev = p
        else:
            out.append([start // 2, prev // 2])
            start = prev = p
    out.append([start // 2, prev // 2])
    return out


def mi_gen(rng):
    items = []
    for _ in range(rng.randint(1, 7)):
        a = rng.randint(0, 15)
        items.append([a, a + rng.randint(0, 5)])
    return [items]


MERGE_INTERVALS = dict(
    slug="0056-merge-intervals", number=56, title="Merge Intervals", difficulty="Medium",
    tags=["array", "sorting", "intervals"], url=LEETCODE % "merge-intervals", style="solution",
    function="merge", params=["intervals"], compare="unordered",
    desc=["Each item of <code>intervals</code> is a pair <code>[start, end]</code>. Merge every group of overlapping intervals and return the resulting non-overlapping intervals that cover exactly the same ranges.",
          "Intervals that only touch at an endpoint, such as <code>[1,4]</code> and <code>[4,5]</code>, count as overlapping. The result may be in any order."],
    examples=[
        E(args=[[[1, 3], [2, 6], [8, 10], [15, 18]]], expected=[[1, 6], [8, 10], [15, 18]], why="[1,3] and [2,6] overlap, so they become [1,6]."),
        E(args=[[[1, 4], [4, 5]]], expected=[[1, 5]], why="They touch at 4."),
        E(args=[[[4, 7], [1, 4]]], expected=[[1, 7]], why="The input is not sorted."),
    ],
    constraints=["1 <= intervals.length <= 10^4", "intervals[i].length == 2", "0 <= start <= end <= 10^4"],
    hints=["It is hard to merge when intervals arrive in random order. What if they were sorted by start?",
           "After sorting by start, an interval overlaps the last merged one only if its start <= the last merged end.",
           "Either extend the last merged interval's end with max(end, new_end) or append a fresh interval."],
    starter="class Solution:\n    def merge(self, intervals: list[list[int]]) -> list[list[int]]:\n        pass\n",
    edges=[[[[1, 4], [0, 4]]], [[[1, 4], [2, 3]]], [[[0, 0], [0, 0]]], [[[2, 3], [4, 5], [6, 7], [8, 9], [1, 10]]]],
    oracle=mi_oracle, gen=mi_gen, n_random=25,
    solutions=[
        sol("Repeatedly merge any overlapping pair", "O(n^3)", "O(n)",
            "Look for any two intervals that overlap, replace them by their union, and repeat until no pair overlaps. Easy to reason about but slow.",
            """
class Solution:
    def merge(self, intervals: list[list[int]]) -> list[list[int]]:
        intervals = [list(x) for x in intervals]
        changed = True
        while changed:
            changed = False
            for i in range(len(intervals)):
                for j in range(i + 1, len(intervals)):
                    a, b = intervals[i], intervals[j]
                    if a[0] <= b[1] and b[0] <= a[1]:
                        intervals[i] = [min(a[0], b[0]), max(a[1], b[1])]
                        intervals.pop(j)
                        changed = True
                        break
                if changed:
                    break
        return sorted(intervals)
"""),
        sol("Sort and sweep", "O(n log n)", "O(n)",
            "Sort by start. Walk through the intervals, extending the last merged interval while the next one starts at or before its end; otherwise start a new merged interval.",
            """
class Solution:
    def merge(self, intervals: list[list[int]]) -> list[list[int]]:
        merged = []
        for start, end in sorted(intervals):
            if merged and start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])
        return merged
"""),
    ],
)


# ----------------------------------------- 121 Best Time to Buy and Sell Stock
def bt_oracle(prices):
    best = 0
    for i in range(len(prices)):
        for j in range(i + 1, len(prices)):
            best = max(best, prices[j] - prices[i])
    return best


def bt_gen(rng):
    return [[rng.randint(0, 20) for _ in range(rng.randint(1, 12))]]


STOCK = dict(
    slug="0121-best-time-to-buy-and-sell-stock", number=121, title="Best Time to Buy and Sell Stock", difficulty="Easy",
    tags=["array", "dynamic-programming"], url=LEETCODE % "best-time-to-buy-and-sell-stock", style="solution",
    function="maxProfit", params=["prices"],
    desc=["<code>prices[i]</code> is a stock's price on day <code>i</code>. You may buy on one day and sell on a <b>later</b> day, once. Return the maximum profit you can make, or <code>0</code> if no profitable trade exists."],
    examples=[
        E(args=[[7, 1, 5, 3, 6, 4]], expected=5, why="Buy at 1 (day 2), sell at 6 (day 5)."),
        E(args=[[7, 6, 4, 3, 1]], expected=0, why="Prices only fall, so do not trade."),
    ],
    constraints=["1 <= prices.length <= 10^5", "0 <= prices[i] <= 10^4"],
    hints=["Compare every buy day with every later sell day: O(n^2).",
           "When standing on day j, the best day to have bought is the cheapest day before it.",
           "Track the minimum price so far while scanning; profit candidate = price - minimum."],
    starter="class Solution:\n    def maxProfit(self, prices: list[int]) -> int:\n        pass\n",
    edges=[[[1]], [[2, 1, 2, 1, 0, 1, 2]], [[0, 5]], [[5, 5, 5]]],
    oracle=bt_oracle, gen=bt_gen, n_random=22,
    solutions=[
        sol("Brute force", "O(n^2)", "O(1)", "Try every (buy, sell) pair with buy before sell.",
            """
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        best = 0
        for i in range(len(prices)):
            for j in range(i + 1, len(prices)):
                best = max(best, prices[j] - prices[i])
        return best
"""),
        sol("One pass with running minimum", "O(n)", "O(1)",
            "Keep the lowest price seen so far. Selling today would earn price - lowest, so update the best profit, then update the lowest.",
            """
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        lowest = prices[0]
        best = 0
        for price in prices[1:]:
            best = max(best, price - lowest)
            lowest = min(lowest, price)
        return best
"""),
    ],
)


# ------------------------------------------------------------ 125 Valid Palindrome
def vp_oracle(s):
    t = [c.lower() for c in s if c.isalnum()]
    return all(t[i] == t[len(t) - 1 - i] for i in range(len(t)))


def vp_gen(rng):
    return ["".join(rng.choice("aAbB1 ,.:") for _ in range(rng.randint(1, 12)))]


VALID_PALINDROME = dict(
    slug="0125-valid-palindrome", number=125, title="Valid Palindrome", difficulty="Easy", tags=["string", "two-pointers"],
    url=LEETCODE % "valid-palindrome", style="solution", function="isPalindrome", params=["s"],
    desc=["A phrase is a palindrome if, after turning every letter lowercase and removing everything that is not a letter or digit, it reads the same forwards and backwards.",
          "Return <code>true</code> if the string <code>s</code> is such a palindrome, otherwise <code>false</code>."],
    examples=[
        E(args=["A man, a plan, a canal: Panama"], expected=True, why='After cleaning it is "amanaplanacanalpanama".'),
        E(args=["race a car"], expected=False, why='"raceacar" is not a palindrome.'),
        E(args=[" "], expected=True, why="Cleaning leaves an empty string, which counts as a palindrome."),
    ],
    constraints=["1 <= s.length <= 2 * 10^5", "s consists only of printable ASCII characters."],
    hints=["You could build a cleaned copy of the string and compare it to its reverse.",
           "To save memory, compare from both ends with two pointers and skip characters that are not letters or digits.",
           "Use str.isalnum() and lower() for the comparison; move the pointers inward after each match."],
    starter="class Solution:\n    def isPalindrome(self, s: str) -> bool:\n        pass\n",
    edges=[["0P"], [".,"], ["ab_a"], ["Madam"], ["ab"]],
    oracle=vp_oracle, gen=vp_gen, n_random=25,
    solutions=[
        sol("Clean then compare with reverse", "O(n)", "O(n)",
            "Keep only alphanumeric characters (lowercased) and check the result equals its own reverse.",
            """
class Solution:
    def isPalindrome(self, s: str) -> bool:
        cleaned = [c.lower() for c in s if c.isalnum()]
        return cleaned == cleaned[::-1]
"""),
        sol("Two pointers", "O(n)", "O(1)",
            "Walk inward from both ends, skipping non-alphanumeric characters, and compare lowercase letters. Any mismatch means it is not a palindrome.",
            """
class Solution:
    def isPalindrome(self, s: str) -> bool:
        left, right = 0, len(s) - 1
        while left < right:
            while left < right and not s[left].isalnum():
                left += 1
            while left < right and not s[right].isalnum():
                right -= 1
            if s[left].lower() != s[right].lower():
                return False
            left += 1
            right -= 1
        return True
"""),
    ],
)


# --------------------------------------------------------------- 136 Single Number
def sn_oracle(nums):
    return [x for x in nums if nums.count(x) == 1][0]


def sn_gen(rng):
    pairs = rng.randint(0, 5)
    values = rng.sample(range(-10, 11), pairs + 1)
    nums = values[1:] * 2 + [values[0]]
    rng.shuffle(nums)
    return [nums]


SINGLE_NUMBER = dict(
    slug="0136-single-number", number=136, title="Single Number", difficulty="Easy", tags=["array", "bit-manipulation"],
    url=LEETCODE % "single-number", style="solution", function="singleNumber", params=["nums"],
    desc=["In <code>nums</code> every value appears exactly twice, except for one value that appears once. Return that single value.",
          "Aim for linear time and constant extra space."],
    examples=[
        E(args=[[2, 2, 1]], expected=1),
        E(args=[[4, 1, 2, 1, 2]], expected=4),
        E(args=[[1]], expected=1),
    ],
    constraints=["1 <= nums.length <= 3 * 10^4", "-3 * 10^4 <= nums[i] <= 3 * 10^4", "Every element appears twice except one, which appears once."],
    hints=["Counting occurrences with a dictionary works but needs O(n) memory.",
           "Think about an operation where a number combined with itself disappears.",
           "XOR: x ^ x = 0 and x ^ 0 = x, and XOR is order independent. XOR all numbers together."],
    starter="class Solution:\n    def singleNumber(self, nums: list[int]) -> int:\n        pass\n",
    edges=[[[7, 7, -3]], [[0, 5, 5]], [[-1, 2, 2, -1, 9]]],
    oracle=sn_oracle, gen=sn_gen, n_random=20,
    solutions=[
        sol("Count with a dictionary", "O(n)", "O(n)", "Count each value; the one with count 1 is the answer.",
            """
class Solution:
    def singleNumber(self, nums: list[int]) -> int:
        counts = {}
        for x in nums:
            counts[x] = counts.get(x, 0) + 1
        for x, c in counts.items():
            if c == 1:
                return x
"""),
        sol("XOR everything", "O(n)", "O(1)",
            "Equal numbers cancel under XOR (x ^ x = 0), so XOR-ing the whole list leaves only the single value.",
            """
class Solution:
    def singleNumber(self, nums: list[int]) -> int:
        result = 0
        for x in nums:
            result ^= x
        return result
"""),
    ],
)


# ------------------------------------------------------------ 217 Contains Duplicate
def cd_oracle(nums):
    return any(nums[i] == nums[j] for i in range(len(nums)) for j in range(i + 1, len(nums)))


def cd_gen(rng):
    return [[rng.randint(0, 12) for _ in range(rng.randint(1, 10))]]


CONTAINS_DUPLICATE = dict(
    slug="0217-contains-duplicate", number=217, title="Contains Duplicate", difficulty="Easy", tags=["array", "hash-table", "sorting"],
    url=LEETCODE % "contains-duplicate", style="solution", function="containsDuplicate", params=["nums"],
    desc=["Return <code>true</code> if any value appears at least twice in <code>nums</code>, and <code>false</code> if every element is distinct."],
    examples=[
        E(args=[[1, 2, 3, 1]], expected=True, why="1 appears twice."),
        E(args=[[1, 2, 3, 4]], expected=False),
        E(args=[[1, 1, 1, 3, 3, 4, 3, 2, 4, 2]], expected=True),
    ],
    constraints=["1 <= nums.length <= 10^5", "-10^9 <= nums[i] <= 10^9"],
    hints=["Comparing every pair is O(n^2).", "What data structure answers 'have I seen this value?' in O(1)?",
           "Add each value to a set; if it is already there, return true. (Or sort and compare neighbours.)"],
    starter="class Solution:\n    def containsDuplicate(self, nums: list[int]) -> bool:\n        pass\n",
    edges=[[[1]], [[5, 5]], [[-1, 1, -1]], [[0, 1, 2, 3, 4, 5]]],
    oracle=cd_oracle, gen=cd_gen, n_random=22,
    solutions=[
        sol("Hash set", "O(n)", "O(n)", "Insert values into a set; a value that is already present is a duplicate.",
            """
class Solution:
    def containsDuplicate(self, nums: list[int]) -> bool:
        seen = set()
        for x in nums:
            if x in seen:
                return True
            seen.add(x)
        return False
"""),
        sol("Sort and compare neighbours", "O(n log n)", "O(n)", "After sorting, duplicates are adjacent, so one scan finds them.",
            """
class Solution:
    def containsDuplicate(self, nums: list[int]) -> bool:
        nums = sorted(nums)
        for i in range(1, len(nums)):
            if nums[i] == nums[i - 1]:
                return True
        return False
"""),
    ],
)


# ------------------------------------------------ 238 Product of Array Except Self
def pe_oracle(nums):
    out = []
    for i in range(len(nums)):
        prod = 1
        for j in range(len(nums)):
            if j != i:
                prod *= nums[j]
        out.append(prod)
    return out


def pe_gen(rng):
    return [[rng.randint(-4, 4) for _ in range(rng.randint(2, 8))]]


PRODUCT_EXCEPT_SELF = dict(
    slug="0238-product-of-array-except-self", number=238, title="Product of Array Except Self", difficulty="Medium",
    tags=["array", "prefix-sum"], url=LEETCODE % "product-of-array-except-self", style="solution",
    function="productExceptSelf", params=["nums"],
    desc=["Return a list <code>answer</code> where <code>answer[i]</code> equals the product of all elements of <code>nums</code> except <code>nums[i]</code>.",
          "Do it in O(n) time <b>without using division</b>."],
    examples=[
        E(args=[[1, 2, 3, 4]], expected=[24, 12, 8, 6]),
        E(args=[[-1, 1, 0, -3, 3]], expected=[0, 0, 9, 0, 0], why="One zero makes every other product zero."),
    ],
    constraints=["2 <= nums.length <= 10^5", "-30 <= nums[i] <= 30", "Every prefix and suffix product fits in a 32-bit integer."],
    hints=["Dividing the total product by nums[i] fails on zeros and is not allowed anyway.",
           "answer[i] = (product of everything left of i) * (product of everything right of i).",
           "Fill answer with prefix products in one pass, then multiply in suffix products in a backwards pass."],
    starter="class Solution:\n    def productExceptSelf(self, nums: list[int]) -> list[int]:\n        pass\n",
    edges=[[[0, 0]], [[2, 3]], [[1, 1, 1]], [[5, 0, 2]]],
    oracle=pe_oracle, gen=pe_gen, n_random=22,
    solutions=[
        sol("Brute force", "O(n^2)", "O(1) extra", "For each index multiply every other element.",
            """
class Solution:
    def productExceptSelf(self, nums: list[int]) -> list[int]:
        result = []
        for i in range(len(nums)):
            product = 1
            for j in range(len(nums)):
                if j != i:
                    product *= nums[j]
            result.append(product)
        return result
"""),
        sol("Prefix and suffix products", "O(n)", "O(1) extra",
            "First pass stores in result[i] the product of everything to the left of i. Second pass walks backwards keeping a running product of everything to the right and multiplies it in.",
            """
class Solution:
    def productExceptSelf(self, nums: list[int]) -> list[int]:
        n = len(nums)
        result = [1] * n
        prefix = 1
        for i in range(n):
            result[i] = prefix
            prefix *= nums[i]
        suffix = 1
        for i in range(n - 1, -1, -1):
            result[i] *= suffix
            suffix *= nums[i]
        return result
"""),
    ],
)


# ------------------------------------------------------------- 242 Valid Anagram
def va_oracle(s, t):
    return all(s.count(c) == t.count(c) for c in set(s + t))


def va_gen(rng):
    s = "".join(rng.choice("abc") for _ in range(rng.randint(1, 6)))
    if rng.random() < 0.5:
        chars = list(s)
        rng.shuffle(chars)
        t = "".join(chars)
        if rng.random() < 0.3:
            t = t[:-1] + rng.choice("abcd")
    else:
        t = "".join(rng.choice("abc") for _ in range(rng.randint(1, 6)))
    return [s, t]


VALID_ANAGRAM = dict(
    slug="0242-valid-anagram", number=242, title="Valid Anagram", difficulty="Easy", tags=["string", "hash-table", "sorting"],
    url=LEETCODE % "valid-anagram", style="solution", function="isAnagram", params=["s", "t"],
    desc=["Return <code>true</code> if <code>t</code> can be formed by rearranging all the letters of <code>s</code> (each letter used exactly as many times), otherwise <code>false</code>."],
    examples=[
        E(args=["anagram", "nagaram"], expected=True),
        E(args=["rat", "car"], expected=False),
    ],
    constraints=["1 <= s.length, t.length <= 5 * 10^4", "s and t consist of lowercase English letters."],
    hints=["Strings of different lengths can never be anagrams.", "Anagrams contain the same letters the same number of times.",
           "Compare sorted(s) with sorted(t), or count letters with a 26-slot array."],
    starter="class Solution:\n    def isAnagram(self, s: str, t: str) -> bool:\n        pass\n",
    edges=[["a", "a"], ["ab", "a"], ["aa", "bb"], ["abc", "cab"], ["aab", "abb"]],
    oracle=va_oracle, gen=va_gen, n_random=25,
    solutions=[
        sol("Sort both strings", "O(n log n)", "O(n)", "Anagrams are equal once their letters are sorted.",
            """
class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        return sorted(s) == sorted(t)
"""),
        sol("Letter counts", "O(n)", "O(1)",
            "Count +1 for every letter of s and -1 for every letter of t in a 26-slot array; if everything ends at zero they are anagrams.",
            """
class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False
        counts = [0] * 26
        for a, b in zip(s, t):
            counts[ord(a) - ord("a")] += 1
            counts[ord(b) - ord("a")] -= 1
        return all(c == 0 for c in counts)
"""),
    ],
)


# ------------------------------------------------------ 14 Longest Common Prefix
def lcp_oracle(strs):
    shortest = min(len(s) for s in strs)
    for k in range(shortest, -1, -1):
        if all(s.startswith(strs[0][:k]) for s in strs):
            return strs[0][:k]


def lcp_gen(rng):
    base = "".join(rng.choice("ab") for _ in range(rng.randint(0, 3)))
    return [[base + "".join(rng.choice("ab") for _ in range(rng.randint(0, 3))) for _ in range(rng.randint(1, 5))]]


LCP = dict(
    slug="0014-longest-common-prefix", number=14, title="Longest Common Prefix", difficulty="Easy", tags=["string", "trie"],
    url=LEETCODE % "longest-common-prefix", style="solution", function="longestCommonPrefix", params=["strs"],
    desc=["Find the longest string that is a prefix of every string in <code>strs</code>. Return an empty string <code>\"\"</code> if there is none."],
    examples=[
        E(args=[["flower", "flow", "flight"]], expected="fl"),
        E(args=[["dog", "racecar", "car"]], expected="", why="The words share no prefix."),
    ],
    constraints=["1 <= strs.length <= 200", "0 <= strs[i].length <= 200", "strs[i] consists of lowercase English letters if it is non-empty."],
    hints=["The common prefix can be at most as long as the shortest word.",
           "Compare column by column: the i-th character must match in all words.",
           "Stop at the first column where a word is too short or has a different character. (Or sort and compare only the first and last word.)"],
    starter="class Solution:\n    def longestCommonPrefix(self, strs: list[str]) -> str:\n        pass\n",
    edges=[[[""]], [["a"]], [["ab", "a"]], [["", "b"]], [["same", "same"]], [["abc", "abd", "abe"]]],
    oracle=lcp_oracle, gen=lcp_gen, n_random=25,
    solutions=[
        sol("Vertical scanning", "O(S)", "O(1)",
            "Take the first word as a reference. For each column i check that every other word has the same character at i; return the prefix before the first mismatch.",
            """
class Solution:
    def longestCommonPrefix(self, strs: list[str]) -> str:
        for i, ch in enumerate(strs[0]):
            for word in strs[1:]:
                if i >= len(word) or word[i] != ch:
                    return strs[0][:i]
        return strs[0]
"""),
        sol("Sort and compare first and last", "O(S + n log n)", "O(1)",
            "After sorting alphabetically, the two most different words are the first and the last. Their common prefix is the prefix shared by everything in between.",
            """
class Solution:
    def longestCommonPrefix(self, strs: list[str]) -> str:
        ordered = sorted(strs)
        first, last = ordered[0], ordered[-1]
        i = 0
        while i < len(first) and i < len(last) and first[i] == last[i]:
            i += 1
        return first[:i]
"""),
    ],
)


PROBLEMS = [TWO_SUM, LSW, CWMW, THREE_SUM, REMOVE_DUP, GROUP_ANAGRAMS, MAX_SUBARRAY, MERGE_INTERVALS, STOCK,
            VALID_PALINDROME, SINGLE_NUMBER, CONTAINS_DUPLICATE, PRODUCT_EXCEPT_SELF, VALID_ANAGRAM, LCP]
