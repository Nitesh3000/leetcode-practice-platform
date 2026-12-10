"""Seed pack E1: arrays/strings, trees, backtracking/DP, linked lists, heaps/intervals/binary search (33 problems)."""
import itertools
import re
from collections import Counter, deque

from seedlib import E, LEETCODE, sol
from seed_structs import LIST_NODE_NOTE, TREE_NODE_NOTE

PROBLEMS = []


def mk(num, title, diff, tags, sig, desc, examples, constraints, hints, edges, oracle, gen, solutions,
       pre="", n_random=22, style="solution", **kw):
    kebab = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    d = dict(slug="%04d-%s" % (num, kebab), number=num, title=title, difficulty=diff, tags=tags,
             url=LEETCODE % kebab, style=style, desc=desc, examples=examples, constraints=constraints,
             hints=hints, edges=edges, oracle=oracle, gen=gen, solutions=solutions, n_random=n_random)
    if style == "solution":
        inside = sig[sig.index("(") + 1: sig.index(")")]
        d["function"] = sig.split("(")[0]
        d["params"] = [p.split(":")[0].strip() for p in inside.split(",")][1:]
        d["starter"] = pre + "class Solution:\n    def %s:\n        pass\n" % sig
    else:
        d["function"] = ""
        d["starter"] = sig
    d.update(kw)
    PROBLEMS.append(d)
    return d


# ---------------------------------------------------------------- tree helpers (independent of the runner)
def tparse(arr):
    """level-order list -> nested (val, left, right) tuples."""
    if not arr:
        return None
    nodes = [[arr[0], None, None]]
    q, i = deque([nodes[0]]), 1
    while q and i < len(arr):
        cur = q.popleft()
        for side in (1, 2):
            if i < len(arr):
                if arr[i] is not None:
                    cur[side] = [arr[i], None, None]
                    q.append(cur[side])
                i += 1

    def freeze(n):
        return None if n is None else (n[0], freeze(n[1]), freeze(n[2]))
    return freeze(nodes[0])


def tser(t):
    out, q = [], deque([t])
    while q:
        x = q.popleft()
        if x is None:
            out.append(None)
        else:
            out.append(x[0])
            q.append(x[1])
            q.append(x[2])
    while out and out[-1] is None:
        out.pop()
    return out


def trand(rng, n, lo=-9, hi=9):
    if n == 0:
        return None
    mode = rng.random()
    left = 0 if mode < 0.15 else (n - 1 if mode < 0.3 else rng.randint(0, n - 1))
    return (rng.randint(lo, hi), trand(rng, left, lo, hi), trand(rng, n - 1 - left, lo, hi))


def tpaths(t):
    if t is None:
        return []
    v, l, r = t
    if l is None and r is None:
        return [[v]]
    return [[v] + p for c in (l, r) for p in tpaths(c)]


def rtree(rng, lo=0, hi=10, vlo=-9, vhi=9):
    t = trand(rng, rng.randint(lo, hi), vlo, vhi)
    arr = tser(t)
    assert tparse(arr) == t
    return arr


# ====================================================================== 448 Find All Numbers Disappeared
def fnd_oracle(nums):
    s = set(nums)
    return [i for i in range(1, len(nums) + 1) if i not in s]


def fnd_gen(rng):
    n = rng.randint(1, 10)
    return [[rng.randint(1, n) for _ in range(n)]]


mk(448, "Find All Numbers Disappeared in an Array", "Easy", ["array", "hash-table"],
   "findDisappearedNumbers(self, nums: List[int]) -> List[int]",
   ["<code>nums</code> holds <code>n</code> integers and every value is between 1 and <code>n</code> (repeats are allowed). Return every number in the range <code>[1, n]</code> that never appears in <code>nums</code>. The order of the answer does not matter.",
    "Try to do it without an extra set or array (the returned list does not count as extra space)."],
   [E(args=[[4, 3, 2, 7, 8, 2, 3, 1]], expected=[5, 6]),
    E(args=[[1, 1]], expected=[2])],
   ["n == nums.length", "1 <= n <= 10^5", "1 <= nums[i] <= n"],
   ["Because every value is in [1, n], each value can be treated as an index (value - 1).",
    "A set of seen values makes the answer easy; the stretch goal is to remember 'seen' inside nums itself.",
    "When you meet value v, make nums[abs(v) - 1] negative. Afterwards the positions that are still positive are the missing numbers."],
   [[[1]], [[1, 1]], [[1, 2, 3]], [[2, 2, 2]], [[5, 5, 5, 5, 5]], [[3, 3, 3, 3]]], fnd_oracle, fnd_gen,
   [sol("Hash set", "O(n)", "O(n)", "Put all values in a set, then list the numbers from 1 to n that are not in it.",
        """
class Solution:
    def findDisappearedNumbers(self, nums: List[int]) -> List[int]:
        seen = set(nums)
        return [i for i in range(1, len(nums) + 1) if i not in seen]
"""),
    sol("Negative marking in place", "O(n)", "O(1) extra", "Use the sign of nums[v - 1] as a 'v was seen' flag. After one pass, any index that is still positive means index + 1 never appeared.",
        """
class Solution:
    def findDisappearedNumbers(self, nums: List[int]) -> List[int]:
        for x in nums:
            i = abs(x) - 1
            if nums[i] > 0:
                nums[i] = -nums[i]
        return [i + 1 for i, v in enumerate(nums) if v > 0]
""")],
   compare="unordered")


# ====================================================================== 303 Range Sum Query - Immutable
def nsum_oracle(ops, args):
    arr = args[0][0]
    out = [None]
    for a in args[1:]:
        out.append(sum(arr[a[0]:a[1] + 1]))
    return out


def nsum_gen(rng):
    n = rng.randint(1, 10)
    arr = [rng.randint(-9, 9) for _ in range(n)]
    ops, args = ["NumArray"], [[arr]]
    for _ in range(rng.randint(1, 8)):
        l = rng.randint(0, n - 1)
        r = rng.randint(l, n - 1)
        ops.append("sumRange")
        args.append([l, r])
    return {"ops": ops, "args": args}


mk(303, "Range Sum Query - Immutable", "Easy", ["design", "array", "prefix-sum"],
   ("class NumArray:\n\n    def __init__(self, nums: List[int]):\n        pass\n\n"
    "    def sumRange(self, left: int, right: int) -> int:\n        pass\n"),
   ["Build a class <code>NumArray</code> that is created from an integer list <code>nums</code> and never changes afterwards.",
    "<code>sumRange(left, right)</code> returns the sum of <code>nums[left..right]</code>, both ends included. There can be many queries, so each one should be fast.",
    "The tests call the methods in order; the first operation constructs the object."],
   [E(ops=["NumArray", "sumRange", "sumRange", "sumRange"],
      args=[[[-2, 0, 3, -5, 2, -1]], [0, 2], [2, 5], [0, 5]], expected=[None, 1, -1, -3])],
   ["1 <= nums.length <= 10^4", "-10^5 <= nums[i] <= 10^5", "0 <= left <= right < nums.length", "At most 10^4 calls to sumRange."],
   ["Summing the slice on every call works but repeats work when queries overlap.",
    "Precompute once: prefix[i] = sum of the first i numbers.",
    "Then sumRange(l, r) = prefix[r + 1] - prefix[l]."],
   [{"ops": ["NumArray", "sumRange"], "args": [[[5]], [0, 0]]},
    {"ops": ["NumArray", "sumRange", "sumRange"], "args": [[[-1, -1, -1]], [0, 2], [1, 1]]},
    {"ops": ["NumArray", "sumRange", "sumRange", "sumRange"], "args": [[[100000, -100000, 100000]], [0, 0], [0, 1], [1, 2]]}],
   nsum_oracle, nsum_gen,
   [sol("Prefix sums", "O(n) build, O(1) query", "O(n)", "Store running totals. A range sum is the difference of two totals.",
        """
class NumArray:

    def __init__(self, nums: List[int]):
        self.prefix = [0]
        for x in nums:
            self.prefix.append(self.prefix[-1] + x)

    def sumRange(self, left: int, right: int) -> int:
        return self.prefix[right + 1] - self.prefix[left]
"""),
    sol("Sum the slice each time", "O(1) build, O(n) query", "O(n)", "Keep the list and add up the requested slice on every call. Simple, but slow when there are many queries.",
        """
class NumArray:

    def __init__(self, nums: List[int]):
        self.nums = list(nums)

    def sumRange(self, left: int, right: int) -> int:
        return sum(self.nums[left:right + 1])
""")],
   style="design")


# ====================================================================== 203 Remove Linked List Elements
def rle_oracle(l, val):
    return [x for x in l if x != val]


def rle_gen(rng):
    return [[rng.randint(1, 5) for _ in range(rng.randint(0, 8))], rng.randint(1, 5)]


mk(203, "Remove Linked List Elements", "Easy", ["linked-list", "recursion"],
   "removeElements(self, head: Optional[ListNode], val: int) -> Optional[ListNode]",
   ["Given the head of a linked list and an integer <code>val</code>, delete every node whose value equals <code>val</code> and return the head of the resulting list (which may be empty).",
    "In the examples a list is written as a Python list; the judge converts it to real <code>ListNode</code> objects for you."],
   [E(args=[[1, 2, 6, 3, 4, 5, 6], 6], expected=[1, 2, 3, 4, 5]),
    E(args=[[], 1], expected=[]),
    E(args=[[7, 7, 7, 7], 7], expected=[])],
   ["0 <= number of nodes <= 10^4", "1 <= Node.val <= 50", "0 <= val <= 50"],
   ["The head itself may need to be deleted, which is awkward if you only track the previous node.",
    "Put a dummy node before the head so that every real node has a predecessor.",
    "Walk with prev/cur: if cur.val == val, set prev.next = cur.next, otherwise advance prev."],
   [[[], 1], [[1], 2], [[1], 1], [[2, 1], 2], [[1, 1, 2, 1], 1], [[3, 4, 5], 9]], rle_oracle, rle_gen,
   [sol("Dummy head, one pass", "O(n)", "O(1)", "A dummy node removes the special case for deleting the head. Skip any node whose value matches by re-linking the previous node.",
        """
class Solution:
    def removeElements(self, head: Optional[ListNode], val: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        while prev.next:
            if prev.next.val == val:
                prev.next = prev.next.next
            else:
                prev = prev.next
        return dummy.next
"""),
    sol("Recursion", "O(n)", "O(n)", "Clean the rest of the list first, then decide whether the current node stays.",
        """
class Solution:
    def removeElements(self, head: Optional[ListNode], val: int) -> Optional[ListNode]:
        if not head:
            return None
        head.next = self.removeElements(head.next, val)
        return head.next if head.val == val else head
""")],
   pre=LIST_NODE_NOTE, arg_types=["list_node", None], return_type="list_node")


# ====================================================================== 83 Remove Duplicates from Sorted List
def rds_oracle(l):
    return list(dict.fromkeys(l))


def rds_gen(rng):
    return [sorted(rng.randint(-4, 4) for _ in range(rng.randint(0, 10)))]


