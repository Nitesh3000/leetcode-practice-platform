"""Seed pack H5: class-based design problems (caches, iterators, queues, counters, calendars, file systems)."""
import bisect
import re
from collections import OrderedDict, defaultdict, deque

from seedlib import E, LEETCODE, sol


def stub(cls, init, *methods):
    parts = ["class %s:\n\n    def __init__(self%s):\n        pass\n" % (cls, (", " + init) if init else "")]
    for m in methods:
        parts.append("    def %s:\n        pass\n" % m)
    return "\n".join(parts)


def dz(num, kebab, title, diff, tags, cls, init, methods, **kw):
    spec = dict(slug="%04d-%s" % (num, kebab), number=num, title=title, difficulty=diff, tags=tags, url=LEETCODE % kebab,
                style="design", function="", params=[], starter=stub(cls, init, *methods))
    spec.update(kw)
    return spec


def simulate(factory, ops, args):
    obj, out = None, []
    for k, (op, a) in enumerate(zip(ops, args)):
        if k == 0:
            obj = factory(*a)
            out.append(None)
        else:
            out.append(getattr(obj, op)(*a))
    return out


def seq(cls, ctor_args, calls):
    return {"ops": [cls] + [c[0] for c in calls], "args": [list(ctor_args)] + [list(c[1:]) for c in calls]}


# ------------------------------------------------------------ 460 LFU Cache
class NaiveLFU:
    def __init__(self, capacity):
        self.cap, self.d, self.t = capacity, {}, 0

    def get(self, key):
        if key not in self.d:
            return -1
        self.t += 1
        v, f, _ = self.d[key]
        self.d[key] = (v, f + 1, self.t)
        return v

    def put(self, key, value):
        if self.cap == 0:
            return None
        self.t += 1
        if key in self.d:
            _, f, _ = self.d[key]
            self.d[key] = (value, f + 1, self.t)
            return None
        if len(self.d) >= self.cap:
            victim = min(self.d, key=lambda k: (self.d[k][1], self.d[k][2]))
            del self.d[victim]
        self.d[key] = (value, 1, self.t)
        return None


def g460(rng):
    calls = []
    for _ in range(rng.randint(6, 26)):
        if rng.random() < 0.5:
            calls.append(("put", rng.randint(1, 5), rng.randint(1, 20)))
        else:
            calls.append(("get", rng.randint(1, 5)))
    return seq("LFUCache", [rng.randint(1, 4)], calls)


P460 = dz(460, "lfu-cache", "LFU Cache", "Hard", ["design", "hash-table", "linked-list"], "LFUCache", "capacity: int",
          ["get(self, key: int) -> int", "put(self, key: int, value: int) -> None"],
          desc=["Design a cache that evicts the <b>least frequently used</b> key when it is full. <code>LFUCache(capacity)</code> creates a cache holding at most <code>capacity</code> keys.",
                "<code>get(key)</code> returns the value of the key, or <code>-1</code> if it is absent. <code>put(key, value)</code> stores the value; if the key is new and the cache is already full, first remove one existing key: the one with the smallest <i>use count</i>, and when several keys share the smallest count, the one that was used <b>least recently</b>.",
                "The use count of a key is the number of <code>get</code> and <code>put</code> calls made on it since it was inserted (a fresh insert counts as 1; overwriting a key with <code>put</code> counts as a use). When a key is evicted its count is forgotten."],
          examples=[E(ops=["LFUCache", "put", "put", "get", "put", "get", "get", "put", "get", "get", "get"],
                      args=[[2], [1, 1], [2, 2], [1], [3, 3], [2], [3], [4, 4], [1], [3], [4]],
                      expected=[None, None, None, 1, None, -1, 3, None, -1, 3, 4],
                      why="After put(3, 3) key 2 is evicted (count 1, oldest). After put(4, 4) keys 1 and 3 both have count 2; key 1 was used less recently, so it goes.")],
          constraints=["1 <= capacity <= 10^4", "0 <= key <= 10^5, 0 <= value <= 10^9", "At most 2 * 10^5 calls; get and put should run in O(1) on average"],
          hints=["Keep a dictionary from key to (value, count) and decide how to find the eviction victim quickly.",
                 "Group keys by use count: for each count keep the keys in the order of last use (an ordered dictionary works well). Remember the smallest count currently present.",
                 "On every use, move the key from bucket c to bucket c + 1. If bucket c was the minimum and became empty, the minimum is now c + 1. A newly inserted key resets the minimum to 1."],
          edges=[seq("LFUCache", [1], [("put", 1, 1), ("get", 1), ("put", 2, 2), ("get", 1), ("get", 2)]),
                 seq("LFUCache", [1], [("get", 1)]),
                 seq("LFUCache", [2], [("put", 1, 1), ("put", 2, 2), ("get", 1), ("get", 1), ("put", 3, 3), ("get", 2), ("get", 3)]),
                 seq("LFUCache", [3], [("put", 1, 1), ("put", 2, 2), ("put", 3, 3), ("put", 1, 10), ("put", 4, 4), ("get", 2), ("get", 1)])],
          oracle=lambda ops, args: simulate(NaiveLFU, ops, args), gen=g460, n_random=24,
          solutions=[
              sol("Frequency buckets of ordered dictionaries", "O(1) per call", "O(capacity)",
                  "A dictionary maps key to value and key to count. For every count there is an ordered dictionary of keys in order of last use. The eviction victim is the oldest key of the minimum-count bucket.",
                  """
from collections import OrderedDict, defaultdict


class LFUCache:

    def __init__(self, capacity: int):
        self.cap = capacity
        self.vals = {}
        self.freq = {}
        self.buckets = defaultdict(OrderedDict)
        self.min_freq = 0

    def _touch(self, key):
        f = self.freq[key]
        del self.buckets[f][key]
        if not self.buckets[f] and self.min_freq == f:
            self.min_freq += 1
        self.freq[key] = f + 1
        self.buckets[f + 1][key] = None

    def get(self, key: int) -> int:
        if key not in self.vals:
            return -1
        self._touch(key)
        return self.vals[key]

    def put(self, key: int, value: int) -> None:
        if self.cap == 0:
            return
        if key in self.vals:
            self.vals[key] = value
            self._touch(key)
            return
        if len(self.vals) >= self.cap:
            old, _ = self.buckets[self.min_freq].popitem(last=False)
            del self.vals[old]
            del self.freq[old]
        self.vals[key] = value
        self.freq[key] = 1
        self.buckets[1][key] = None
        self.min_freq = 1
"""),
              sol("Timestamps and a linear scan", "O(capacity) per eviction", "O(capacity)",
                  "Store (value, count, last-use tick) per key and, when an eviction is needed, scan all keys for the smallest (count, tick). Simple and correct, but slow for large capacities.",
                  """
class LFUCache:

    def __init__(self, capacity: int):
        self.cap = capacity
        self.data = {}
        self.tick = 0

    def get(self, key: int) -> int:
        if key not in self.data:
            return -1
        self.tick += 1
        v, c, _ = self.data[key]
        self.data[key] = (v, c + 1, self.tick)
        return v

    def put(self, key: int, value: int) -> None:
        if self.cap == 0:
            return
        self.tick += 1
        if key in self.data:
            _, c, _ = self.data[key]
            self.data[key] = (value, c + 1, self.tick)
            return
        if len(self.data) >= self.cap:
            victim = min(self.data, key=lambda k: (self.data[k][1], self.data[k][2]))
            del self.data[victim]
        self.data[key] = (value, 1, self.tick)
"""),
          ])


