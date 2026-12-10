"""Seed pack F: cyclic linked lists and k-way list merge (uses runner kinds list_node_cycle, list_node_pos, list_node_list)."""
from seedlib import E, LEETCODE, sol
from seed_structs import LIST_NODE_NOTE

CYCLE_NOTE = ("The judge builds the list for you from each test's input <code>{\"list\": [...], \"pos\": i}</code>: it creates one node per value, "
              "links them in order, and if <code>pos</code> is not -1 it makes the last node point back to the node at index <code>pos</code>. "
              "<code>pos</code> is only used to build the input and is <b>not</b> passed to your function; you receive just <code>head</code>.")


# ---------------------------------------------------------------- independent oracles
def walk_first_repeat(inp):
    """Follow 'next' indices from node 0 until an index repeats. Own simulation on an index array (no node objects)."""
    vals, pos = inp["list"], inp["pos"]
    n = len(vals)
    if n == 0:
        return -1
    nxt = [i + 1 for i in range(n)]
    nxt[-1] = pos if 0 <= pos < n else None
    seen, cur = set(), 0
    while cur is not None:
        if cur in seen:
            return cur
        seen.add(cur)
        cur = nxt[cur]
    return -1


def gen_cycle(rng):
    n = rng.choice([0, 1, 1, 2, 3, 4, 5, 6, 8, 10, 15, 25, 40])
    vals = [rng.randint(-8, 8) for _ in range(n)]  # many duplicate values on purpose
    pos = -1 if n == 0 or rng.random() < 0.35 else rng.randint(0, n - 1)
    return [{"list": vals, "pos": pos}]


def edge_cycles():
    big = list(range(2000))
    return [[{"list": [], "pos": -1}], [{"list": [1], "pos": -1}], [{"list": [1], "pos": 0}],
            [{"list": [1, 2], "pos": 0}], [{"list": [1, 2], "pos": 1}], [{"list": [1, 2], "pos": -1}],
            [{"list": [5, 5, 5, 5], "pos": 2}], [{"list": [5, 5, 5, 5], "pos": -1}],
            [{"list": [3, 2, 0, -4], "pos": 1}],
            [{"list": big, "pos": 0}], [{"list": big, "pos": 1999}], [{"list": big, "pos": -1}]]


HAS_CYCLE = dict(
    slug="0141-linked-list-cycle", number=141, title="Linked List Cycle", difficulty="Easy", tags=["hash-table", "linked-list", "two-pointers"],
    url=LEETCODE % "linked-list-cycle", style="solution", function="hasCycle", params=["head"],
    arg_types=["list_node_cycle"],
    desc=["Given the head of a singly linked list, decide whether the list contains a cycle, meaning that following <code>next</code> pointers from the head can lead you back to a node you have already visited. Return <code>True</code> if there is a cycle and <code>False</code> if the list simply ends at <code>None</code>.",
          CYCLE_NOTE],
    examples=[E(args=[{"list": [3, 2, 0, -4], "pos": 1}], expected=True, why="The tail (-4) points back to the node at index 1 (value 2)."),
              E(args=[{"list": [1, 2], "pos": 0}], expected=True, why="The tail points back to the head."),
              E(args=[{"list": [1], "pos": -1}], expected=False, why="A single node with no link back: no cycle.")],
    constraints=["0 <= length of the list <= 10^4", "-10^5 <= Node.val <= 10^5", "pos is -1 or a valid index in the list"],
    hints=["Walking forward forever is a problem if there is a cycle, so you need some way to notice that you are repeating yourself.",
           "Easy way: remember every node you have visited; if you reach one again, there is a cycle. Can you do it without extra memory?",
           "Use two pointers: slow moves 1 step, fast moves 2 steps. If the list ends, fast hits None; if there is a cycle, fast eventually catches up with slow."],
    starter=LIST_NODE_NOTE + "class Solution:\n    def hasCycle(self, head: Optional[ListNode]) -> bool:\n        pass\n",
    edges=edge_cycles(), oracle=lambda inp: walk_first_repeat(inp) != -1, gen=gen_cycle, n_random=22,
    solutions=[
        sol("Visited set", "O(n)", "O(n)",
            "Walk down the list and store each node in a set. If the next node is already in the set, you have looped; if you reach None, there is no cycle.",
            """
class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        seen = set()
        node = head
        while node:
            if node in seen:
                return True
            seen.add(node)
            node = node.next
        return False
"""),
        sol("Slow and fast pointers (Floyd)", "O(n)", "O(1)",
            "Move one pointer one step and another two steps at a time. Inside a cycle the fast pointer gains one step per round on the slow one, so they must meet; without a cycle the fast pointer falls off the end.",
            """
class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
            if slow is fast:
                return True
        return False
"""),
    ])