mk(83, "Remove Duplicates from Sorted List", "Easy", ["linked-list"],
   "deleteDuplicates(self, head: Optional[ListNode]) -> Optional[ListNode]",
   ["A linked list is sorted in non-decreasing order. Delete nodes so every value appears exactly once, and return the head of the list.",
    "Unlike the array version, you re-link nodes instead of copying values."],
   [E(args=[[1, 1, 2]], expected=[1, 2]),
    E(args=[[1, 1, 2, 3, 3]], expected=[1, 2, 3])],
   ["0 <= number of nodes <= 300", "-100 <= Node.val <= 100", "The list is sorted in non-decreasing order."],
   ["Equal values are adjacent because the list is sorted.",
    "Compare each node with the next one. If they match, skip the next one.",
    "Only advance when the next value differs; otherwise keep checking the same node (a run may be longer than 2)."],
   [[[]], [[1]], [[1, 1, 1]], [[1, 2, 3]], [[-1, -1, 0, 0, 5, 5, 5]]], rds_oracle, rds_gen,
   [sol("Single pass re-linking", "O(n)", "O(1)", "Stand on a node; while its next node has the same value, cut that next node out. Then step forward.",
        """
class Solution:
    def deleteDuplicates(self, head: Optional[ListNode]) -> Optional[ListNode]:
        cur = head
        while cur and cur.next:
            if cur.next.val == cur.val:
                cur.next = cur.next.next
            else:
                cur = cur.next
        return head
"""),
    sol("Recursion", "O(n)", "O(n)", "Fix the tail first. Then if the new next node equals the current value, the current node is redundant and can be dropped.",
        """
class Solution:
    def deleteDuplicates(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if not head or not head.next:
            return head
        head.next = self.deleteDuplicates(head.next)
        return head.next if head.next.val == head.val else head
""")],
   pre=LIST_NODE_NOTE, arg_types=["list_node"], return_type="list_node")


# ====================================================================== 744 Find Smallest Letter Greater Than Target
def fsl_oracle(letters, target):
    bigger = [c for c in letters if c > target]
    return min(bigger) if bigger else min(letters)


def fsl_gen(rng):
    alpha = "abcdefghijklm"
    while True:
        letters = sorted(rng.choice(alpha) for _ in range(rng.randint(2, 8)))
        if len(set(letters)) >= 2:
            return [letters, rng.choice("abcdefghijklmnop")]


mk(744, "Find Smallest Letter Greater Than Target", "Easy", ["array", "binary-search"],
   "nextGreatestLetter(self, letters: List[str], target: str) -> str",
   ["<code>letters</code> is a sorted list of lowercase letters (repeats allowed, at least two different letters). Return the smallest letter that is strictly greater than <code>target</code>.",
    "The alphabet wraps around: if no letter is greater, return the first letter of the list."],
   [E(args=[["c", "f", "j"], "a"], expected="c"),
    E(args=[["c", "f", "j"], "c"], expected="f"),
    E(args=[["x", "x", "y", "y"], "z"], expected="x", why="Nothing is greater than z, so we wrap to the first letter.")],
   ["2 <= letters.length <= 10^4", "letters[i] is a lowercase English letter", "letters is sorted in non-decreasing order and has at least two different letters", "target is a lowercase English letter"],
   ["A plain scan from the left finds the first letter greater than target.",
    "Because the list is sorted, 'first index with letters[i] > target' can be found with binary search.",
    "If that index is past the end, wrap around to index 0 (a modulo does it)."],
   [[["c", "f", "j"], "z"], [["a", "b"], "a"], [["a", "b"], "b"], [["a", "a", "b", "b"], "a"], [["e", "e", "e", "k", "q", "q"], "e"]],
   fsl_oracle, fsl_gen,
   [sol("Linear scan", "O(n)", "O(1)", "Return the first letter above the target; if none, return the first letter.",
        """
class Solution:
    def nextGreatestLetter(self, letters: List[str], target: str) -> str:
        for c in letters:
            if c > target:
                return c
        return letters[0]
"""),
    sol("Binary search (upper bound)", "O(log n)", "O(1)", "bisect_right gives the first index whose letter is greater than target. Take it modulo the length to wrap.",
        """
class Solution:
    def nextGreatestLetter(self, letters: List[str], target: str) -> str:
        lo, hi = 0, len(letters)
        while lo < hi:
            mid = (lo + hi) // 2
            if letters[mid] <= target:
                lo = mid + 1
            else:
                hi = mid
        return letters[lo % len(letters)]
""")])


# ====================================================================== 637 Average of Levels in Binary Tree
def avl_oracle(arr):
    t = tparse(arr)
    out, level = [], [t]
    while level:
        out.append(sum(n[0] for n in level) / len(level))
        level = [c for n in level for c in (n[1], n[2]) if c is not None]
    return out


def avl_gen(rng):
    return [rtree(rng, 1, 10)]


mk(637, "Average of Levels in Binary Tree", "Easy", ["tree", "breadth-first-search", "binary-tree"],
   "averageOfLevels(self, root: Optional[TreeNode]) -> List[float]",
   ["Given the root of a non-empty binary tree, return a list with the average value of the nodes on each level, from the top level down. Answers within <code>1e-5</code> of the true value are accepted.",
    "In the examples the tree is given in level-order with <code>null</code> for missing children."],
   [E(args=[[3, 9, 20, None, None, 15, 7]], expected=[3.0, 14.5, 11.0]),
    E(args=[[3, 9, 20, 15, 7]], expected=[3.0, 14.5, 11.0])],
   ["1 <= number of nodes <= 10^4", "-2^31 <= Node.val <= 2^31 - 1"],
   ["The nodes of one level should be processed together; that is what breadth-first search does naturally.",
    "Take len(queue) at the start of each round: those nodes are exactly one level.",
    "Add the values of that level, divide by its size, and push the children for the next round."],
   [[[1]], [[1, 2, None, 3]], [[5, 1, 1, 1, 1, 1, 1]], [[-3, -3, None, -3]], [[2147483647, 2147483647, 2147483647]]],
   avl_oracle, avl_gen,
   [sol("BFS by level", "O(n)", "O(w)", "Process the queue one level at a time, summing values and averaging by the level size.",
        """
class Solution:
    def averageOfLevels(self, root: Optional[TreeNode]) -> List[float]:
        res, level = [], [root]
        while level:
            res.append(sum(n.val for n in level) / len(level))
            level = [c for n in level for c in (n.left, n.right) if c]
        return res
"""),
    sol("DFS with per-depth totals", "O(n)", "O(h + d)", "Walk the tree recursively and keep a running sum and count for every depth. Divide at the end.",
        """
class Solution:
    def averageOfLevels(self, root: Optional[TreeNode]) -> List[float]:
        sums, counts = [], []

        def dfs(node, depth):
            if not node:
                return
            if depth == len(sums):
                sums.append(0)
                counts.append(0)
            sums[depth] += node.val
            counts[depth] += 1
            dfs(node.left, depth + 1)
            dfs(node.right, depth + 1)

        dfs(root, 0)
        return [s / c for s, c in zip(sums, counts)]
""")],
   pre=TREE_NODE_NOTE, arg_types=["tree_node"])


# ====================================================================== 111 Minimum Depth of Binary Tree
def mnd_oracle(arr):
    paths = tpaths(tparse(arr))
    return min(len(p) for p in paths) if paths else 0


def mnd_gen(rng):
    return [rtree(rng, 0, 10)]


mk(111, "Minimum Depth of Binary Tree", "Easy", ["tree", "depth-first-search", "breadth-first-search", "binary-tree"],
   "minDepth(self, root: Optional[TreeNode]) -> int",
   ["Return the minimum depth of a binary tree: the number of nodes on the shortest path from the root to a <b>leaf</b> (a node with no children). An empty tree has depth 0.",
    "Careful: a node with only one child is not a leaf, so the path must continue through that child."],
   [E(args=[[3, 9, 20, None, None, 15, 7]], expected=2),
    E(args=[[2, None, 3, None, 4, None, 5, None, 6]], expected=5, why="The only leaf is the 6, five nodes down.")],
   ["0 <= number of nodes <= 10^5", "-1000 <= Node.val <= 1000"],
   ["Copying the 'max depth' idea with min() breaks on nodes that have exactly one child.",
    "If one child is missing, the answer for that node is 1 + the depth of the other child.",
    "Or run BFS level by level and stop at the first node with no children."],
   [[[]], [[1]], [[1, 2]], [[1, None, 2]], [[1, 2, 3, 4, None, None, 5]], [[1, 2, None, 3, None, 4]]], mnd_oracle, mnd_gen,
   [sol("BFS, stop at first leaf", "O(n)", "O(w)", "Go level by level; the first leaf encountered lies on the shallowest level, so its depth is the answer.",
        """
class Solution:
    def minDepth(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0
        level, depth = [root], 1
        while level:
            nxt = []
            for n in level:
                if not n.left and not n.right:
                    return depth
                if n.left:
                    nxt.append(n.left)
                if n.right:
                    nxt.append(n.right)
            level, depth = nxt, depth + 1
"""),
    sol("Recursive DFS", "O(n)", "O(h)", "For a node with two children take the smaller depth; with a single child use that child's depth.",
        """
class Solution:
    def minDepth(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0
        if not root.left:
            return 1 + self.minDepth(root.right)
        if not root.right:
            return 1 + self.minDepth(root.left)
        return 1 + min(self.minDepth(root.left), self.minDepth(root.right))
""")],
   pre=TREE_NODE_NOTE, arg_types=["tree_node"])


# ====================================================================== 112 Path Sum
def ps_oracle(arr, target):
    return any(sum(p) == target for p in tpaths(tparse(arr)))


def ps_gen(rng):
    arr = rtree(rng, 0, 10)
    paths = tpaths(tparse(arr))
    if paths and rng.random() < 0.5:
        target = sum(rng.choice(paths))
    else:
        target = rng.randint(-20, 20)
    return [arr, target]


mk(112, "Path Sum", "Easy", ["tree", "depth-first-search", "binary-tree"],
   "hasPathSum(self, root: Optional[TreeNode], targetSum: int) -> bool",
   ["Return <code>true</code> if the tree has a path that starts at the root, ends at a leaf, and whose node values add up to <code>targetSum</code>. Otherwise return <code>false</code>.",
    "A leaf is a node with no children. An empty tree has no such path."],
   [E(args=[[5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1], 22], expected=True, why="5 + 4 + 11 + 2 = 22."),
    E(args=[[1, 2, 3], 5], expected=False),
    E(args=[[], 0], expected=False)],
   ["0 <= number of nodes <= 5000", "-1000 <= Node.val <= 1000", "-1000 <= targetSum <= 1000"],
   ["Subtract the current node's value from the target as you go down.",
    "At a leaf, the path works exactly when the remaining target equals the leaf's value.",
    "A node with a single child is not a leaf: only check the sum when both children are missing."],
   [[[], 5], [[1], 1], [[1], 2], [[1, 2], 1], [[1, 2], 3], [[-2, None, -3], -5], [[1, -2, -3, 1, 3, -2, None, -1], -1]],
   ps_oracle, ps_gen,
   [sol("Recursive DFS", "O(n)", "O(h)", "Pass the remaining sum down. A leaf succeeds when its value equals what is left; otherwise try both children.",
        """
class Solution:
    def hasPathSum(self, root: Optional[TreeNode], targetSum: int) -> bool:
        if not root:
            return False
        if not root.left and not root.right:
            return root.val == targetSum
        rest = targetSum - root.val
        return self.hasPathSum(root.left, rest) or self.hasPathSum(root.right, rest)
"""),
    sol("Iterative DFS with a stack", "O(n)", "O(h)", "Store (node, sum so far) pairs on a stack and test the total whenever a leaf is popped.",
        """
class Solution:
    def hasPathSum(self, root: Optional[TreeNode], targetSum: int) -> bool:
        if not root:
            return False
        stack = [(root, root.val)]
        while stack:
            node, total = stack.pop()
            if not node.left and not node.right and total == targetSum:
                return True
            if node.right:
                stack.append((node.right, total + node.right.val))
            if node.left:
                stack.append((node.left, total + node.left.val))
        return False
""")],
   pre=TREE_NODE_NOTE, arg_types=["tree_node", None])


# ====================================================================== 617 Merge Two Binary Trees
def mt_merge(a, b):
    if a is None:
        return b
    if b is None:
        return a
    return (a[0] + b[0], mt_merge(a[1], b[1]), mt_merge(a[2], b[2]))


def mt_oracle(x, y):
    return tser(mt_merge(tparse(x), tparse(y)))