# ------------------------------------------------------------ 284 Peeking Iterator
class NaivePeek:
    def __init__(self, nums):
        self.a, self.i = list(nums), 0

    def next(self):
        v = self.a[self.i]
        self.i += 1
        return v

    def peek(self):
        return self.a[self.i]

    def hasNext(self):
        return self.i < len(self.a)


def g284(rng):
    nums = [rng.randint(1, 9) for _ in range(rng.randint(0, 6))]
    left, calls = len(nums), []
    for _ in range(rng.randint(3, 14)):
        r = rng.random()
        if r < 0.3:
            calls.append(("hasNext",))
        elif left and r < 0.65:
            calls.append(("peek",))
        elif left:
            calls.append(("next",))
            left -= 1
        else:
            calls.append(("hasNext",))
    return seq("PeekingIterator", [nums], calls)


P284 = dz(284, "peeking-iterator", "Peeking Iterator", "Medium", ["design", "array", "iterator"], "PeekingIterator", "nums: list[int]",
          ["peek(self) -> int", "next(self) -> int", "hasNext(self) -> bool"],
          desc=["Wrap a one-pass sequence so that it supports <b>peeking</b>. <code>PeekingIterator(nums)</code> is built from a list of integers; <code>next()</code> returns the next element and moves forward, <code>hasNext()</code> says whether any element is left, and <code>peek()</code> returns the next element <b>without</b> moving forward.",
                "The tests never call <code>next</code> or <code>peek</code> when no element is left. To keep the spirit of an iterator, build your class on <code>iter(nums)</code> and its <code>next()</code> instead of indexing the list."],
          examples=[E(ops=["PeekingIterator", "next", "peek", "next", "next", "hasNext"], args=[[[1, 2, 3]], [], [], [], [], []], expected=[None, 1, 2, 2, 3, False],
                      why="peek() returns 2 without consuming it, so the following next() also returns 2.")],
          constraints=["1 <= nums.length <= 1000", "1 <= nums[i] <= 1000", "next and peek are only called while hasNext() is true"],
          hints=["An iterator only knows how to move forward, so peeking means you have to read ahead and remember the value.",
                 "Keep one cached element: the value that the underlying iterator would return next.",
                 "next() returns the cached value and refills the cache from the iterator (or marks it empty); peek() returns the cache; hasNext() asks whether the cache holds a value."],
          edges=[seq("PeekingIterator", [[5]], [("hasNext",), ("peek",), ("next",), ("hasNext",)]), seq("PeekingIterator", [[]], [("hasNext",)]),
                 seq("PeekingIterator", [[1, 2]], [("peek",), ("peek",), ("next",), ("peek",), ("next",), ("hasNext",)]),
                 seq("PeekingIterator", [[7, 7, 7]], [("next",), ("next",), ("hasNext",), ("next",), ("hasNext",)])],
          oracle=lambda ops, args: simulate(NaivePeek, ops, args), gen=g284, n_random=24,
          solutions=[
              sol("Cache one lookahead element", "O(1) per call", "O(1)", "Pull one element ahead from the iterator and keep it in a field; next() hands it out and pulls the following one.",
                  """
class PeekingIterator:

    _EMPTY = object()

    def __init__(self, nums: list[int]):
        self.it = iter(nums)
        self.cache = next(self.it, self._EMPTY)

    def peek(self) -> int:
        return self.cache

    def next(self) -> int:
        value = self.cache
        self.cache = next(self.it, self._EMPTY)
        return value

    def hasNext(self) -> bool:
        return self.cache is not self._EMPTY
"""),
              sol("Peek by remembering a pending value", "O(1) per call", "O(1)", "Only read from the iterator when needed: a peek stores the value in a pending slot, and a later next() uses it instead of reading again.",
                  """
class PeekingIterator:

    def __init__(self, nums: list[int]):
        self.it = iter(nums)
        self.has_pending = False
        self.pending = None
        self._fetch()

    def _fetch(self):
        try:
            self.pending = next(self.it)
            self.has_pending = True
        except StopIteration:
            self.has_pending = False

    def peek(self) -> int:
        return self.pending

    def next(self) -> int:
        value = self.pending
        self._fetch()
        return value

    def hasNext(self) -> bool:
        return self.has_pending
"""),
          ])


# ------------------------------------------------------------ 341 Flatten Nested List Iterator
def _flatten(x):
    out = []
    for item in x:
        if isinstance(item, list):
            out += _flatten(item)
        else:
            out.append(item)
    return out


class NaiveNested:
    def __init__(self, nested):
        self.a, self.i = _flatten(nested), 0

    def next(self):
        v = self.a[self.i]
        self.i += 1
        return v

    def hasNext(self):
        return self.i < len(self.a)


def _nested(rng, depth, budget):
    items = []
    for _ in range(rng.randint(0, 3)):
        if budget[0] <= 0:
            break
        if depth < 3 and rng.random() < 0.4:
            items.append(_nested(rng, depth + 1, budget))
        else:
            items.append(rng.randint(-5, 9))
            budget[0] -= 1
    return items


def g341(rng):
    nested = _nested(rng, 0, [10])
    left, calls = len(_flatten(nested)), []
    for _ in range(rng.randint(2, 16)):
        if left and rng.random() < 0.6:
            calls.append(("next",))
            left -= 1
        else:
            calls.append(("hasNext",))
    return seq("NestedIterator", [nested], calls)


