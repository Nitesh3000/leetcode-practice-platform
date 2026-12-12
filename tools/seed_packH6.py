"""Seed pack H6: more class-based design problems."""
import bisect
from collections import defaultdict, deque

from seedlib import E, sol
from seed_packH5 import dz, seq, simulate


# ------------------------------------------------------------ 346 Moving Average from Data Stream
class NaiveMA:
    def __init__(self, size):
        self.k, self.a = size, []

    def next(self, val):
        self.a.append(val)
        w = self.a[-self.k:]
        return sum(w) / len(w)


def g346(rng):
    return seq("MovingAverage", [rng.randint(1, 5)], [("next", rng.randint(-10, 20)) for _ in range(rng.randint(4, 16))])


P346 = dz(346, "moving-average-from-data-stream", "Moving Average from Data Stream", "Easy", ["design", "queue", "data-stream"], "MovingAverage", "size: int",
          ["next(self, val: int) -> float"],
          desc=["<code>MovingAverage(size)</code> keeps a window over the most recent <code>size</code> numbers of a stream. Each call <code>next(val)</code> adds a new number and returns the average of the numbers currently in the window; while fewer than <code>size</code> numbers have arrived, the average is taken over all of them.",
                "Answers are compared with a small tolerance."],
          examples=[E(ops=["MovingAverage", "next", "next", "next", "next"], args=[[3], [1], [10], [3], [5]], expected=[None, 1.0, 5.5, 4.666666666666667, 6.0],
                      why="The windows are [1], [1,10], [1,10,3] and [10,3,5].")],
          constraints=["1 <= size <= 1000", "-10^5 <= val <= 10^5", "At most 10^4 calls"],
          hints=["Only the last size values matter.", "Keep them in a queue together with their running sum.", "When the queue grows beyond size, pop the oldest value and subtract it from the sum."],
          edges=[seq("MovingAverage", [1], [("next", 5), ("next", -3)]), seq("MovingAverage", [3], [("next", 0), ("next", 0), ("next", 0), ("next", 9)]),
                 seq("MovingAverage", [2], [("next", -4), ("next", 4), ("next", 8)])],
          oracle=lambda ops, args: simulate(NaiveMA, ops, args), gen=g346, n_random=24,
          solutions=[sol("Queue and running sum", "O(1) per call", "O(size)", "Keep a deque and the sum of its contents.",
                         "\nfrom collections import deque\n\n\nclass MovingAverage:\n\n    def __init__(self, size: int):\n        self.k = size\n        self.q = deque()\n        self.total = 0\n\n    def next(self, val: int) -> float:\n        self.q.append(val)\n        self.total += val\n        if len(self.q) > self.k:\n            self.total -= self.q.popleft()\n        return self.total / len(self.q)\n"),
                  sol("Circular buffer", "O(1) per call", "O(size)", "Overwrite the oldest slot of a fixed array and adjust the sum.",
                      "\nclass MovingAverage:\n\n    def __init__(self, size: int):\n        self.buf = [0] * size\n        self.k = size\n        self.count = 0\n        self.total = 0\n\n    def next(self, val: int) -> float:\n        i = self.count % self.k\n        self.total += val - self.buf[i]\n        self.buf[i] = val\n        self.count += 1\n        return self.total / min(self.count, self.k)\n")])


# ------------------------------------------------------------ 359 Logger Rate Limiter
class NaiveLogger:
    def __init__(self):
        self.last = {}

    def shouldPrintMessage(self, t, m):
        if m in self.last and t - self.last[m] < 10:
            return False
        self.last[m] = t
        return True


def g359(rng):
    t, calls = 1, []
    for _ in range(rng.randint(5, 20)):
        t += rng.choice([0, 1, 3, 9, 10, 11])
        calls.append(("shouldPrintMessage", t, rng.choice(["a", "b", "c"])))
    return seq("Logger", [], calls)


P359 = dz(359, "logger-rate-limiter", "Logger Rate Limiter", "Easy", ["design", "hash-table"], "Logger", "",
          ["shouldPrintMessage(self, timestamp: int, message: str) -> bool"],
          desc=["A logger receives a stream of messages with timestamps (in seconds, non-decreasing). The same message text may be printed at most once every 10 seconds.",
                "<code>shouldPrintMessage(timestamp, message)</code> returns <code>True</code> and counts the message as printed when it was <b>not</b> printed during the previous 10 seconds, that is, when no earlier printing of the same message happened at a time <code>t</code> with <code>timestamp - t &lt; 10</code>. Otherwise it returns <code>False</code> and does not update anything."],
          examples=[E(ops=["Logger", "shouldPrintMessage", "shouldPrintMessage", "shouldPrintMessage", "shouldPrintMessage"], args=[[], [1, "foo"], [2, "bar"], [3, "foo"], [11, "foo"]], expected=[None, True, True, False, True],
                      why="foo printed at time 1 is blocked until time 11.")],
          constraints=["0 <= timestamp <= 10^9", "Timestamps never decrease", "1 <= message.length <= 30"],
          hints=["Remember, for each message, the time it was last printed.", "A denied message must not move that time forward.", "Allow when the message is new or timestamp - last >= 10."],
          edges=[seq("Logger", [], [("shouldPrintMessage", 0, "a"), ("shouldPrintMessage", 9, "a"), ("shouldPrintMessage", 10, "a"), ("shouldPrintMessage", 19, "a"), ("shouldPrintMessage", 20, "a")]),
                 seq("Logger", [], [("shouldPrintMessage", 5, "x"), ("shouldPrintMessage", 5, "y"), ("shouldPrintMessage", 5, "x")])],
          oracle=lambda ops, args: simulate(NaiveLogger, ops, args), gen=g359, n_random=24,
          solutions=[sol("Dictionary of last print times", "O(1) per call", "O(distinct messages)", "Map each message to the time it was last printed.",
                         "\nclass Logger:\n\n    def __init__(self):\n        self.last = {}\n\n    def shouldPrintMessage(self, timestamp: int, message: str) -> bool:\n        if message in self.last and timestamp - self.last[message] < 10:\n            return False\n        self.last[message] = timestamp\n        return True\n"),
                  sol("Queue with expiry", "O(1) amortised", "O(messages in the last 10 s)", "Keep a queue of (time, message) and a set of live messages; expire entries older than 10 seconds before each query.",
                      "\nfrom collections import deque\n\n\nclass Logger:\n\n    def __init__(self):\n        self.q = deque()\n        self.live = set()\n\n    def shouldPrintMessage(self, timestamp: int, message: str) -> bool:\n        while self.q and timestamp - self.q[0][0] >= 10:\n            self.live.discard(self.q.popleft()[1])\n        if message in self.live:\n            return False\n        self.live.add(message)\n        self.q.append((timestamp, message))\n        return True\n")])


