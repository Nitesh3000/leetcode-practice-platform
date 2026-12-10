"""Seed problems: linked lists, trees, design (operation sequences)."""
from seedlib import E, LEETCODE, sol

LIST_NODE_NOTE = ("# Definition for singly-linked list (provided by the judge):\n"
                  "# class ListNode:\n#     def __init__(self, val=0, next=None):\n#         self.val = val\n#         self.next = next\n")
TREE_NODE_NOTE = ("# Definition for a binary tree node (provided by the judge):\n"
                  "# class TreeNode:\n#     def __init__(self, val=0, left=None, right=None):\n#         self.val = val\n"
                  "#         self.left = left\n#         self.right = right\n")


# ------------------------------------------------------ 21 Merge Two Sorted Lists
def mtl_oracle(a, b):
    return sorted(a + b)


def mtl_gen(rng):
    return [sorted(rng.randint(-5, 10) for _ in range(rng.randint(0, 7))),
            sorted(rng.randint(-5, 10) for _ in range(rng.randint(0, 7)))]


MERGE_LISTS = dict(
    slug="0021-merge-two-sorted-lists", number=21, title="Merge Two Sorted Lists", difficulty="Easy", tags=["linked-list", "recursion"],
    url=LEETCODE % "merge-two-sorted-lists", style="solution", function="mergeTwoLists", params=["list1", "list2"],
    arg_types=["list_node", "list_node"], return_type="list_node",
    desc=["You are given the heads of two linked lists, each sorted in non-decreasing order. Splice their nodes together into <b>one sorted linked list</b> and return its head.",
          "In the examples a list is written as a Python list; the judge converts it to real <code>ListNode</code> objects for you."],
    examples=[
        E(args=[[1, 2, 4], [1, 3, 4]], expected=[1, 1, 2, 3, 4, 4]),
        E(args=[[], []], expected=[]),
        E(args=[[], [0]], expected=[0]),
    ],
    constraints=["0 <= length of each list <= 50", "-100 <= Node.val <= 100", "Both lists are sorted in non-decreasing order."],
    hints=["Compare the two current heads; the smaller one comes next in the merged list.",
           "A dummy node in front of the result removes special cases for the first node. Keep a tail pointer.",
           "When one list runs out, attach the rest of the other list in one step."],
    starter=LIST_NODE_NOTE + "class Solution:\n    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:\n        pass\n",
    edges=[[[1], []], [[], [5]], [[1, 1, 1], [1, 1]], [[1, 2, 3], [4, 5, 6]], [[4, 5, 6], [1, 2, 3]]],
    oracle=mtl_oracle, gen=mtl_gen, n_random=25,
    solutions=[
        sol("Iterative with a dummy head", "O(n + m)", "O(1)",
            "Keep a tail pointer on the merged list. Repeatedly attach the smaller of the two current nodes, then attach whatever remains.",
            """
class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = tail = ListNode()
        while list1 and list2:
            if list1.val <= list2.val:
                tail.next, list1 = list1, list1.next
            else:
                tail.next, list2 = list2, list2.next
            tail = tail.next
        tail.next = list1 or list2
        return dummy.next
"""),
        sol("Recursion", "O(n + m)", "O(n + m)",
            "The head of the merged list is the smaller head; its next is the merge of the remaining nodes. An empty list returns the other list.",
            """
class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        if not list1:
            return list2
        if not list2:
            return list1
        if list1.val <= list2.val:
            list1.next = self.mergeTwoLists(list1.next, list2)
            return list1
        list2.next = self.mergeTwoLists(list1, list2.next)
        return list2
"""),
    ],
)


# ------------------------------------------------------- 206 Reverse Linked List
def rl_oracle(values):
    return list(reversed(values))


def rl_gen(rng):
    return [[rng.randint(-9, 9) for _ in range(rng.randint(0, 8))]]