P341 = dz(341, "flatten-nested-list-iterator", "Flatten Nested List Iterator", "Medium", ["design", "stack", "iterator", "recursion"], "NestedIterator", "nestedList: list",
          ["next(self) -> int", "hasNext(self) -> bool"],
          desc=["<code>nestedList</code> is a list whose elements are either integers or (recursively) lists of the same kind, for example <code>[1, [2, [3]], 4]</code>. Implement an iterator that returns all integers in the order you would read them from left to right, ignoring the nesting: 1, 2, 3, 4.",
                "<code>NestedIterator(nestedList)</code> receives the nested list (plain Python lists and integers), <code>next()</code> returns the next integer, and <code>hasNext()</code> says whether an integer is left. The tests never call <code>next</code> when <code>hasNext()</code> would be false. Empty lists, even deeply nested ones, contain no integers."],
          examples=[E(ops=["NestedIterator", "next", "hasNext", "next", "next", "hasNext"], args=[[[[1, 1], 2, [1, 1]]], [], [], [], [], []], expected=[None, 1, True, 1, 2, True],
                      why="The flattened order is 1, 1, 2, 1, 1.")],
          constraints=["The total number of integers is at most 10^5", "Nesting depth is at most 100", "-10^6 <= value <= 10^6"],
          hints=["You could flatten everything in the constructor, but that costs memory for the entire list up front. Try producing values lazily.",
                 "Keep a stack of iterators (or of list/index pairs). The top of the stack is the list you are currently reading.",
                 "In hasNext(), repeatedly look at the top: pop exhausted lists, step into nested lists by pushing them, and stop when the next item is an integer (remember it for next())."],
          edges=[seq("NestedIterator", [[]], [("hasNext",)]), seq("NestedIterator", [[[]]], [("hasNext",)]), seq("NestedIterator", [[[[1]]]], [("hasNext",), ("next",), ("hasNext",)]),
                 seq("NestedIterator", [[[], 1, [[], 2], [[[3]]], []]], [("next",), ("next",), ("hasNext",), ("next",), ("hasNext",)]),
                 seq("NestedIterator", [[5, 6]], [("next",), ("next",), ("hasNext",)])],
          oracle=lambda ops, args: simulate(NaiveNested, ops, args), gen=g341, n_random=24,
          solutions=[
              sol("Lazy stack of iterators", "O(1) amortised per call", "O(depth)", "Keep a stack of iterators over the lists being read. hasNext() advances until the next integer is found (pushing nested lists, popping finished ones) and stores it.",
                  """
class NestedIterator:

    def __init__(self, nestedList: list):
        self.stack = [iter(nestedList)]
        self.nxt = None
        self.ready = False

    def _advance(self):
        while self.stack and not self.ready:
            try:
                item = next(self.stack[-1])
            except StopIteration:
                self.stack.pop()
                continue
            if isinstance(item, list):
                self.stack.append(iter(item))
            else:
                self.nxt = item
                self.ready = True

    def next(self) -> int:
        self._advance()
        self.ready = False
        return self.nxt

    def hasNext(self) -> bool:
        self._advance()
        return self.ready
"""),
              sol("Flatten recursively up front", "O(total) construction", "O(total)", "Recursively collect all integers into one list in the constructor, then iterate over it with an index.",
                  """
class NestedIterator:

    def __init__(self, nestedList: list):
        self.values = []

        def walk(items):
            for item in items:
                if isinstance(item, list):
                    walk(item)
                else:
                    self.values.append(item)

        walk(nestedList)
        self.i = 0

    def next(self) -> int:
        self.i += 1
        return self.values[self.i - 1]

    def hasNext(self) -> bool:
        return self.i < len(self.values)
"""),
          ])


# ------------------------------------------------------------ 1146 Snapshot Array
class NaiveSnap:
    def __init__(self, length):
        self.cur, self.snaps = [0] * length, []

    def set(self, index, val):
        self.cur[index] = val

    def snap(self):
        self.snaps.append(list(self.cur))
        return len(self.snaps) - 1

    def get(self, index, snap_id):
        return self.snaps[snap_id][index]


def g1146(rng):
    n = rng.randint(1, 5)
    calls, snaps = [], 0
    for _ in range(rng.randint(5, 22)):
        r = rng.random()
        if r < 0.45:
            calls.append(("set", rng.randrange(n), rng.randint(0, 9)))
        elif r < 0.65:
            calls.append(("snap",))
            snaps += 1
        elif snaps:
            calls.append(("get", rng.randrange(n), rng.randrange(snaps)))
        else:
            calls.append(("snap",))
            snaps += 1
    return seq("SnapshotArray", [n], calls)