CYCLE_START = dict(
    slug="0142-linked-list-cycle-ii", number=142, title="Linked List Cycle II", difficulty="Medium", tags=["hash-table", "linked-list", "two-pointers"],
    url=LEETCODE % "linked-list-cycle-ii", style="solution", function="detectCycle", params=["head"],
    arg_types=["list_node_cycle"], return_type="list_node_pos",
    desc=["Given the head of a linked list, return the node where the cycle begins, that is the first node that is reached twice when you follow <code>next</code> pointers from the head. If the list has no cycle, return <code>None</code>. Do not modify the list.",
          CYCLE_NOTE,
          "To judge your answer, the judge converts the node you return into its index in the list it built (or -1 for <code>None</code>) and compares that with the expected index. So the expected output is the index of the cycle's entry node, which always equals <code>pos</code>, and -1 when there is no cycle. You must return the actual node object, not a copy."],
    examples=[E(args=[{"list": [3, 2, 0, -4], "pos": 1}], expected=1, why="The cycle begins at the node with value 2, which is at index 1."),
              E(args=[{"list": [1, 2], "pos": 0}], expected=0, why="The cycle begins at the head."),
              E(args=[{"list": [1], "pos": -1}], expected=-1, why="No cycle, so return None.")],
    constraints=["0 <= length of the list <= 10^4", "-10^5 <= Node.val <= 10^5", "pos is -1 or a valid index in the list"],
    hints=["First solve the yes/no version: either store visited nodes or use a slow and a fast pointer.",
           "With a visited set, the first node you see for the second time is exactly where the cycle begins.",
           "With Floyd: after slow and fast meet, put one pointer back at the head and move both one step at a time. They meet at the cycle's entry. (Distance from head to entry equals distance from the meeting point to entry, going around the loop.)"],
    starter=LIST_NODE_NOTE + "class Solution:\n    def detectCycle(self, head: Optional[ListNode]) -> Optional[ListNode]:\n        pass\n",
    edges=edge_cycles(), oracle=walk_first_repeat, gen=gen_cycle, n_random=22,
    solutions=[
        sol("Visited set", "O(n)", "O(n)",
            "Walk the list storing each node. The first node you reach that is already stored is the start of the cycle; reaching None means there is none.",
            """
class Solution:
    def detectCycle(self, head: Optional[ListNode]) -> Optional[ListNode]:
        seen = set()
        node = head
        while node:
            if node in seen:
                return node
            seen.add(node)
            node = node.next
        return None
"""),
        sol("Floyd's two phases", "O(n)", "O(1)",
            "Phase 1: slow and fast pointers meet inside the cycle if one exists. Phase 2: restart one pointer at the head and advance both one step at a time; the distance from head to entry equals the distance from the meeting point to the entry around the loop, so they meet exactly at the entry.",
            """
class Solution:
    def detectCycle(self, head: Optional[ListNode]) -> Optional[ListNode]:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
            if slow is fast:
                ptr = head
                while ptr is not slow:
                    ptr = ptr.next
                    slow = slow.next
                return ptr
        return None
"""),
    ])


# ---------------------------------------------------------------- 23 Merge k Sorted Lists
def gen_k(rng):
    k = rng.choice([0, 1, 2, 3, 4, 5, 7, 10])
    return [[sorted(rng.randint(-10, 10) for _ in range(rng.choice([0, 0, 1, 2, 3, 5, 8]))) for _ in range(k)]]