REVERSE_LIST = dict(
    slug="0206-reverse-linked-list", number=206, title="Reverse Linked List", difficulty="Easy", tags=["linked-list", "recursion"],
    url=LEETCODE % "reverse-linked-list", style="solution", function="reverseList", params=["head"],
    arg_types=["list_node"], return_type="list_node",
    desc=["Reverse a singly linked list and return the new head. Both an iterative and a recursive solution are worth knowing.",
          "In the examples the list is shown as a Python list; the judge turns it into <code>ListNode</code> objects."],
    examples=[
        E(args=[[1, 2, 3, 4, 5]], expected=[5, 4, 3, 2, 1]),
        E(args=[[1, 2]], expected=[2, 1]),
        E(args=[[]], expected=[]),
    ],
    constraints=["0 <= number of nodes <= 5000", "-5000 <= Node.val <= 5000"],
    hints=["Each node's next pointer has to end up pointing at the previous node.",
           "Walk the list with prev (starting at None) and curr. Before changing curr.next remember the old next node.",
           "Loop: nxt = curr.next; curr.next = prev; prev = curr; curr = nxt. Return prev."],
    starter=LIST_NODE_NOTE + "class Solution:\n    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:\n        pass\n",
    edges=[[[7]], [[1, 1, 1]], [[1, 2, 3]]],
    oracle=rl_oracle, gen=rl_gen, n_random=20,
    solutions=[
        sol("Iterative pointer reversal", "O(n)", "O(1)",
            "Walk through the list flipping each next pointer to point backwards. prev trails curr; when curr falls off the end, prev is the new head.",
            """
class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        prev, curr = None, head
        while curr:
            nxt = curr.next
            curr.next = prev
            prev = curr
            curr = nxt
        return prev
"""),
        sol("Recursion", "O(n)", "O(n)",
            "Reverse everything after the head recursively, then make the node after head point back to head and cut head's own next pointer.",
            """
class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if head is None or head.next is None:
            return head
        new_head = self.reverseList(head.next)
        head.next.next = head
        head.next = None
        return new_head
"""),
    ],
)


# ------------------------------------------------- 104 Maximum Depth of Binary Tree
def depth_oracle(arr):
    """Depth computed straight from the level-order list (independent of the judge's tree builder)."""
    if not arr:
        return 0
    idx, present, depth = 1, 1, 0
    while present:
        depth += 1
        nxt = 0
        for _ in range(present):
            for _ in range(2):
                if idx < len(arr):
                    nxt += arr[idx] is not None
                    idx += 1
        present = nxt
    return depth


def _rand_tree(rng, n):
    if n == 0:
        return None
    left = rng.randint(0, n - 1)
    return (rng.randint(-9, 9), _rand_tree(rng, left), _rand_tree(rng, n - 1 - left))


def _serialize(root):
    out, queue = [], [root]
    while queue:
        node = queue.pop(0)
        if node is None:
            out.append(None)
        else:
            out.append(node[0])
            queue += [node[1], node[2]]
    while out and out[-1] is None:
        out.pop()
    return out


def _depth_struct(t):
    return 0 if t is None else 1 + max(_depth_struct(t[1]), _depth_struct(t[2]))


def depth_gen(rng):
    tree = _rand_tree(rng, rng.randint(0, 12))
    arr = _serialize(tree)
    assert depth_oracle(arr) == _depth_struct(tree)  # the oracle itself is checked against the tree structure
    return [arr]