P1146 = dz(1146, "snapshot-array", "Snapshot Array", "Medium", ["design", "array", "hash-table", "binary-search"], "SnapshotArray", "length: int",
           ["set(self, index: int, val: int) -> None", "snap(self) -> int", "get(self, index: int, snap_id: int) -> int"],
           desc=["Implement an array that can be frozen at moments in time. <code>SnapshotArray(length)</code> creates an array of <code>length</code> elements, all <code>0</code>. <code>set(index, val)</code> changes one element.",
                 "<code>snap()</code> takes a snapshot of the whole array and returns its id: the first snapshot has id <code>0</code>, the next <code>1</code>, and so on. <code>get(index, snap_id)</code> returns the value that <code>array[index]</code> had at the moment snapshot <code>snap_id</code> was taken."],
           examples=[E(ops=["SnapshotArray", "set", "snap", "set", "get"], args=[[3], [0, 5], [], [0, 6], [0, 0]], expected=[None, None, 0, None, 5],
                       why="The snapshot with id 0 saw the value 5; the later set(0, 6) does not change it.")],
           constraints=["1 <= length <= 5 * 10^4", "0 <= index < length", "0 <= val <= 10^9", "snap_id is less than the number of snapshots taken so far", "At most 5 * 10^4 calls"],
           hints=["Copying the whole array at every snap uses far too much memory when the array is long and snaps are frequent.",
                  "Store, for each index, the history of its changes as (snapshot id at the time of change, new value). Only changed cells take space.",
                  "To read, binary search the history of that index for the last entry whose snapshot id is <= snap_id; if there is none the value is 0."],
           edges=[seq("SnapshotArray", [1], [("get", 0, 0)][:0] + [("snap",), ("get", 0, 0)]), seq("SnapshotArray", [2], [("set", 0, 1), ("snap",), ("set", 0, 2), ("snap",), ("get", 0, 0), ("get", 0, 1), ("get", 1, 1)]),
                  seq("SnapshotArray", [2], [("set", 1, 9), ("set", 1, 8), ("snap",), ("get", 1, 0)]), seq("SnapshotArray", [3], [("snap",), ("snap",), ("set", 2, 4), ("snap",), ("get", 2, 0), ("get", 2, 2)])],
           oracle=lambda ops, args: simulate(NaiveSnap, ops, args), gen=g1146, n_random=24,
           solutions=[
               sol("Per-index change history with binary search", "O(log h) per get, O(1) set and snap", "O(changes)", "Each index keeps a sorted list of (snap id, value). A later set in the same snapshot overwrites the last entry. get() binary searches for the last entry not newer than the requested snapshot.",
                   """
import bisect


class SnapshotArray:

    def __init__(self, length: int):
        self.history = [[(0, 0)] for _ in range(length)]
        self.snap_id = 0

    def set(self, index: int, val: int) -> None:
        h = self.history[index]
        if h[-1][0] == self.snap_id:
            h[-1] = (self.snap_id, val)
        else:
            h.append((self.snap_id, val))

    def snap(self) -> int:
        self.snap_id += 1
        return self.snap_id - 1

    def get(self, index: int, snap_id: int) -> int:
        h = self.history[index]
        i = bisect.bisect_right(h, (snap_id, float('inf'))) - 1
        return h[i][1]
"""),
               sol("Store only the changes of each snapshot", "O(S) per get worst case", "O(changes)", "Keep the current array plus, for every snapshot, a dictionary of the cells changed during it. get() walks back from the requested snapshot until it finds a change of that cell.",
                   """
class SnapshotArray:

    def __init__(self, length: int):
        self.changes = [{}]  # changes[s] = cells set while snapshot id s was the open one

    def set(self, index: int, val: int) -> None:
        self.changes[-1][index] = val

    def snap(self) -> int:
        self.changes.append({})
        return len(self.changes) - 2

    def get(self, index: int, snap_id: int) -> int:
        for s in range(snap_id, -1, -1):
            if index in self.changes[s]:
                return self.changes[s][index]
        return 0
"""),
           ])


# ------------------------------------------------------------ 232 Implement Queue using Stacks
class NaiveQueue:
    def __init__(self):
        self.q = deque()

    def push(self, x):
        self.q.append(x)

    def pop(self):
        return self.q.popleft()

    def peek(self):
        return self.q[0]

    def empty(self):
        return not self.q


def g232(rng):
    calls, size = [], 0
    for _ in range(rng.randint(4, 20)):
        r = rng.random()
        if r < 0.4 or size == 0:
            if rng.random() < 0.8:
                calls.append(("push", rng.randint(1, 9)))
                size += 1
            else:
                calls.append(("empty",))
        elif r < 0.65:
            calls.append(("pop",))
            size -= 1
        elif r < 0.85:
            calls.append(("peek",))
        else:
            calls.append(("empty",))
    return seq("MyQueue", [], calls)


P232 = dz(232, "implement-queue-using-stacks", "Implement Queue using Stacks", "Easy", ["design", "stack", "queue"], "MyQueue", "",
          ["push(self, x: int) -> None", "pop(self) -> int", "peek(self) -> int", "empty(self) -> bool"],
          desc=["Build a first-in-first-out queue using only <b>stack</b> operations: push to the top, pop from the top, look at the top, check the size and emptiness (use plain Python lists as stacks and only call <code>append</code>, <code>pop()</code> and <code>[-1]</code> on them).",
                "<code>push(x)</code> adds to the back of the queue, <code>pop()</code> removes and returns the front element, <code>peek()</code> returns the front element and <code>empty()</code> tells whether the queue is empty. The tests only call <code>pop</code> and <code>peek</code> on a non-empty queue."],
          examples=[E(ops=["MyQueue", "push", "push", "peek", "pop", "empty"], args=[[], [1], [2], [], [], []], expected=[None, None, None, 1, 1, False])],
          constraints=["1 <= x <= 9", "At most 100 calls", "pop and peek are never called on an empty queue"],
          hints=["A stack reverses order. What happens if you move all elements from one stack to a second stack?",
                 "Use an input stack for pushes and an output stack for pops. When the output stack is empty, pour the whole input stack into it.",
                 "Each element moves at most once from input to output, so the amortised cost of every operation is O(1)."],
          edges=[seq("MyQueue", [], [("empty",), ("push", 1), ("empty",), ("pop",), ("empty",)]), seq("MyQueue", [], [("push", 1), ("push", 2), ("push", 3), ("pop",), ("push", 4), ("pop",), ("pop",), ("peek",)]),
                 seq("MyQueue", [], [("push", 5), ("peek",), ("peek",), ("pop",)])],
          oracle=lambda ops, args: simulate(NaiveQueue, ops, args), gen=g232, n_random=24,
          solutions=[
              sol("Two stacks with lazy transfer", "O(1) amortised", "O(n)", "Pushes go on the input stack. When the front is needed and the output stack is empty, move everything over, which reverses the order.",
                  """
class MyQueue:

    def __init__(self):
        self.inp = []
        self.out = []

    def _shift(self):
        if not self.out:
            while self.inp:
                self.out.append(self.inp.pop())

    def push(self, x: int) -> None:
        self.inp.append(x)

    def pop(self) -> int:
        self._shift()
        return self.out.pop()

    def peek(self) -> int:
        self._shift()
        return self.out[-1]

    def empty(self) -> bool:
        return not self.inp and not self.out
"""),
              sol("Reverse on every push", "O(n) push, O(1) pop", "O(n)", "Keep one stack with the front element on top: on push, move everything to a helper stack, add the new element at the bottom, and move everything back.",
                  """
class MyQueue:

    def __init__(self):
        self.s = []

    def push(self, x: int) -> None:
        tmp = []
        while self.s:
            tmp.append(self.s.pop())
        self.s.append(x)
        while tmp:
            self.s.append(tmp.pop())

    def pop(self) -> int:
        return self.s.pop()

    def peek(self) -> int:
        return self.s[-1]

    def empty(self) -> bool:
        return not self.s
"""),
          ])


# ------------------------------------------------------------ 622 Design Circular Queue
class NaiveCircular:
    def __init__(self, k):
        self.k, self.a = k, []

    def enQueue(self, v):
        if len(self.a) == self.k:
            return False
        self.a.append(v)
        return True

    def deQueue(self):
        if not self.a:
            return False
        self.a.pop(0)
        return True

    def Front(self):
        return self.a[0] if self.a else -1

    def Rear(self):
        return self.a[-1] if self.a else -1

    def isEmpty(self):
        return not self.a

    def isFull(self):
        return len(self.a) == self.k