# ------------------------------------------------------------ 1472 Design Browser History
class NaiveBrowser:
    def __init__(self, home):
        self.h, self.i = [home], 0

    def visit(self, url):
        self.h = self.h[:self.i + 1] + [url]
        self.i += 1

    def back(self, steps):
        self.i = max(0, self.i - steps)
        return self.h[self.i]

    def forward(self, steps):
        self.i = min(len(self.h) - 1, self.i + steps)
        return self.h[self.i]


def g1472(rng):
    calls = []
    for _ in range(rng.randint(5, 20)):
        r = rng.random()
        if r < 0.35:
            calls.append(("visit", rng.choice("abcdefgh") + ".com"))
        elif r < 0.7:
            calls.append(("back", rng.randint(1, 4)))
        else:
            calls.append(("forward", rng.randint(1, 4)))
    return seq("BrowserHistory", ["home.com"], calls)


P1472 = dz(1472, "design-browser-history", "Design Browser History", "Medium", ["design", "array", "linked-list", "stack"], "BrowserHistory", "homepage: str",
           ["visit(self, url: str) -> None", "back(self, steps: int) -> str", "forward(self, steps: int) -> str"],
           desc=["Model a browser tab's history. <code>BrowserHistory(homepage)</code> starts on the homepage. <code>visit(url)</code> opens a new page and <b>erases all forward history</b>. <code>back(steps)</code> moves back at most <code>steps</code> pages (stopping at the first page) and returns the current URL; <code>forward(steps)</code> moves forward at most <code>steps</code> pages (stopping at the last page) and returns the current URL."],
           examples=[E(ops=["BrowserHistory", "visit", "visit", "back", "back", "forward", "visit", "forward", "back"], args=[["a.com"], ["b.com"], ["c.com"], [1], [1], [1], ["d.com"], [2], [2]],
                       expected=[None, None, None, "b.com", "a.com", "b.com", None, "d.com", "a.com"], why="visit(d.com) removes c.com, so forward(2) cannot move.")],
           constraints=["1 <= url.length <= 20", "1 <= steps <= 100", "At most 5000 calls"],
           hints=["Keep the list of pages and the index of the current page.", "Visiting truncates the list after the current index, then appends.", "back and forward clamp the index to [0, len - 1]."],
           edges=[seq("BrowserHistory", ["x"], [("back", 5), ("forward", 5)]), seq("BrowserHistory", ["x"], [("visit", "y"), ("back", 1), ("visit", "z"), ("forward", 1), ("back", 1)]),
                  seq("BrowserHistory", ["x"], [("visit", "a"), ("visit", "b"), ("visit", "c"), ("back", 2), ("forward", 100), ("back", 100)])],
           oracle=lambda ops, args: simulate(NaiveBrowser, ops, args), gen=g1472, n_random=24,
           solutions=[sol("List with a cursor", "O(1) amortised", "O(n)", "Truncate with slice assignment on visit and clamp the cursor on moves.",
                          "\nclass BrowserHistory:\n\n    def __init__(self, homepage: str):\n        self.pages = [homepage]\n        self.cur = 0\n\n    def visit(self, url: str) -> None:\n        del self.pages[self.cur + 1:]\n        self.pages.append(url)\n        self.cur += 1\n\n    def back(self, steps: int) -> str:\n        self.cur = max(0, self.cur - steps)\n        return self.pages[self.cur]\n\n    def forward(self, steps: int) -> str:\n        self.cur = min(len(self.pages) - 1, self.cur + steps)\n        return self.pages[self.cur]\n"),
                   sol("Two stacks", "O(steps) per move", "O(n)", "A back stack holds pages behind the current one and a forward stack the pages ahead.",
                       "\nclass BrowserHistory:\n\n    def __init__(self, homepage: str):\n        self.back_s = []\n        self.fwd_s = []\n        self.cur = homepage\n\n    def visit(self, url: str) -> None:\n        self.back_s.append(self.cur)\n        self.cur = url\n        self.fwd_s = []\n\n    def back(self, steps: int) -> str:\n        while steps and self.back_s:\n            self.fwd_s.append(self.cur)\n            self.cur = self.back_s.pop()\n            steps -= 1\n        return self.cur\n\n    def forward(self, steps: int) -> str:\n        while steps and self.fwd_s:\n            self.back_s.append(self.cur)\n            self.cur = self.fwd_s.pop()\n            steps -= 1\n        return self.cur\n")])