def mt_gen(rng):
    return [rtree(rng, 0, 8), rtree(rng, 0, 8)]


mk(617, "Merge Two Binary Trees", "Easy", ["tree", "depth-first-search", "breadth-first-search", "binary-tree"],
   "mergeTrees(self, root1: Optional[TreeNode], root2: Optional[TreeNode]) -> Optional[TreeNode]",
   ["Lay one binary tree on top of another. Where both trees have a node in the same position, the merged node holds the <b>sum</b> of the two values. Where only one tree has a node, that node (with its whole subtree) is used as is.",
    "Return the root of the merged tree."],
   [E(args=[[1, 3, 2, 5], [2, 1, 3, None, 4, None, 7]], expected=[3, 4, 5, 5, 4, None, 7]),
    E(args=[[1], [1, 2]], expected=[2, 2])],
   ["0 <= number of nodes in each tree <= 2000", "-10^4 <= Node.val <= 10^4"],
   ["Think about what the merged node at the root is, then ask the same question about the two left children and the two right children.",
    "If one of the two nodes is missing, the answer for that position is simply the other node.",
    "Recursion mirrors the structure: val = a.val + b.val, left = merge(a.left, b.left), right = merge(a.right, b.right)."],
   [[[], []], [[], [1]], [[1], []], [[1, 2, 3], [4, 5, 6]], [[1, None, 2], [3, 4]], [[-5, 2], [5, None, -2]]],
   mt_oracle, mt_gen,
   [sol("Recursion reusing the first tree", "O(min(n, m))", "O(min(h1, h2))", "Merge into root1 where both exist; when one side is missing, reuse the other subtree directly.",
        """
class Solution:
    def mergeTrees(self, root1: Optional[TreeNode], root2: Optional[TreeNode]) -> Optional[TreeNode]:
        if not root1:
            return root2
        if not root2:
            return root1
        root1.val += root2.val
        root1.left = self.mergeTrees(root1.left, root2.left)
        root1.right = self.mergeTrees(root1.right, root2.right)
        return root1
"""),
    sol("Iterative with a stack", "O(min(n, m))", "O(min(h1, h2))", "Keep a stack of node pairs that overlap. Add values, then attach or push the children depending on which exist.",
        """
class Solution:
    def mergeTrees(self, root1: Optional[TreeNode], root2: Optional[TreeNode]) -> Optional[TreeNode]:
        if not root1:
            return root2
        stack = [(root1, root2)]
        while stack:
            a, b = stack.pop()
            if not b:
                continue
            a.val += b.val
            if a.left and b.left:
                stack.append((a.left, b.left))
            elif not a.left:
                a.left = b.left
            if a.right and b.right:
                stack.append((a.right, b.right))
            elif not a.right:
                a.right = b.right
        return root1
""")],
   pre=TREE_NODE_NOTE, arg_types=["tree_node", "tree_node"], return_type="tree_node")


# ====================================================================== 844 Backspace String Compare
def bsc_type(s):
    out = []
    for ch in s:
        if ch == "#":
            if out:
                out.pop()
        else:
            out.append(ch)
    return "".join(out)


def bsc_oracle(s, t):
    return bsc_type(s) == bsc_type(t)


def bsc_gen(rng):
    s = "".join(rng.choice("abc##") for _ in range(rng.randint(1, 9)))
    if rng.random() < 0.4:
        i = rng.randint(0, len(s))
        t = s[:i] + rng.choice("abc") + "#" + s[i:]
    else:
        t = "".join(rng.choice("abc##") for _ in range(rng.randint(1, 9)))
    return [s, t]


mk(844, "Backspace String Compare", "Easy", ["two-pointers", "string", "stack", "simulation"],
   "backspaceCompare(self, s: str, t: str) -> bool",
   ["Both <code>s</code> and <code>t</code> describe what is typed into a text editor, where the character <code>#</code> means backspace (it deletes the previous character if there is one, and does nothing on empty text).",
    "Return <code>true</code> if the two typed texts end up equal."],
   [E(args=["ab#c", "ad#c"], expected=True, why="Both become \"ac\"."),
    E(args=["ab##", "c#d#"], expected=True, why="Both become the empty string."),
    E(args=["a#c", "b"], expected=False)],
   ["1 <= s.length, t.length <= 200", "s and t contain lowercase letters and '#'", "Follow-up: can you use O(1) extra space?"],
   ["Simulating the typing with a stack is straightforward: push letters, pop on '#'.",
    "A backspace only affects characters before it, so scanning from the right lets you know how many characters to skip.",
    "Use two pointers moving left. Each pointer skips letters while its backspace counter is positive, then compare the surviving letters."],
   [["a", "a"], ["#", "a#"], ["####", "#"], ["a##c", "#a#c"], ["abc", "abc#"], ["bxj##tw", "bxo#j##tw"]],
   bsc_oracle, bsc_gen,
   [sol("Stack simulation", "O(n + m)", "O(n + m)", "Build the final text of each string with a stack, then compare.",
        """
class Solution:
    def backspaceCompare(self, s: str, t: str) -> bool:
        def build(x):
            st = []
            for ch in x:
                if ch != '#':
                    st.append(ch)
                elif st:
                    st.pop()
            return st
        return build(s) == build(t)
"""),
    sol("Two pointers from the end", "O(n + m)", "O(1)", "Walk both strings from the right. A helper jumps to the next letter that survives the backspaces; then compare those letters.",
        """
class Solution:
    def backspaceCompare(self, s: str, t: str) -> bool:
        def nxt(x, i):
            skip = 0
            while i >= 0:
                if x[i] == '#':
                    skip += 1
                elif skip:
                    skip -= 1
                else:
                    break
                i -= 1
            return i

        i, j = len(s) - 1, len(t) - 1
        while True:
            i, j = nxt(s, i), nxt(t, j)
            if i < 0 and j < 0:
                return True
            if i < 0 or j < 0 or s[i] != t[j]:
                return False
            i -= 1
            j -= 1
""")])


# ====================================================================== 2022 Convert 1D Array Into 2D Array
def c2d_oracle(original, m, n):
    if len(original) != m * n:
        return []
    return [[original[r * n + c] for c in range(n)] for r in range(m)]


def c2d_gen(rng):
    L = rng.randint(1, 10)
    if rng.random() < 0.6:
        m = rng.choice([d for d in range(1, L + 1) if L % d == 0])
        n = L // m
    else:
        m, n = rng.randint(1, 5), rng.randint(1, 5)
    return [[rng.randint(1, 20) for _ in range(L)], m, n]


mk(2022, "Convert 1D Array Into 2D Array", "Easy", ["array", "matrix", "simulation"],
   "construct2DArray(self, original: List[int], m: int, n: int) -> List[List[int]]",
   ["Reshape the list <code>original</code> into a matrix with <code>m</code> rows and <code>n</code> columns, filling row by row from left to right.",
    "If the numbers cannot fill the matrix exactly (that is, <code>len(original) != m * n</code>), return an empty list."],
   [E(args=[[1, 2, 3, 4], 2, 2], expected=[[1, 2], [3, 4]]),
    E(args=[[1, 2, 3], 1, 3], expected=[[1, 2, 3]]),
    E(args=[[1, 2], 1, 1], expected=[], why="Two numbers cannot fit in a 1 x 1 matrix.")],
   ["1 <= original.length <= 5 * 10^4", "1 <= original[i] <= 10^5", "1 <= m, n <= 4 * 10^4"],
   ["First check whether the sizes agree: m * n must equal the length.",
    "Row r is the slice original[r*n : (r+1)*n].",
    "Build the answer with one slice per row."],
   [[[1], 1, 1], [[1, 2, 3, 4, 5, 6], 3, 2], [[1, 2, 3, 4, 5, 6], 2, 3], [[1, 2, 3, 4, 5, 6], 6, 1], [[1, 2, 3], 2, 2], [[7], 1, 2]],
   c2d_oracle, c2d_gen,
   [sol("Slice per row", "O(m*n)", "O(m*n)", "After the size check, row r is a slice of length n starting at r*n.",
        """
class Solution:
    def construct2DArray(self, original: List[int], m: int, n: int) -> List[List[int]]:
        if len(original) != m * n:
            return []
        return [original[r * n:(r + 1) * n] for r in range(m)]
"""),
    sol("Index arithmetic", "O(m*n)", "O(m*n)", "Allocate an m x n grid and place element i at row i // n, column i % n.",
        """
class Solution:
    def construct2DArray(self, original: List[int], m: int, n: int) -> List[List[int]]:
        if len(original) != m * n:
            return []
        grid = [[0] * n for _ in range(m)]
        for i, x in enumerate(original):
            grid[i // n][i % n] = x
        return grid
""")])


# ====================================================================== 392 Is Subsequence
def isq_oracle(s, t):
    # s is a subsequence of t exactly when the longest common subsequence has length len(s)
    dp = [[0] * (len(t) + 1) for _ in range(len(s) + 1)]
    for i in range(1, len(s) + 1):
        for j in range(1, len(t) + 1):
            dp[i][j] = dp[i - 1][j - 1] + 1 if s[i - 1] == t[j - 1] else max(dp[i - 1][j], dp[i][j - 1])
    return dp[-1][-1] == len(s)


def isq_gen(rng):
    t = "".join(rng.choice("abc") for _ in range(rng.randint(0, 10)))
    if t and rng.random() < 0.5:
        s = "".join(ch for ch in t if rng.random() < 0.4)
    else:
        s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 4)))
    return [s, t]


mk(392, "Is Subsequence", "Easy", ["two-pointers", "string", "dynamic-programming"],
   "isSubsequence(self, s: str, t: str) -> bool",
   ["Decide whether <code>s</code> can be obtained from <code>t</code> by deleting zero or more characters of <code>t</code> without reordering the rest.",
    "The empty string is a subsequence of every string."],
   [E(args=["abc", "ahbgdc"], expected=True),
    E(args=["axc", "ahbgdc"], expected=False)],
   ["0 <= s.length <= 100", "0 <= t.length <= 10^4", "s and t consist of lowercase English letters"],
   ["Match the characters of s against t in order.",
    "Keep a pointer i into s. Scan t once and advance i whenever t's character equals s[i].",
    "s is a subsequence exactly when i reaches len(s)."],
   [["", ""], ["", "abc"], ["a", ""], ["abc", "abc"], ["abc", "acb"], ["aaa", "aa"], ["b", "abc"], ["ace", "abcde"]],
   isq_oracle, isq_gen,
   [sol("Two pointers", "O(len(t))", "O(1)", "Walk through t once; each time t's current letter equals the next needed letter of s, move on in s.",
        """
class Solution:
    def isSubsequence(self, s: str, t: str) -> bool:
        i = 0
        for ch in t:
            if i < len(s) and s[i] == ch:
                i += 1
        return i == len(s)
"""),
    sol("Iterator trick", "O(len(t))", "O(1)", "'c in it' consumes the iterator up to the first match, so successive letters of s are searched for further and further to the right.",
        """
class Solution:
    def isSubsequence(self, s: str, t: str) -> bool:
        it = iter(t)
        return all(ch in it for ch in s)
""")])


# ====================================================================== 257 Binary Tree Paths
def btp_oracle(arr):
    return ["->".join(map(str, p)) for p in tpaths(tparse(arr))]


def btp_gen(rng):
    return [rtree(rng, 1, 9)]