def g622(rng):
    calls = []
    for _ in range(rng.randint(6, 24)):
        r = rng.random()
        if r < 0.4:
            calls.append(("enQueue", rng.randint(1, 9)))
        elif r < 0.6:
            calls.append(("deQueue",))
        else:
            calls.append((rng.choice(["Front", "Rear", "isEmpty", "isFull"]),))
    return seq("MyCircularQueue", [rng.randint(1, 4)], calls)


P622 = dz(622, "design-circular-queue", "Design Circular Queue", "Medium", ["design", "queue", "array", "linked-list"], "MyCircularQueue", "k: int",
          ["enQueue(self, value: int) -> bool", "deQueue(self) -> bool", "Front(self) -> int", "Rear(self) -> int", "isEmpty(self) -> bool", "isFull(self) -> bool"],
          desc=["Implement a fixed-size queue that reuses the space of removed elements (a <i>circular buffer</i>). <code>MyCircularQueue(k)</code> creates a queue that holds at most <code>k</code> elements.",
                "<code>enQueue(value)</code> adds an element at the back and returns <code>True</code>, or returns <code>False</code> if the queue is full. <code>deQueue()</code> removes the front element and returns <code>True</code>, or <code>False</code> if the queue is empty. <code>Front()</code> and <code>Rear()</code> return the first and last element, or <code>-1</code> if the queue is empty. <code>isEmpty()</code> and <code>isFull()</code> do what their names say.",
                "Do not use a ready-made queue; use a fixed array of size <code>k</code> (or a linked list) and index arithmetic."],
          examples=[E(ops=["MyCircularQueue", "enQueue", "enQueue", "enQueue", "enQueue", "Rear", "isFull", "deQueue", "enQueue", "Rear"], args=[[3], [1], [2], [3], [4], [], [], [], [4], []],
                      expected=[None, True, True, True, False, 3, True, True, True, 4])],
          constraints=["1 <= k <= 1000", "0 <= value <= 1000", "At most 3000 calls"],
          hints=["Keep an array of size k, the index of the front element, and the current size.",
                 "The back element lives at (front + size - 1) % k, and the next free slot at (front + size) % k.",
                 "enQueue fails when size == k; deQueue advances front to (front + 1) % k and decreases size."],
          edges=[seq("MyCircularQueue", [1], [("isEmpty",), ("Front",), ("Rear",), ("deQueue",), ("enQueue", 5), ("isFull",), ("enQueue", 6), ("Front",), ("deQueue",), ("isEmpty",)]),
                 seq("MyCircularQueue", [2], [("enQueue", 1), ("enQueue", 2), ("deQueue",), ("enQueue", 3), ("Front",), ("Rear",), ("deQueue",), ("deQueue",), ("deQueue",), ("Rear",)])],
          oracle=lambda ops, args: simulate(NaiveCircular, ops, args), gen=g622, n_random=26,
          solutions=[
              sol("Array with front index and size", "O(1) per call", "O(k)", "A fixed array, the index of the front and a count give every position through modular arithmetic.",
                  """
class MyCircularQueue:

    def __init__(self, k: int):
        self.buf = [0] * k
        self.k = k
        self.front = 0
        self.size = 0

    def enQueue(self, value: int) -> bool:
        if self.size == self.k:
            return False
        self.buf[(self.front + self.size) % self.k] = value
        self.size += 1
        return True

    def deQueue(self) -> bool:
        if self.size == 0:
            return False
        self.front = (self.front + 1) % self.k
        self.size -= 1
        return True

    def Front(self) -> int:
        return -1 if self.size == 0 else self.buf[self.front]

    def Rear(self) -> int:
        return -1 if self.size == 0 else self.buf[(self.front + self.size - 1) % self.k]

    def isEmpty(self) -> bool:
        return self.size == 0

    def isFull(self) -> bool:
        return self.size == self.k
"""),
              sol("Array with head and tail pointers and one spare slot", "O(1) per call", "O(k)", "Allocate k + 1 slots. The queue is empty when head == tail and full when advancing tail would hit head, which avoids a separate counter.",
                  """
class MyCircularQueue:

    def __init__(self, k: int):
        self.n = k + 1
        self.buf = [0] * self.n
        self.head = 0
        self.tail = 0

    def enQueue(self, value: int) -> bool:
        if self.isFull():
            return False
        self.buf[self.tail] = value
        self.tail = (self.tail + 1) % self.n
        return True

    def deQueue(self) -> bool:
        if self.isEmpty():
            return False
        self.head = (self.head + 1) % self.n
        return True

    def Front(self) -> int:
        return -1 if self.isEmpty() else self.buf[self.head]

    def Rear(self) -> int:
        return -1 if self.isEmpty() else self.buf[(self.tail - 1) % self.n]

    def isEmpty(self) -> bool:
        return self.head == self.tail

    def isFull(self) -> bool:
        return (self.tail + 1) % self.n == self.head
"""),
          ])


# ------------------------------------------------------------ 641 Design Circular Deque
class NaiveDeque:
    def __init__(self, k):
        self.k, self.a = k, []

    def insertFront(self, v):
        if len(self.a) == self.k:
            return False
        self.a.insert(0, v)
        return True

    def insertLast(self, v):
        if len(self.a) == self.k:
            return False
        self.a.append(v)
        return True

    def deleteFront(self):
        if not self.a:
            return False
        self.a.pop(0)
        return True

    def deleteLast(self):
        if not self.a:
            return False
        self.a.pop()
        return True

    def getFront(self):
        return self.a[0] if self.a else -1

    def getRear(self):
        return self.a[-1] if self.a else -1

    def isEmpty(self):
        return not self.a

    def isFull(self):
        return len(self.a) == self.k


def g641(rng):
    calls = []
    for _ in range(rng.randint(6, 26)):
        r = rng.random()
        if r < 0.45:
            calls.append((rng.choice(["insertFront", "insertLast"]), rng.randint(1, 9)))
        else:
            calls.append((rng.choice(["deleteFront", "deleteLast", "getFront", "getRear", "isEmpty", "isFull"]),))
    return seq("MyCircularDeque", [rng.randint(1, 4)], calls)