MAX_DEPTH = dict(
    slug="0104-maximum-depth-of-binary-tree", number=104, title="Maximum Depth of Binary Tree", difficulty="Easy",
    tags=["tree", "depth-first-search", "breadth-first-search", "binary-tree"], url=LEETCODE % "maximum-depth-of-binary-tree",
    style="solution", function="maxDepth", params=["root"], arg_types=["tree_node"],
    desc=["Return the maximum depth of a binary tree: the number of nodes on the longest path from the root down to the farthest leaf. An empty tree has depth 0.",
          "In the examples the tree is given in level-order with <code>null</code> for missing children; the judge builds real <code>TreeNode</code> objects."],
    examples=[
        E(args=[[3, 9, 20, None, None, 15, 7]], expected=3),
        E(args=[[1, None, 2]], expected=2),
        E(args=[[]], expected=0),
    ],
    constraints=["0 <= number of nodes <= 10^4", "-100 <= Node.val <= 100"],
    hints=["The depth of a node is 1 plus the larger depth of its two children.",
           "An empty subtree has depth 0, which is the base case of the recursion.",
           "Alternatively do a level-order (BFS) traversal and count how many levels there are."],
    starter=TREE_NODE_NOTE + "class Solution:\n    def maxDepth(self, root: Optional[TreeNode]) -> int:\n        pass\n",
    edges=[[[1]], [[1, 2, None, 3, None, 4]], [[1, None, 2, None, 3]], [[1, 2, 3, 4, 5, 6, 7]]],
    oracle=depth_oracle, gen=depth_gen, n_random=25,
    solutions=[
        sol("Recursive DFS", "O(n)", "O(h)",
            "depth(node) = 0 for None, otherwise 1 + max(depth(left), depth(right)).",
            """
class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        return 1 + max(self.maxDepth(root.left), self.maxDepth(root.right))
"""),
        sol("Iterative BFS by levels", "O(n)", "O(w)",
            "Process the tree one level at a time with a queue; the number of levels processed is the depth.",
            """
from collections import deque


class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        depth = 0
        queue = deque([root])
        while queue:
            depth += 1
            for _ in range(len(queue)):
                node = queue.popleft()
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
        return depth
"""),
    ],
)


# -------------------------------------------------------------------- 146 LRU Cache
def lru_oracle(ops, args):
    out, cap, items = [], None, []  # items: [key, value] pairs, least recently used first

    def find(k):
        for i, (kk, _) in enumerate(items):
            if kk == k:
                return i
        return None

    for op, a in zip(ops, args):
        if op == "LRUCache":
            cap, items = a[0], []
            out.append(None)
        elif op == "get":
            pos = find(a[0])
            if pos is None:
                out.append(-1)
            else:
                pair = items.pop(pos)
                items.append(pair)
                out.append(pair[1])
        else:
            k, v = a
            pos = find(k)
            if pos is not None:
                items.pop(pos)
            elif len(items) == cap:
                items.pop(0)
            items.append([k, v])
            out.append(None)
    return out


def lru_gen(rng):
    cap = rng.randint(1, 4)
    ops, args = ["LRUCache"], [[cap]]
    for _ in range(rng.randint(6, 25)):
        if rng.random() < 0.5:
            ops.append("get")
            args.append([rng.randint(0, 5)])
        else:
            ops.append("put")
            args.append([rng.randint(0, 5), rng.randint(0, 9)])
    return {"ops": ops, "args": args}