def merge_k_oracle(lists):
    """Independent: repeatedly take the smallest front element (plain selection, no sort/heap on the whole pool)."""
    idx = [0] * len(lists)
    out = []
    while True:
        best = None
        for i, l in enumerate(lists):
            if idx[i] < len(l) and (best is None or l[idx[i]] < lists[best][idx[best]]):
                best = i
        if best is None:
            return out
        out.append(lists[best][idx[best]])
        idx[best] += 1


MERGE_K = dict(
    slug="0023-merge-k-sorted-lists", number=23, title="Merge k Sorted Lists", difficulty="Hard", tags=["linked-list", "divide-and-conquer", "heap-priority-queue", "merge-sort"],
    url=LEETCODE % "merge-k-sorted-lists", style="solution", function="mergeKLists", params=["lists"],
    arg_types=["list_node_list"], return_type="list_node",
    desc=["You get an array <code>lists</code> of <code>k</code> linked lists, each already sorted in ascending order. Merge them into a single sorted linked list and return its head. An input list may be empty (<code>None</code>), and <code>lists</code> itself may be empty.",
          "In the examples each list is a Python list; the judge converts every one of them to <code>ListNode</code> objects and passes you a Python list of the heads."],
    examples=[E(args=[[[1, 4, 5], [1, 3, 4], [2, 6]]], expected=[1, 1, 2, 3, 4, 4, 5, 6], why="Merging the three lists gives one sorted list."),
              E(args=[[]], expected=[]),
              E(args=[[[]]], expected=[])],
    constraints=["0 <= k <= 10^4", "0 <= lists[i].length <= 500", "-10^4 <= lists[i][j] <= 10^4", "The total number of nodes is at most 10^4"],
    hints=["Merging two sorted lists is the easy building block. How could you use it repeatedly?",
           "At any moment the next output value is the smallest among the k current front nodes. A min-heap finds it in O(log k).",
           "Alternatively merge the lists in pairs, then pairs of results, like merge sort: only log k rounds, each touching every node once."],
    starter=LIST_NODE_NOTE + "class Solution:\n    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:\n        pass\n",
    edges=[[[]], [[[]]], [[[], []]], [[[1]]], [[[], [1]]], [[[1, 1], [1, 1], [1]]], [[[-3, -1], [-2], [0, 5, 9]]],
           [[[i] for i in range(40, 0, -1)]], [[list(range(0, 300, 3)), list(range(1, 300, 3)), list(range(2, 300, 3))]]],
    oracle=merge_k_oracle, gen=gen_k, n_random=22,
    solutions=[
        sol("Min-heap of list fronts", "O(N log k)", "O(k)",
            "Push the head of every non-empty list into a min-heap (with the list index as a tie-breaker, since nodes cannot be compared). Pop the smallest, append it to the result, and push its next node.",
            """
import heapq

class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        heap = [(node.val, i, node) for i, node in enumerate(lists) if node]
        heapq.heapify(heap)
        dummy = tail = ListNode(0)
        while heap:
            _, i, node = heapq.heappop(heap)
            tail.next = node
            tail = node
            if node.next:
                heapq.heappush(heap, (node.next.val, i, node.next))
        return dummy.next
"""),
        sol("Divide and conquer (pairwise merge)", "O(N log k)", "O(log k)",
            "Merge lists two at a time using the standard two-list merge, then merge the results again, halving the number of lists each round, like merge sort.",
            """
class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        def merge2(a, b):
            dummy = tail = ListNode(0)
            while a and b:
                if a.val <= b.val:
                    tail.next, a = a, a.next
                else:
                    tail.next, b = b, b.next
                tail = tail.next
            tail.next = a or b
            return dummy.next

        def solve(lo, hi):
            if lo > hi:
                return None
            if lo == hi:
                return lists[lo]
            mid = (lo + hi) // 2
            return merge2(solve(lo, mid), solve(mid + 1, hi))

        return solve(0, len(lists) - 1)
"""),
    ])


PROBLEMS = [HAS_CYCLE, CYCLE_START, MERGE_K]

if __name__ == "__main__":
    from seedlib import write_problem
    for p in PROBLEMS:
        print(p["slug"], write_problem(p), "tests")