P641 = dz(641, "design-circular-deque", "Design Circular Deque", "Medium", ["design", "queue", "array", "linked-list"], "MyCircularDeque", "k: int",
          ["insertFront(self, value: int) -> bool", "insertLast(self, value: int) -> bool", "deleteFront(self) -> bool", "deleteLast(self) -> bool", "getFront(self) -> int", "getRear(self) -> int", "isEmpty(self) -> bool", "isFull(self) -> bool"],
          desc=["Build a double-ended queue of fixed capacity <code>k</code> on top of a circular array. <code>insertFront(value)</code> and <code>insertLast(value)</code> add an element at the front or the back and return <code>True</code>, or <code>False</code> if the deque is full. <code>deleteFront()</code> and <code>deleteLast()</code> remove an element and return <code>True</code>, or <code>False</code> if the deque is empty.",
                "<code>getFront()</code> and <code>getRear()</code> return the first and the last element, or <code>-1</code> when empty. <code>isEmpty()</code> and <code>isFull()</code> report the state. All operations should take O(1) time."],
          examples=[E(ops=["MyCircularDeque", "insertLast", "insertLast", "insertFront", "insertFront", "getRear", "isFull", "deleteLast", "insertFront", "getFront"], args=[[3], [1], [2], [3], [4], [], [], [], [4], []],
                      expected=[None, True, True, True, False, 2, True, True, True, 4])],
          constraints=["1 <= k <= 1000", "0 <= value <= 1000", "At most 2000 calls"],
          hints=["Keep the array, the index of the front element and the number of elements.",
                 "Inserting at the front moves the front index one step back: front = (front - 1) % k. Inserting at the back writes to (front + size) % k.",
                 "The last element is at (front + size - 1) % k. Deleting from the front moves front forward; deleting from the back only decreases size."],
          edges=[seq("MyCircularDeque", [1], [("getFront",), ("deleteLast",), ("insertFront", 3), ("insertLast", 4), ("getRear",), ("deleteFront",), ("isEmpty",)]),
                 seq("MyCircularDeque", [2], [("insertFront", 1), ("insertFront", 2), ("getFront",), ("getRear",), ("deleteLast",), ("insertLast", 3), ("getRear",), ("isFull",)])],
          oracle=lambda ops, args: simulate(NaiveDeque, ops, args), gen=g641, n_random=26,
          solutions=[
              sol("Circular array with front index and size", "O(1) per call", "O(k)", "All positions come from the front index and the size using modular arithmetic; inserting at the front steps the front pointer backwards.",
                  """
class MyCircularDeque:

    def __init__(self, k: int):
        self.buf = [0] * k
        self.k = k
        self.front = 0
        self.size = 0

    def insertFront(self, value: int) -> bool:
        if self.size == self.k:
            return False
        self.front = (self.front - 1) % self.k
        self.buf[self.front] = value
        self.size += 1
        return True

    def insertLast(self, value: int) -> bool:
        if self.size == self.k:
            return False
        self.buf[(self.front + self.size) % self.k] = value
        self.size += 1
        return True

    def deleteFront(self) -> bool:
        if self.size == 0:
            return False
        self.front = (self.front + 1) % self.k
        self.size -= 1
        return True

    def deleteLast(self) -> bool:
        if self.size == 0:
            return False
        self.size -= 1
        return True

    def getFront(self) -> int:
        return -1 if self.size == 0 else self.buf[self.front]

    def getRear(self) -> int:
        return -1 if self.size == 0 else self.buf[(self.front + self.size - 1) % self.k]

    def isEmpty(self) -> bool:
        return self.size == 0

    def isFull(self) -> bool:
        return self.size == self.k
"""),
              sol("Doubly linked list with sentinels", "O(1) per call", "O(k)", "A doubly linked list with a head and a tail sentinel gives O(1) insertion and deletion at both ends; a counter enforces the capacity.",
                  """
class Node:
    def __init__(self, val=0):
        self.val = val
        self.prev = None
        self.next = None


class MyCircularDeque:

    def __init__(self, k: int):
        self.k = k
        self.size = 0
        self.head = Node()
        self.tail = Node()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _insert_after(self, node, value):
        new = Node(value)
        new.prev, new.next = node, node.next
        node.next.prev = new
        node.next = new

    def _remove(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def insertFront(self, value: int) -> bool:
        if self.size == self.k:
            return False
        self._insert_after(self.head, value)
        self.size += 1
        return True

    def insertLast(self, value: int) -> bool:
        if self.size == self.k:
            return False
        self._insert_after(self.tail.prev, value)
        self.size += 1
        return True

    def deleteFront(self) -> bool:
        if self.size == 0:
            return False
        self._remove(self.head.next)
        self.size -= 1
        return True

    def deleteLast(self) -> bool:
        if self.size == 0:
            return False
        self._remove(self.tail.prev)
        self.size -= 1
        return True

    def getFront(self) -> int:
        return -1 if self.size == 0 else self.head.next.val

    def getRear(self) -> int:
        return -1 if self.size == 0 else self.tail.prev.val

    def isEmpty(self) -> bool:
        return self.size == 0

    def isFull(self) -> bool:
        return self.size == self.k
"""),
          ])


# ------------------------------------------------------------ 348 Design Tic-Tac-Toe
class NaiveTTT:
    def __init__(self, n):
        self.n = n
        self.b = [[0] * n for _ in range(n)]

    def move(self, row, col, player):
        n, b = self.n, self.b
        b[row][col] = player
        lines_ = [[b[row][j] for j in range(n)], [b[i][col] for i in range(n)],
                  [b[i][i] for i in range(n)], [b[i][n - 1 - i] for i in range(n)]]
        return player if any(all(c == player for c in ln) for ln in lines_) else 0


def g348(rng):
    n = rng.randint(2, 4)
    cells = [(i, j) for i in range(n) for j in range(n)]
    rng.shuffle(cells)
    board = NaiveTTT(n)
    calls, player = [], 1
    for (i, j) in cells[:rng.randint(1, n * n)]:
        calls.append(("move", i, j, player))
        if board.move(i, j, player):
            break
        player = 3 - player
    return seq("TicTacToe", [n], calls)