LRU = dict(
    slug="0146-lru-cache", number=146, title="LRU Cache", difficulty="Medium", tags=["design", "hash-table", "linked-list", "doubly-linked-list"],
    url=LEETCODE % "lru-cache", style="design", function="",
    desc=["Design a cache with a fixed capacity that evicts the <b>least recently used</b> entry when it is full.",
          "Implement <code>LRUCache(capacity)</code>, <code>get(key)</code> (return the value, or -1 if absent) and <code>put(key, value)</code> (insert or update; if the insert exceeds the capacity, evict the least recently used key first). Both <code>get</code> and <code>put</code> count as a use and must run in O(1) average time.",
          "The tests call the methods in order; the first operation constructs the object."],
    examples=[
        E(ops=["LRUCache", "put", "put", "get", "put", "get", "put", "get", "get", "get"],
          args=[[2], [1, 1], [2, 2], [1], [3, 3], [2], [4, 4], [1], [3], [4]],
          expected=[None, None, None, 1, None, -1, None, -1, 3, 4],
          why="put(3,3) evicts key 2 and put(4,4) evicts key 1."),
    ],
    constraints=["1 <= capacity <= 3000", "0 <= key <= 10^4", "0 <= value <= 10^5", "At most 2 * 10^5 calls to get and put."],
    hints=["A dictionary gives O(1) lookup but does not know the usage order.",
           "You need something that can move an entry to the 'most recent' end in O(1): a doubly linked list.",
           "In Python, collections.OrderedDict does both: move_to_end(key) on use and popitem(last=False) to evict."],
    starter=("class LRUCache:\n\n    def __init__(self, capacity: int):\n        pass\n\n"
             "    def get(self, key: int) -> int:\n        pass\n\n    def put(self, key: int, value: int) -> None:\n        pass\n"),
    edges=[
        {"ops": ["LRUCache", "put", "put", "get", "get"], "args": [[1], [1, 1], [2, 2], [1], [2]]},
        {"ops": ["LRUCache", "put", "put", "put", "get", "get"], "args": [[2], [1, 1], [2, 2], [1, 10], [1], [2]]},
        {"ops": ["LRUCache", "get"], "args": [[3], [7]]},
        {"ops": ["LRUCache", "put", "put", "get", "put", "get", "get"], "args": [[2], [2, 1], [3, 2], [3], [4, 3], [2], [3]]},
    ],
    oracle=lru_oracle, gen=lru_gen, n_random=25,
    solutions=[
        sol("OrderedDict", "O(1)", "O(capacity)",
            "OrderedDict remembers insertion order. Moving a key to the end marks it as most recently used; popitem(last=False) removes the least recently used one.",
            """
from collections import OrderedDict


class LRUCache:

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.data = OrderedDict()

    def get(self, key: int) -> int:
        if key not in self.data:
            return -1
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key: int, value: int) -> None:
        if key in self.data:
            self.data.move_to_end(key)
        self.data[key] = value
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)
"""),
        sol("Hash map + doubly linked list", "O(1)", "O(capacity)",
            "The dictionary maps keys to list nodes. The list keeps nodes ordered by recency (most recent next to the head, least recent next to the tail). Using a key unlinks its node and re-inserts it at the front; eviction removes the node before the tail.",
            """
class Node:
    def __init__(self, key=0, value=0):
        self.key, self.value = key, value
        self.prev = self.next = None


class LRUCache:

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.map = {}
        self.head, self.tail = Node(), Node()
        self.head.next, self.tail.prev = self.tail, self.head

    def _remove(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def _add_front(self, node):
        node.next, node.prev = self.head.next, self.head
        self.head.next.prev = node
        self.head.next = node

    def get(self, key: int) -> int:
        if key not in self.map:
            return -1
        node = self.map[key]
        self._remove(node)
        self._add_front(node)
        return node.value

    def put(self, key: int, value: int) -> None:
        if key in self.map:
            node = self.map[key]
            node.value = value
            self._remove(node)
            self._add_front(node)
            return
        if len(self.map) == self.capacity:
            lru = self.tail.prev
            self._remove(lru)
            del self.map[lru.key]
        node = Node(key, value)
        self.map[key] = node
        self._add_front(node)
"""),
    ],
)


# ---------------------------------------------------------------------- 155 Min Stack
def minstack_oracle(ops, args):
    out, items = [], []
    for op, a in zip(ops, args):
        if op == "MinStack":
            items = []
            out.append(None)
        elif op == "push":
            items.append(a[0])
            out.append(None)
        elif op == "pop":
            items.pop()
            out.append(None)
        elif op == "top":
            out.append(items[-1])
        else:  # getMin
            out.append(min(items))
    return out