mk(257, "Binary Tree Paths", "Easy", ["tree", "depth-first-search", "string", "backtracking", "binary-tree"],
   "binaryTreePaths(self, root: Optional[TreeNode]) -> List[str]",
   ["Return every path from the root to a leaf in the form of strings. Join the node values of a path with <code>\"->\"</code>, for example <code>\"1->2->5\"</code>. A leaf has no children. The paths may be returned in any order."],
   [E(args=[[1, 2, 3, None, 5]], expected=["1->2->5", "1->3"]),
    E(args=[[1]], expected=["1"])],
   ["1 <= number of nodes <= 100", "-100 <= Node.val <= 100"],
   ["Every answer corresponds to exactly one leaf.",
    "Carry the path-so-far while descending. When you arrive at a node with no children, record the path.",
    "Passing the path as an immutable string (or list copy) avoids having to undo changes on the way back up."],
   [[[1]], [[1, 2]], [[1, None, 2]], [[-1, -2, -3]], [[1, 2, 3, 4, 5, 6, 7]], [[0, 0, None, 0]]], btp_oracle, btp_gen,
   [sol("Recursive DFS with a path string", "O(n * h)", "O(h)", "Extend the path string at each node; emit it at leaves.",
        """
class Solution:
    def binaryTreePaths(self, root: Optional[TreeNode]) -> List[str]:
        res = []

        def dfs(node, path):
            path += str(node.val)
            if not node.left and not node.right:
                res.append(path)
                return
            if node.left:
                dfs(node.left, path + "->")
            if node.right:
                dfs(node.right, path + "->")

        if root:
            dfs(root, "")
        return res
"""),
    sol("Iterative DFS with a stack", "O(n * h)", "O(n * h)", "Push (node, path string) pairs. Pop one, emit if it is a leaf, otherwise push its children with the extended path.",
        """
class Solution:
    def binaryTreePaths(self, root: Optional[TreeNode]) -> List[str]:
        if not root:
            return []
        res, stack = [], [(root, str(root.val))]
        while stack:
            node, path = stack.pop()
            if not node.left and not node.right:
                res.append(path)
                continue
            for child in (node.left, node.right):
                if child:
                    stack.append((child, path + "->" + str(child.val)))
        return res
""")],
   pre=TREE_NODE_NOTE, arg_types=["tree_node"], compare="unordered")


# ====================================================================== 643 Maximum Average Subarray I
def mas_oracle(nums, k):
    return max(sum(nums[i:i + k]) / k for i in range(len(nums) - k + 1))


def mas_gen(rng):
    n = rng.randint(1, 10)
    return [[rng.randint(-20, 20) for _ in range(n)], rng.randint(1, n)]


mk(643, "Maximum Average Subarray I", "Easy", ["array", "sliding-window"],
   "findMaxAverage(self, nums: List[int], k: int) -> float",
   ["Among all contiguous blocks of exactly <code>k</code> numbers in <code>nums</code>, find the one with the largest average and return that average. An answer within <code>1e-5</code> of the true value is accepted."],
   [E(args=[[1, 12, -5, -6, 50, 3], 4], expected=12.75, why="The block 12, -5, -6, 50 has the largest sum, 51; 51 / 4 = 12.75."),
    E(args=[[5], 1], expected=5.0)],
   ["1 <= k <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4"],
   ["For a fixed k, maximising the average is the same as maximising the sum.",
    "Adjacent windows share k-1 elements, so there is no need to re-add them.",
    "Slide: add the entering element, subtract the leaving one, and track the best sum."],
   [[[0], 1], [[-1], 1], [[1, 2, 3, 4], 4], [[4, 2, 1, 3, 3], 2], [[-5, -4, -3], 2], [[10000, -10000, 10000, -10000], 2]],
   mas_oracle, mas_gen,
   [sol("Sliding window", "O(n)", "O(1)", "Compute the first window sum, then slide by adding the new element and dropping the old one, keeping the maximum.",
        """
class Solution:
    def findMaxAverage(self, nums: List[int], k: int) -> float:
        cur = sum(nums[:k])
        best = cur
        for i in range(k, len(nums)):
            cur += nums[i] - nums[i - k]
            best = max(best, cur)
        return best / k
"""),
    sol("Prefix sums", "O(n)", "O(n)", "With prefix sums, any window sum is prefix[i + k] - prefix[i]. Take the best one.",
        """
class Solution:
    def findMaxAverage(self, nums: List[int], k: int) -> float:
        prefix = [0]
        for x in nums:
            prefix.append(prefix[-1] + x)
        best = max(prefix[i + k] - prefix[i] for i in range(len(nums) - k + 1))
        return best / k
""")])


# ====================================================================== 442 Find All Duplicates in an Array
def fad_oracle(nums):
    c = Counter(nums)
    return [v for v, k in c.items() if k == 2]


def fad_gen(rng):
    n = rng.randint(1, 10)
    return [rng.sample(list(range(1, n + 1)) * 2, n)]


mk(442, "Find All Duplicates in an Array", "Medium", ["array", "hash-table"],
   "findDuplicates(self, nums: List[int]) -> List[int]",
   ["<code>nums</code> has <code>n</code> integers, each between 1 and <code>n</code>, and every value occurs either once or twice. Return all values that occur twice, in any order.",
    "A linear-time solution that uses no extra space (apart from the output) is possible."],
   [E(args=[[4, 3, 2, 7, 8, 2, 3, 1]], expected=[2, 3]),
    E(args=[[1, 1, 2]], expected=[1]),
    E(args=[[1]], expected=[])],
   ["n == nums.length", "1 <= n <= 10^5", "1 <= nums[i] <= n", "Each value appears once or twice."],
   ["Counting occurrences with a dictionary is easy but uses O(n) memory.",
    "Values are in [1, n], so each value can point to the index value - 1.",
    "When visiting value v, flip the sign of nums[abs(v) - 1]. If it was already negative, v is a duplicate."],
   [[[1]], [[1, 1]], [[2, 2]], [[1, 1, 2, 2]], [[3, 1, 3, 1, 2, 4]], [[1, 2, 3, 4]]], fad_oracle, fad_gen,
   [sol("Counter", "O(n)", "O(n)", "Count each value and keep the ones seen twice.",
        """
class Solution:
    def findDuplicates(self, nums: List[int]) -> List[int]:
        return [v for v, c in Counter(nums).items() if c == 2]
"""),
    sol("Sign marking in place", "O(n)", "O(1) extra", "Use the sign of nums[v - 1] as a 'v seen once' flag. Meeting a value whose slot is already negative proves it is a duplicate.",
        """
class Solution:
    def findDuplicates(self, nums: List[int]) -> List[int]:
        res = []
        for x in nums:
            i = abs(x) - 1
            if nums[i] < 0:
                res.append(i + 1)
            else:
                nums[i] = -nums[i]
        return res
""")],
   compare="unordered")


# ====================================================================== 784 Letter Case Permutation
def lcp_oracle(s):
    opts = [(c.lower(), c.upper()) if c.isalpha() else (c,) for c in s]
    return ["".join(p) for p in itertools.product(*opts)]


def lcp_gen(rng):
    return ["".join(rng.choice("abcXYZ0123") for _ in range(rng.randint(1, 7)))]


mk(784, "Letter Case Permutation", "Medium", ["string", "backtracking", "bit-manipulation"],
   "letterCasePermutation(self, s: str) -> List[str]",
   ["Every letter in <code>s</code> may be written in lowercase or uppercase; digits never change. Return all distinct strings you can get this way, in any order."],
   [E(args=["a1b2"], expected=["a1b2", "a1B2", "A1b2", "A1B2"]),
    E(args=["3z4"], expected=["3z4", "3Z4"])],
   ["1 <= s.length <= 12", "s consists of lowercase letters, uppercase letters and digits"],
   ["Each letter doubles the number of results; digits keep it unchanged.",
    "Build results character by character: for a digit append it, for a letter branch into two.",
    "A breadth-style loop (extend every partial string) or a DFS over positions both work."],
   [["1"], ["a"], ["Z"], ["12345"], ["aB"], ["a1B2c3"], ["abcdefgh"]], lcp_oracle, lcp_gen,
   [sol("Iterative expansion", "O(2^L * n)", "O(2^L * n)", "Keep a list of partial strings. For each letter, replace every partial string by two copies, one per case.",
        """
class Solution:
    def letterCasePermutation(self, s: str) -> List[str]:
        res = [""]
        for ch in s:
            if ch.isalpha():
                res = [p + c for p in res for c in (ch.lower(), ch.upper())]
            else:
                res = [p + ch for p in res]
        return res
"""),
    sol("Backtracking", "O(2^L * n)", "O(n)", "Walk through positions; at a letter, recurse once with each case; at a digit recurse once.",
        """
class Solution:
    def letterCasePermutation(self, s: str) -> List[str]:
        res, cur = [], list(s)

        def dfs(i):
            if i == len(cur):
                res.append("".join(cur))
                return
            dfs(i + 1)
            if cur[i].isalpha():
                cur[i] = cur[i].swapcase()
                dfs(i + 1)
                cur[i] = cur[i].swapcase()

        dfs(0)
        return res
""")],
   compare="unordered")


# ====================================================================== 47 Permutations II
def pm2_oracle(nums):
    return [list(p) for p in sorted(set(itertools.permutations(nums)))]


def pm2_gen(rng):
    return [[rng.randint(-2, 3) for _ in range(rng.randint(1, 6))]]


mk(47, "Permutations II", "Medium", ["array", "backtracking"],
   "permuteUnique(self, nums: List[int]) -> List[List[int]]",
   ["<code>nums</code> may contain repeated numbers. Return every <b>distinct</b> ordering (permutation) of the numbers, in any order. Two orderings that look the same must be reported only once."],
   [E(args=[[1, 1, 2]], expected=[[1, 1, 2], [1, 2, 1], [2, 1, 1]]),
    E(args=[[1, 2, 3]], expected=[[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]])],
   ["1 <= nums.length <= 8", "-10 <= nums[i] <= 10"],
   ["The usual permutation backtracking produces duplicates when equal values are swapped around.",
    "Sort the numbers so equal values are neighbours, and track which indices are already used.",
    "Skip nums[i] if it equals nums[i-1] and nums[i-1] is not used in the current path: that order was already explored."],
   [[[1]], [[0, 0]], [[1, 1, 1]], [[2, 1]], [[1, 1, 2, 2]], [[-1, 2, -1, 2, 1]]], pm2_oracle, pm2_gen,
   [sol("Backtracking with a used[] array", "O(n * n!)", "O(n)", "Sort first. At each step choose an unused value, but never choose a value that equals its left neighbour unless that neighbour is already in the path.",
        """
class Solution:
    def permuteUnique(self, nums: List[int]) -> List[List[int]]:
        nums = sorted(nums)
        n = len(nums)
        used = [False] * n
        res, path = [], []

        def dfs():
            if len(path) == n:
                res.append(path[:])
                return
            for i in range(n):
                if used[i]:
                    continue
                if i > 0 and nums[i] == nums[i - 1] and not used[i - 1]:
                    continue
                used[i] = True
                path.append(nums[i])
                dfs()
                path.pop()
                used[i] = False

        dfs()
        return res
"""),
    sol("Backtracking with a Counter", "O(n * n!)", "O(n)", "Count how many of each value remain. At each step choose any value with count left, so duplicates are never tried twice at the same position.",
        """
class Solution:
    def permuteUnique(self, nums: List[int]) -> List[List[int]]:
        counts = Counter(nums)
        n = len(nums)
        res, path = [], []

        def dfs():
            if len(path) == n:
                res.append(path[:])
                return
            for v in list(counts):
                if counts[v] > 0:
                    counts[v] -= 1
                    path.append(v)
                    dfs()
                    path.pop()
                    counts[v] += 1

        dfs()
        return res
""")],
   compare="unordered_nested")


# ====================================================================== 77 Combinations
def cmb_oracle(n, k):
    return [list(c) for c in itertools.combinations(range(1, n + 1), k)]


def cmb_gen(rng):
    n = rng.randint(1, 8)
    return [n, rng.randint(1, n)]