P348 = dz(348, "design-tic-tac-toe", "Design Tic-Tac-Toe", "Medium", ["design", "matrix", "simulation"], "TicTacToe", "n: int",
          ["move(self, row: int, col: int, player: int) -> int"],
          desc=["Implement the referee of an <code>n x n</code> tic-tac-toe game for two players, 1 and 2. <code>TicTacToe(n)</code> creates an empty board. <code>move(row, col, player)</code> places the mark of <code>player</code> on the empty cell <code>(row, col)</code> and returns the winner caused by this move: <code>1</code> or <code>2</code> if the player now owns a complete row, a complete column or one of the two main diagonals, otherwise <code>0</code>.",
                "Every move is valid (the cell is empty) and no move is made after a player has won. Try to answer each move faster than scanning the board."],
          examples=[E(ops=["TicTacToe", "move", "move", "move", "move", "move", "move", "move"], args=[[3], [0, 0, 1], [0, 2, 2], [2, 2, 1], [1, 1, 2], [2, 0, 1], [1, 0, 2], [2, 1, 1]],
                      expected=[None, 0, 0, 0, 0, 0, 0, 1], why="After the last move player 1 owns the whole bottom row.")],
          constraints=["2 <= n <= 100", "1 <= player <= 2", "0 <= row, col < n", "At most n * n calls to move"],
          hints=["Scanning the board after every move costs O(n); you can do better.",
                 "Keep one counter per row, per column and for each diagonal. Player 1 adds +1, player 2 adds -1.",
                 "After a move, if any of the affected counters reaches n (or -n), that player wins."],
          edges=[seq("TicTacToe", [2], [("move", 0, 0, 1), ("move", 1, 1, 2), ("move", 0, 1, 1)]), seq("TicTacToe", [2], [("move", 0, 0, 2), ("move", 1, 1, 2)]),
                 seq("TicTacToe", [3], [("move", 0, 2, 1), ("move", 0, 0, 2), ("move", 1, 1, 1), ("move", 1, 0, 2), ("move", 2, 0, 1)])],
          oracle=lambda ops, args: simulate(NaiveTTT, ops, args), gen=g348, n_random=26,
          solutions=[
              sol("Row, column and diagonal counters", "O(1) per move", "O(n)", "Add +1 for player 1 or -1 for player 2 to the counters of the row, the column and (if the cell lies on them) the two diagonals. A counter with absolute value n means a complete line of one player.",
                  """
class TicTacToe:

    def __init__(self, n: int):
        self.n = n
        self.rows = [0] * n
        self.cols = [0] * n
        self.diag = 0
        self.anti = 0

    def move(self, row: int, col: int, player: int) -> int:
        d = 1 if player == 1 else -1
        self.rows[row] += d
        self.cols[col] += d
        if row == col:
            self.diag += d
        if row + col == self.n - 1:
            self.anti += d
        n = self.n
        if n in (abs(self.rows[row]), abs(self.cols[col]), abs(self.diag), abs(self.anti)):
            return player
        return 0
"""),
              sol("Scan the board", "O(n) per move", "O(n^2)", "Store the whole board and, after each move, check the row, the column and the diagonals the cell belongs to.",
                  """
class TicTacToe:

    def __init__(self, n: int):
        self.n = n
        self.b = [[0] * n for _ in range(n)]

    def move(self, row: int, col: int, player: int) -> int:
        n, b = self.n, self.b
        b[row][col] = player
        if all(b[row][j] == player for j in range(n)):
            return player
        if all(b[i][col] == player for i in range(n)):
            return player
        if row == col and all(b[i][i] == player for i in range(n)):
            return player
        if row + col == n - 1 and all(b[i][n - 1 - i] == player for i in range(n)):
            return player
        return 0
"""),
          ])


# ------------------------------------------------------------ 355 Design Twitter
class NaiveTwitter:
    def __init__(self):
        self.tweets, self.follows = [], defaultdict(set)

    def postTweet(self, user, tid):
        self.tweets.append((user, tid))

    def getNewsFeed(self, user):
        return [t for u, t in reversed(self.tweets) if u == user or u in self.follows[user]][:10]

    def follow(self, a, b):
        self.follows[a].add(b)

    def unfollow(self, a, b):
        self.follows[a].discard(b)


def g355(rng):
    calls, tid = [], 0
    for _ in range(rng.randint(8, 40)):
        r = rng.random()
        if r < 0.45:
            tid += 1
            calls.append(("postTweet", rng.randint(1, 4), tid * 3 + 100))
        elif r < 0.7:
            calls.append(("getNewsFeed", rng.randint(1, 4)))
        elif r < 0.88:
            a, b = rng.sample(range(1, 5), 2)
            calls.append(("follow", a, b))
        else:
            a, b = rng.sample(range(1, 5), 2)
            calls.append(("unfollow", a, b))
    return seq("Twitter", [], calls)


