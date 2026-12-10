"""Seed pack B: linked lists, trees, heaps, design (stream) problems.

Skipped (runner cannot represent them): 138 Copy List With Random Pointer, 141 Linked List Cycle,
160 Intersection of Two Linked Lists (no way to build random pointers / cycles / shared tails from test data),
23 Merge k Sorted Lists (arg_types converts one list per parameter, not a list of lists).
"""
import bisect
import collections
import heapq
import itertools

from seedlib import E, LEETCODE, sol
from seed_structs import LIST_NODE_NOTE, TREE_NODE_NOTE

TREE_IN = ("In the examples a tree is written in level order with <code>null</code> for a missing child; "
           "the judge builds real <code>TreeNode</code> objects for you.")
LIST_IN = "In the examples a linked list is written as a Python list; the judge converts it to <code>ListNode</code> objects."


# ------------------------------------------------------------------ tree helpers (independent of the judge)
def parse(arr):
    """Level-order list -> nested [val, left, right] lists (own parser, not the runner's)."""
    if not arr or arr[0] is None:
        return None
    root = [arr[0], None, None]
    queue, i = collections.deque([root]), 1
    while queue and i < len(arr):
        node = queue.popleft()
        for side in (1, 2):
            if i < len(arr):
                if arr[i] is not None:
                    node[side] = [arr[i], None, None]
                    queue.append(node[side])
                i += 1
    return root


def ser(root):
    out, queue = [], collections.deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
        else:
            out.append(node[0])
            queue.append(node[1])
            queue.append(node[2])
    while out and out[-1] is None:
        out.pop()
    return out


def all_nodes(root):
    if root is None:
        return []
    return [root] + all_nodes(root[1]) + all_nodes(root[2])


def pre(r):
    return [] if r is None else [r[0]] + pre(r[1]) + pre(r[2])


def ino(r):
    return [] if r is None else ino(r[1]) + [r[0]] + ino(r[2])


def post(r):
    return [] if r is None else post(r[1]) + post(r[2]) + [r[0]]


def rt(rng, n, lo=-9, hi=9):
    """Random-shape tree with n nodes."""
    if n == 0:
        return None
    left = rng.randint(0, n - 1)
    return [rng.randint(lo, hi), rt(rng, left, lo, hi), rt(rng, n - 1 - left, lo, hi)]


def complete(vals):
    nodes = [[v, None, None] for v in vals]
    for i, nd in enumerate(nodes):
        if 2 * i + 1 < len(nodes):
            nd[1] = nodes[2 * i + 1]
        if 2 * i + 2 < len(nodes):
            nd[2] = nodes[2 * i + 2]
    return nodes[0] if nodes else None


def bst_insert(root, v):
    if root is None:
        return [v, None, None]
    cur = root
    while True:
        side = 1 if v < cur[0] else 2
        if cur[side] is None:
            cur[side] = [v, None, None]
            return root
        cur = cur[side]


def rbst(rng, n, lo=-20, hi=30):
    vals = rng.sample(range(lo, hi + 1), n)
    root = None
    for v in vals:
        root = bst_insert(root, v)
    return root


def clone(t):
    return parse(ser(t))


def edge_graph(root):
    """Adjacency over node indices (used by brute-force oracles that treat the tree as an undirected graph)."""
    nodes = all_nodes(root)
    idx = {id(n): i for i, n in enumerate(nodes)}
    adj = [[] for _ in nodes]
    for n in nodes:
        for c in (n[1], n[2]):
            if c is not None:
                adj[idx[id(n)]].append(idx[id(c)])
                adj[idx[id(c)]].append(idx[id(n)])
    return nodes, adj


def tree_args(rng, nmax=12):
    return [ser(rt(rng, rng.randint(0, nmax)))]


# ====================================================================== 19 Remove Nth Node From End
def rnfe_oracle(vals, n):
    cut = len(vals) - n
    return vals[:cut] + vals[cut + 1:]


def rnfe_gen(rng):
    ln = rng.randint(1, 9)
    return [[rng.randint(-9, 9) for _ in range(ln)], rng.randint(1, ln)]


REMOVE_NTH = dict(
    slug="0019-remove-nth-node-from-end-of-list", number=19, title="Remove Nth Node From End of List", difficulty="Medium",
    tags=["linked-list", "two-pointers"], url=LEETCODE % "remove-nth-node-from-end-of-list", style="solution",
    function="removeNthFromEnd", params=["head", "n"], arg_types=["list_node", None], return_type="list_node",
    desc=["Given the head of a singly linked list and an integer <code>n</code>, delete the node that is <code>n</code> positions from the <b>end</b> of the list (the last node is position 1) and return the head of the resulting list.",
          "Try to do it in a single pass over the list. " + LIST_IN],
    examples=[E(args=[[1, 2, 3, 4, 5], 2], expected=[1, 2, 3, 5], why="The 2nd node from the end holds 4."),
              E(args=[[1], 1], expected=[]),
              E(args=[[1, 2], 1], expected=[1])],
    constraints=["1 <= length of the list <= 30", "0 <= Node.val <= 100", "1 <= n <= length of the list"],
    hints=["Counting the length first and then walking length - n steps works but needs two passes.",
           "Use two pointers separated by n nodes. When the front one reaches the end, the back one is just before the node to delete.",
           "Start both pointers at a dummy node placed before the head, so deleting the first node needs no special case."],
    starter=LIST_NODE_NOTE + "class Solution:\n    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:\n        pass\n",
    edges=[[[5], 1], [[1, 2, 3], 3], [[1, 2, 3], 1], [[1, 2, 3, 4], 2], [[7, 7, 7, 7], 4]],
    oracle=rnfe_oracle, gen=rnfe_gen, n_random=22,
    solutions=[
        sol("Two passes", "O(L)", "O(1)",
            "Count the nodes to get the length L, then walk to the node at index L - n - 1 and skip over its successor. A dummy node handles the case where the head itself is removed.",
            """
class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        length, node = 0, head
        while node:
            length += 1
            node = node.next
        dummy = ListNode(0, head)
        node = dummy
        for _ in range(length - n):
            node = node.next
        node.next = node.next.next
        return dummy.next
"""),
        sol("One pass with two pointers", "O(L)", "O(1)",
            "Move a fast pointer n steps ahead of a slow pointer (both start at a dummy node). Then advance both until fast sits on the last node; slow is then right before the node to remove.",
            """
class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        fast = slow = dummy
        for _ in range(n):
            fast = fast.next
        while fast.next:
            fast = fast.next
            slow = slow.next
        slow.next = slow.next.next
        return dummy.next
"""),
    ])


# ====================================================================== 143 Reorder List
def reorder_value(vals):
    out, lo, hi, front = [], 0, len(vals) - 1, True
    while lo <= hi:
        if front:
            out.append(vals[lo])
            lo += 1
        else:
            out.append(vals[hi])
            hi -= 1
        front = not front
    return out


assert reorder_value([1, 2, 3, 4]) == [1, 4, 2, 3] and reorder_value([1, 2, 3, 4, 5]) == [1, 5, 2, 4, 3]


def reorder_gen(rng):
    return [[rng.randint(-9, 9) for _ in range(rng.randint(1, 10))]]


REORDER = dict(
    slug="0143-reorder-list", number=143, title="Reorder List", difficulty="Medium",
    tags=["linked-list", "two-pointers", "stack", "recursion"], url=LEETCODE % "reorder-list", style="solution",
    function="reorderList", params=["head"], arg_types=["list_node"], no_expected=True,
    check_fn=lambda args, expected: "to_list(head) == %s" % expected,
    desc=["A list is L0 -> L1 -> ... -> Ln. Rearrange it <b>in place</b> into L0 -> Ln -> L1 -> Ln-1 -> L2 -> Ln-2 -> ... : take one node from the front, then one from the back, alternating until all nodes are used.",
          "Do not return anything and do not change the values stored in nodes; only relink nodes. The judge reads the list from <code>head</code> after your function returns. " + LIST_IN],
    examples=[E(args=[[1, 2, 3, 4]], expected=[1, 4, 2, 3], out="head becomes [1,4,2,3]"),
              E(args=[[1, 2, 3, 4, 5]], expected=[1, 5, 2, 4, 3], out="head becomes [1,5,2,4,3]")],
    constraints=["1 <= number of nodes <= 5 * 10^4", "1 <= Node.val <= 1000"],
    hints=["The back half of the list needs to be visited in reverse order. A singly linked list cannot walk backwards on its own.",
           "Find the middle with slow and fast pointers, then reverse the second half in place.",
           "Finally merge the first half and the reversed second half by alternating nodes."],
    starter=LIST_NODE_NOTE + "class Solution:\n    def reorderList(self, head: Optional[ListNode]) -> None:\n        \"\"\"Do not return anything, modify head in-place instead.\"\"\"\n        pass\n",
    edges=[[[1]], [[1, 2]], [[1, 2, 3]], [[5, 5, 5, 5]], [[1, 2, 3, 4, 5, 6]]],
    oracle=lambda vals: reorder_value(vals), gen=reorder_gen, n_random=22,
    solutions=[
        sol("Store nodes in an array", "O(n)", "O(n)",
            "Put all nodes in a Python list so any node can be reached by index, then relink with two indices moving inward from both ends.",
            """
class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        nodes = []
        node = head
        while node:
            nodes.append(node)
            node = node.next
        i, j = 0, len(nodes) - 1
        while i < j:
            nodes[i].next = nodes[j]
            i += 1
            if i == j:
                break
            nodes[j].next = nodes[i]
            j -= 1
        nodes[i].next = None
"""),
        sol("Split, reverse, interleave", "O(n)", "O(1)",
            "Slow and fast pointers locate the middle. Cut the list there, reverse the second half, and weave the two halves together one node at a time.",
            """
class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        slow, fast = head, head
        while fast and fast.next:
            slow, fast = slow.next, fast.next.next
        second, prev = slow.next, None
        slow.next = None
        while second:
            nxt = second.next
            second.next = prev
            prev, second = second, nxt
        first, second = head, prev
        while second:
            a, b = first.next, second.next
            first.next = second
            second.next = a
            first, second = a, b
"""),
    ])


# ====================================================================== 2 Add Two Numbers
def atn_oracle(a, b):
    x = int("".join(map(str, reversed(a))))
    y = int("".join(map(str, reversed(b))))
    return [int(c) for c in reversed(str(x + y))]


def _digits(rng, n):
    d = [rng.randint(0, 9) for _ in range(n)]
    if n > 1 and d[-1] == 0:
        d[-1] = rng.randint(1, 9)
    return d


def atn_gen(rng):
    return [_digits(rng, rng.randint(1, 7)), _digits(rng, rng.randint(1, 7))]


ADD_TWO = dict(
    slug="0002-add-two-numbers", number=2, title="Add Two Numbers", difficulty="Medium", tags=["linked-list", "math", "recursion"],
    url=LEETCODE % "add-two-numbers", style="solution", function="addTwoNumbers", params=["l1", "l2"],
    arg_types=["list_node", "list_node"], return_type="list_node",
    desc=["Two non-negative integers are stored in two linked lists, one digit per node, with the <b>least significant digit first</b>. Add the two numbers and return the sum as a linked list in the same format.",
          "Neither number has leading zeros, except for the number 0 itself. " + LIST_IN],
    examples=[E(args=[[2, 4, 3], [5, 6, 4]], expected=[7, 0, 8], why="342 + 465 = 807."),
              E(args=[[0], [0]], expected=[0]),
              E(args=[[9, 9, 9, 9, 9, 9, 9], [9, 9, 9, 9]], expected=[8, 9, 9, 9, 0, 0, 0, 1], why="9999999 + 9999 = 10009998.")],
    constraints=["1 <= length of each list <= 100", "0 <= Node.val <= 9", "No leading zeros unless the number is 0."],
    hints=["Add digit by digit from the head, exactly like on paper, remembering a carry.",
           "The lists can have different lengths. Treat a missing digit as 0.",
           "Keep going while either list has nodes or the carry is non-zero; the final carry may create an extra node."],
    starter=LIST_NODE_NOTE + "class Solution:\n    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:\n        pass\n",
    edges=[[[5], [5]], [[9], [1]], [[1], [9, 9, 9]], [[0], [7, 3]], [[9, 9], [9, 9]]],
    oracle=atn_oracle, gen=atn_gen, n_random=24,
    solutions=[
        sol("Digit-by-digit with carry", "O(max(n, m))", "O(1) extra",
            "Walk both lists together. At each step add the two digits (0 if a list ended) plus the carry, append digit % 10 to the result and keep digit // 10 as the new carry.",
            """
class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = tail = ListNode()
        carry = 0
        while l1 or l2 or carry:
            total = carry
            if l1:
                total += l1.val
                l1 = l1.next
            if l2:
                total += l2.val
                l2 = l2.next
            carry, digit = divmod(total, 10)
            tail.next = ListNode(digit)
            tail = tail.next
        return dummy.next
"""),
        sol("Convert to integers", "O(n + m)", "O(n + m)",
            "Python integers have no size limit, so read each list into an int, add them, and write the digits of the sum back as a list (least significant first).",
            """
class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        def to_int(node):
            digits = []
            while node:
                digits.append(str(node.val))
                node = node.next
            return int("".join(reversed(digits)))

        total = to_int(l1) + to_int(l2)
        dummy = tail = ListNode()
        for ch in reversed(str(total)):
            tail.next = ListNode(int(ch))
            tail = tail.next
        return dummy.next
"""),
    ])