# ------------------------------------------------------------ 1352 Product of the Last K Numbers
class NaiveProd:
    def __init__(self):
        self.a = []

    def add(self, n):
        self.a.append(n)

    def getProduct(self, k):
        r = 1
        for x in self.a[-k:]:
            r *= x
        return r


def g1352(rng):
    calls, n = [], 0
    for _ in range(rng.randint(5, 22)):
        if n == 0 or rng.random() < 0.55:
            calls.append(("add", rng.choice([0, 1, 2, 3, 4, 5])))
            n += 1
        else:
            calls.append(("getProduct", rng.randint(1, n)))
    return seq("ProductOfNumbers", [], calls)


P1352 = dz(1352, "product-of-the-last-k-numbers", "Product of the Last K Numbers", "Medium", ["design", "prefix-sum", "math", "data-stream"], "ProductOfNumbers", "",
           ["add(self, num: int) -> None", "getProduct(self, k: int) -> int"],
           desc=["Maintain a growing stream of non-negative integers. <code>add(num)</code> appends a number to the stream; <code>getProduct(k)</code> returns the product of the last <code>k</code> numbers. The stream always holds at least <code>k</code> numbers when <code>getProduct</code> is called, and every product fits in a 64-bit integer.",
                 "Aim for O(1) per operation, including when zeros appear."],
           examples=[E(ops=["ProductOfNumbers", "add", "add", "add", "add", "add", "getProduct", "getProduct", "getProduct", "add", "getProduct"], args=[[], [3], [0], [2], [5], [4], [2], [3], [4], [8], [2]],
                       expected=[None, None, None, None, None, None, 20, 40, 0, None, 32])],
           constraints=["0 <= num <= 100", "1 <= k <= number of elements added so far", "At most 4 * 10^4 calls", "Products fit in 32 bits for the original constraints; here they fit in 64 bits"],
           hints=["Prefix products let you divide: product of the last k = prefix[n] / prefix[n - k].", "A zero breaks prefix products. When a zero is added, forget all earlier history (restart the prefix list).",
                  "If k reaches back past the last zero, the answer is 0; otherwise use the division."],
           edges=[seq("ProductOfNumbers", [], [("add", 7), ("getProduct", 1)]), seq("ProductOfNumbers", [], [("add", 0), ("getProduct", 1), ("add", 5), ("getProduct", 1), ("getProduct", 2)]),
                  seq("ProductOfNumbers", [], [("add", 2), ("add", 3), ("add", 4), ("getProduct", 3), ("getProduct", 1)])],
           oracle=lambda ops, args: simulate(NaiveProd, ops, args), gen=g1352, n_random=26,
           solutions=[sol("Prefix products reset by zeros", "O(1) per call", "O(n)", "Keep prefix products starting from 1; a zero clears the list. If k exceeds the stored length a zero is inside the window.",
                          "\nclass ProductOfNumbers:\n\n    def __init__(self):\n        self.pre = [1]\n\n    def add(self, num: int) -> None:\n        if num == 0:\n            self.pre = [1]\n        else:\n            self.pre.append(self.pre[-1] * num)\n\n    def getProduct(self, k: int) -> int:\n        if k >= len(self.pre):\n            return 0\n        return self.pre[-1] // self.pre[-1 - k]\n"),
                   sol("Multiply the tail directly", "O(k) per query", "O(n)", "Store the numbers and multiply the last k on each query.",
                       "\nclass ProductOfNumbers:\n\n    def __init__(self):\n        self.a = []\n\n    def add(self, num: int) -> None:\n        self.a.append(num)\n\n    def getProduct(self, k: int) -> int:\n        r = 1\n        for x in self.a[-k:]:\n            r *= x\n        return r\n")])


# ------------------------------------------------------------ 1429 First Unique Number
class NaiveFU:
    def __init__(self, nums):
        self.a = list(nums)

    def showFirstUnique(self):
        for x in self.a:
            if self.a.count(x) == 1:
                return x
        return -1

    def add(self, v):
        self.a.append(v)


def g1429(rng):
    nums = [rng.randint(1, 5) for _ in range(rng.randint(0, 5))]
    calls = [(rng.choice(["add", "showFirstUnique"]),) for _ in range(rng.randint(5, 18))]
    calls = [("add", rng.randint(1, 6)) if c[0] == "add" else c for c in calls]
    return seq("FirstUnique", [nums], calls)