mk(77, "Combinations", "Medium", ["backtracking"],
   "combine(self, n: int, k: int) -> List[List[int]]",
   ["Choose <code>k</code> different numbers from <code>1..n</code>. Return every possible choice (order inside a choice does not matter, so <code>[1,2]</code> and <code>[2,1]</code> count once). The result may be in any order."],
   [E(args=[4, 2], expected=[[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]),
    E(args=[1, 1], expected=[[1]])],
   ["1 <= n <= 20", "1 <= k <= n"],
   ["Always pick numbers in increasing order so each set is built in only one way.",
    "Recurse with a 'next number to consider' argument; after choosing x you may only choose numbers greater than x.",
    "Prune: if too few numbers remain to complete k picks, stop early."],
   [[1, 1], [2, 1], [2, 2], [5, 1], [5, 5], [5, 3], [6, 4]], cmb_oracle, cmb_gen,
   [sol("Backtracking with pruning", "O(k * C(n, k))", "O(k)", "Add numbers in increasing order. The loop bound n - (k - len(path)) + 1 stops when there are not enough numbers left.",
        """
class Solution:
    def combine(self, n: int, k: int) -> List[List[int]]:
        res, path = [], []

        def dfs(start):
            if len(path) == k:
                res.append(path[:])
                return
            for x in range(start, n - (k - len(path)) + 2):
                path.append(x)
                dfs(x + 1)
                path.pop()

        dfs(1)
        return res
"""),
    sol("Iterative lexicographic generation", "O(k * C(n, k))", "O(k)", "Start with [1..k]. To get the next combination, find the rightmost slot that can still grow, bump it, and reset the slots after it.",
        """
class Solution:
    def combine(self, n: int, k: int) -> List[List[int]]:
        c = list(range(1, k + 1))
        res = []
        while True:
            res.append(c[:])
            i = k - 1
            while i >= 0 and c[i] == n - k + i + 1:
                i -= 1
            if i < 0:
                break
            c[i] += 1
            for j in range(i + 1, k):
                c[j] = c[j - 1] + 1
        return res
""")],
   compare="unordered_nested")


# ====================================================================== 216 Combination Sum III
def cs3_oracle(k, n):
    return [list(c) for c in itertools.combinations(range(1, 10), k) if sum(c) == n]


def cs3_gen(rng):
    return [rng.randint(2, 9), rng.randint(3, 45)]


mk(216, "Combination Sum III", "Medium", ["array", "backtracking"],
   "combinationSum3(self, k: int, n: int) -> List[List[int]]",
   ["Find every set of exactly <code>k</code> different digits from 1 to 9 whose sum is <code>n</code>. A digit may be used at most once in a set. Return all such sets (no set twice) in any order. If there are none, return an empty list."],
   [E(args=[3, 7], expected=[[1, 2, 4]]),
    E(args=[3, 9], expected=[[1, 2, 6], [1, 3, 5], [2, 3, 4]]),
    E(args=[4, 1], expected=[], why="Four different digits already sum to at least 10.")],
   ["2 <= k <= 9", "1 <= n <= 60"],
   ["There are only 9 candidate digits, so the search space is small.",
    "Pick digits in increasing order to avoid listing the same set twice.",
    "Stop as soon as the running sum exceeds n or you have chosen k digits."],
   [[2, 3], [2, 17], [2, 18], [9, 45], [9, 44], [3, 24], [4, 1], [5, 25], [7, 28], [2, 60]], cs3_oracle, cs3_gen,
   [sol("Backtracking", "O(C(9, k) * k)", "O(k)", "Build the set in increasing order, subtracting from the remaining target. Record it when exactly k digits sum to n.",
        """
class Solution:
    def combinationSum3(self, k: int, n: int) -> List[List[int]]:
        res, path = [], []

        def dfs(start, remain):
            if len(path) == k:
                if remain == 0:
                    res.append(path[:])
                return
            for d in range(start, 10):
                if d > remain:
                    break
                path.append(d)
                dfs(d + 1, remain - d)
                path.pop()

        dfs(1, n)
        return res
"""),
    sol("Enumerate all 512 subsets with bitmasks", "O(2^9 * 9)", "O(k)", "Every subset of the nine digits is a bitmask from 0 to 511. Keep masks with exactly k bits and digit sum n.",
        """
class Solution:
    def combinationSum3(self, k: int, n: int) -> List[List[int]]:
        res = []
        for mask in range(1 << 9):
            digits = [d + 1 for d in range(9) if mask >> d & 1]
            if len(digits) == k and sum(digits) == n:
                res.append(digits)
        return res
""")],
   compare="unordered_nested")


# ====================================================================== 377 Combination Sum IV
def cs4_oracle(nums, target):
    def count(t):  # plain recursion over every first element, no caching
        if t == 0:
            return 1
        return sum(count(t - x) for x in nums if x <= t)
    return count(target)


def cs4_gen(rng):
    return [rng.sample(range(1, 9), rng.randint(1, 4)), rng.randint(1, 11)]


mk(377, "Combination Sum IV", "Medium", ["array", "dynamic-programming"],
   "combinationSum4(self, nums: List[int], target: int) -> int",
   ["<code>nums</code> holds distinct positive integers. Count the sequences of numbers from <code>nums</code> (a number may be reused any number of times) that add up to <code>target</code>. Different orders count as <b>different</b> sequences, so 1+2 and 2+1 are two answers.",
    "The result fits in a 32-bit signed integer."],
   [E(args=[[1, 2, 3], 4], expected=7, why="1+1+1+1, 1+1+2, 1+2+1, 2+1+1, 2+2, 1+3, 3+1."),
    E(args=[[9], 3], expected=0)],
   ["1 <= nums.length <= 200", "1 <= nums[i] <= 1000", "All values of nums are distinct", "1 <= target <= 1000"],
   ["Think of the LAST number in the sequence. What is left to build before it?",
    "ways(t) = sum of ways(t - x) over every x in nums with x <= t, and ways(0) = 1.",
    "Many subproblems repeat: memoise them, or fill a table dp[0..target] from small to large."],
   [[[1], 1], [[2, 3], 1], [[1], 6], [[1, 2, 3], 5], [[2, 4], 7], [[3, 5], 11], [[1, 2, 3, 4], 8], [[4, 2, 1], 3]],
   cs4_oracle, cs4_gen,
   [sol("Bottom-up DP", "O(target * n)", "O(target)", "dp[t] counts sequences summing to t. Loop over totals in the outer loop (so order matters) and over numbers inside.",
        """
class Solution:
    def combinationSum4(self, nums: List[int], target: int) -> int:
        dp = [0] * (target + 1)
        dp[0] = 1
        for t in range(1, target + 1):
            for x in nums:
                if x <= t:
                    dp[t] += dp[t - x]
        return dp[target]
"""),
    sol("Top-down memoisation", "O(target * n)", "O(target)", "Recurse on the remaining target and cache each answer.",
        """
class Solution:
    def combinationSum4(self, nums: List[int], target: int) -> int:
        @lru_cache(maxsize=None)
        def ways(t):
            if t == 0:
                return 1
            return sum(ways(t - x) for x in nums if x <= t)
        return ways(target)
""")])


# ====================================================================== 673 Number of Longest Increasing Subsequence
def nlis_oracle(nums):
    n = len(nums)
    for r in range(n, 0, -1):
        c = sum(1 for idx in itertools.combinations(range(n), r)
                if all(nums[idx[i]] < nums[idx[i + 1]] for i in range(r - 1)))
        if c:
            return c


def nlis_gen(rng):
    return [[rng.randint(-3, 5) for _ in range(rng.randint(1, 9))]]


mk(673, "Number of Longest Increasing Subsequence", "Medium", ["array", "dynamic-programming", "binary-indexed-tree", "segment-tree"],
   "findNumberOfLIS(self, nums: List[int]) -> int",
   ["A subsequence keeps the original order but may skip elements; it is strictly increasing when every element is larger than the previous one. Return how many strictly increasing subsequences have the maximum possible length.",
    "Subsequences are counted by positions: two equal-looking subsequences that use different indices are different."],
   [E(args=[[1, 3, 5, 4, 7]], expected=2, why="The longest length is 4: [1,3,4,7] and [1,3,5,7]."),
    E(args=[[2, 2, 2, 2, 2]], expected=5, why="Every single element is a longest (length 1) subsequence.")],
   ["1 <= nums.length <= 2000", "-10^6 <= nums[i] <= 10^6"],
   ["First recall how to compute the LIS length with dp[i] = longest increasing subsequence ending at i.",
    "Keep a second array cnt[i] = how many subsequences of that best length end at i.",
    "For j < i with nums[j] < nums[i]: if dp[j] + 1 beats dp[i], copy cnt[j]; if it ties, add cnt[j]. Finally sum cnt[i] over all i with dp[i] equal to the maximum."],
   [[[1]], [[1, 2]], [[2, 1]], [[5, 4, 3, 2, 1]], [[1, 1, 2, 2]], [[1, 2, 4, 3, 5, 4, 7, 2]], [[3, 1, 2]]],
   nlis_oracle, nlis_gen,
   [sol("DP with length and count arrays", "O(n^2)", "O(n)", "dp[i] is the best length ending at i and cnt[i] how many ways reach it. Combine information from every earlier smaller element.",
        """
class Solution:
    def findNumberOfLIS(self, nums: List[int]) -> int:
        n = len(nums)
        dp = [1] * n
        cnt = [1] * n
        for i in range(n):
            for j in range(i):
                if nums[j] < nums[i]:
                    if dp[j] + 1 > dp[i]:
                        dp[i] = dp[j] + 1
                        cnt[i] = cnt[j]
                    elif dp[j] + 1 == dp[i]:
                        cnt[i] += cnt[j]
        best = max(dp)
        return sum(c for d, c in zip(dp, cnt) if d == best)
"""),
    sol("Level lists with binary search", "O(n log n)", "O(n)", "Keep, for every subsequence length, the list of (ending value, running count) in the order added; ending values go down inside a level. Binary search finds the level for a new number and the range of counts that can precede it.",
        """
class Solution:
    def findNumberOfLIS(self, nums: List[int]) -> int:
        levels = []  # levels[l] = [(end value, cumulative count)], end values non-increasing
        for x in nums:
            lo, hi = 0, len(levels)
            while lo < hi:  # first level whose last end value is >= x
                mid = (lo + hi) // 2
                if levels[mid][-1][0] < x:
                    lo = mid + 1
                else:
                    hi = mid
            count = 1
            if lo > 0:
                prev = levels[lo - 1]
                a, b = 0, len(prev)
                while a < b:  # first entry whose end value is < x
                    m = (a + b) // 2
                    if prev[m][0] >= x:
                        a = m + 1
                    else:
                        b = m
                count = prev[-1][1] - (prev[a - 1][1] if a > 0 else 0)
            if lo == len(levels):
                levels.append([])
            before = levels[lo][-1][1] if levels[lo] else 0
            levels[lo].append((x, before + count))
        return levels[-1][-1][1]
""")])


# ====================================================================== 698 Partition to K Equal Sum Subsets
def pks_oracle(nums, k):
    total = sum(nums)
    if total % k or max(nums) > total // k:
        return False
    target = total // k
    for assign in itertools.product(range(k), repeat=len(nums)):
        sums = [0] * k
        for x, b in zip(nums, assign):
            sums[b] += x
        if all(s == target for s in sums):
            return True
    return False


def pks_gen(rng):
    for _ in range(20):
        if rng.random() < 0.55:
            k = rng.randint(1, 4)
            T = rng.randint(2, 9)
            nums = []
            for _ in range(k):
                a = rng.randint(1, T)
                nums.extend([a, T - a] if a < T else [T])
            if len(nums) <= 8:
                rng.shuffle(nums)
                return [nums, k]
    n = rng.randint(1, 8)
    return [[rng.randint(1, 6) for _ in range(n)], rng.randint(1, min(4, n))]


mk(698, "Partition to K Equal Sum Subsets", "Medium", ["array", "dynamic-programming", "backtracking", "bit-manipulation", "memoization", "bitmask"],
   "canPartitionKSubsets(self, nums: List[int], k: int) -> bool",
   ["Can the numbers of <code>nums</code> be split into <code>k</code> groups, using every number exactly once, so that all groups have the same sum? Return <code>true</code> or <code>false</code>."],
   [E(args=[[4, 3, 2, 3, 5, 2, 1], 4], expected=True, why="(5), (1,4), (2,3), (2,3) each sum to 5."),
    E(args=[[1, 2, 3, 4], 3], expected=False)],
   ["1 <= k <= nums.length <= 16", "1 <= nums[i] <= 10^4"],
   ["If the total is not divisible by k, or one number exceeds total / k, the answer is immediately false.",
    "Try to fill k buckets of capacity total / k: place each number (largest first) into a bucket where it fits, undoing if it leads nowhere.",
    "Skip buckets with the same current fill (they are interchangeable), or use a bitmask DP where dp[mask] is the fill of the bucket being built."],
   [[[1], 1], [[1, 1], 2], [[1, 2], 2], [[5, 5, 5, 5], 4], [[2, 2, 2, 2, 3, 4, 5], 4], [[1, 1, 1, 1, 1, 1], 4],
    [[1] * 14, 2], [[3] * 16, 1], [[10, 10, 10, 7, 7, 7, 7, 7, 7, 6, 6, 6], 3]],
   pks_oracle, pks_gen,
   [sol("Backtracking over buckets", "O(k^n) worst case", "O(n + k)", "Sort descending so large numbers fail fast. Place each number into any bucket with room, skipping buckets whose fill was already tried for this number.",
        """
class Solution:
    def canPartitionKSubsets(self, nums: List[int], k: int) -> bool:
        total = sum(nums)
        if total % k:
            return False
        target = total // k
        nums = sorted(nums, reverse=True)
        if nums[0] > target:
            return False
        buckets = [0] * k

        def dfs(i):
            if i == len(nums):
                return True
            tried = set()
            for j in range(k):
                if buckets[j] + nums[i] <= target and buckets[j] not in tried:
                    tried.add(buckets[j])
                    buckets[j] += nums[i]
                    if dfs(i + 1):
                        return True
                    buckets[j] -= nums[i]
            return False

        return dfs(0)
"""),
    sol("Bitmask DP", "O(2^n * n)", "O(2^n)", "dp[mask] is the fill (modulo target) of the partly built bucket after using the numbers in mask, or -1 if mask is unreachable. All numbers used with fill 0 means success.",
        """
class Solution:
    def canPartitionKSubsets(self, nums: List[int], k: int) -> bool:
        total = sum(nums)
        if total % k:
            return False
        target = total // k
        if max(nums) > target:
            return False
        n = len(nums)
        dp = [-1] * (1 << n)
        dp[0] = 0
        for mask in range(1 << n):
            if dp[mask] < 0:
                continue
            for i in range(n):
                if not mask >> i & 1 and dp[mask] + nums[i] <= target:
                    nxt = mask | (1 << i)
                    if dp[nxt] < 0:
                        dp[nxt] = (dp[mask] + nums[i]) % target
        return dp[-1] == 0
""")])


# ====================================================================== 148 Sort List
def sl_oracle(l):
    return sorted(l)


def sl_gen(rng):
    return [[rng.randint(-9, 9) for _ in range(rng.randint(0, 12))]]


mk(148, "Sort List", "Medium", ["linked-list", "two-pointers", "divide-and-conquer", "sorting", "merge-sort"],
   "sortList(self, head: Optional[ListNode]) -> Optional[ListNode]",
   ["Sort a singly linked list in ascending order and return the head of the sorted list. A solution running in O(n log n) time is expected."],
   [E(args=[[4, 2, 1, 3]], expected=[1, 2, 3, 4]),
    E(args=[[-1, 5, 3, 4, 0]], expected=[-1, 0, 3, 4, 5]),
    E(args=[[]], expected=[])],
   ["0 <= number of nodes <= 5 * 10^4", "-10^5 <= Node.val <= 10^5"],
   ["Arrays are sorted by index tricks; a linked list has no random access, but merging two sorted lists is easy.",
    "Merge sort fits: find the middle with slow/fast pointers, cut the list there, sort both halves, merge them.",
    "The base case is a list with zero or one node."],
   [[[]], [[1]], [[2, 1]], [[1, 2, 3]], [[3, 2, 1]], [[5, 5, 5]], [[3, 1, 2, 3, 1, 2]]], sl_oracle, sl_gen,
   [sol("Top-down merge sort", "O(n log n)", "O(log n)", "Split at the middle, sort each half recursively and merge the two sorted lists with a dummy head.",
        """
class Solution:
    def sortList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if not head or not head.next:
            return head
        slow, fast = head, head.next
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        mid, slow.next = slow.next, None
        a, b = self.sortList(head), self.sortList(mid)
        dummy = tail = ListNode()
        while a and b:
            if a.val <= b.val:
                tail.next, a = a, a.next
            else:
                tail.next, b = b, b.next
            tail = tail.next
        tail.next = a or b
        return dummy.next
"""),
    sol("Copy values, sort, write back", "O(n log n)", "O(n)", "Read all values into a list, sort the list, then overwrite the node values in order. Simple, but uses linear extra space.",
        """
class Solution:
    def sortList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        vals = []
        node = head
        while node:
            vals.append(node.val)
            node = node.next
        vals.sort()
        node = head
        for v in vals:
            node.val = v
            node = node.next
        return head
""")],
   pre=LIST_NODE_NOTE, arg_types=["list_node"], return_type="list_node")


# ====================================================================== 92 Reverse Linked List II
def rl2_oracle(l, left, right):
    return l[:left - 1] + l[left - 1:right][::-1] + l[right:]


def rl2_gen(rng):
    n = rng.randint(1, 9)
    left = rng.randint(1, n)
    return [[rng.randint(-9, 9) for _ in range(n)], left, rng.randint(left, n)]


mk(92, "Reverse Linked List II", "Medium", ["linked-list"],
   "reverseBetween(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]",
   ["Reverse only the part of a linked list from position <code>left</code> to position <code>right</code> (positions start at 1 and both ends are included). Everything outside that part stays as it was. Return the head of the list.",
    "A single pass over the list is possible."],
   [E(args=[[1, 2, 3, 4, 5], 2, 4], expected=[1, 4, 3, 2, 5]),
    E(args=[[5], 1, 1], expected=[5])],
   ["1 <= number of nodes <= 500", "-500 <= Node.val <= 500", "1 <= left <= right <= number of nodes"],
   ["If left is 1 the head changes. A dummy node in front makes that case look like the others.",
    "Walk to the node just before position left; call it prev. The node at left will end up at the tail of the reversed part.",
    "Repeat right - left times: take the node after cur and move it to the front of the segment (right after prev)."],
   [[[1], 1, 1], [[1, 2], 1, 2], [[1, 2], 2, 2], [[1, 2, 3], 1, 3], [[1, 2, 3, 4, 5], 1, 3], [[1, 2, 3, 4, 5], 3, 5], [[1, 2, 3, 4, 5], 2, 2]],
   rl2_oracle, rl2_gen,
   [sol("Head insertion in one pass", "O(n)", "O(1)", "After reaching prev, repeatedly pull the node after cur out and insert it right after prev. Each pull grows the reversed prefix by one.",
        """
class Solution:
    def reverseBetween(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        for _ in range(left - 1):
            prev = prev.next
        cur = prev.next
        for _ in range(right - left):
            nxt = cur.next
            cur.next = nxt.next
            nxt.next = prev.next
            prev.next = nxt
        return dummy.next
"""),
    sol("Collect nodes, reverse the slice, relink", "O(n)", "O(n)", "Store the nodes in a list, reverse the slice between the two positions, then reconnect all nodes in the new order.",
        """
class Solution:
    def reverseBetween(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        nodes = []
        node = head
        while node:
            nodes.append(node)
            node = node.next
        nodes[left - 1:right] = nodes[left - 1:right][::-1]
        for a, b in zip(nodes, nodes[1:]):
            a.next = b
        nodes[-1].next = None
        return nodes[0]
""")],
   pre=LIST_NODE_NOTE, arg_types=["list_node", None, None], return_type="list_node")


# ====================================================================== 61 Rotate List
def rot_oracle(l, k):
    if not l:
        return []
    k %= len(l)
    return l[-k:] + l[:-k] if k else l[:]


def rot_gen(rng):
    return [[rng.randint(-9, 9) for _ in range(rng.randint(0, 8))], rng.choice([0, 1, 2, 3, 5, 8, 13, rng.randint(0, 100)])]


mk(61, "Rotate List", "Medium", ["linked-list", "two-pointers"],
   "rotateRight(self, head: Optional[ListNode], k: int) -> Optional[ListNode]",
   ["Rotate a linked list to the right by <code>k</code> places: each step moves the last node to the front. Return the new head.",
    "<code>k</code> can be much larger than the length of the list."],
   [E(args=[[1, 2, 3, 4, 5], 2], expected=[4, 5, 1, 2, 3]),
    E(args=[[0, 1, 2], 4], expected=[2, 0, 1])],
   ["0 <= number of nodes <= 500", "-100 <= Node.val <= 100", "0 <= k <= 2 * 10^9"],
   ["Rotating by the list length gives back the same list, so only k mod length matters.",
    "The new head is the node at position length - k (counting from 0). The node before it becomes the new tail.",
    "Find the length and the old tail, link tail to head (a ring), then cut the ring at the right spot."],
   [[[], 0], [[], 5], [[1], 99], [[1, 2], 0], [[1, 2], 2], [[1, 2], 1], [[1, 2, 3], 3], [[1, 2, 3], 2000000000]],
   rot_oracle, rot_gen,
   [sol("Close into a ring, then cut", "O(n)", "O(1)", "Count the nodes while finding the tail, connect tail to head, walk n - k % n - 1 steps to the new tail, and break the ring after it.",
        """
class Solution:
    def rotateRight(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if not head or not head.next:
            return head
        n, tail = 1, head
        while tail.next:
            tail = tail.next
            n += 1
        k %= n
        if k == 0:
            return head
        tail.next = head
        new_tail = head
        for _ in range(n - k - 1):
            new_tail = new_tail.next
        new_head = new_tail.next
        new_tail.next = None
        return new_head
"""),
    sol("Array of nodes", "O(n)", "O(n)", "Keep all nodes in a list so the new tail and head can be found by index, then cut and relink.",
        """
class Solution:
    def rotateRight(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if not head:
            return None
        nodes = []
        node = head
        while node:
            nodes.append(node)
            node = node.next
        k %= len(nodes)
        if k == 0:
            return head
        nodes[-k - 1].next = None
        nodes[-1].next = head
        return nodes[-k]
""")],
   pre=LIST_NODE_NOTE, arg_types=["list_node", None], return_type="list_node")


# ====================================================================== 24 Swap Nodes in Pairs
def snp_oracle(l):
    out = l[:]
    for i in range(0, len(out) - 1, 2):
        out[i], out[i + 1] = out[i + 1], out[i]
    return out


def snp_gen(rng):
    return [[rng.randint(0, 99) for _ in range(rng.randint(0, 9))]]


mk(24, "Swap Nodes in Pairs", "Medium", ["linked-list", "recursion"],
   "swapPairs(self, head: Optional[ListNode]) -> Optional[ListNode]",
   ["Swap every two adjacent nodes of a linked list (1st with 2nd, 3rd with 4th, and so on) and return the new head. If the length is odd, the last node stays where it is.",
    "You must change the links; changing node values is not allowed."],
   [E(args=[[1, 2, 3, 4]], expected=[2, 1, 4, 3]),
    E(args=[[]], expected=[]),
    E(args=[[1, 2, 3]], expected=[2, 1, 3])],
   ["0 <= number of nodes <= 100", "0 <= Node.val <= 100"],
   ["Handle one pair at a time; the pair's first node ends up second and must point to whatever follows the pair.",
    "A dummy node before the head lets you treat the first pair like all others.",
    "With prev pointing before the pair (a, b): prev.next = b, a.next = b.next, b.next = a, then prev = a."],
   [[[]], [[1]], [[1, 2]], [[1, 2, 3]], [[1, 2, 3, 4, 5, 6]], [[5, 5, 5, 5]]], snp_oracle, snp_gen,
   [sol("Iterative with a dummy head", "O(n)", "O(1)", "Re-link three pointers for each pair and move prev to the end of the swapped pair.",
        """
class Solution:
    def swapPairs(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        while prev.next and prev.next.next:
            a, b = prev.next, prev.next.next
            prev.next = b
            a.next = b.next
            b.next = a
            prev = a
        return dummy.next
"""),
    sol("Recursion", "O(n)", "O(n)", "Swap the first two nodes and let the recursion handle the rest of the list, which becomes the new second node's tail.",
        """
class Solution:
    def swapPairs(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if not head or not head.next:
            return head
        second = head.next
        head.next = self.swapPairs(second.next)
        second.next = head
        return second
""")],
   pre=LIST_NODE_NOTE, arg_types=["list_node"], return_type="list_node")


# ====================================================================== 328 Odd Even Linked List
def oel_oracle(l):
    return l[0::2] + l[1::2]


def oel_gen(rng):
    return [[rng.randint(-9, 9) for _ in range(rng.randint(0, 10))]]


mk(328, "Odd Even Linked List", "Medium", ["linked-list"],
   "oddEvenList(self, head: Optional[ListNode]) -> Optional[ListNode]",
   ["Regroup a linked list: first all nodes at odd positions (1st, 3rd, 5th, ...), then all nodes at even positions (2nd, 4th, ...). Inside each group the original relative order is kept. Positions are about where a node sits in the list, not about its value.",
    "Aim for O(1) extra space and O(n) time by re-linking the existing nodes."],
   [E(args=[[1, 2, 3, 4, 5]], expected=[1, 3, 5, 2, 4]),
    E(args=[[2, 1, 3, 5, 6, 4, 7]], expected=[2, 3, 6, 7, 1, 5, 4])],
   ["0 <= number of nodes <= 10^4", "-10^6 <= Node.val <= 10^6"],
   ["Think of two chains being built in one walk: one for odd positions, one for even positions.",
    "Remember where the even chain starts (even_head) so it can be attached after the odd chain.",
    "Loop while even and even.next exist: odd.next = even.next; odd = odd.next; even.next = odd.next; even = even.next. Finally odd.next = even_head."],
   [[[]], [[1]], [[1, 2]], [[1, 2, 3]], [[1, 2, 3, 4]], [[9, 8, 7, 6, 5, 4]]], oel_oracle, oel_gen,
   [sol("Two pointers in place", "O(n)", "O(1)", "odd and even pointers hop two nodes at a time, stitching each chain; at the end the odd chain is attached to the saved even head.",
        """
class Solution:
    def oddEvenList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if not head:
            return None
        odd, even = head, head.next
        even_head = even
        while even and even.next:
            odd.next = even.next
            odd = odd.next
            even.next = odd.next
            even = even.next
        odd.next = even_head
        return head
"""),
    sol("Two dummy lists by index parity", "O(n)", "O(1)", "Walk once with an index. Append each node to the odd tail or even tail, then join the two lists.",
        """
class Solution:
    def oddEvenList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        odd_d, even_d = ListNode(), ListNode()
        tails = [odd_d, even_d]
        i, node = 0, head
        while node:
            tails[i % 2].next = node
            tails[i % 2] = node
            node = node.next
            i += 1
        tails[1].next = None
        tails[0].next = even_d.next
        return odd_d.next
""")],
   pre=LIST_NODE_NOTE, arg_types=["list_node"], return_type="list_node")


# ====================================================================== 378 Kth Smallest Element in a Sorted Matrix
def ksm_oracle(matrix, k):
    return sorted(x for row in matrix for x in row)[k - 1]


def ksm_gen(rng):
    n = rng.randint(1, 5)
    m = [sorted(rng.randint(-9, 15) for _ in range(n)) for _ in range(n)]
    m = [list(c) for c in zip(*[sorted(col) for col in zip(*m)])]
    assert all(m[i][j] <= m[i][j + 1] for i in range(n) for j in range(n - 1))
    assert all(m[i][j] <= m[i + 1][j] for i in range(n - 1) for j in range(n))
    return [m, rng.randint(1, n * n)]


mk(378, "Kth Smallest Element in a Sorted Matrix", "Medium", ["array", "binary-search", "sorting", "heap-priority-queue", "matrix"],
   "kthSmallest(self, matrix: List[List[int]], k: int) -> int",
   ["An <code>n x n</code> matrix has every row sorted ascending and every column sorted ascending. Return the <code>k</code>-th smallest value when all <code>n*n</code> values are put in sorted order (duplicates count separately).",
    "Try to use less than O(n^2) memory."],
   [E(args=[[[1, 5, 9], [10, 11, 13], [12, 13, 15]], 8], expected=13),
    E(args=[[[-5]], 1], expected=-5)],
   ["n == matrix.length == matrix[i].length", "1 <= n <= 300", "-10^9 <= matrix[i][j] <= 10^9", "Rows and columns are sorted in non-decreasing order", "1 <= k <= n^2"],
   ["Flattening and sorting works but ignores the sorted structure.",
    "Merge-style idea: the smallest unseen value of each row sits at its front. A min-heap of those fronts yields values in order; pop k times.",
    "Alternatively binary search on the VALUE: count how many entries are <= mid by walking the staircase from the bottom-left corner."],
   [[[[7]], 1], [[[1, 2], [1, 3]], 2], [[[1, 2], [1, 3]], 3], [[[1, 1], [1, 1]], 4], [[[1, 3, 5], [6, 7, 12], [11, 14, 14]], 6], [[[-5, -4], [-5, -3]], 1]],
   ksm_oracle, ksm_gen,
   [sol("Min-heap over row fronts", "O(k log n)", "O(n)", "Push the first element of each row. Pop the smallest k times, each time pushing the next element of the popped row.",
        """
class Solution:
    def kthSmallest(self, matrix: List[List[int]], k: int) -> int:
        n = len(matrix)
        heap = [(matrix[i][0], i, 0) for i in range(min(n, k))]
        heapify(heap)
        for _ in range(k):
            val, i, j = heappop(heap)
            if j + 1 < n:
                heappush(heap, (matrix[i][j + 1], i, j + 1))
        return val
"""),
    sol("Binary search on the answer", "O(n log(max - min))", "O(1)", "For a guess mid, count entries <= mid in O(n) by walking from the bottom-left. If the count is at least k the answer is <= mid, otherwise it is larger.",
        """
class Solution:
    def kthSmallest(self, matrix: List[List[int]], k: int) -> int:
        n = len(matrix)
        lo, hi = matrix[0][0], matrix[-1][-1]
        while lo < hi:
            mid = (lo + hi) // 2
            count, r, c = 0, n - 1, 0
            while r >= 0 and c < n:
                if matrix[r][c] <= mid:
                    count += r + 1
                    c += 1
                else:
                    r -= 1
            if count >= k:
                hi = mid
            else:
                lo = mid + 1
        return lo
""")])


# ====================================================================== 373 Find K Pairs with Smallest Sums
def kps_all(nums1, nums2):
    return sorted(((a + b, i, j) for i, a in enumerate(nums1) for j, b in enumerate(nums2)))


def kps_oracle(nums1, nums2, k):
    return [[nums1[i], nums2[j]] for _, i, j in kps_all(nums1, nums2)[:k]]


def kps_check(raw, expected):
    return ("len(result) == %d and sorted(a + b for a, b in result) == %s and "
            "not (Counter(map(tuple, result)) - Counter((a, b) for a in nums1 for b in nums2))"
            % (len(expected), sorted(a + b for a, b in expected)))


def kps_gen(rng):
    return [sorted(rng.randint(-4, 8) for _ in range(rng.randint(1, 5))),
            sorted(rng.randint(-4, 8) for _ in range(rng.randint(1, 5))), rng.randint(1, 9)]


mk(373, "Find K Pairs with Smallest Sums", "Medium", ["array", "heap-priority-queue"],
   "kSmallestPairs(self, nums1: List[int], nums2: List[int], k: int) -> List[List[int]]",
   ["Two lists <code>nums1</code> and <code>nums2</code> are sorted ascending. A <b>pair</b> takes one number from each list, as <code>[u, v]</code>. Return the <code>k</code> pairs with the smallest sums <code>u + v</code>, or all pairs if there are fewer than k.",
    "Ties between equal sums can be broken any way: the judge checks that the returned pairs are real, that no index pair is used twice, and that their sums are the k smallest possible."],
   [E(args=[[1, 7, 11], [2, 4, 6], 3], expected=[[1, 2], [1, 4], [1, 6]]),
    E(args=[[1, 1, 2], [1, 2, 3], 2], expected=[[1, 1], [1, 1]], why="Equal values at different positions give separate pairs."),
    E(args=[[1, 2], [3], 3], expected=[[1, 3], [2, 3]], why="Only two pairs exist.")],
   ["1 <= nums1.length, nums2.length <= 10^5", "-10^9 <= nums1[i], nums2[i] <= 10^9", "Both lists are sorted in non-decreasing order", "1 <= k <= 10^4"],
   ["Building all n*m pairs and sorting is correct but far too large for big inputs.",
    "The smallest sum is nums1[0] + nums2[0]. After taking pair (i, j), the next candidates are (i, j+1) (and (i+1, 0) when starting).",
    "Keep a min-heap of candidate (sum, i, j). Start with (nums1[i] + nums2[0], i, 0) for the first min(k, n) values of i; pop, record, push (i, j+1)."],
   [[[1], [1], 1], [[1], [1], 5], [[1, 2, 3], [1, 2, 3], 9], [[1, 1, 1], [1, 1, 1], 4], [[-3, 0, 5], [-4, 2], 4], [[1, 2], [3], 1]],
   kps_oracle, kps_gen,
   [sol("Min-heap of frontier pairs", "O(k log k)", "O(k)", "Seed the heap with each nums1 element paired with nums2[0]. Every pop emits the next smallest pair and pushes the same nums1 element paired with the following nums2 element.",
        """
class Solution:
    def kSmallestPairs(self, nums1: List[int], nums2: List[int], k: int) -> List[List[int]]:
        if not nums1 or not nums2:
            return []
        heap = [(nums1[i] + nums2[0], i, 0) for i in range(min(k, len(nums1)))]
        heapify(heap)
        res = []
        while heap and len(res) < k:
            _, i, j = heappop(heap)
            res.append([nums1[i], nums2[j]])
            if j + 1 < len(nums2):
                heappush(heap, (nums1[i] + nums2[j + 1], i, j + 1))
        return res
"""),
    sol("Brute force: all pairs, then take k", "O(n*m*log(n*m))", "O(n*m)", "Generate every pair, sort by sum and cut off the first k. Fine for small inputs but memory-hungry.",
        """
class Solution:
    def kSmallestPairs(self, nums1: List[int], nums2: List[int], k: int) -> List[List[int]]:
        pairs = sorted(([a, b] for a in nums1 for b in nums2), key=lambda p: p[0] + p[1])
        return pairs[:k]
""")],
   check_fn=kps_check, no_expected=True)


# ====================================================================== 986 Interval List Intersections
def ili_oracle(first, second):
    out = []
    for a, b in first:
        for c, d in second:
            lo, hi = max(a, c), min(b, d)
            if lo <= hi:
                out.append([lo, hi])
    return sorted(out)


def _ili_list(rng):
    cur, res = rng.randint(0, 3), []
    for _ in range(rng.randint(0, 4)):
        s = cur + rng.randint(0, 4)
        e = s + rng.randint(0, 5)
        res.append([s, e])
        cur = e + 1 + rng.randint(0, 3)
    return res


def ili_gen(rng):
    return [_ili_list(rng), _ili_list(rng)]


mk(986, "Interval List Intersections", "Medium", ["array", "two-pointers"],
   "intervalIntersection(self, firstList: List[List[int]], secondList: List[List[int]]) -> List[List[int]]",
   ["Each of the two lists contains closed intervals <code>[start, end]</code> that do not overlap inside the same list, and each list is sorted by start. Return the intersection of the two lists: every non-empty overlap between an interval of the first list and an interval of the second, sorted by start.",
    "A single point such as <code>[5, 5]</code> counts as an intersection (the intervals are closed)."],
   [E(args=[[[0, 2], [5, 10], [13, 23], [24, 25]], [[1, 5], [8, 12], [15, 24], [25, 26]]],
      expected=[[1, 2], [5, 5], [8, 10], [15, 23], [24, 24], [25, 25]]),
    E(args=[[[1, 3], [5, 9]], []], expected=[])],
   ["0 <= firstList.length, secondList.length <= 1000", "0 <= start <= end <= 10^9", "Inside one list the intervals are disjoint and sorted: end_i < start_(i+1)"],
   ["Two closed intervals overlap exactly when max(starts) <= min(ends), and the overlap is [max(starts), min(ends)].",
    "Walk both lists with one pointer each; there is no need to compare every pair.",
    "After handling the current pair, advance the pointer of the interval that ends first (it cannot overlap anything further in the other list)."],
   [[[], []], [[[1, 5]], [[2, 3]]], [[[1, 3]], [[3, 5]]], [[[1, 2]], [[3, 4]]], [[[0, 0]], [[0, 0]]], [[[1, 10]], [[1, 2], [4, 5], [9, 12]]], [[[1, 3], [5, 7]], [[2, 6]]]],
   ili_oracle, ili_gen,
   [sol("Two pointers", "O(n + m)", "O(1) extra", "Compute the overlap of the current pair if any, then step past the interval that finishes first.",
        """
class Solution:
    def intervalIntersection(self, firstList: List[List[int]], secondList: List[List[int]]) -> List[List[int]]:
        i = j = 0
        res = []
        while i < len(firstList) and j < len(secondList):
            lo = max(firstList[i][0], secondList[j][0])
            hi = min(firstList[i][1], secondList[j][1])
            if lo <= hi:
                res.append([lo, hi])
            if firstList[i][1] < secondList[j][1]:
                i += 1
            else:
                j += 1
        return res
"""),
    sol("Brute force over all pairs", "O(n * m)", "O(1) extra", "Test every pair of intervals for overlap and collect the intersections, then sort by start.",
        """
class Solution:
    def intervalIntersection(self, firstList: List[List[int]], secondList: List[List[int]]) -> List[List[int]]:
        res = []
        for a, b in firstList:
            for c, d in secondList:
                lo, hi = max(a, c), min(b, d)
                if lo <= hi:
                    res.append([lo, hi])
        res.sort()
        return res
""")])


# ====================================================================== 452 Minimum Number of Arrows to Burst Balloons
def arw_oracle(points):
    cands = sorted({p[1] for p in points})
    for r in range(1, len(cands) + 1):
        for combo in itertools.combinations(cands, r):
            if all(any(s <= x <= e for x in combo) for s, e in points):
                return r


def arw_gen(rng):
    pts = []
    for _ in range(rng.randint(1, 7)):
        a = rng.randint(-6, 8)
        pts.append([a, a + rng.randint(0, 6)])
    return [pts]


mk(452, "Minimum Number of Arrows to Burst Balloons", "Medium", ["array", "greedy", "sorting"],
   "findMinArrowShots(self, points: List[List[int]]) -> int",
   ["Each balloon is a horizontal segment <code>[x_start, x_end]</code> on the x-axis. An arrow shot straight up at position <code>x</code> bursts every balloon with <code>x_start <= x <= x_end</code> (touching an end counts) and keeps flying. Return the minimum number of arrows needed to burst all balloons."],
   [E(args=[[[10, 16], [2, 8], [1, 6], [7, 12]]], expected=2, why="One arrow at x = 6 pops [2,8] and [1,6]; another at x = 11 pops [10,16] and [7,12]."),
    E(args=[[[1, 2], [3, 4], [5, 6], [7, 8]]], expected=4),
    E(args=[[[1, 2], [2, 3], [3, 4], [4, 5]]], expected=2)],
   ["1 <= points.length <= 10^5", "points[i].length == 2", "-2^31 <= x_start < x_end <= 2^31 - 1"],
   ["Sort the balloons so that decisions can be made left to right.",
    "Greedy: shoot at the right end of the balloon that finishes first; that spot hits as many balloons as any other choice could.",
    "Sort by end. Keep the position of the last arrow; a balloon needs a new arrow only if its start is greater than that position."],
   [[[[1, 2]]], [[[1, 2], [1, 2]]], [[[1, 5], [2, 3], [4, 6]]], [[[-2147483648, 2147483647]]], [[[1, 4], [2, 3], [3, 5], [6, 7]]], [[[0, 0], [0, 0], [1, 1]]]],
   arw_oracle, arw_gen,
   [sol("Sort by end, greedy", "O(n log n)", "O(1)", "Process balloons by right end. If a balloon starts after the last arrow's position, fire a new arrow at its right end.",
        """
class Solution:
    def findMinArrowShots(self, points: List[List[int]]) -> int:
        arrows = 0
        last = -inf
        for start, end in sorted(points, key=lambda p: p[1]):
            if start > last:
                arrows += 1
                last = end
        return arrows
"""),
    sol("Sort by start, merge overlaps", "O(n log n)", "O(1)", "Sweep by start while keeping the shared overlap of the current group. A balloon that starts after the overlap's right end begins a new group (one more arrow).",
        """
class Solution:
    def findMinArrowShots(self, points: List[List[int]]) -> int:
        points = sorted(points)
        arrows = 1
        limit = points[0][1]
        for start, end in points[1:]:
            if start > limit:
                arrows += 1
                limit = end
            else:
                limit = min(limit, end)
        return arrows
""")])


# ====================================================================== 852 Peak Index in a Mountain Array
def pim_oracle(arr):
    return arr.index(max(arr))


def pim_gen(rng):
    n = rng.randint(3, 12)
    p = rng.randint(1, n - 2)
    peak = rng.randint(12, 60)
    left = sorted(rng.sample(range(0, peak), p))
    right = sorted(rng.sample(range(0, peak), n - 1 - p), reverse=True)
    arr = left + [peak] + right
    assert len(arr) == n
    return [arr]


mk(852, "Peak Index in a Mountain Array", "Medium", ["array", "binary-search"],
   "peakIndexInMountainArray(self, arr: List[int]) -> int",
   ["A mountain array strictly rises to one peak and then strictly falls (the peak is never the first or last element). Return the index of the peak.",
    "A solution faster than a linear scan is expected: O(log n)."],
   [E(args=[[0, 1, 0]], expected=1),
    E(args=[[0, 2, 1, 0]], expected=1),
    E(args=[[0, 10, 5, 2]], expected=1)],
   ["3 <= arr.length <= 10^5", "0 <= arr[i] <= 10^6", "arr is guaranteed to be a mountain array"],
   ["Compare an element with its right neighbour: while rising it is smaller, after the peak it is larger.",
    "That yes/no pattern (rising? rising? ... falling? falling?) is monotone, which is exactly what binary search needs.",
    "If arr[mid] < arr[mid + 1] the peak is to the right (lo = mid + 1), otherwise it is at mid or to the left (hi = mid)."],
   [[[0, 1, 0]], [[0, 1, 2, 3, 4, 5, 3]], [[3, 5, 3, 2, 0]], [[1, 100, 99, 98, 97, 96]], [[0, 1, 2, 1]], [[1, 2, 3, 4, 3, 2, 1]]],
   pim_oracle, pim_gen,
   [sol("Binary search on the slope", "O(log n)", "O(1)", "Test whether the slope at mid still rises. Shrink toward the side that must contain the peak.",
        """
class Solution:
    def peakIndexInMountainArray(self, arr: List[int]) -> int:
        lo, hi = 0, len(arr) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if arr[mid] < arr[mid + 1]:
                lo = mid + 1
            else:
                hi = mid
        return lo
"""),
    sol("Linear scan", "O(n)", "O(1)", "Walk right while the values keep rising; the first index whose next value is smaller is the peak.",
        """
class Solution:
    def peakIndexInMountainArray(self, arr: List[int]) -> int:
        i = 0
        while arr[i] < arr[i + 1]:
            i += 1
        return i
""")])


# ====================================================================== 162 Find Peak Element
def fpe_oracle(nums):
    n = len(nums)
    for i in range(n):
        left = nums[i - 1] if i > 0 else float("-inf")
        right = nums[i + 1] if i < n - 1 else float("-inf")
        if nums[i] > left and nums[i] > right:
            return i


def fpe_check(raw, expected):
    return ("isinstance(result, int) and 0 <= result < len(nums) and "
            "(result == 0 or nums[result] > nums[result - 1]) and "
            "(result == len(nums) - 1 or nums[result] > nums[result + 1])")


def fpe_gen(rng):
    nums = [rng.randint(-8, 8)]
    for _ in range(rng.randint(0, 11)):
        v = rng.randint(-8, 8)
        while v == nums[-1]:
            v = rng.randint(-8, 8)
        nums.append(v)
    return [nums]


mk(162, "Find Peak Element", "Medium", ["array", "binary-search"],
   "findPeakElement(self, nums: List[int]) -> int",
   ["A peak is an element strictly greater than both of its neighbours. Treat the positions just outside the list as having value negative infinity, so the first and last elements can be peaks too. Return the index of <b>any</b> peak.",
    "No two adjacent elements are equal. The judge accepts any valid peak index. Aim for O(log n)."],
   [E(args=[[1, 2, 3, 1]], expected=2),
    E(args=[[1, 2, 1, 3, 5, 6, 4]], expected=1, out="1 (index 5 is also a valid peak)")],
   ["1 <= nums.length <= 1000", "-2^31 <= nums[i] <= 2^31 - 1", "nums[i] != nums[i + 1] for every valid i"],
   ["If you walk uphill you must eventually reach a peak, because the far side is treated as -infinity.",
    "Look at nums[mid] and nums[mid + 1]. If the right neighbour is larger, a peak exists to the right; otherwise one exists at mid or to the left.",
    "Use lo/hi binary search with lo = mid + 1 when nums[mid] < nums[mid + 1], else hi = mid."],
   [[[1]], [[1, 2]], [[2, 1]], [[1, 2, 3, 4]], [[4, 3, 2, 1]], [[1, 3, 2, 3, 1]], [[-5, 7, -5, 7, -5]]],
   fpe_oracle, fpe_gen,
   [sol("Binary search uphill", "O(log n)", "O(1)", "Always move toward the larger neighbour; a peak must exist in that direction.",
        """
class Solution:
    def findPeakElement(self, nums: List[int]) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] < nums[mid + 1]:
                lo = mid + 1
            else:
                hi = mid
        return lo
"""),
    sol("Linear scan", "O(n)", "O(1)", "The first index that is larger than its right neighbour is a peak (everything before it was rising). If none, the last element is the peak.",
        """
class Solution:
    def findPeakElement(self, nums: List[int]) -> int:
        for i in range(len(nums) - 1):
            if nums[i] > nums[i + 1]:
                return i
        return len(nums) - 1
""")],
   check_fn=fpe_check, no_expected=True)