# ====================================================================== 287 Find the Duplicate Number
def dup_oracle(nums):
    c = collections.Counter(nums)
    d = [k for k, v in c.items() if v > 1]
    assert len(d) == 1
    return d[0]


def dup_gen(rng):
    n = rng.randint(1, 12)
    d = rng.randint(1, n)
    c = rng.randint(2, min(n + 1, 4)) if rng.random() < 0.7 else rng.randint(2, n + 1)
    others = rng.sample([x for x in range(1, n + 1) if x != d], n + 1 - c)
    arr = [d] * c + others
    rng.shuffle(arr)
    return [arr]


FIND_DUP = dict(
    slug="0287-find-the-duplicate-number", number=287, title="Find the Duplicate Number", difficulty="Medium",
    tags=["array", "two-pointers", "binary-search", "bit-manipulation"], url=LEETCODE % "find-the-duplicate-number", style="solution",
    function="findDuplicate", params=["nums"],
    desc=["An array <code>nums</code> holds <code>n + 1</code> integers, each between 1 and <code>n</code> inclusive. Exactly one value occurs more than once (it may occur many times); every other value occurs once. Return the repeated value.",
          "The intended solution neither modifies <code>nums</code> nor uses more than constant extra space."],
    examples=[E(args=[[1, 3, 4, 2, 2]], expected=2), E(args=[[3, 1, 3, 4, 2]], expected=3), E(args=[[3, 3, 3, 3, 3]], expected=3)],
    constraints=["1 <= n <= 10^5", "nums.length == n + 1", "1 <= nums[i] <= n", "Exactly one value is repeated (two or more times)."],
    hints=["A hash set finds the answer in one pass, but uses O(n) space. Can you avoid it?",
           "Because the values are in 1..n, treat the array as a function i -> nums[i]. A repeated value means two indices point to the same place.",
           "That makes a linked list with a cycle, and the duplicate is the cycle entrance. Use Floyd's tortoise and hare, or binary search on the value range by counting."],
    starter="class Solution:\n    def findDuplicate(self, nums: List[int]) -> int:\n        pass\n",
    edges=[[[1, 1]], [[2, 2, 1]], [[1, 2, 2]], [[2, 1, 2, 2]], [[4, 3, 1, 4, 2]]],
    oracle=dup_oracle, gen=dup_gen, n_random=24,
    solutions=[
        sol("Floyd cycle detection", "O(n)", "O(1)",
            "Follow i -> nums[i] starting from index 0. Since two indices lead to the duplicate, the walk enters a cycle there. Find the meeting point with slow/fast pointers, then restart one pointer from 0; stepping both one at a time they meet at the cycle entrance, which is the duplicate.",
            """
class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        slow = fast = 0
        while True:
            slow = nums[slow]
            fast = nums[nums[fast]]
            if slow == fast:
                break
        slow = 0
        while slow != fast:
            slow = nums[slow]
            fast = nums[fast]
        return slow
"""),
        sol("Binary search on the value", "O(n log n)", "O(1)",
            "For a guess m, count how many numbers are <= m. If the count exceeds m, the duplicate lies in 1..m (pigeonhole); otherwise it lies above m.",
            """
class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        lo, hi = 1, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if sum(1 for x in nums if x <= mid) > mid:
                hi = mid
            else:
                lo = mid + 1
        return lo
"""),
    ])


# ====================================================================== 25 Reverse Nodes in k-Group
def rkg_oracle(vals, k):
    out = []
    for i in range(0, len(vals), k):
        chunk = vals[i:i + k]
        out += chunk[::-1] if len(chunk) == k else chunk
    return out


def rkg_gen(rng):
    ln = rng.randint(1, 11)
    return [[rng.randint(-9, 9) for _ in range(ln)], rng.randint(1, min(ln, 5))]


REVERSE_K = dict(
    slug="0025-reverse-nodes-in-k-group", number=25, title="Reverse Nodes in k-Group", difficulty="Hard",
    tags=["linked-list", "recursion"], url=LEETCODE % "reverse-nodes-in-k-group", style="solution",
    function="reverseKGroup", params=["head", "k"], arg_types=["list_node", None], return_type="list_node",
    desc=["Cut a linked list into consecutive blocks of <code>k</code> nodes and reverse each full block. If the final block has fewer than <code>k</code> nodes, leave it as it is. Return the new head.",
          "Only relink nodes; do not overwrite node values. " + LIST_IN],
    examples=[E(args=[[1, 2, 3, 4, 5], 2], expected=[2, 1, 4, 3, 5], why="[1,2] and [3,4] are reversed; the lone 5 stays."),
              E(args=[[1, 2, 3, 4, 5], 3], expected=[3, 2, 1, 4, 5])],
    constraints=["1 <= k <= length of the list <= 5000", "0 <= Node.val <= 1000"],
    hints=["First check whether k nodes remain; if not, stop and leave the rest untouched.",
           "Reverse exactly k nodes with the usual prev/curr loop, then connect the reversed block to the block before it and to what follows.",
           "Keep a pointer to the node just before each block (start with a dummy node). After reversing, that block's old first node becomes its tail."],
    starter=LIST_NODE_NOTE + "class Solution:\n    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:\n        pass\n",
    edges=[[[1], 1], [[1, 2, 3, 4], 4], [[1, 2, 3, 4], 1], [[1, 2, 3, 4, 5, 6], 3], [[1, 2, 3], 2], [[1, 2], 3 - 1]],
    oracle=rkg_oracle, gen=rkg_gen, n_random=24,
    solutions=[
        sol("Iterative, block by block", "O(n)", "O(1)",
            "For each block: walk k steps from the node before the block to confirm k nodes exist, reverse those k nodes in place, and stitch them back between the previous block's tail and the remainder.",
            """
class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        group_prev = dummy
        while True:
            kth = group_prev
            for _ in range(k):
                kth = kth.next
                if not kth:
                    return dummy.next
            group_next = kth.next
            prev, curr = group_next, group_prev.next
            while curr is not group_next:
                nxt = curr.next
                curr.next = prev
                prev, curr = curr, nxt
            old_first = group_prev.next
            group_prev.next = kth
            group_prev = old_first
"""),
        sol("Recursion", "O(n)", "O(n / k)",
            "If fewer than k nodes remain, return the head unchanged. Otherwise reverse the first k nodes, attach the recursive answer for the rest to the original head (now the block's tail), and return the new block head.",
            """
class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        node = head
        for _ in range(k):
            if not node:
                return head
            node = node.next
        prev, curr = None, head
        for _ in range(k):
            nxt = curr.next
            curr.next = prev
            prev, curr = curr, nxt
        head.next = self.reverseKGroup(curr, k)
        return prev
"""),
    ])


# ====================================================================== 226 Invert Binary Tree
def invert(t):
    return None if t is None else [t[0], invert(t[2]), invert(t[1])]


def invert_oracle(arr):
    return ser(invert(parse(arr)))