P1429 = dz(1429, "first-unique-number", "First Unique Number", "Medium", ["design", "hash-table", "queue", "data-stream"], "FirstUnique", "nums: list[int]",
           ["showFirstUnique(self) -> int", "add(self, value: int) -> None"],
           desc=["<code>FirstUnique(nums)</code> starts with a queue of numbers. <code>showFirstUnique()</code> returns the value of the <b>first</b> number in the queue that occurs exactly once in the whole queue, or <code>-1</code> if there is none. <code>add(value)</code> appends a number to the end of the queue."],
           examples=[E(ops=["FirstUnique", "showFirstUnique", "add", "showFirstUnique", "add", "showFirstUnique", "add", "showFirstUnique"], args=[[[2, 3, 5]], [], [5], [], [2], [], [3], []],
                       expected=[None, 2, None, 2, None, 3, None, -1])],
           constraints=["0 <= nums.length <= 10^5", "1 <= nums[i], value <= 10^8", "At most 5 * 10^4 calls"],
           hints=["Counting occurrences is easy; the hard part is finding the first unique one fast.", "Keep a queue of candidates in arrival order plus a count dictionary.",
                  "In showFirstUnique, pop from the front of the queue while its count is greater than 1 (lazy deletion)."],
           edges=[seq("FirstUnique", [[]], [("showFirstUnique",), ("add", 1), ("showFirstUnique",), ("add", 1), ("showFirstUnique",)]),
                  seq("FirstUnique", [[7, 7, 7, 7]], [("showFirstUnique",), ("add", 3), ("showFirstUnique",)]),
                  seq("FirstUnique", [[1, 2, 3]], [("add", 1), ("showFirstUnique",), ("add", 2), ("showFirstUnique",), ("add", 3), ("showFirstUnique",)])],
           oracle=lambda ops, args: simulate(NaiveFU, ops, args), gen=g1429, n_random=26,
           solutions=[sol("Counts and a lazy queue", "O(1) amortised", "O(n)", "Count every value; keep a queue of values in arrival order and drop front entries whose count exceeds one when asked.",
                          "\nfrom collections import Counter, deque\n\n\nclass FirstUnique:\n\n    def __init__(self, nums: list[int]):\n        self.cnt = Counter(nums)\n        self.q = deque(nums)\n\n    def showFirstUnique(self) -> int:\n        while self.q and self.cnt[self.q[0]] > 1:\n            self.q.popleft()\n        return self.q[0] if self.q else -1\n\n    def add(self, value: int) -> None:\n        self.cnt[value] += 1\n        self.q.append(value)\n"),
                   sol("Count every query", "O(n) per query", "O(n)", "Scan the whole list with a counter each time.",
                       "\nfrom collections import Counter\n\n\nclass FirstUnique:\n\n    def __init__(self, nums: list[int]):\n        self.a = list(nums)\n\n    def showFirstUnique(self) -> int:\n        c = Counter(self.a)\n        for x in self.a:\n            if c[x] == 1:\n                return x\n        return -1\n\n    def add(self, value: int) -> None:\n        self.a.append(value)\n")])


# ------------------------------------------------------------ 716 Max Stack
class NaiveMaxStack:
    def __init__(self):
        self.a = []

    def push(self, x):
        self.a.append(x)

    def pop(self):
        return self.a.pop()

    def top(self):
        return self.a[-1]

    def peekMax(self):
        return max(self.a)

    def popMax(self):
        m = max(self.a)
        i = len(self.a) - 1 - self.a[::-1].index(m)
        del self.a[i]
        return m


def g716(rng):
    calls, n = [], 0
    for _ in range(rng.randint(6, 22)):
        if n == 0 or rng.random() < 0.45:
            calls.append(("push", rng.randint(1, 6)))
            n += 1
        else:
            op = rng.choice(["pop", "top", "peekMax", "popMax"])
            calls.append((op,))
            if op in ("pop", "popMax"):
                n -= 1
    return seq("MaxStack", [], calls)


P716 = dz(716, "max-stack", "Max Stack", "Hard", ["design", "stack", "heap", "linked-list"], "MaxStack", "",
          ["push(self, x: int) -> None", "pop(self) -> int", "top(self) -> int", "peekMax(self) -> int", "popMax(self) -> int"],
          desc=["Design a stack that can also report and remove its maximum. <code>push(x)</code>, <code>pop()</code> and <code>top()</code> behave like an ordinary stack. <code>peekMax()</code> returns the largest element without removing it. <code>popMax()</code> removes and returns the largest element; if the maximum occurs several times, remove the one nearest to the <b>top</b>.",
                "The tests never call <code>pop</code>, <code>top</code>, <code>peekMax</code> or <code>popMax</code> on an empty stack."],
          examples=[E(ops=["MaxStack", "push", "push", "push", "top", "popMax", "top", "peekMax", "pop", "top"], args=[[], [5], [1], [5], [], [], [], [], [], []], expected=[None, None, None, None, 5, 5, 1, 5, 1, 5])],
          constraints=["-10^7 <= x <= 10^7", "At most 10^4 calls"],
          hints=["A normal min/max stack gives peekMax in O(1) but popMax is the hard part.", "Two stacks: the main stack and a helper. For popMax, pop elements into the helper until you reach the maximum, remove it, then push the helper's contents back.",
                 "For O(log n), use a heap with lazy deletion plus a set of removed ids."],
          edges=[seq("MaxStack", [], [("push", 3), ("peekMax",), ("popMax",)]), seq("MaxStack", [], [("push", 2), ("push", 2), ("push", 2), ("popMax",), ("popMax",), ("top",)]),
                 seq("MaxStack", [], [("push", 1), ("push", 9), ("push", 4), ("popMax",), ("top",), ("peekMax",)])],
          oracle=lambda ops, args: simulate(NaiveMaxStack, ops, args), gen=g716, n_random=26,
          solutions=[sol("Stack with running maxima; popMax via helper stack", "O(n) popMax, O(1) others", "O(n)", "Each stack entry stores the maximum so far. popMax pops down to the nearest maximum, removes it and re-pushes the others (recomputing running maxima).",
                         "\nclass MaxStack:\n\n    def __init__(self):\n        self.s = []\n\n    def push(self, x: int) -> None:\n        self.s.append((x, max(x, self.s[-1][1]) if self.s else x))\n\n    def pop(self) -> int:\n        return self.s.pop()[0]\n\n    def top(self) -> int:\n        return self.s[-1][0]\n\n    def peekMax(self) -> int:\n        return self.s[-1][1]\n\n    def popMax(self) -> int:\n        m = self.s[-1][1]\n        tmp = []\n        while self.s[-1][0] != m:\n            tmp.append(self.s.pop()[0])\n        self.s.pop()\n        while tmp:\n            self.push(tmp.pop())\n        return m\n"),
                  sol("Heap with lazy deletion", "O(log n) amortised", "O(n)", "Give every push an id. A max-heap ordered by (value, id) and the stack both hold ids; removing from one marks the id dead so the other discards it later.",
                      "\nimport heapq\n\n\nclass MaxStack:\n\n    def __init__(self):\n        self.stack = []\n        self.heap = []\n        self.dead = set()\n        self.uid = 0\n\n    def push(self, x: int) -> None:\n        self.uid += 1\n        self.stack.append((x, self.uid))\n        heapq.heappush(self.heap, (-x, -self.uid))\n\n    def _clean_stack(self):\n        while self.stack[-1][1] in self.dead:\n            self.stack.pop()\n\n    def _clean_heap(self):\n        while -self.heap[0][1] in self.dead:\n            heapq.heappop(self.heap)\n\n    def pop(self) -> int:\n        self._clean_stack()\n        x, i = self.stack.pop()\n        self.dead.add(i)\n        return x\n\n    def top(self) -> int:\n        self._clean_stack()\n        return self.stack[-1][0]\n\n    def peekMax(self) -> int:\n        self._clean_heap()\n        return -self.heap[0][0]\n\n    def popMax(self) -> int:\n        self._clean_heap()\n        x, i = heapq.heappop(self.heap)\n        self.dead.add(-i)\n        return -x\n")])