P355 = dz(355, "design-twitter", "Design Twitter", "Medium", ["design", "hash-table", "heap", "linked-list"], "Twitter", "",
          ["postTweet(self, userId: int, tweetId: int) -> None", "getNewsFeed(self, userId: int) -> list[int]", "follow(self, followerId: int, followeeId: int) -> None", "unfollow(self, followerId: int, followeeId: int) -> None"],
          desc=["Build a tiny social feed. <code>postTweet(userId, tweetId)</code> makes the user publish a tweet; tweet ids are unique and tweets are ordered by the time of posting (later calls are newer).",
                "<code>getNewsFeed(userId)</code> returns the ids of the <b>10 most recent tweets</b> posted by the user or by anybody the user follows, ordered from the newest to the oldest (fewer if there are fewer tweets). <code>follow(followerId, followeeId)</code> makes the follower start following the followee, and <code>unfollow</code> stops it. Following somebody twice or unfollowing somebody you do not follow does nothing; a user never needs to follow or unfollow himself."],
          examples=[E(ops=["Twitter", "postTweet", "getNewsFeed", "follow", "postTweet", "getNewsFeed", "unfollow", "getNewsFeed"], args=[[], [1, 5], [1], [1, 2], [2, 6], [1], [1, 2], [1]],
                      expected=[None, None, [5], None, None, [6, 5], None, [5]])],
          constraints=["1 <= userId, followerId, followeeId <= 500", "0 <= tweetId <= 10^4, all tweet ids are distinct", "followerId != followeeId in follow/unfollow", "At most 3 * 10^4 calls"],
          hints=["Store tweets with a global counter as timestamp, and keep for each user the list of their own tweets plus the set of followees.",
                 "A news feed is the merge of several already time-sorted lists. A heap of (negative timestamp, user, index) merges them while stopping after 10 elements.",
                 "A simple alternative is to collect the tweets of all relevant users, sort by timestamp and cut to 10: slower but easy."],
          edges=[seq("Twitter", [], [("getNewsFeed", 1)]), seq("Twitter", [], [("postTweet", 1, 1), ("follow", 1, 2), ("unfollow", 1, 2), ("unfollow", 1, 3), ("getNewsFeed", 1), ("getNewsFeed", 2)]),
                 seq("Twitter", [], [("postTweet", 1, i) for i in range(1, 14)] + [("getNewsFeed", 1)])],
          oracle=lambda ops, args: simulate(NaiveTwitter, ops, args), gen=g355, n_random=26,
          solutions=[
              sol("Merge the users' tweet lists with a heap", "O(f + 10 log f) per feed", "O(tweets)", "Each user keeps tweets as (timestamp, id). A feed pushes the newest tweet of each relevant user into a max-heap and repeatedly pops the newest, pushing that user's next older tweet.",
                  """
import heapq
from collections import defaultdict


class Twitter:

    def __init__(self):
        self.time = 0
        self.tweets = defaultdict(list)
        self.following = defaultdict(set)

    def postTweet(self, userId: int, tweetId: int) -> None:
        self.time += 1
        self.tweets[userId].append((self.time, tweetId))

    def getNewsFeed(self, userId: int) -> list[int]:
        heap = []
        for u in self.following[userId] | {userId}:
            if self.tweets[u]:
                t, tid = self.tweets[u][-1]
                heap.append((-t, tid, u, len(self.tweets[u]) - 1))
        heapq.heapify(heap)
        feed = []
        while heap and len(feed) < 10:
            _, tid, u, i = heapq.heappop(heap)
            feed.append(tid)
            if i > 0:
                t, nid = self.tweets[u][i - 1]
                heapq.heappush(heap, (-t, nid, u, i - 1))
        return feed

    def follow(self, followerId: int, followeeId: int) -> None:
        self.following[followerId].add(followeeId)

    def unfollow(self, followerId: int, followeeId: int) -> None:
        self.following[followerId].discard(followeeId)
"""),
              sol("Collect all relevant tweets and sort", "O(T log T) per feed", "O(tweets)", "Gather every tweet by the user and by the followees, sort by timestamp descending and keep ten.",
                  """
from collections import defaultdict


class Twitter:

    def __init__(self):
        self.time = 0
        self.tweets = defaultdict(list)
        self.following = defaultdict(set)

    def postTweet(self, userId: int, tweetId: int) -> None:
        self.time += 1
        self.tweets[userId].append((self.time, tweetId))

    def getNewsFeed(self, userId: int) -> list[int]:
        pool = []
        for u in self.following[userId] | {userId}:
            pool.extend(self.tweets[u])
        pool.sort(reverse=True)
        return [tid for _, tid in pool[:10]]

    def follow(self, followerId: int, followeeId: int) -> None:
        self.following[followerId].add(followeeId)

    def unfollow(self, followerId: int, followeeId: int) -> None:
        self.following[followerId].discard(followeeId)
"""),
          ])


# ------------------------------------------------------------ 362 Design Hit Counter
class NaiveHits:
    def __init__(self):
        self.h = []

    def hit(self, t):
        self.h.append(t)

    def getHits(self, t):
        return sum(1 for x in self.h if x > t - 300)


def g362(rng):
    t, calls = 1, []
    for _ in range(rng.randint(6, 24)):
        t += rng.choice([0, 0, 1, 5, 40, 150, 299, 300, 301])
        calls.append((rng.choice(["hit", "hit", "getHits"]), t))
    return seq("HitCounter", [], calls)


P362 = dz(362, "design-hit-counter", "Design Hit Counter", "Medium", ["design", "queue", "binary-search", "data-stream"], "HitCounter", "",
          ["hit(self, timestamp: int) -> None", "getHits(self, timestamp: int) -> int"],
          desc=["Count website hits in a sliding window. <code>hit(timestamp)</code> records one hit at the given time (in seconds). <code>getHits(timestamp)</code> returns the number of hits that happened in the last 300 seconds up to and including <code>timestamp</code>, that is, hits at times <code>t</code> with <code>timestamp - 300 &lt; t &lt;= timestamp</code>.",
                "Timestamps passed to the methods never decrease from one call to the next. Several hits can share a timestamp."],
          examples=[E(ops=["HitCounter", "hit", "hit", "hit", "getHits", "hit", "getHits", "getHits"], args=[[], [1], [2], [3], [4], [300], [300], [301]], expected=[None, None, None, None, 3, None, 4, 3],
                      why="At time 301 the hit at time 1 is exactly 300 seconds old and no longer counts.")],
          constraints=["1 <= timestamp <= 2 * 10^9", "Timestamps are non-decreasing across calls", "At most 300 calls, but aim for O(1) amortised work per call"],
          hints=["Only hits from the last 300 seconds matter, and timestamps only go forward.",
                 "Store the hit times in a queue. Before answering, pop from the front all times that are <= timestamp - 300.",
                 "The answer is the size of the queue. If hits can be extremely frequent you may store (time, count) pairs instead of every hit."],
          edges=[seq("HitCounter", [], [("getHits", 1)]), seq("HitCounter", [], [("hit", 1), ("hit", 1), ("getHits", 300), ("getHits", 301), ("hit", 301), ("getHits", 301)]),
                 seq("HitCounter", [], [("hit", 5), ("getHits", 304), ("getHits", 305), ("hit", 600), ("getHits", 600)])],
          oracle=lambda ops, args: simulate(NaiveHits, ops, args), gen=g362, n_random=26,
          solutions=[
              sol("Queue of hit times", "O(1) amortised", "O(hits in window)", "Append every hit time to a deque; before counting, drop all times that fall out of the window.",
                  """
from collections import deque


class HitCounter:

    def __init__(self):
        self.q = deque()

    def hit(self, timestamp: int) -> None:
        self.q.append(timestamp)

    def getHits(self, timestamp: int) -> int:
        while self.q and self.q[0] <= timestamp - 300:
            self.q.popleft()
        return len(self.q)
"""),
              sol("300 circular buckets", "O(300) per call", "O(300)", "Keep an array of 300 (time, count) buckets indexed by timestamp % 300; a bucket whose time is stale is reset on the next hit and ignored when counting.",
                  """
class HitCounter:

    def __init__(self):
        self.times = [0] * 300
        self.counts = [0] * 300

    def hit(self, timestamp: int) -> None:
        i = timestamp % 300
        if self.times[i] != timestamp:
            self.times[i] = timestamp
            self.counts[i] = 0
        self.counts[i] += 1

    def getHits(self, timestamp: int) -> int:
        return sum(c for t, c in zip(self.times, self.counts) if t > timestamp - 300)
"""),
          ])


PROBLEMS = [v for k, v in list(globals().items()) if k.isupper() and isinstance(v, dict) and "slug" in v]