INVERT = dict(
    slug="0226-invert-binary-tree", number=226, title="Invert Binary Tree", difficulty="Easy", tags=["tree", "depth-first-search", "breadth-first-search", "binary-tree"],
    url=LEETCODE % "invert-binary-tree", style="solution", function="invertTree", params=["root"],
    arg_types=["tree_node"], return_type="tree_node",
    desc=["Mirror a binary tree: swap the left and right child of every node, at every level. Return the root of the mirrored tree.", TREE_IN],
    examples=[E(args=[[4, 2, 7, 1, 3, 6, 9]], expected=[4, 7, 2, 9, 6, 3, 1]),
              E(args=[[2, 1, 3]], expected=[2, 3, 1]),
              E(args=[[]], expected=[])],
    constraints=["0 <= number of nodes <= 100", "-100 <= Node.val <= 100"],
    hints=["Think about one node: its two children trade places.",
           "The children's own subtrees must be mirrored as well, which is the same problem on a smaller tree.",
           "Recurse: invert(left) and invert(right), then assign them swapped. An empty tree returns None."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:\n        pass\n",
    edges=[[[1]], [[1, 2]], [[1, None, 2]], [[1, 2, 3, 4, 5, 6, 7]], [[1, 2, None, 3, None, 4]]],
    oracle=invert_oracle, gen=tree_args, n_random=24,
    solutions=[
        sol("Recursive DFS", "O(n)", "O(h)",
            "Swap the children, then invert both subtrees. h is the tree height (recursion depth).",
            """
class Solution:
    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        if root is None:
            return None
        root.left, root.right = self.invertTree(root.right), self.invertTree(root.left)
        return root
"""),
        sol("Iterative with a queue", "O(n)", "O(w)",
            "Visit nodes level by level; for each visited node swap its children and queue the non-empty ones.",
            """
from collections import deque


class Solution:
    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        queue = deque([root] if root else [])
        while queue:
            node = queue.popleft()
            node.left, node.right = node.right, node.left
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        return root
"""),
    ])


# ====================================================================== 543 Diameter of Binary Tree
def diam_oracle(arr):
    root = parse(arr)
    nodes, adj = edge_graph(root)
    best = 0
    for s in range(len(nodes)):  # BFS from every node over the undirected tree
        dist = {s: 0}
        queue = collections.deque([s])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        best = max(best, max(dist.values()))
    return best


DIAMETER = dict(
    slug="0543-diameter-of-binary-tree", number=543, title="Diameter of Binary Tree", difficulty="Easy",
    tags=["tree", "depth-first-search", "binary-tree"], url=LEETCODE % "diameter-of-binary-tree", style="solution",
    function="diameterOfBinaryTree", params=["root"], arg_types=["tree_node"],
    desc=["The diameter of a binary tree is the number of <b>edges</b> on the longest path between any two of its nodes. The path may or may not pass through the root. Return the diameter.",
          TREE_IN],
    examples=[E(args=[[1, 2, 3, 4, 5]], expected=3, why="The path 4 -> 2 -> 1 -> 3 (or 5 -> 2 -> 1 -> 3) has 3 edges."),
              E(args=[[1, 2]], expected=1)],
    constraints=["1 <= number of nodes <= 10^4", "-100 <= Node.val <= 100"],
    hints=["The longest path has a highest node. Consider each node as that top point.",
           "Through a node, the longest path is (height of left subtree) + (height of right subtree), measured in edges.",
           "Compute heights bottom-up with one DFS and update a global maximum at every node, instead of recomputing heights."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:\n        pass\n",
    edges=[[[1]], [[1, 2, None, 3, None, 4]], [[1, None, 2, None, 3, None, 4]], [[1, 2, 3, 4, 5, 6, 7]], [[1, 2, 3, 4, None, None, 5, 6, None, None, 7]]],
    oracle=diam_oracle, gen=lambda rng: [ser(rt(rng, rng.randint(1, 12)))], n_random=24,
    solutions=[
        sol("DFS returning heights", "O(n)", "O(h)",
            "A helper returns the height of a subtree (in nodes). At each node the best path that bends there has length left_height + right_height edges; track the maximum.",
            """
class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        best = 0

        def height(node):
            nonlocal best
            if node is None:
                return 0
            l, r = height(node.left), height(node.right)
            best = max(best, l + r)
            return 1 + max(l, r)

        height(root)
        return best
"""),
        sol("Recompute heights at every node", "O(n^2) worst case", "O(h)",
            "diameter(node) = max(height(left) + height(right), diameter(left), diameter(right)). Simple, but heights are recomputed repeatedly, so a skewed tree is quadratic.",
            """
class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        def height(node):
            return 0 if node is None else 1 + max(height(node.left), height(node.right))

        def diameter(node):
            if node is None:
                return 0
            return max(height(node.left) + height(node.right), diameter(node.left), diameter(node.right))

        return diameter(root)
"""),
    ])


# ====================================================================== 110 Balanced Binary Tree
def balanced_oracle(arr):
    def h(t):
        return 0 if t is None else 1 + max(h(t[1]), h(t[2]))

    return all(abs(h(n[1]) - h(n[2])) <= 1 for n in all_nodes(parse(arr)))


def balanced_gen(rng):
    mode = rng.randint(0, 2)
    if mode == 0:
        return [ser(rt(rng, rng.randint(0, 12)))]
    tree = complete([rng.randint(-9, 9) for _ in range(rng.randint(1, 12))])
    if mode == 2:
        slots = [(n, s) for n in all_nodes(tree) for s in (1, 2) if n[s] is None]
        node, side = rng.choice(slots)
        for _ in range(rng.randint(1, 3)):
            node[side] = [rng.randint(-9, 9), None, None]
            node, side = node[side], rng.choice((1, 2))
    return [ser(tree)]


BALANCED = dict(
    slug="0110-balanced-binary-tree", number=110, title="Balanced Binary Tree", difficulty="Easy",
    tags=["tree", "depth-first-search", "binary-tree"], url=LEETCODE % "balanced-binary-tree", style="solution",
    function="isBalanced", params=["root"], arg_types=["tree_node"],
    desc=["A binary tree is height-balanced when, for <b>every</b> node, the heights of its left and right subtrees differ by at most 1. Decide whether the given tree is height-balanced.", TREE_IN],
    examples=[E(args=[[3, 9, 20, None, None, 15, 7]], expected=True),
              E(args=[[1, 2, 2, 3, 3, None, None, 4, 4]], expected=False),
              E(args=[[]], expected=True)],
    constraints=["0 <= number of nodes <= 5000", "-10^4 <= Node.val <= 10^4"],
    hints=["Checking only the root is not enough; the condition must hold at every node.",
           "Computing the height of both subtrees at each node works, but repeats a lot of work on deep trees.",
           "Return the height from a single DFS, and use a sentinel such as -1 to signal 'already unbalanced' so the answer can bubble up immediately."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def isBalanced(self, root: Optional[TreeNode]) -> bool:\n        pass\n",
    edges=[[[1]], [[1, 2]], [[1, 2, None, 3]], [[1, 2, 3, 4, 5, 6, 7]], [[1, 2, 2, 3, None, None, 3, 4, None, None, 4]], [[1, None, 2, None, 3]]],
    oracle=balanced_oracle, gen=balanced_gen, n_random=26,
    solutions=[
        sol("Bottom-up DFS with early exit", "O(n)", "O(h)",
            "A helper returns the subtree height, or -1 if some node below is unbalanced. If either child reports -1, or the child heights differ by more than 1, return -1.",
            """
class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        def height(node):
            if node is None:
                return 0
            l = height(node.left)
            if l < 0:
                return -1
            r = height(node.right)
            if r < 0 or abs(l - r) > 1:
                return -1
            return 1 + max(l, r)

        return height(root) >= 0
"""),
        sol("Top-down, recompute heights", "O(n^2) worst case", "O(h)",
            "A node is balanced if its two subtree heights differ by at most 1 and both subtrees are balanced. Heights are recomputed at each level, which is slow on skewed trees.",
            """
class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        def height(node):
            return 0 if node is None else 1 + max(height(node.left), height(node.right))

        if root is None:
            return True
        return (abs(height(root.left) - height(root.right)) <= 1
                and self.isBalanced(root.left) and self.isBalanced(root.right))
"""),
    ])


# ====================================================================== 100 Same Tree
def mutate(rng, t, lo=-3, hi=3):
    """Return a modified clone of t (value change, leaf removal, mirror, or untouched)."""
    t = clone(t)
    if t is None:
        return [rng.randint(lo, hi), None, None]
    kind = rng.randint(0, 3)
    nodes = all_nodes(t)
    if kind == 0:
        n = rng.choice(nodes)
        n[0] = n[0] + rng.choice((-1, 1))
    elif kind == 1:
        leaves = [(n, s) for n in nodes for s in (1, 2) if n[s] is not None and n[s][1] is None and n[s][2] is None]
        if leaves:
            n, s = rng.choice(leaves)
            n[s] = None
    elif kind == 2:
        t = invert(t)
    return t


def same_oracle(p, q):
    return parse(p) == parse(q)


def same_gen(rng):
    a = rt(rng, rng.randint(0, 9), -3, 3)
    b = a if rng.random() < 0.35 else (mutate(rng, a) if rng.random() < 0.8 else rt(rng, rng.randint(0, 9), -3, 3))
    return [ser(a), ser(b)]


SAME_TREE = dict(
    slug="0100-same-tree", number=100, title="Same Tree", difficulty="Easy", tags=["tree", "depth-first-search", "breadth-first-search", "binary-tree"],
    url=LEETCODE % "same-tree", style="solution", function="isSameTree", params=["p", "q"], arg_types=["tree_node", "tree_node"],
    desc=["Two binary trees are the same if they have identical shape and every pair of corresponding nodes holds the same value. Given the roots <code>p</code> and <code>q</code>, return whether the trees are the same.", TREE_IN],
    examples=[E(args=[[1, 2, 3], [1, 2, 3]], expected=True),
              E(args=[[1, 2], [1, None, 2]], expected=False, why="Same values, but 2 is a left child in one tree and a right child in the other."),
              E(args=[[1, 2, 1], [1, 1, 2]], expected=False)],
    constraints=["0 <= number of nodes in each tree <= 100", "-10^4 <= Node.val <= 10^4"],
    hints=["Compare the two roots first: both missing is fine, exactly one missing is a mismatch.",
           "If both exist, their values must match, and the left subtrees must be the same, and the right subtrees must be the same.",
           "That is a direct recursion: same(p.left, q.left) and same(p.right, q.right)."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:\n        pass\n",
    edges=[[[], []], [[], [1]], [[1], []], [[0], [0]], [[1, 2, 3], [1, 3, 2]], [[1, None, 2], [1, None, 2]]],
    oracle=same_oracle, gen=same_gen, n_random=26,
    solutions=[
        sol("Recursion", "O(min(n, m))", "O(h)",
            "Two empty trees match; one empty and one not do not. Otherwise the values must be equal and both pairs of children must match.",
            """
class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        if p is None and q is None:
            return True
        if p is None or q is None or p.val != q.val:
            return False
        return self.isSameTree(p.left, q.left) and self.isSameTree(p.right, q.right)
"""),
        sol("Iterative with a stack of pairs", "O(min(n, m))", "O(h)",
            "Keep a stack of node pairs that still have to be compared; push the child pairs after each successful comparison.",
            """
class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        stack = [(p, q)]
        while stack:
            a, b = stack.pop()
            if a is None and b is None:
                continue
            if a is None or b is None or a.val != b.val:
                return False
            stack.append((a.left, b.left))
            stack.append((a.right, b.right))
        return True
"""),
    ])


# ====================================================================== 572 Subtree of Another Tree
def subtree_oracle(root, sub):
    s = parse(sub)
    return any(n == s for n in all_nodes(parse(root)))


def subtree_gen(rng):
    root = rt(rng, rng.randint(1, 11), -2, 2)
    mode = rng.randint(0, 3)
    cand = clone(rng.choice(all_nodes(root)))
    if mode == 0:
        sub = cand
    elif mode == 1:
        rng.choice(all_nodes(cand))[0] += 1
        sub = cand
    elif mode == 2:
        slots = [(n, s) for n in all_nodes(cand) for s in (1, 2) if n[s] is None]
        n, s = rng.choice(slots)
        n[s] = [rng.randint(-2, 2), None, None]
        sub = cand
    else:
        sub = rt(rng, rng.randint(1, 4), -2, 2)
    return [ser(root), ser(sub)]


SUBTREE = dict(
    slug="0572-subtree-of-another-tree", number=572, title="Subtree of Another Tree", difficulty="Easy",
    tags=["tree", "depth-first-search", "string-matching", "binary-tree", "hash-function"], url=LEETCODE % "subtree-of-another-tree",
    style="solution", function="isSubtree", params=["root", "subRoot"], arg_types=["tree_node", "tree_node"],
    desc=["Return true if some node of <code>root</code>, together with <b>all</b> of its descendants, forms a tree identical to <code>subRoot</code> (same shape, same values). A tree counts as a subtree of itself.",
          "Note that matching only the top part of a branch is not enough: the candidate node must have exactly the descendants that <code>subRoot</code> has. " + TREE_IN],
    examples=[E(args=[[3, 4, 5, 1, 2], [4, 1, 2]], expected=True),
              E(args=[[3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2]], expected=False, why="The node 4 in root has an extra descendant 0.")],
    constraints=["1 <= number of nodes in root <= 2000", "1 <= number of nodes in subRoot <= 1000", "-10^4 <= Node.val <= 10^4"],
    hints=["You already know how to test whether two trees are identical (Same Tree).",
           "Try that test at every node of root, since the matching subtree could start anywhere.",
           "For a faster method, serialise both trees to strings (mark missing children explicitly and delimit values) and look for the subtree's string inside root's string."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:\n        pass\n",
    edges=[[[1], [1]], [[1, 1], [1]], [[1, 2], [2]], [[1, None, 1, None, 1], [1, None, 1]], [[2, 1], [1, 2]], [[1, 2, 3], [1, 2, 3]]],
    oracle=subtree_oracle, gen=subtree_gen, n_random=26,
    solutions=[
        sol("Same-tree check at every node", "O(n * m)", "O(h)",
            "Walk every node of root; at each one run an identical-tree comparison against subRoot. Stop at the first match.",
            """
class Solution:
    def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
        def same(a, b):
            if a is None and b is None:
                return True
            if a is None or b is None or a.val != b.val:
                return False
            return same(a.left, b.left) and same(a.right, b.right)

        if root is None:
            return False
        return same(root, subRoot) or self.isSubtree(root.left, subRoot) or self.isSubtree(root.right, subRoot)
"""),
        sol("Serialise and search", "O(n + m)", "O(n + m)",
            "Turn each tree into a preorder string where null children are written as '#' and every value is wrapped in delimiters (so 1 cannot match inside 11). subRoot is a subtree iff its string occurs inside root's string.",
            """
class Solution:
    def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
        def encode(node, out):
            if node is None:
                out.append(",#")
            else:
                out.append(",[%d]" % node.val)
                encode(node.left, out)
                encode(node.right, out)
            return "".join(out)

        return encode(subRoot, []) in encode(root, [])
"""),
    ])


# ====================================================================== 235 LCA of a BST
def path_to(t, v, acc=None):
    acc = (acc or []) + [t]
    if t[0] == v:
        return acc
    for c in (t[1], t[2]):
        if c is not None:
            r = path_to(c, v, acc)
            if r:
                return r
    return None


def lca_oracle(arr, p, q):
    root = parse(arr)
    a, b = path_to(root, p), path_to(root, q)
    last = None
    for x, y in zip(a, b):
        if x is y:
            last = x
    return ser(last)


def lca_gen(rng):
    n = rng.randint(2, 11)
    t = rbst(rng, n)
    p, q = rng.sample(pre(t), 2)
    return [ser(t), p, q]


LCA_BST = dict(
    slug="0235-lowest-common-ancestor-of-a-binary-search-tree", number=235, title="Lowest Common Ancestor of a Binary Search Tree",
    difficulty="Medium", tags=["tree", "depth-first-search", "binary-search-tree", "binary-tree"],
    url=LEETCODE % "lowest-common-ancestor-of-a-binary-search-tree", style="solution", function="lowestCommonAncestor",
    params=["root", "p", "q"], arg_types=["tree_node", None, None], return_type="tree_node",
    desc=["In a binary search tree with distinct values, the lowest common ancestor (LCA) of two nodes is the deepest node that has both of them in its subtree. A node counts as a descendant of itself, so one of the two nodes can itself be the LCA.",
          "<b>Judge note:</b> <code>p</code> and <code>q</code> are given as the integer <b>values</b> of two different nodes that exist in the tree (not as node objects). Return the LCA node; the judge shows it as the level-order list of the subtree rooted at the node you returned.",
          TREE_IN],
    examples=[E(args=[[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 8], expected=[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], why="The LCA is the root 6, so its whole subtree is shown."),
              E(args=[[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 4], expected=[2, 0, 4, None, None, 3, 5], why="Node 2 is an ancestor of node 4, so it is the LCA.")],
    constraints=["2 <= number of nodes <= 10^5", "All node values are unique and the tree is a valid BST", "p != q, and both values are present in the tree"],
    hints=["Use the BST ordering: everything in the left subtree of a node is smaller, everything in the right subtree is larger.",
           "If both p and q are smaller than the current node, the LCA is in the left subtree; if both are larger, it is in the right subtree.",
           "The first node where p and q are not on the same side (or equal to one of them) is the LCA. A loop is enough, no recursion needed."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def lowestCommonAncestor(self, root: 'TreeNode', p: int, q: int) -> 'TreeNode':\n        # p and q are node VALUES here; return the LCA node.\n        pass\n",
    edges=[[[2, 1], 1, 2], [[2, 1, 3], 1, 3], [[5, 3, 8, 2, 4], 2, 4], [[5, 3, 8, 2, 4], 3, 5], [[1, None, 2, None, 3], 2, 3]],
    oracle=lca_oracle, gen=lca_gen, n_random=26,
    solutions=[
        sol("Walk down using BST order", "O(h)", "O(1)",
            "Start at the root. Both values smaller than the node: go left. Both larger: go right. Otherwise the two values split here (or one equals the node), so this node is the LCA.",
            """
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: int, q: int) -> 'TreeNode':
        node = root
        while node:
            if p < node.val and q < node.val:
                node = node.left
            elif p > node.val and q > node.val:
                node = node.right
            else:
                return node
        return None
"""),
        sol("Recursive version", "O(h)", "O(h)",
            "Same decision as the loop, expressed as recursion: descend into the side holding both values, otherwise return the current node.",
            """
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: int, q: int) -> 'TreeNode':
        if p < root.val and q < root.val:
            return self.lowestCommonAncestor(root.left, p, q)
        if p > root.val and q > root.val:
            return self.lowestCommonAncestor(root.right, p, q)
        return root
"""),
    ])


# ====================================================================== 102 Level Order
def levels(root):
    out, cur = [], [root] if root else []
    while cur:
        out.append([n[0] for n in cur])
        cur = [c for n in cur for c in (n[1], n[2]) if c is not None]
    return out


def level_oracle(arr):
    return levels(parse(arr))


LEVEL_ORDER = dict(
    slug="0102-binary-tree-level-order-traversal", number=102, title="Binary Tree Level Order Traversal", difficulty="Medium",
    tags=["tree", "breadth-first-search", "binary-tree"], url=LEETCODE % "binary-tree-level-order-traversal", style="solution",
    function="levelOrder", params=["root"], arg_types=["tree_node"],
    desc=["Return the values of a binary tree grouped by depth: first the root, then its children from left to right, then the grandchildren, and so on. The result is a list of lists, one inner list per level. An empty tree gives an empty list.", TREE_IN],
    examples=[E(args=[[3, 9, 20, None, None, 15, 7]], expected=[[3], [9, 20], [15, 7]]),
              E(args=[[1]], expected=[[1]]), E(args=[[]], expected=[])],
    constraints=["0 <= number of nodes <= 2000", "-1000 <= Node.val <= 1000"],
    hints=["Visiting nodes level by level is exactly what breadth-first search does with a queue.",
           "At the start of each round, the queue holds precisely the nodes of one level. Remember len(queue) before you start popping.",
           "Pop that many nodes, record their values as one inner list, and push their children for the next round."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:\n        pass\n",
    edges=[[[1, 2]], [[1, None, 2, None, 3]], [[1, 2, 3, 4, 5, 6, 7]], [[0, 0, 0, 0]]],
    oracle=level_oracle, gen=tree_args, n_random=24,
    solutions=[
        sol("BFS with a queue", "O(n)", "O(w)",
            "Process the queue one level at a time: the size of the queue at the start of a round is the size of the level.",
            """
from collections import deque


class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        result = []
        queue = deque([root] if root else [])
        while queue:
            level = []
            for _ in range(len(queue)):
                node = queue.popleft()
                level.append(node.val)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            result.append(level)
        return result
"""),
        sol("DFS carrying the depth", "O(n)", "O(h)",
            "Walk the tree recursively (left before right) passing the current depth; append each value to the list for its depth, creating the list the first time that depth is reached.",
            """
class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        result = []

        def dfs(node, depth):
            if node is None:
                return
            if depth == len(result):
                result.append([])
            result[depth].append(node.val)
            dfs(node.left, depth + 1)
            dfs(node.right, depth + 1)

        dfs(root, 0)
        return result
"""),
    ])


# ====================================================================== 199 Right Side View
def rsv_oracle(arr):
    seen = {}

    def dfs(n, d):  # right child first: the first value met at a depth is the rightmost one
        if n is None:
            return
        seen.setdefault(d, n[0])
        dfs(n[2], d + 1)
        dfs(n[1], d + 1)

    dfs(parse(arr), 0)
    return [seen[d] for d in sorted(seen)]


RIGHT_VIEW = dict(
    slug="0199-binary-tree-right-side-view", number=199, title="Binary Tree Right Side View", difficulty="Medium",
    tags=["tree", "depth-first-search", "breadth-first-search", "binary-tree"], url=LEETCODE % "binary-tree-right-side-view", style="solution",
    function="rightSideView", params=["root"], arg_types=["tree_node"],
    desc=["Imagine standing to the right of a binary tree and looking at it. Return the values of the nodes you can see, from top to bottom: for each depth, the rightmost node on that level.", TREE_IN],
    examples=[E(args=[[1, 2, 3, None, 5, None, 4]], expected=[1, 3, 4]),
              E(args=[[1, 2, 3, 4, None, None, None, 5]], expected=[1, 3, 4, 5], why="Level 3 has only the node 4 and level 4 only the node 5, both hanging on the left side but visible."),
              E(args=[[1, None, 3]], expected=[1, 3]), E(args=[[]], expected=[])],
    constraints=["0 <= number of nodes <= 100", "-100 <= Node.val <= 100"],
    hints=["For each level only one node matters: the last one from left to right.",
           "With a level-order traversal, take the last node popped in each round.",
           "Alternatively, DFS visiting the right child before the left; the first node reached at each new depth is the visible one."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:\n        pass\n",
    edges=[[[1]], [[1, 2]], [[1, None, 2]], [[1, 2, 3, 4, 5, 6, 7]], [[1, 2, None, 3, None, 4]]],
    oracle=rsv_oracle, gen=tree_args, n_random=24,
    solutions=[
        sol("BFS, keep the last node of each level", "O(n)", "O(w)",
            "Do a level-order traversal; after finishing a level, its last visited node is what the right-hand viewer sees.",
            """
from collections import deque


class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        view = []
        queue = deque([root] if root else [])
        while queue:
            for _ in range(len(queue)):
                node = queue.popleft()
                last = node.val
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            view.append(last)
        return view
"""),
        sol("DFS, right child first", "O(n)", "O(h)",
            "Recurse with the depth, visiting right before left. The first time a depth is reached, the node must be the rightmost one on that level, so record it then.",
            """
class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        view = []

        def dfs(node, depth):
            if node is None:
                return
            if depth == len(view):
                view.append(node.val)
            dfs(node.right, depth + 1)
            dfs(node.left, depth + 1)

        dfs(root, 0)
        return view
"""),
    ])


# ====================================================================== 1448 Count Good Nodes
def good_oracle(arr):
    def walk(n, path):
        if n is None:
            return 0
        path = path + [n[0]]
        return (n[0] >= max(path)) + walk(n[1], path) + walk(n[2], path)

    return walk(parse(arr), [])


def good_gen(rng):
    return [ser(rt(rng, rng.randint(1, 12), -6, 6))]


GOOD_NODES = dict(
    slug="1448-count-good-nodes-in-binary-tree", number=1448, title="Count Good Nodes in Binary Tree", difficulty="Medium",
    tags=["tree", "depth-first-search", "breadth-first-search", "binary-tree"], url=LEETCODE % "count-good-nodes-in-binary-tree", style="solution",
    function="goodNodes", params=["root"], arg_types=["tree_node"],
    desc=["In a binary tree, call a node <b>good</b> if no node on the path from the root down to it (the root and the node itself included) holds a larger value than the node. The root is always good. Return how many good nodes the tree has.", TREE_IN],
    examples=[E(args=[[3, 1, 4, 3, None, 1, 5]], expected=4, why="Good nodes: the root 3, the 4, the 5, and the left-most 3."),
              E(args=[[3, 3, None, 4, 2]], expected=3),
              E(args=[[1]], expected=1)],
    constraints=["1 <= number of nodes <= 10^5", "-10^4 <= Node.val <= 10^4"],
    hints=["Whether a node is good depends only on the maximum value seen on its way down from the root.",
           "Pass that running maximum as an extra argument to a DFS.",
           "At each node: count 1 if node.val >= running max, then recurse into both children with max(running max, node.val)."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def goodNodes(self, root: TreeNode) -> int:\n        pass\n",
    edges=[[[5]], [[1, 2, 3]], [[3, 2, 1]], [[-1, -2, -3, -4]], [[2, 2, 2, 2, 2]], [[1, None, 1, None, 1, None, 1]]],
    oracle=good_oracle, gen=good_gen, n_random=26,
    solutions=[
        sol("DFS with running maximum", "O(n)", "O(h)",
            "Carry the largest value seen so far on the path. A node is good if its value reaches it; recurse into the children with the updated maximum.",
            """
class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        def dfs(node, best):
            if node is None:
                return 0
            count = 1 if node.val >= best else 0
            best = max(best, node.val)
            return count + dfs(node.left, best) + dfs(node.right, best)

        return dfs(root, root.val)
"""),
        sol("Iterative with a stack", "O(n)", "O(h)",
            "Same idea without recursion: the stack stores (node, maximum on the path to that node).",
            """
class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        count = 0
        stack = [(root, root.val)]
        while stack:
            node, best = stack.pop()
            if node.val >= best:
                count += 1
            best = max(best, node.val)
            if node.left:
                stack.append((node.left, best))
            if node.right:
                stack.append((node.right, best))
        return count
"""),
    ])


# ====================================================================== 98 Validate BST
def vbst_oracle(arr):
    seq = ino(parse(arr))
    return all(a < b for a, b in zip(seq, seq[1:]))


def vbst_gen(rng):
    mode = rng.randint(0, 3)
    if mode == 3:
        return [ser(rt(rng, rng.randint(1, 10), -4, 4))]
    t = rbst(rng, rng.randint(1, 10), -15, 15)
    if mode == 1:
        rng.choice(all_nodes(t))[0] = rng.randint(-15, 15)
    elif mode == 2:  # a classic trap: a value that fits its parent but violates a grandparent
        n = rng.choice(all_nodes(t))
        n[0] = n[0] + rng.choice((-6, 6))
    return [ser(t)]


VALIDATE_BST = dict(
    slug="0098-validate-binary-search-tree", number=98, title="Validate Binary Search Tree", difficulty="Medium",
    tags=["tree", "depth-first-search", "binary-search-tree", "binary-tree"], url=LEETCODE % "validate-binary-search-tree", style="solution",
    function="isValidBST", params=["root"], arg_types=["tree_node"],
    desc=["Decide whether a binary tree is a valid binary search tree: for every node, <b>all</b> values in its left subtree are strictly smaller than the node's value, and <b>all</b> values in its right subtree are strictly larger.",
          "Checking only the direct children is not sufficient. " + TREE_IN],
    examples=[E(args=[[2, 1, 3]], expected=True),
              E(args=[[5, 1, 4, None, None, 3, 6]], expected=False, why="The right child 4 is smaller than the root 5."),
              E(args=[[5, 4, 6, None, None, 3, 7]], expected=False, why="3 is under 6 on the right of 5, but 3 < 5.")],
    constraints=["1 <= number of nodes <= 10^4", "-2^31 <= Node.val <= 2^31 - 1"],
    hints=["Comparing a node with only its children misses violations that involve a grandparent or higher.",
           "Each node must lie inside an open interval (low, high) inherited from its ancestors; the root's interval is unbounded.",
           "Going left narrows the upper bound to the parent's value; going right raises the lower bound. Alternatively, check that an in-order walk is strictly increasing."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def isValidBST(self, root: Optional[TreeNode]) -> bool:\n        pass\n",
    edges=[[[1]], [[1, 1]], [[2, 2, 2]], [[2, 1, 3]], [[3, 1, 5, None, 2, 4, 6]], [[10, 5, 15, None, None, 6, 20]], [[0, -1]], [[-2147483648]]],
    oracle=vbst_oracle, gen=vbst_gen, n_random=28,
    solutions=[
        sol("Recursion with bounds", "O(n)", "O(h)",
            "Pass the allowed open interval (low, high) down the tree. A node outside it is invalid; its left child gets high = node.val and its right child gets low = node.val.",
            """
class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        def check(node, low, high):
            if node is None:
                return True
            if not (low < node.val < high):
                return False
            return check(node.left, low, node.val) and check(node.right, node.val, high)

        return check(root, float("-inf"), float("inf"))
"""),
        sol("Iterative in-order traversal", "O(n)", "O(h)",
            "A tree is a valid BST exactly when its in-order sequence is strictly increasing. Walk in order with an explicit stack and compare each value with the previous one.",
            """
class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        stack, node, prev = [], root, None
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            if prev is not None and node.val <= prev:
                return False
            prev = node.val
            node = node.right
        return True
"""),
    ])


# ====================================================================== 230 Kth Smallest in BST
def kth_small_oracle(arr, k):
    return sorted(pre(parse(arr)))[k - 1]


def kth_small_gen(rng):
    n = rng.randint(1, 11)
    return [ser(rbst(rng, n)), rng.randint(1, n)]


KTH_SMALL = dict(
    slug="0230-kth-smallest-element-in-a-bst", number=230, title="Kth Smallest Element in a BST", difficulty="Medium",
    tags=["tree", "depth-first-search", "binary-search-tree", "binary-tree"], url=LEETCODE % "kth-smallest-element-in-a-bst", style="solution",
    function="kthSmallest", params=["root", "k"], arg_types=["tree_node", None],
    desc=["Given the root of a binary search tree and an integer <code>k</code>, return the k-th smallest value stored in the tree, counting from 1.", TREE_IN],
    examples=[E(args=[[3, 1, 4, None, 2], 1], expected=1),
              E(args=[[5, 3, 6, 2, 4, None, None, 1], 3], expected=3)],
    constraints=["1 <= k <= number of nodes <= 10^4", "0 <= Node.val <= 10^4"],
    hints=["An in-order traversal of a BST visits the values in increasing order.",
           "You do not need to collect everything: stop as soon as you have visited k nodes.",
           "Use an explicit stack for an iterative in-order walk, decrementing k at each visited node."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:\n        pass\n",
    edges=[[[1], 1], [[2, 1, 3], 2], [[2, 1, 3], 3], [[3, 2, None, 1], 3], [[1, None, 2, None, 3], 2]],
    oracle=kth_small_oracle, gen=kth_small_gen, n_random=26,
    solutions=[
        sol("Iterative in-order, stop early", "O(h + k)", "O(h)",
            "Simulate in-order recursion with a stack: go as far left as possible, pop a node (that is the next smallest), then move to its right child. Return when the k-th node is popped.",
            """
class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        stack, node = [], root
        while True:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            k -= 1
            if k == 0:
                return node.val
            node = node.right
"""),
        sol("Full in-order list", "O(n)", "O(n)",
            "Collect all values with a recursive in-order walk (which yields them sorted) and index the list.",
            """
class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        values = []

        def inorder(node):
            if node:
                inorder(node.left)
                values.append(node.val)
                inorder(node.right)

        inorder(root)
        return values[k - 1]
"""),
    ])


# ====================================================================== 105 Construct from Preorder and Inorder
def build_ref(preo, ino_):
    """Independent slice-based reconstruction used for the oracle (the generator also cross-checks it)."""
    if not preo:
        return None
    r = preo[0]
    m = ino_.index(r)
    return [r, build_ref(preo[1:1 + m], ino_[:m]), build_ref(preo[1 + m:], ino_[m + 1:])]


def build_oracle(preo, ino_):
    return ser(build_ref(preo, ino_))


def build_gen(rng):
    n = rng.randint(1, 10)
    vals = rng.sample(range(-20, 21), n)
    # shape from a random tree, then relabel with distinct values in preorder
    t = rt(rng, n)
    it = iter(vals)

    def relabel(x):
        if x is None:
            return None
        v = next(it)
        return [v, relabel(x[1]), relabel(x[2])]

    t = relabel(t)
    assert build_ref(pre(t), ino(t)) == t
    return [pre(t), ino(t)]


BUILD_TREE = dict(
    slug="0105-construct-binary-tree-from-preorder-and-inorder-traversal", number=105,
    title="Construct Binary Tree from Preorder and Inorder Traversal", difficulty="Medium",
    tags=["array", "hash-table", "divide-and-conquer", "tree", "binary-tree"],
    url=LEETCODE % "construct-binary-tree-from-preorder-and-inorder-traversal", style="solution", function="buildTree",
    params=["preorder", "inorder"], return_type="tree_node",
    desc=["You are given the preorder and the inorder traversal of the same binary tree. All values in the tree are distinct. Rebuild the tree and return its root.",
          "The judge shows the returned tree in level order with <code>null</code> for missing children."],
    examples=[E(args=[[3, 9, 20, 15, 7], [9, 3, 15, 20, 7]], expected=[3, 9, 20, None, None, 15, 7]),
              E(args=[[-1], [-1]], expected=[-1])],
    constraints=["1 <= number of nodes <= 3000", "inorder.length == preorder.length", "All values are unique and both arrays describe the same tree"],
    hints=["The first value of the preorder list is always the root.",
           "Find the root in the inorder list: everything to its left is the left subtree, everything to its right is the right subtree.",
           "The size of the left part tells you how many of the next preorder values belong to the left subtree. Recurse on both halves; a hash map from value to inorder index avoids repeated searches."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:\n        pass\n",
    edges=[[[1, 2], [2, 1]], [[1, 2], [1, 2]], [[1, 2, 3], [3, 2, 1]], [[1, 2, 3], [1, 2, 3]], [[2, 1, 3], [1, 2, 3]]],
    oracle=build_oracle, gen=build_gen, n_random=26,
    solutions=[
        sol("Recursion with an index map", "O(n)", "O(n)",
            "Keep a pointer into the preorder list. Take the next preorder value as the root, look up its position in the inorder list, build the left subtree from the inorder range to the left, then the right subtree from the range to the right.",
            """
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        position = {v: i for i, v in enumerate(inorder)}
        self.next_root = 0

        def build(lo, hi):
            if lo > hi:
                return None
            value = preorder[self.next_root]
            self.next_root += 1
            node = TreeNode(value)
            node.left = build(lo, position[value] - 1)
            node.right = build(position[value] + 1, hi)
            return node

        return build(0, len(inorder) - 1)
"""),
        sol("Recursion with list slicing", "O(n^2)", "O(n^2)",
            "Same idea written with slices: split preorder and inorder around the root and recurse on the two pieces. Easy to read, but copying slices costs quadratic time.",
            """
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        if not preorder:
            return None
        root = TreeNode(preorder[0])
        mid = inorder.index(preorder[0])
        root.left = self.buildTree(preorder[1:1 + mid], inorder[:mid])
        root.right = self.buildTree(preorder[1 + mid:], inorder[mid + 1:])
        return root
"""),
    ])


# ====================================================================== 124 Max Path Sum
def mps_oracle(arr):
    nodes, adj = edge_graph(parse(arr))
    best = None

    def dfs(u, parent, total):
        nonlocal best
        total += nodes[u][0]
        best = total if best is None else max(best, total)
        for v in adj[u]:
            if v != parent:
                dfs(v, u, total)

    for s in range(len(nodes)):  # every simple path starts somewhere; try all starts
        dfs(s, -1, 0)
    return best


MAX_PATH = dict(
    slug="0124-binary-tree-maximum-path-sum", number=124, title="Binary Tree Maximum Path Sum", difficulty="Hard",
    tags=["dynamic-programming", "tree", "depth-first-search", "binary-tree"], url=LEETCODE % "binary-tree-maximum-path-sum", style="solution",
    function="maxPathSum", params=["root"], arg_types=["tree_node"],
    desc=["A path in a binary tree is a sequence of nodes where each consecutive pair is joined by an edge, and no node appears twice. The path may start and end at any node and does not need to pass through the root. Its sum is the total of the node values along it.",
          "Return the largest sum that any non-empty path can have. Values can be negative. " + TREE_IN],
    examples=[E(args=[[1, 2, 3]], expected=6, why="Path 2 -> 1 -> 3."),
              E(args=[[-10, 9, 20, None, None, 15, 7]], expected=42, why="Path 15 -> 20 -> 7.")],
    constraints=["1 <= number of nodes <= 3 * 10^4", "-1000 <= Node.val <= 1000"],
    hints=["Every path has a topmost node. Consider each node as that top point and combine what you can get from below.",
           "Define gain(node) = the best sum of a path that starts at node and goes straight down (it can stop at any depth). Negative gains are better replaced with 0 by not extending the path.",
           "At a node, the best path bending there is node.val + max(0, gain(left)) + max(0, gain(right)); update a global answer with it, and return node.val + max(0, gain(left), gain(right)) to the parent."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def maxPathSum(self, root: Optional[TreeNode]) -> int:\n        pass\n",
    edges=[[[-3]], [[-1, -2]], [[-1, -2, -3]], [[2, -1]], [[1, -2, 3]], [[5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1]], [[1, None, 2, None, 3]]],
    oracle=mps_oracle, gen=lambda rng: [ser(rt(rng, rng.randint(1, 11), -9, 9))], n_random=28,
    solutions=[
        sol("DFS computing downward gains", "O(n)", "O(h)",
            "gain(node) is the best downward path sum starting at node, ignoring negative branches (using max with 0). The best path bending at a node adds its two gains; keep the maximum over all nodes.",
            """
class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        best = float("-inf")

        def gain(node):
            nonlocal best
            if node is None:
                return 0
            left = max(0, gain(node.left))
            right = max(0, gain(node.right))
            best = max(best, node.val + left + right)
            return node.val + max(left, right)

        gain(root)
        return best
"""),
        sol("Iterative post-order", "O(n)", "O(h)",
            "The same gain values computed with an explicit stack in post-order, so deep trees do not hit the recursion limit. Gains are stored in a dictionary keyed by node.",
            """
class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        best = float("-inf")
        gains = {None: 0}
        stack = [(root, False)]
        while stack:
            node, visited = stack.pop()
            if node is None:
                continue
            if not visited:
                stack.append((node, True))
                stack.append((node.right, False))
                stack.append((node.left, False))
                continue
            left = max(0, gains[node.left])
            right = max(0, gains[node.right])
            best = max(best, node.val + left + right)
            gains[node] = node.val + max(left, right)
        return best
"""),
    ])


# ====================================================================== 703 Kth Largest in a Stream
def kls_oracle(ops, args):
    out, k, items = [], None, []
    for op, a in zip(ops, args):
        if op == "KthLargest":
            k, items = a[0], sorted(a[1])
            out.append(None)
        else:
            items.append(a[0])
            items.sort()
            out.append(items[-k])
    return out


def kls_gen(rng):
    k = rng.randint(1, 5)
    init = [rng.randint(-10, 10) for _ in range(rng.randint(0, 6))]
    ops, args = ["KthLargest"], [[k, list(init)]]
    size = len(init)
    for _ in range(rng.randint(3, 12)):
        v = rng.randint(-10, 10)
        ops.append("add")
        args.append([v])
        size += 1
    if len(init) + 1 < k:  # the first add must already give at least k elements
        args[0][1] += [rng.randint(-10, 10) for _ in range(k - 1 - len(init))]
    return {"ops": ops, "args": args}


KTH_STREAM = dict(
    slug="0703-kth-largest-element-in-a-stream", number=703, title="Kth Largest Element in a Stream", difficulty="Easy",
    tags=["tree", "design", "binary-search-tree", "heap-priority-queue", "binary-tree", "data-stream"],
    url=LEETCODE % "kth-largest-element-in-a-stream", style="design", function="",
    desc=["Build a class that tracks the k-th largest value among all numbers seen so far in a stream (the k-th largest in sorted order, so duplicates count separately).",
          "<code>KthLargest(k, nums)</code> starts with the initial numbers <code>nums</code>. <code>add(val)</code> appends a number to the stream and returns the current k-th largest. <code>add</code> is only called when the stream already holds at least k numbers after adding.",
          "The tests call the methods in order; the first operation constructs the object."],
    examples=[E(ops=["KthLargest", "add", "add", "add", "add", "add"], args=[[3, [4, 5, 8, 2]], [3], [5], [10], [9], [4]],
                expected=[None, 4, 5, 5, 8, 8], why="After adding 3 the stream is 2,3,4,5,8 and the 3rd largest is 4.")],
    constraints=["1 <= k <= 10^4", "0 <= nums.length <= 10^4", "-10^4 <= nums[i], val <= 10^4", "At most 10^4 calls to add."],
    hints=["Sorting the whole stream after every add works but is slow if there are many calls.",
           "Only the k largest values ever matter. Anything smaller than them can be forgotten forever.",
           "Keep a min-heap of size k: its smallest element is exactly the k-th largest. On add, push the value and pop the heap's minimum if the size exceeds k."],
    starter="class KthLargest:\n\n    def __init__(self, k: int, nums: List[int]):\n        pass\n\n    def add(self, val: int) -> int:\n        pass\n",
    edges=[
        {"ops": ["KthLargest", "add", "add"], "args": [[1, []], [5], [3]]},
        {"ops": ["KthLargest", "add", "add", "add"], "args": [[2, [0]], [-1], [1], [-2]]},
        {"ops": ["KthLargest", "add", "add", "add"], "args": [[1, [4, 5]], [9], [1], [10]]},
        {"ops": ["KthLargest", "add", "add"], "args": [[3, [1, 1, 1]], [1], [2]]},
    ],
    oracle=kls_oracle, gen=kls_gen, n_random=26,
    solutions=[
        sol("Min-heap of size k", "O(log k) per add", "O(k)",
            "The heap holds the k largest values seen. Its root is the smallest of them, i.e. the k-th largest overall. Push each new value, then pop while the heap is bigger than k.",
            """
import heapq


class KthLargest:

    def __init__(self, k: int, nums: List[int]):
        self.k = k
        self.heap = []
        for x in nums:
            self.add(x)

    def add(self, val: int) -> int:
        heapq.heappush(self.heap, val)
        if len(self.heap) > self.k:
            heapq.heappop(self.heap)
        return self.heap[0]
"""),
        sol("Sorted list with bisect", "O(n) per add", "O(n)",
            "Keep every value in a sorted list, inserting each new one with bisect.insort. The k-th largest is at index -k. Simple, but inserting into a list is linear.",
            """
import bisect


class KthLargest:

    def __init__(self, k: int, nums: List[int]):
        self.k = k
        self.items = sorted(nums)

    def add(self, val: int) -> int:
        bisect.insort(self.items, val)
        return self.items[-self.k]
"""),
    ])


# ====================================================================== 1046 Last Stone Weight
def lsw_oracle(stones):
    s = sorted(stones)
    while len(s) > 1:
        a, b = s.pop(), s.pop()
        if a != b:
            s.append(a - b)
            s.sort()
    return s[0] if s else 0


LAST_STONE = dict(
    slug="1046-last-stone-weight", number=1046, title="Last Stone Weight", difficulty="Easy", tags=["array", "heap-priority-queue"],
    url=LEETCODE % "last-stone-weight", style="solution", function="lastStoneWeight", params=["stones"],
    desc=["You have a pile of stones with positive integer weights. Each round, take the two heaviest stones and smash them together. If they weigh the same, both are destroyed. Otherwise the lighter one is destroyed and the heavier one shrinks to the difference of the two weights.",
          "Repeat until at most one stone is left. Return the weight of the remaining stone, or 0 if none remains."],
    examples=[E(args=[[2, 7, 4, 1, 8, 1]], expected=1, why="8 and 7 give 1; then 4 and 2 give 2; then 2 and 1 give 1; then 1 and 1 vanish, leaving a single 1."),
              E(args=[[1]], expected=1)],
    constraints=["1 <= stones.length <= 30", "1 <= stones[i] <= 1000"],
    hints=["Each round needs the current largest two elements, and the pile changes after every smash.",
           "Re-sorting every round works for this size. A max-heap does it more elegantly.",
           "Python's heapq is a min-heap: store negated weights. Pop two, and push back the difference if it is non-zero."],
    starter="class Solution:\n    def lastStoneWeight(self, stones: List[int]) -> int:\n        pass\n",
    edges=[[[5]], [[3, 3]], [[1, 1, 1]], [[10, 4, 4]], [[9, 3, 2, 10]], [[1, 2, 3, 4, 5, 6, 7, 8]]],
    oracle=lsw_oracle, gen=lambda rng: [[rng.randint(1, 20) for _ in range(rng.randint(1, 9))]], n_random=26,
    solutions=[
        sol("Max-heap (negated min-heap)", "O(n log n)", "O(n)",
            "Store negative weights in heapq. Pop the two most negative (heaviest) stones, and if they differ push back the difference.",
            """
import heapq


class Solution:
    def lastStoneWeight(self, stones: List[int]) -> int:
        heap = [-s for s in stones]
        heapq.heapify(heap)
        while len(heap) > 1:
            a = -heapq.heappop(heap)
            b = -heapq.heappop(heap)
            if a != b:
                heapq.heappush(heap, -(a - b))
        return -heap[0] if heap else 0
"""),
        sol("Sort every round", "O(n^2 log n)", "O(1) extra",
            "Sort the list, take the last two, put back the difference. Slower but trivially correct for 30 stones.",
            """
class Solution:
    def lastStoneWeight(self, stones: List[int]) -> int:
        stones = sorted(stones)
        while len(stones) > 1:
            a = stones.pop()
            b = stones.pop()
            if a != b:
                stones.append(a - b)
                stones.sort()
        return stones[0] if stones else 0
"""),
    ])


# ====================================================================== 973 K Closest Points
def kcp_oracle(points, k):
    return sorted(points, key=lambda p: p[0] ** 2 + p[1] ** 2)[:k]


def kcp_gen(rng):
    while True:
        n = rng.randint(1, 9)
        pts = [[rng.randint(-8, 8), rng.randint(-8, 8)] for _ in range(n)]
        k = rng.randint(1, n)
        d = sorted(p[0] ** 2 + p[1] ** 2 for p in pts)
        if k == n or d[k - 1] != d[k]:  # no tie at the cut, so the answer set is unique
            return [pts, k]


K_CLOSEST = dict(
    slug="0973-k-closest-points-to-origin", number=973, title="K Closest Points to Origin", difficulty="Medium",
    tags=["array", "math", "divide-and-conquer", "geometry", "sorting", "heap-priority-queue", "quickselect"],
    url=LEETCODE % "k-closest-points-to-origin", style="solution", function="kClosest", params=["points", "k"], compare="unordered",
    desc=["Given a list of points <code>[x, y]</code> on a plane and an integer <code>k</code>, return the <code>k</code> points that are closest to the origin (0, 0), using ordinary Euclidean distance. The points may be returned in any order.",
          "The tests are built so that the answer set is unique (no tie for the k-th place)."],
    examples=[E(args=[[[1, 3], [-2, 2]], 1], expected=[[-2, 2]], why="Squared distances are 10 and 8."),
              E(args=[[[3, 3], [5, -1], [-2, 4]], 2], expected=[[3, 3], [-2, 4]])],
    constraints=["1 <= k <= points.length <= 10^4", "-10^4 <= x, y <= 10^4", "The k closest points are unique"],
    hints=["You never need the actual square root: compare x*x + y*y instead.",
           "Sorting all points by that value and slicing the first k is the simplest approach.",
           "To avoid a full sort, keep a max-heap of size k (or use nsmallest / quickselect)."],
    starter="class Solution:\n    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:\n        pass\n",
    edges=[[[[0, 0]], 1], [[[1, 0], [0, 2], [3, 0]], 3], [[[1, 1], [2, 2], [3, 3], [4, 4]], 2], [[[-1, -1], [10, 10]], 1], [[[5, 5], [0, 1], [-3, 4]], 2]],
    oracle=kcp_oracle, gen=kcp_gen, n_random=26,
    solutions=[
        sol("Sort by squared distance", "O(n log n)", "O(n)",
            "Order the points by x^2 + y^2 and take the first k.",
            """
class Solution:
    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
        return sorted(points, key=lambda p: p[0] * p[0] + p[1] * p[1])[:k]
"""),
        sol("Max-heap of size k", "O(n log k)", "O(k)",
            "Stream through the points keeping the k closest seen so far in a max-heap (negated distances). When the heap grows beyond k, drop the farthest.",
            """
import heapq


class Solution:
    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
        heap = []
        for x, y in points:
            heapq.heappush(heap, (-(x * x + y * y), x, y))
            if len(heap) > k:
                heapq.heappop(heap)
        return [[x, y] for _, x, y in heap]
"""),
    ])


# ====================================================================== 215 Kth Largest in an Array
KTH_LARGEST_ARR = dict(
    slug="0215-kth-largest-element-in-an-array", number=215, title="Kth Largest Element in an Array", difficulty="Medium",
    tags=["array", "divide-and-conquer", "sorting", "heap-priority-queue", "quickselect"], url=LEETCODE % "kth-largest-element-in-an-array",
    style="solution", function="findKthLargest", params=["nums", "k"],
    desc=["Return the k-th largest value of <code>nums</code>, as it would appear in the array sorted in descending order. Duplicates count separately: in <code>[2, 2, 1]</code> the 2nd largest is 2.",
          "Try to do better than sorting the whole array."],
    examples=[E(args=[[3, 2, 1, 5, 6, 4], 2], expected=5), E(args=[[3, 2, 3, 1, 2, 4, 5, 5, 6], 4], expected=4)],
    constraints=["1 <= k <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4"],
    hints=["Sorting and indexing from the end is correct and takes O(n log n).",
           "A min-heap that never grows beyond k elements ends up holding the k largest values; its minimum is the answer.",
           "For average O(n), use quickselect: partition around a pivot and continue only in the side that contains the target position."],
    starter="class Solution:\n    def findKthLargest(self, nums: List[int], k: int) -> int:\n        pass\n",
    edges=[[[1], 1], [[2, 2, 2], 2], [[1, 2], 1], [[1, 2], 2], [[-1, -1, -2], 3], [[7, 6, 5, 4, 3, 2, 1], 7]],
    oracle=lambda nums, k: sorted(nums, reverse=True)[k - 1],
    gen=lambda rng: (lambda n: [[rng.randint(-10, 10) for _ in range(n)], rng.randint(1, n)])(rng.randint(1, 12)), n_random=26,
    solutions=[
        sol("Min-heap of size k", "O(n log k)", "O(k)",
            "Push every number into a min-heap, popping the smallest whenever the heap exceeds k elements. What remains are the k largest; the root is the k-th largest.",
            """
import heapq


class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        heap = []
        for x in nums:
            heapq.heappush(heap, x)
            if len(heap) > k:
                heapq.heappop(heap)
        return heap[0]
"""),
        sol("Quickselect", "O(n) average, O(n^2) worst", "O(n)",
            "The k-th largest is at index n - k of the sorted array. Partition around a random pivot into smaller, equal and larger groups, and recurse only into the group that contains that index.",
            """
import random


class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        target = len(nums) - k
        arr = list(nums)
        while True:
            pivot = random.choice(arr)
            smaller = [x for x in arr if x < pivot]
            equal = [x for x in arr if x == pivot]
            if target < len(smaller):
                arr = smaller
            elif target < len(smaller) + len(equal):
                return pivot
            else:
                target -= len(smaller) + len(equal)
                arr = [x for x in arr if x > pivot]
"""),
    ])


# ====================================================================== 621 Task Scheduler
def _greedy_sched(tasks, n):
    cnt = collections.Counter(tasks)
    ready_at = {t: 0 for t in cnt}
    time = 0
    while any(cnt.values()):
        avail = [t for t in cnt if cnt[t] > 0 and ready_at[t] <= time]
        if avail:
            t = max(avail, key=lambda x: cnt[x])
            cnt[t] -= 1
            ready_at[t] = time + n + 1
        time += 1
    return time


def _brute_sched(tasks, n):
    """BFS over (remaining counts, cooldown left per type) states: exhaustive minimum time."""
    cnt = tuple(sorted(collections.Counter(tasks).values()))
    start = (cnt, tuple(0 for _ in cnt))
    frontier, seen, t = {start}, {start}, 0
    while True:
        for counts, cd in frontier:
            if not any(counts):
                return t
        nxt = set()
        for counts, cd in frontier:
            cool = tuple(max(0, c - 1) for c in cd)
            options = [(counts, cool)]  # idle
            for i in range(len(counts)):
                if counts[i] > 0 and cd[i] == 0:
                    nc = list(counts)
                    nc[i] -= 1
                    ncd = list(cool)
                    ncd[i] = n
                    options.append((tuple(nc), tuple(ncd)))
            for s in options:
                if s not in seen:
                    seen.add(s)
                    nxt.add(s)
        frontier, t = nxt, t + 1


def sched_oracle(tasks, n):
    if len(tasks) <= 7 and n <= 3:
        return _brute_sched(tasks, n)
    return _greedy_sched(tasks, n)


def _selfcheck_sched():
    import random
    rng = random.Random(621)
    for _ in range(120):
        tasks = [rng.choice("ABCD") for _ in range(rng.randint(1, 7))]
        n = rng.randint(0, 3)
        assert _greedy_sched(tasks, n) == _brute_sched(tasks, n), (tasks, n)


_selfcheck_sched()


def sched_gen(rng):
    k = rng.randint(1, 4)
    letters = "ABCDEFG"[:k]
    big = rng.random() < 0.35
    size = rng.randint(8, 16) if big else rng.randint(1, 7)
    return [[rng.choice(letters) for _ in range(size)], rng.randint(0, 3) if not big else rng.randint(0, 5)]


TASK_SCHED = dict(
    slug="0621-task-scheduler", number=621, title="Task Scheduler", difficulty="Medium",
    tags=["array", "hash-table", "greedy", "sorting", "heap-priority-queue", "counting"], url=LEETCODE % "task-scheduler", style="solution",
    function="leastInterval", params=["tasks", "n"],
    desc=["A CPU must run a list of tasks, each labelled by a capital letter. One task runs per time unit (or the CPU idles). Tasks can be run in any order, but two runs of the <b>same</b> letter must be separated by at least <code>n</code> time units in between.",
          "Return the minimum number of time units needed to finish every task, counting idle units."],
    examples=[E(args=[["A", "A", "A", "B", "B", "B"], 2], expected=8, why="A B idle A B idle A B."),
              E(args=[["A", "A", "A", "B", "B", "B"], 0], expected=6),
              E(args=[["A", "A", "A", "A", "A", "A", "B", "C", "D", "E", "F", "G"], 2], expected=16)],
    constraints=["1 <= tasks.length <= 10^4", "tasks[i] is an uppercase English letter", "0 <= n <= 100"],
    hints=["The most frequent task is the bottleneck: its runs must be spaced out, and other tasks can fill the gaps.",
           "Picture the most frequent task A running max_count times, with each gap n slots long. Other tasks go into those slots; leftover slots become idle time.",
           "The answer is max(len(tasks), (max_count - 1) * (n + 1) + number_of_tasks_with_max_count). Or simulate greedily with a max-heap and a cooldown queue."],
    starter="class Solution:\n    def leastInterval(self, tasks: List[str], n: int) -> int:\n        pass\n",
    edges=[[["A"], 5], [["A", "A"], 0], [["A", "A"], 3], [["A", "B", "C"], 2], [["A", "A", "B", "B"], 1], [["A"] * 5 + ["B"] * 5, 1],
           [["A", "A", "A", "B", "B", "B", "C", "C", "C", "D"], 2], [["A"] * 4 + ["B"] * 2, 3]],
    oracle=sched_oracle, gen=sched_gen, n_random=26,
    solutions=[
        sol("Counting formula", "O(T)", "O(1)",
            "Let m be the highest frequency and c the number of letters with that frequency. The m-1 gaps before the last block of A-like tasks each span n+1 slots, giving (m-1)*(n+1) + c slots. If there are more tasks than that, no idling is needed, so the answer is max(len(tasks), that value).",
            """
from collections import Counter


class Solution:
    def leastInterval(self, tasks: List[str], n: int) -> int:
        counts = Counter(tasks)
        most = max(counts.values())
        ties = sum(1 for v in counts.values() if v == most)
        return max(len(tasks), (most - 1) * (n + 1) + ties)
"""),
        sol("Greedy simulation with heap and cooldown queue", "O(T log 26)", "O(1)",
            "Each time unit, run the available task with the most remaining runs (max-heap). After running it, park it in a queue with the time it becomes available again. If nothing is available, jump forward in time (idle).",
            """
import heapq
from collections import Counter, deque


class Solution:
    def leastInterval(self, tasks: List[str], n: int) -> int:
        heap = [-c for c in Counter(tasks).values()]
        heapq.heapify(heap)
        cooling = deque()  # (ready_time, remaining_count)
        time = 0
        while heap or cooling:
            time += 1
            if heap:
                remaining = 1 + heapq.heappop(heap)  # counts are negative
                if remaining:
                    cooling.append((time + n, remaining))
            elif cooling:
                time = cooling[0][0]
            if cooling and cooling[0][0] == time:
                heapq.heappush(heap, cooling.popleft()[1])
        return time
"""),
    ])


# ====================================================================== 295 Median from Data Stream
def median_oracle(ops, args):
    out, items = [], []
    for op, a in zip(ops, args):
        if op == "MedianFinder":
            items = []
            out.append(None)
        elif op == "addNum":
            items.append(a[0])
            out.append(None)
        else:
            s = sorted(items)
            m = len(s) // 2
            out.append(float(s[m]) if len(s) % 2 else (s[m - 1] + s[m]) / 2)
    return out


def median_gen(rng):
    ops, args, size = ["MedianFinder"], [[]], 0
    for _ in range(rng.randint(4, 20)):
        if size and rng.random() < 0.4:
            ops.append("findMedian")
            args.append([])
        else:
            ops.append("addNum")
            args.append([rng.randint(-20, 20)])
            size += 1
    if size == 0:
        ops += ["addNum", "findMedian"]
        args += [[3], []]
    return {"ops": ops, "args": args}


MEDIAN_FINDER = dict(
    slug="0295-find-median-from-data-stream", number=295, title="Find Median from Data Stream", difficulty="Hard",
    tags=["two-pointers", "design", "sorting", "heap-priority-queue", "data-stream"], url=LEETCODE % "find-median-from-data-stream", style="design", function="",
    desc=["Design a structure that receives integers one at a time and can report the median of everything received so far. The median is the middle value of the sorted numbers, or the mean of the two middle values when the count is even.",
          "Implement <code>MedianFinder()</code>, <code>addNum(num)</code> and <code>findMedian()</code> (returns a float). <code>findMedian</code> is only called after at least one number was added.",
          "The tests call the methods in order; the first operation constructs the object. Answers within 1e-5 are accepted."],
    examples=[E(ops=["MedianFinder", "addNum", "addNum", "findMedian", "addNum", "findMedian"], args=[[], [1], [2], [], [3], []],
                expected=[None, None, None, 1.5, None, 2.0], why="After 1, 2 the median is 1.5; after adding 3 it is 2.")],
    constraints=["-10^5 <= num <= 10^5", "At most 5 * 10^4 calls in total"],
    hints=["Keeping the numbers sorted makes the median easy to read off, but inserting into a sorted list is linear.",
           "You only need the middle: split the numbers into a lower half and an upper half, with every lower value <= every upper value.",
           "Store the lower half in a max-heap and the upper half in a min-heap, keeping their sizes equal or off by one. The median comes from the heap tops."],
    starter="class MedianFinder:\n\n    def __init__(self):\n        pass\n\n    def addNum(self, num: int) -> None:\n        pass\n\n    def findMedian(self) -> float:\n        pass\n",
    edges=[
        {"ops": ["MedianFinder", "addNum", "findMedian"], "args": [[], [5], []]},
        {"ops": ["MedianFinder", "addNum", "addNum", "findMedian"], "args": [[], [-1], [-2], []]},
        {"ops": ["MedianFinder", "addNum", "addNum", "addNum", "addNum", "findMedian", "addNum", "findMedian"], "args": [[], [7], [7], [7], [7], [], [1], []]},
        {"ops": ["MedianFinder", "addNum", "findMedian", "addNum", "findMedian", "addNum", "findMedian"], "args": [[], [0], [], [100000], [], [-100000], []]},
    ],
    oracle=median_oracle, gen=median_gen, n_random=26,
    solutions=[
        sol("Two heaps", "O(log n) add, O(1) median", "O(n)",
            "A max-heap (negated) holds the smaller half and a min-heap the larger half. Each new number goes through the low heap into the high heap, and if the high heap becomes bigger, its smallest moves back. The low heap is never smaller than the high one, and holds at most one extra element.",
            """
import heapq


class MedianFinder:

    def __init__(self):
        self.low = []   # max-heap via negation
        self.high = []  # min-heap

    def addNum(self, num: int) -> None:
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def findMedian(self) -> float:
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2
"""),
        sol("Sorted list with bisect.insort", "O(n) add, O(1) median", "O(n)",
            "Insert each number at its sorted position with bisect.insort (binary search plus a list shift). The median is then read from the middle index or indices.",
            """
import bisect


class MedianFinder:

    def __init__(self):
        self.items = []

    def addNum(self, num: int) -> None:
        bisect.insort(self.items, num)

    def findMedian(self) -> float:
        n = len(self.items)
        mid = n // 2
        if n % 2:
            return float(self.items[mid])
        return (self.items[mid - 1] + self.items[mid]) / 2
"""),
    ])


# ====================================================================== 94 / 144 / 145 traversals
TRAVERSAL_CONSTRAINTS = ["0 <= number of nodes <= 100", "-100 <= Node.val <= 100"]
TRAVERSAL_EDGES = [[[1]], [[1, 2]], [[1, None, 2]], [[1, 2, 3, 4, 5, 6, 7]], [[1, None, 2, 3]], [[3, 1, None, None, 2]]]

INORDER = dict(
    slug="0094-binary-tree-inorder-traversal", number=94, title="Binary Tree Inorder Traversal", difficulty="Easy",
    tags=["stack", "tree", "depth-first-search", "binary-tree"], url=LEETCODE % "binary-tree-inorder-traversal", style="solution",
    function="inorderTraversal", params=["root"], arg_types=["tree_node"],
    desc=["Return the inorder traversal of a binary tree's values: visit the left subtree, then the node itself, then the right subtree. A recursive solution is straightforward; try an iterative one too.", TREE_IN],
    examples=[E(args=[[1, None, 2, 3]], expected=[1, 3, 2]), E(args=[[]], expected=[]), E(args=[[1]], expected=[1])],
    constraints=TRAVERSAL_CONSTRAINTS,
    hints=["Order of work at a node: left subtree first, then record the node, then right subtree.",
           "An empty subtree contributes nothing; that is the recursion's base case.",
           "Iteratively: push nodes while walking left as far as possible, pop one to record it, then step to its right child and repeat."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def inorderTraversal(self, root: Optional[TreeNode]) -> List[int]:\n        pass\n",
    edges=TRAVERSAL_EDGES, oracle=lambda arr: ino(parse(arr)), gen=tree_args, n_random=22,
    solutions=[
        sol("Recursion", "O(n)", "O(h)", "Recurse on the left child, append the node's value, recurse on the right child.",
            """
class Solution:
    def inorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        if root is None:
            return []
        return self.inorderTraversal(root.left) + [root.val] + self.inorderTraversal(root.right)
"""),
        sol("Iterative with a stack", "O(n)", "O(h)",
            "Walk left pushing nodes on a stack. When you cannot go further left, pop a node, record it, and continue from its right child.",
            """
class Solution:
    def inorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        out, stack, node = [], [], root
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            out.append(node.val)
            node = node.right
        return out
"""),
    ])

PREORDER = dict(
    slug="0144-binary-tree-preorder-traversal", number=144, title="Binary Tree Preorder Traversal", difficulty="Easy",
    tags=["stack", "tree", "depth-first-search", "binary-tree"], url=LEETCODE % "binary-tree-preorder-traversal", style="solution",
    function="preorderTraversal", params=["root"], arg_types=["tree_node"],
    desc=["Return the preorder traversal of a binary tree's values: the node itself first, then its left subtree, then its right subtree.", TREE_IN],
    examples=[E(args=[[1, None, 2, 3]], expected=[1, 2, 3]), E(args=[[1, 2, 3, 4, 5, None, 8, None, None, 6, 7, 9]], expected=[1, 2, 4, 5, 6, 7, 3, 8, 9]),
              E(args=[[]], expected=[])],
    constraints=TRAVERSAL_CONSTRAINTS,
    hints=["Record the node before looking at either child.",
           "Then traverse the left subtree completely, and after that the right subtree.",
           "Iteratively: keep a stack; pop a node, record it, push the right child and then the left child so that the left one is processed first."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def preorderTraversal(self, root: Optional[TreeNode]) -> List[int]:\n        pass\n",
    edges=TRAVERSAL_EDGES, oracle=lambda arr: pre(parse(arr)), gen=tree_args, n_random=22,
    solutions=[
        sol("Recursion", "O(n)", "O(h)", "Add the node's value, then the preorder of the left subtree, then the preorder of the right subtree.",
            """
class Solution:
    def preorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        if root is None:
            return []
        return [root.val] + self.preorderTraversal(root.left) + self.preorderTraversal(root.right)
"""),
        sol("Iterative with a stack", "O(n)", "O(h)",
            "Pop a node, record it, push its right child then its left child (so left comes off the stack first).",
            """
class Solution:
    def preorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        out, stack = [], [root] if root else []
        while stack:
            node = stack.pop()
            out.append(node.val)
            if node.right:
                stack.append(node.right)
            if node.left:
                stack.append(node.left)
        return out
"""),
    ])

POSTORDER = dict(
    slug="0145-binary-tree-postorder-traversal", number=145, title="Binary Tree Postorder Traversal", difficulty="Easy",
    tags=["stack", "tree", "depth-first-search", "binary-tree"], url=LEETCODE % "binary-tree-postorder-traversal", style="solution",
    function="postorderTraversal", params=["root"], arg_types=["tree_node"],
    desc=["Return the postorder traversal of a binary tree's values: the left subtree, then the right subtree, and the node itself last.", TREE_IN],
    examples=[E(args=[[1, None, 2, 3]], expected=[3, 2, 1]), E(args=[[1, 2, 3, 4, 5, None, 8, None, None, 6, 7, 9]], expected=[4, 6, 7, 5, 2, 9, 8, 3, 1]),
              E(args=[[]], expected=[])],
    constraints=TRAVERSAL_CONSTRAINTS,
    hints=["A node is recorded only after both of its subtrees have been fully handled.",
           "Recursively: postorder(left) + postorder(right) + [node].",
           "Iterative trick: do a modified preorder (node, right, left) and reverse the result."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def postorderTraversal(self, root: Optional[TreeNode]) -> List[int]:\n        pass\n",
    edges=TRAVERSAL_EDGES, oracle=lambda arr: post(parse(arr)), gen=tree_args, n_random=22,
    solutions=[
        sol("Recursion", "O(n)", "O(h)", "Collect the left subtree's postorder, then the right's, then the node's own value.",
            """
class Solution:
    def postorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        if root is None:
            return []
        return self.postorderTraversal(root.left) + self.postorderTraversal(root.right) + [root.val]
"""),
        sol("Iterative: reversed (node, right, left)", "O(n)", "O(h)",
            "Walking node, then right, then left, is the exact reverse of postorder (left, right, node). Do that with a stack and reverse the output at the end.",
            """
class Solution:
    def postorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        out, stack = [], [root] if root else []
        while stack:
            node = stack.pop()
            out.append(node.val)
            if node.left:
                stack.append(node.left)
            if node.right:
                stack.append(node.right)
        return out[::-1]
"""),
    ])


# ====================================================================== 876 Middle of the Linked List
MIDDLE = dict(
    slug="0876-middle-of-the-linked-list", number=876, title="Middle of the Linked List", difficulty="Easy", tags=["linked-list", "two-pointers"],
    url=LEETCODE % "middle-of-the-linked-list", style="solution", function="middleNode", params=["head"],
    arg_types=["list_node"], return_type="list_node",
    desc=["Return the middle node of a singly linked list. If the list has two middle nodes (an even length), return the second one. The judge shows the returned node as the list that starts at it.", LIST_IN],
    examples=[E(args=[[1, 2, 3, 4, 5]], expected=[3, 4, 5]), E(args=[[1, 2, 3, 4, 5, 6]], expected=[4, 5, 6], why="Two middle nodes (3 and 4); the second is returned.")],
    constraints=["1 <= number of nodes <= 100", "1 <= Node.val <= 100"],
    hints=["Counting the nodes and walking length // 2 steps works but takes two passes.",
           "Use two pointers: slow moves one step, fast moves two steps at a time.",
           "When fast cannot move any further, slow is at the middle. Loop while fast and fast.next exist."],
    starter=LIST_NODE_NOTE + "class Solution:\n    def middleNode(self, head: Optional[ListNode]) -> Optional[ListNode]:\n        pass\n",
    edges=[[[1]], [[1, 2]], [[1, 2, 3]], [[5, 5, 5, 5]]],
    oracle=lambda vals: vals[len(vals) // 2:], gen=lambda rng: [[rng.randint(1, 20) for _ in range(rng.randint(1, 12))]], n_random=22,
    solutions=[
        sol("Slow and fast pointers", "O(n)", "O(1)",
            "Fast moves two nodes per step and slow moves one, so when fast reaches the end slow is halfway. For even lengths this lands on the second middle node.",
            """
class Solution:
    def middleNode(self, head: Optional[ListNode]) -> Optional[ListNode]:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        return slow
"""),
        sol("Count, then walk", "O(n)", "O(1)",
            "First pass counts the nodes; second pass walks count // 2 steps from the head.",
            """
class Solution:
    def middleNode(self, head: Optional[ListNode]) -> Optional[ListNode]:
        count, node = 0, head
        while node:
            count += 1
            node = node.next
        node = head
        for _ in range(count // 2):
            node = node.next
        return node
"""),
    ])


# ====================================================================== 234 Palindrome Linked List
def plist_gen(rng):
    half = [rng.randint(0, 3) for _ in range(rng.randint(1, 6))]
    mode = rng.randint(0, 2)
    if mode == 0:
        vals = half + half[::-1]
    elif mode == 1:
        vals = half + [rng.randint(0, 3)] + half[::-1]
    else:
        vals = [rng.randint(0, 3) for _ in range(rng.randint(1, 9))]
    if rng.random() < 0.25:
        vals[rng.randrange(len(vals))] = rng.randint(0, 3)
    return [vals]


PALIN_LIST = dict(
    slug="0234-palindrome-linked-list", number=234, title="Palindrome Linked List", difficulty="Easy",
    tags=["linked-list", "two-pointers", "stack", "recursion"], url=LEETCODE % "palindrome-linked-list", style="solution",
    function="isPalindrome", params=["head"], arg_types=["list_node"],
    desc=["Return true if a singly linked list reads the same from head to tail as from tail to head. Can you do it in O(n) time and O(1) extra space?", LIST_IN],
    examples=[E(args=[[1, 2, 2, 1]], expected=True), E(args=[[1, 2]], expected=False)],
    constraints=["1 <= number of nodes <= 10^5", "0 <= Node.val <= 9"],
    hints=["Copying the values into an array makes the check easy: compare it with its reverse.",
           "To use no extra space, find the middle with slow/fast pointers and reverse the second half in place.",
           "Compare the first half with the reversed second half node by node. (Reverse it back afterwards if you want to restore the list.)"],
    starter=LIST_NODE_NOTE + "class Solution:\n    def isPalindrome(self, head: Optional[ListNode]) -> bool:\n        pass\n",
    edges=[[[1]], [[1, 1]], [[1, 2, 1]], [[1, 2, 3]], [[0, 0, 0, 0, 0]], [[1, 0, 0, 1, 1]]],
    oracle=lambda vals: vals == vals[::-1], gen=plist_gen, n_random=26,
    solutions=[
        sol("Copy values to an array", "O(n)", "O(n)",
            "Read the values into a Python list and compare it with its reverse.",
            """
class Solution:
    def isPalindrome(self, head: Optional[ListNode]) -> bool:
        values = []
        while head:
            values.append(head.val)
            head = head.next
        return values == values[::-1]
"""),
        sol("Reverse the second half in place", "O(n)", "O(1)",
            "Find the middle, reverse the half after it, then walk the first half and the reversed half together comparing values.",
            """
class Solution:
    def isPalindrome(self, head: Optional[ListNode]) -> bool:
        slow = fast = head
        while fast and fast.next:
            slow, fast = slow.next, fast.next.next
        prev = None
        while slow:
            nxt = slow.next
            slow.next = prev
            prev, slow = slow, nxt
        left, right = head, prev
        while right:
            if left.val != right.val:
                return False
            left, right = left.next, right.next
        return True
"""),
    ])


# ====================================================================== 108 Sorted Array to BST
BST_CHECK = ("(lambda R: (lambda r: r[2] and r[1] == nums)(R(R, tree_from_list(result))))"
             "(lambda R, n: (0, [], True) if n is None else (lambda a, b: (1 + max(a[0], b[0]), a[1] + [n.val] + b[1], "
             "a[2] and b[2] and abs(a[0] - b[0]) <= 1))(R(R, n.left), R(R, n.right)))")


def s2b_gen(rng):
    n = rng.randint(1, 14)
    return [sorted(rng.sample(range(-30, 31), n))]


SORTED_TO_BST = dict(
    slug="0108-convert-sorted-array-to-binary-search-tree", number=108, title="Convert Sorted Array to Binary Search Tree", difficulty="Easy",
    tags=["array", "divide-and-conquer", "tree", "binary-search-tree", "binary-tree"], url=LEETCODE % "convert-sorted-array-to-binary-search-tree",
    style="solution", function="sortedArrayToBST", params=["nums"], return_type="tree_node", no_expected=True,
    check_fn=lambda args, expected: BST_CHECK,
    desc=["Given an array of distinct integers sorted in increasing order, build a <b>height-balanced</b> binary search tree that contains exactly these values, and return its root. Height-balanced means that at every node the heights of the two subtrees differ by at most 1.",
          "Several different trees can be valid. The judge accepts any tree whose inorder sequence equals <code>nums</code> and which is height-balanced at every node. The tree is shown in level order, so your output may differ from the examples."],
    examples=[E(args=[[-10, -3, 0, 5, 9]], expected=[-10, -3, 0, 5, 9], out="[0,-3,9,-10,null,5] (any valid answer, such as [0,-10,5,null,-3,null,9], is accepted)"),
              E(args=[[1, 3]], expected=[1, 3], out="[3,1] or [1,null,3]")],
    constraints=["1 <= nums.length <= 10^4", "-10^4 <= nums[i] <= 10^4", "nums is sorted in strictly increasing order"],
    hints=["The root should split the values into two halves of nearly equal size so that the tree stays balanced.",
           "Choose the middle element as the root. Everything to its left builds the left subtree, everything to its right builds the right subtree.",
           "Recurse on index ranges (lo, hi) instead of slicing; an empty range returns None."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def sortedArrayToBST(self, nums: List[int]) -> Optional[TreeNode]:\n        pass\n",
    edges=[[[1]], [[1, 2]], [[1, 2, 3]], [[1, 2, 3, 4]], [[-5, -1, 0, 7, 8, 9, 20]]],
    oracle=lambda nums: sorted(nums), gen=s2b_gen, n_random=24,
    solutions=[
        sol("Recursive middle split", "O(n)", "O(log n)",
            "Use the middle index of the current range as the root, then build the left subtree from the part before it and the right subtree from the part after it.",
            """
class Solution:
    def sortedArrayToBST(self, nums: List[int]) -> Optional[TreeNode]:
        def build(lo, hi):
            if lo > hi:
                return None
            mid = (lo + hi) // 2
            return TreeNode(nums[mid], build(lo, mid - 1), build(mid + 1, hi))

        return build(0, len(nums) - 1)
"""),
        sol("Iterative with an explicit stack", "O(n)", "O(log n)",
            "Same splitting without recursion: each stack entry holds a node together with the index range it must cover; popping an entry creates its children for the two halves.",
            """
class Solution:
    def sortedArrayToBST(self, nums: List[int]) -> Optional[TreeNode]:
        if not nums:
            return None
        mid = (len(nums) - 1) // 2
        root = TreeNode(nums[mid])
        stack = [(root, 0, len(nums) - 1)]
        while stack:
            node, lo, hi = stack.pop()
            m = (lo + hi) // 2
            if lo <= m - 1:
                lm = (lo + m - 1) // 2
                node.left = TreeNode(nums[lm])
                stack.append((node.left, lo, m - 1))
            if m + 1 <= hi:
                rm = (m + 1 + hi) // 2
                node.right = TreeNode(nums[rm])
                stack.append((node.right, m + 1, hi))
        return root
"""),
    ])


PROBLEMS = [REMOVE_NTH, REORDER, ADD_TWO, FIND_DUP, REVERSE_K, INVERT, DIAMETER, BALANCED, SAME_TREE, SUBTREE, LCA_BST,
            LEVEL_ORDER, RIGHT_VIEW, GOOD_NODES, VALIDATE_BST, KTH_SMALL, BUILD_TREE, MAX_PATH, KTH_STREAM, LAST_STONE,
            K_CLOSEST, KTH_LARGEST_ARR, TASK_SCHED, MEDIAN_FINDER, INORDER, PREORDER, POSTORDER, MIDDLE, PALIN_LIST, SORTED_TO_BST]