# ------------------------------------------------------------ 1244 Design A Leaderboard
class NaiveLB:
    def __init__(self):
        self.s = defaultdict(int)

    def addScore(self, p, v):
        self.s[p] += v

    def top(self, k):
        return sum(sorted(self.s.values(), reverse=True)[:k])

    def reset(self, p):
        self.s[p] = 0


def g1244(rng):
    calls = []
    for _ in range(rng.randint(6, 22)):
        r = rng.random()
        if r < 0.5:
            calls.append(("addScore", rng.randint(1, 6), rng.randint(1, 50)))
        elif r < 0.75:
            calls.append(("top", rng.randint(1, 4)))
        else:
            calls.append(("reset", rng.randint(1, 6)))
    # reset only for players seen, top only when enough players; fix up by filtering
    seen, out = set(), []
    for c in calls:
        if c[0] == "addScore":
            seen.add(c[1])
            out.append(c)
        elif c[0] == "reset" and c[1] in seen:
            out.append(c)
        elif c[0] == "top" and len(seen) >= c[1]:
            out.append(c)
    return seq("Leaderboard", [], out or [("addScore", 1, 1)])


P1244 = dz(1244, "design-a-leaderboard", "Design A Leaderboard", "Medium", ["design", "hash-table", "sorting"], "Leaderboard", "",
           ["addScore(self, playerId: int, score: int) -> None", "top(self, K: int) -> int", "reset(self, playerId: int) -> None"],
           desc=["Keep a leaderboard. <code>addScore(playerId, score)</code> adds <code>score</code> to the player's total (a new player starts at 0). <code>top(K)</code> returns the sum of the <code>K</code> highest totals. <code>reset(playerId)</code> sets the player's total back to 0 (the player stays on the board).",
                 "<code>reset</code> is only called for players that have been added, and <code>top(K)</code> only when at least <code>K</code> players exist."],
           examples=[E(ops=["Leaderboard", "addScore", "addScore", "addScore", "addScore", "addScore", "top", "reset", "addScore", "top"], args=[[], [1, 73], [2, 56], [3, 39], [4, 51], [5, 4], [1], [1], [2, 51], [2]],
                       expected=[None, None, None, None, None, None, 73, None, None, 158])],
           constraints=["1 <= playerId, K <= 10^4", "1 <= score <= 100", "At most 1000 calls"],
           hints=["A dictionary from player to total handles addScore and reset.", "top(K) needs the K largest totals: sort them, or use heapq.nlargest.", "Sorting all values each call is fine for these limits; nlargest is O(n log K)."],
           edges=[seq("Leaderboard", [], [("addScore", 1, 5), ("top", 1), ("reset", 1), ("top", 1)]), seq("Leaderboard", [], [("addScore", 1, 5), ("addScore", 2, 5), ("top", 2), ("addScore", 1, 5), ("top", 1)])],
           oracle=lambda ops, args: simulate(NaiveLB, ops, args), gen=g1244, n_random=26,
           solutions=[sol("Dictionary and nlargest", "O(n log K) per top", "O(n)", "Totals in a dictionary; top uses heapq.nlargest.",
                          "\nimport heapq\nfrom collections import defaultdict\n\n\nclass Leaderboard:\n\n    def __init__(self):\n        self.s = defaultdict(int)\n\n    def addScore(self, playerId: int, score: int) -> None:\n        self.s[playerId] += score\n\n    def top(self, K: int) -> int:\n        return sum(heapq.nlargest(K, self.s.values()))\n\n    def reset(self, playerId: int) -> None:\n        self.s[playerId] = 0\n"),
                   sol("Dictionary and full sort", "O(n log n) per top", "O(n)", "Same dictionary, but sort all totals descending.",
                       "\nclass Leaderboard:\n\n    def __init__(self):\n        self.s = {}\n\n    def addScore(self, playerId: int, score: int) -> None:\n        self.s[playerId] = self.s.get(playerId, 0) + score\n\n    def top(self, K: int) -> int:\n        return sum(sorted(self.s.values(), reverse=True)[:K])\n\n    def reset(self, playerId: int) -> None:\n        self.s[playerId] = 0\n")])