def minstack_gen(rng):
    ops, args, size = ["MinStack"], [[]], 0
    for _ in range(rng.randint(5, 22)):
        choices = ["push", "push"]
        if size:
            choices += ["pop", "top", "getMin", "getMin"]
        op = rng.choice(choices)
        ops.append(op)
        if op == "push":
            args.append([rng.randint(-8, 8)])
            size += 1
        else:
            args.append([])
            if op == "pop":
                size -= 1
    return {"ops": ops, "args": args}


MIN_STACK = dict(
    slug="0155-min-stack", number=155, title="Min Stack", difficulty="Medium", tags=["design", "stack"],
    url=LEETCODE % "min-stack", style="design", function="",
    desc=["Design a stack that, besides <code>push</code>, <code>pop</code> and <code>top</code>, can return its smallest element with <code>getMin()</code>. Every operation must run in O(1) time.",
          "<code>pop</code>, <code>top</code> and <code>getMin</code> are only called when the stack is not empty."],
    examples=[
        E(ops=["MinStack", "push", "push", "push", "getMin", "pop", "top", "getMin"],
          args=[[], [-2], [0], [-3], [], [], [], []],
          expected=[None, None, None, None, -3, None, 0, -2],
          why="After pushing -2, 0, -3 the minimum is -3. After pop the stack is [-2, 0]: top is 0, min is -2."),
    ],
    constraints=["-2^31 <= val <= 2^31 - 1", "At most 3 * 10^4 calls in total."],
    hints=["Recomputing min() on every getMin is O(n). Can the minimum be remembered?",
           "The minimum changes only when you push or pop. Store, together with each element, the minimum of the stack up to that element.",
           "Keep a second stack of running minimums, or push (value, current_min) pairs onto one stack."],
    starter=("class MinStack:\n\n    def __init__(self):\n        pass\n\n    def push(self, val: int) -> None:\n        pass\n\n"
             "    def pop(self) -> None:\n        pass\n\n    def top(self) -> int:\n        pass\n\n    def getMin(self) -> int:\n        pass\n"),
    edges=[
        {"ops": ["MinStack", "push", "getMin", "top", "pop"], "args": [[], [5], [], [], []]},
        {"ops": ["MinStack", "push", "push", "push", "getMin", "pop", "getMin", "pop", "getMin"], "args": [[], [3], [3], [1], [], [], [], [], []]},
        {"ops": ["MinStack", "push", "push", "pop", "getMin", "top"], "args": [[], [2], [-2], [], [], []]},
    ],
    oracle=minstack_oracle, gen=minstack_gen, n_random=25,
    solutions=[
        sol("Two stacks", "O(1)", "O(n)",
            "The main stack holds the values; the second stack holds the running minimum, pushing a new entry whenever a value is less than or equal to the current minimum. Pop from both when the popped value equals the minimum.",
            """
class MinStack:

    def __init__(self):
        self.stack = []
        self.mins = []

    def push(self, val: int) -> None:
        self.stack.append(val)
        if not self.mins or val <= self.mins[-1]:
            self.mins.append(val)

    def pop(self) -> None:
        if self.stack.pop() == self.mins[-1]:
            self.mins.pop()

    def top(self) -> int:
        return self.stack[-1]

    def getMin(self) -> int:
        return self.mins[-1]
"""),
        sol("One stack of (value, minimum so far)", "O(1)", "O(n)",
            "Each stack entry remembers the minimum of everything beneath and including it, so the minimum is always in the top entry.",
            """
class MinStack:

    def __init__(self):
        self.stack = []

    def push(self, val: int) -> None:
        current_min = min(val, self.stack[-1][1]) if self.stack else val
        self.stack.append((val, current_min))

    def pop(self) -> None:
        self.stack.pop()

    def top(self) -> int:
        return self.stack[-1][0]

    def getMin(self) -> int:
        return self.stack[-1][1]
"""),
    ],
)


PROBLEMS = [MERGE_LISTS, REVERSE_LIST, MAX_DEPTH, LRU, MIN_STACK]