# ------------------------------------------------------------ 2349 Design a Number Container System
class NaiveNC:
    def __init__(self):
        self.m = {}

    def change(self, i, n):
        self.m[i] = n

    def find(self, n):
        c = [i for i, v in self.m.items() if v == n]
        return min(c) if c else -1


def g2349(rng):
    calls = []
    for _ in range(rng.randint(6, 22)):
        if rng.random() < 0.55:
            calls.append(("change", rng.randint(1, 6), rng.randint(1, 3)))
        else:
            calls.append(("find", rng.randint(1, 3)))
    return seq("NumberContainers", [], calls)


P2349 = dz(2349, "design-a-number-container-system", "Design a Number Container System", "Medium", ["design", "hash-table", "heap", "ordered-set"], "NumberContainers", "",
           ["change(self, index: int, number: int) -> None", "find(self, number: int) -> int"],
           desc=["There are infinitely many numbered containers, each initially empty. <code>change(index, number)</code> puts <code>number</code> into container <code>index</code>, replacing whatever was there. <code>find(number)</code> returns the <b>smallest</b> container index that currently holds <code>number</code>, or <code>-1</code> if no container does."],
           examples=[E(ops=["NumberContainers", "find", "change", "change", "change", "change", "find", "change", "find"], args=[[], [10], [2, 10], [1, 10], [3, 10], [5, 10], [10], [1, 20], [10]],
                       expected=[None, -1, None, None, None, None, 1, None, 2])],
           constraints=["1 <= index, number <= 10^9", "At most 10^5 calls"],
           hints=["Keep container -> number and number -> set of containers.", "On change, remove the index from the old number's set before adding it to the new one.", "Use a min-heap per number with lazy deletion (check the index still holds that number), or a sorted structure."],
           edges=[seq("NumberContainers", [], [("find", 1)]), seq("NumberContainers", [], [("change", 5, 1), ("change", 5, 2), ("find", 1), ("find", 2)]),
                  seq("NumberContainers", [], [("change", 3, 7), ("change", 1, 7), ("change", 1, 8), ("find", 7), ("find", 8)])],
           oracle=lambda ops, args: simulate(NaiveNC, ops, args), gen=g2349, n_random=26,
           solutions=[sol("Min-heap per number with lazy deletion", "O(log n) amortised", "O(n)", "Push the index into the heap of the new number on every change; on find, pop stale tops whose container no longer holds that number.",
                          "\nimport heapq\nfrom collections import defaultdict\n\n\nclass NumberContainers:\n\n    def __init__(self):\n        self.at = {}\n        self.heaps = defaultdict(list)\n\n    def change(self, index: int, number: int) -> None:\n        self.at[index] = number\n        heapq.heappush(self.heaps[number], index)\n\n    def find(self, number: int) -> int:\n        h = self.heaps[number]\n        while h and self.at.get(h[0]) != number:\n            heapq.heappop(h)\n        return h[0] if h else -1\n"),
                   sol("Scan all containers", "O(n) per find", "O(n)", "Keep only the index -> number dictionary and scan it.",
                       "\nclass NumberContainers:\n\n    def __init__(self):\n        self.at = {}\n\n    def change(self, index: int, number: int) -> None:\n        self.at[index] = number\n\n    def find(self, number: int) -> int:\n        best = -1\n        for i, v in self.at.items():\n            if v == number and (best == -1 or i < best):\n                best = i\n        return best\n")])


# ------------------------------------------------------------ 1166 Design File System
class NaiveFS:
    def __init__(self):
        self.m = {}

    def createPath(self, path, value):
        parent = path.rsplit("/", 1)[0]
        if path in self.m or (parent and parent not in self.m):
            return False
        self.m[path] = value
        return True

    def get(self, path):
        return self.m.get(path, -1)


def g1166(rng):
    names = ["/a", "/b", "/a/x", "/a/y", "/b/x", "/a/x/z"]
    calls = []
    for _ in range(rng.randint(6, 20)):
        p = rng.choice(names)
        calls.append(("createPath", p, rng.randint(1, 9)) if rng.random() < 0.6 else ("get", p))
    return seq("FileSystem", [], calls)


P1166 = dz(1166, "design-file-system", "Design File System", "Medium", ["design", "hash-table", "string", "trie"], "FileSystem", "",
           ["createPath(self, path: str, value: int) -> bool", "get(self, path: str) -> int"],
           desc=["Build a tiny file system that maps paths such as <code>/a/b</code> to integer values. <code>createPath(path, value)</code> creates the path and returns <code>True</code>, unless the path already exists or its <b>parent</b> does not exist, in which case it returns <code>False</code> and changes nothing. The parent of <code>/a</code> is the root, which always exists.",
                 "<code>get(path)</code> returns the value of the path, or <code>-1</code> if it does not exist."],
           examples=[E(ops=["FileSystem", "createPath", "get", "createPath", "createPath", "get"], args=[[], ["/a", 1], ["/a"], ["/a/b", 2], ["/c/d", 3], ["/c"]], expected=[None, True, 1, True, False, -1])],
           constraints=["2 <= path.length <= 100", "Paths start with / and contain lowercase letters and slashes, with no trailing slash", "1 <= value <= 10^9", "At most 10^4 calls"],
           hints=["A dictionary from full path to value is enough.", "The parent of a path is everything before its last slash.", "createPath fails if the path exists or the (non-empty) parent is missing."],
           edges=[seq("FileSystem", [], [("get", "/a"), ("createPath", "/a/b", 1), ("createPath", "/a", 2), ("createPath", "/a/b", 3), ("get", "/a/b")]),
                  seq("FileSystem", [], [("createPath", "/leet", 1), ("createPath", "/leet/code", 2), ("createPath", "/leet/code/x", 3), ("get", "/leet/code/x"), ("createPath", "/leet/co/x", 4)])],
           oracle=lambda ops, args: simulate(NaiveFS, ops, args), gen=g1166, n_random=26,
           solutions=[sol("Dictionary of paths", "O(L) per call", "O(total path length)", "Store every path; verify the parent exists before creating.",
                          "\nclass FileSystem:\n\n    def __init__(self):\n        self.m = {}\n\n    def createPath(self, path: str, value: int) -> bool:\n        parent = path[:path.rfind('/')]\n        if path in self.m or (parent and parent not in self.m):\n            return False\n        self.m[path] = value\n        return True\n\n    def get(self, path: str) -> int:\n        return self.m.get(path, -1)\n"),
                   sol("Trie of path components", "O(depth) per call", "O(total path length)", "Walk a tree of nested dictionaries, one node per path component.",
                       "\nclass FileSystem:\n\n    def __init__(self):\n        self.root = {}\n\n    def createPath(self, path: str, value: int) -> bool:\n        parts = path.split('/')[1:]\n        node = self.root\n        for p in parts[:-1]:\n            if p not in node:\n                return False\n            node = node[p][1]\n        if parts[-1] in node:\n            return False\n        node[parts[-1]] = [value, {}]\n        return True\n\n    def get(self, path: str) -> int:\n        node = {'': [-1, self.root]}\n        cur = node['']\n        for p in path.split('/')[1:]:\n            if p not in cur[1]:\n                return -1\n            cur = cur[1][p]\n        return cur[0]\n")])


# ------------------------------------------------------------ 1797 Design Authentication Manager
class NaiveAuth:
    def __init__(self, ttl):
        self.ttl, self.t = ttl, {}

    def generate(self, tid, now):
        self.t[tid] = now + self.ttl

    def renew(self, tid, now):
        if tid in self.t and self.t[tid] > now:
            self.t[tid] = now + self.ttl

    def countUnexpiredTokens(self, now):
        return sum(1 for e in self.t.values() if e > now)


def g1797(rng):
    now, calls, made = 0, [], 0
    for _ in range(rng.randint(6, 20)):
        now += rng.randint(1, 4)
        op = rng.choice(["generate", "renew", "countUnexpiredTokens"])
        if op == "countUnexpiredTokens":
            calls.append((op, now))
        elif op == "generate":
            made += 1
            calls.append((op, "t%d" % made, now))
        else:
            calls.append((op, "t%d" % rng.randint(1, max(made, 1)), now))
    return seq("AuthenticationManager", [rng.randint(2, 6)], calls)


P1797 = dz(1797, "design-authentication-manager", "Design Authentication Manager", "Medium", ["design", "hash-table"], "AuthenticationManager", "timeToLive: int",
           ["generate(self, tokenId: str, currentTime: int) -> None", "renew(self, tokenId: str, currentTime: int) -> None", "countUnexpiredTokens(self, currentTime: int) -> int"],
           desc=["Tokens live for <code>timeToLive</code> seconds. <code>generate(tokenId, currentTime)</code> creates a token that expires at <code>currentTime + timeToLive</code>. <code>renew(tokenId, currentTime)</code> pushes the expiry to <code>currentTime + timeToLive</code>, but only if the token exists and has <b>not expired</b> yet; otherwise it is ignored. A token expires at the very moment its expiry time is reached: at time <code>t</code> it is alive only if <code>t &lt; expiry</code>.",
                 "<code>countUnexpiredTokens(currentTime)</code> returns how many tokens are alive at that time. Times in calls never decrease; a token id is generated at most once."],
           examples=[E(ops=["AuthenticationManager", "renew", "generate", "countUnexpiredTokens", "generate", "renew", "renew", "countUnexpiredTokens"], args=[[5], ["aaa", 1], ["aaa", 2], [6], ["bbb", 7], ["aaa", 8], ["bbb", 10], [15]],
                       expected=[None, None, None, 1, None, None, None, 0])],
           constraints=["1 <= timeToLive <= 10^8", "1 <= currentTime <= 10^8", "currentTime never decreases from one call to the next", "At most 2000 calls"],
           hints=["A dictionary from token to its expiry time is all the state you need.", "Renewing requires expiry > currentTime.", "Counting can scan the dictionary; to be faster, keep tokens ordered by expiry and discard expired ones."],
           edges=[seq("AuthenticationManager", [3], [("generate", "t", 1), ("countUnexpiredTokens", 3), ("countUnexpiredTokens", 4), ("renew", "t", 4)]),
                  seq("AuthenticationManager", [3], [("generate", "t", 1), ("renew", "t", 3), ("countUnexpiredTokens", 5), ("countUnexpiredTokens", 6)])],
           oracle=lambda ops, args: simulate(NaiveAuth, ops, args), gen=g1797, n_random=26,
           solutions=[sol("Dictionary of expiry times", "O(n) per count", "O(n)", "Store each token's expiry; scan for counting.",
                          "\nclass AuthenticationManager:\n\n    def __init__(self, timeToLive: int):\n        self.ttl = timeToLive\n        self.exp = {}\n\n    def generate(self, tokenId: str, currentTime: int) -> None:\n        self.exp[tokenId] = currentTime + self.ttl\n\n    def renew(self, tokenId: str, currentTime: int) -> None:\n        if self.exp.get(tokenId, 0) > currentTime:\n            self.exp[tokenId] = currentTime + self.ttl\n\n    def countUnexpiredTokens(self, currentTime: int) -> int:\n        return sum(1 for e in self.exp.values() if e > currentTime)\n"),
                   sol("Ordered dictionary, expired purged from the front", "O(1) amortised", "O(live tokens)", "Because every renewal moves a token to the end with the newest expiry, an OrderedDict stays sorted by expiry. Drop expired ones from the front before each operation.",
                       "\nfrom collections import OrderedDict\n\n\nclass AuthenticationManager:\n\n    def __init__(self, timeToLive: int):\n        self.ttl = timeToLive\n        self.exp = OrderedDict()\n\n    def _purge(self, now):\n        while self.exp and next(iter(self.exp.values())) <= now:\n            self.exp.popitem(last=False)\n\n    def generate(self, tokenId: str, currentTime: int) -> None:\n        self._purge(currentTime)\n        self.exp[tokenId] = currentTime + self.ttl\n\n    def renew(self, tokenId: str, currentTime: int) -> None:\n        self._purge(currentTime)\n        if tokenId in self.exp:\n            del self.exp[tokenId]\n            self.exp[tokenId] = currentTime + self.ttl\n\n    def countUnexpiredTokens(self, currentTime: int) -> int:\n        self._purge(currentTime)\n        return len(self.exp)\n")])


# ------------------------------------------------------------ 225 Implement Stack using Queues
class NaiveStack:
    def __init__(self):
        self.a = []

    def push(self, x):
        self.a.append(x)

    def pop(self):
        return self.a.pop()

    def top(self):
        return self.a[-1]

    def empty(self):
        return not self.a


def g225(rng):
    calls, n = [], 0
    for _ in range(rng.randint(4, 20)):
        r = rng.random()
        if r < 0.45 or n == 0:
            if rng.random() < 0.85:
                calls.append(("push", rng.randint(1, 9)))
                n += 1
            else:
                calls.append(("empty",))
        elif r < 0.7:
            calls.append(("pop",))
            n -= 1
        elif r < 0.88:
            calls.append(("top",))
        else:
            calls.append(("empty",))
    return seq("MyStack", [], calls)


P225 = dz(225, "implement-stack-using-queues", "Implement Stack using Queues", "Easy", ["design", "stack", "queue"], "MyStack", "",
          ["push(self, x: int) -> None", "pop(self) -> int", "top(self) -> int", "empty(self) -> bool"],
          desc=["Build a last-in-first-out stack using only <b>queue</b> operations: add to the back, remove from the front, look at the front, size and emptiness (use <code>collections.deque</code> with only <code>append</code>, <code>popleft</code>, <code>[0]</code> and <code>len</code>).",
                "<code>push(x)</code> puts an element on top, <code>pop()</code> removes and returns the top element, <code>top()</code> returns it without removing and <code>empty()</code> reports whether the stack is empty. <code>pop</code> and <code>top</code> are never called on an empty stack."],
          examples=[E(ops=["MyStack", "push", "push", "top", "pop", "empty"], args=[[], [1], [2], [], [], []], expected=[None, None, None, 2, 2, False])],
          constraints=["1 <= x <= 9", "At most 100 calls"],
          hints=["A queue gives the oldest element first, a stack the newest. How can you rotate a queue?", "On push, append the new element and then rotate the queue len - 1 times so the new element comes to the front.",
                 "Then pop and top are just popleft and [0]."],
          edges=[seq("MyStack", [], [("empty",), ("push", 1), ("empty",), ("pop",), ("empty",)]), seq("MyStack", [], [("push", 1), ("push", 2), ("push", 3), ("pop",), ("push", 4), ("pop",), ("pop",), ("top",)])],
          oracle=lambda ops, args: simulate(NaiveStack, ops, args), gen=g225, n_random=24,
          solutions=[sol("One queue, rotate on push", "O(n) push, O(1) pop", "O(n)", "After appending, move every older element behind the new one.",
                         "\nfrom collections import deque\n\n\nclass MyStack:\n\n    def __init__(self):\n        self.q = deque()\n\n    def push(self, x: int) -> None:\n        self.q.append(x)\n        for _ in range(len(self.q) - 1):\n            self.q.append(self.q.popleft())\n\n    def pop(self) -> int:\n        return self.q.popleft()\n\n    def top(self) -> int:\n        return self.q[0]\n\n    def empty(self) -> bool:\n        return not self.q\n"),
                  sol("Two queues, O(n) pop", "O(1) push, O(n) pop", "O(n)", "Push goes into the main queue. For pop, move all but the last element into a second queue, take the last one, and swap the queues.",
                      "\nfrom collections import deque\n\n\nclass MyStack:\n\n    def __init__(self):\n        self.a = deque()\n        self.b = deque()\n\n    def push(self, x: int) -> None:\n        self.a.append(x)\n\n    def pop(self) -> int:\n        while len(self.a) > 1:\n            self.b.append(self.a.popleft())\n        v = self.a.popleft()\n        self.a, self.b = self.b, self.a\n        return v\n\n    def top(self) -> int:\n        while len(self.a) > 1:\n            self.b.append(self.a.popleft())\n        v = self.a[0]\n        self.b.append(self.a.popleft())\n        self.a, self.b = self.b, self.a\n        return v\n\n    def empty(self) -> bool:\n        return not self.a\n")])


PROBLEMS = [v for k, v in list(globals().items()) if k.isupper() and isinstance(v, dict) and "slug" in v]
