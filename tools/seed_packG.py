"""Seed pack G: deep-copy problems (runner kinds graph_node and random_list; the judge provides class Node)."""
from seedlib import E, LEETCODE, sol

GRAPH_NOTE = ("The starter's <code>Node</code> class is provided by the judge. Each test gives the graph as an adjacency list: entry <code>i</code> lists the values of the neighbours of the node whose value is <code>i + 1</code> "
              "(values are 1..n). The judge builds the nodes and passes you the node with value 1 (or <code>None</code> for an empty graph). "
              "It converts the graph you return back to an adjacency list; if you return the original nodes instead of copies, the test fails.")
RANDOM_NOTE = ("The judge gives each list as <code>[[val, random_index], ...]</code>, where <code>random_index</code> is the position of the node that the random pointer targets, or <code>null</code>. "
               "It builds the nodes and passes you the head. The list you return is converted back to the same form; if it reuses any original node, the test fails.")


# ---------------------------------------------------------------- generators / oracles
def gen_graph(rng):
    n = rng.choice([1, 1, 2, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 30])
    adj = [set() for _ in range(n)]
    for v in range(1, n):  # random spanning tree keeps the graph connected
        u = rng.randrange(v)
        adj[u].add(v + 1)
        adj[v].add(u + 1)
    for _ in range(rng.randint(0, n)):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            adj[a].add(b + 1)
            adj[b].add(a + 1)
    return [[sorted(s) for s in adj]]


def graph_oracle(adj):
    """A faithful copy has exactly the same adjacency lists (neighbours reported in sorted order)."""
    return [sorted(x) for x in adj]


def complete(n):
    return [[j for j in range(1, n + 1) if j != i] for i in range(1, n + 1)]


def edge_graphs():
    path = lambda n: [[j for j in (i - 1, i + 1) if 1 <= j <= n] for i in range(1, n + 1)]
    ring = lambda n: [sorted({(i - 2) % n + 1, i % n + 1}) for i in range(1, n + 1)]
    star = [list(range(2, 9))] + [[1] for _ in range(7)]
    return [[[]], [[[]]], [[[2], [1]]], [[[2, 4], [1, 3], [2, 4], [1, 3]]], [path(6)], [ring(7)], [complete(5)], [star],
            [path(300)], [ring(250)]]


def gen_random(rng):
    n = rng.choice([0, 1, 1, 2, 3, 4, 5, 6, 8, 10, 15, 25, 40])
    return [[[rng.randint(-10, 10), None if rng.random() < 0.3 else rng.randrange(n)] for _ in range(n)]]


def random_oracle(items):
    return [[v, r] for v, r in items]


def edge_randoms():
    return [[[]], [[[7, None]]], [[[7, 0]]], [[[1, 1], [2, 0]]], [[[5, None], [5, None], [5, None]]],
            [[[3, 2], [3, 2], [3, 2]]], [[[1, 0], [2, 1], [3, 2], [4, 3]]], [[[1, 3], [2, None], [3, 0], [4, 1]]],
            [[[i, (i * 7) % 500] for i in range(500)]], [[[i, None] for i in range(400)]]]


CLONE = dict(
    slug="0133-clone-graph", number=133, title="Clone Graph", difficulty="Medium", tags=["hash-table", "depth-first-search", "breadth-first-search", "graph"],
    url=LEETCODE % "clone-graph", style="solution", function="cloneGraph", params=["node"],
    arg_types=["graph_node"], return_type="graph_node",
    desc=["You are given one node of a connected, undirected graph. Every node holds an integer <code>val</code> and a list <code>neighbors</code> of the nodes it is connected to. Build a deep copy of the whole graph: new nodes with the same values and the same connections, sharing no node with the original. Return the copy of the node you were given.",
          GRAPH_NOTE],
    examples=[E(args=[[[2, 4], [1, 3], [2, 4], [1, 3]]], expected=[[2, 4], [1, 3], [2, 4], [1, 3]], why="Four nodes arranged in a square; the copy has the same square shape."),
              E(args=[[[]]], expected=[[]], why="A single node with no neighbours."),
              E(args=[[]], expected=[], why="An empty graph: node is None, so return None.")],
    constraints=["0 <= number of nodes <= 100", "1 <= Node.val <= 100, and Node.val is unique (node i has value i)", "No repeated edges and no self-loops", "The graph is connected, so every node is reachable from the given node"],
    hints=["Walking the graph with DFS or BFS is easy; the trouble is cycles. Without care you would copy the same node forever.",
           "Keep a dictionary from each original node to its copy. When you meet a node, check the dictionary first; if a copy already exists, reuse it.",
           "Create the copy of a node, store it in the dictionary right away (before visiting neighbours), then fill its neighbors list with the copies of the original neighbours."],
    starter="# Definition for a Node (provided by the judge):\n# class Node:\n#     def __init__(self, val=0, neighbors=None):\n#         self.val = val\n#         self.neighbors = neighbors if neighbors is not None else []\n\nclass Solution:\n    def cloneGraph(self, node: Optional['Node']) -> Optional['Node']:\n        pass\n",
    edges=edge_graphs(), oracle=graph_oracle, gen=gen_graph, n_random=22,
    solutions=[
        sol("DFS with a dictionary", "O(V + E)", "O(V)",
            "Map every original node to its copy. The recursive helper returns the existing copy if there is one; otherwise it creates the copy, records it, and fills in the copies of the neighbours.",
            """
class Solution:
    def cloneGraph(self, node):
        if node is None:
            return None
        copies = {}

        def dfs(cur):
            if cur in copies:
                return copies[cur]
            twin = Node(cur.val)
            copies[cur] = twin
            for nb in cur.neighbors:
                twin.neighbors.append(dfs(nb))
            return twin

        return dfs(node)
"""),
        sol("BFS with a dictionary", "O(V + E)", "O(V)",
            "Same idea without recursion: copy the start node, put the original in a queue, and for each node taken from the queue make sure each neighbour has a copy (queueing it if new), then link the copies.",
            """
from collections import deque

class Solution:
    def cloneGraph(self, node):
        if node is None:
            return None
        copies = {node: Node(node.val)}
        queue = deque([node])
        while queue:
            cur = queue.popleft()
            for nb in cur.neighbors:
                if nb not in copies:
                    copies[nb] = Node(nb.val)
                    queue.append(nb)
                copies[cur].neighbors.append(copies[nb])
        return copies[node]
"""),
    ])

COPY_RANDOM = dict(
    slug="0138-copy-list-with-random-pointer", number=138, title="Copy List with Random Pointer", difficulty="Medium", tags=["hash-table", "linked-list"],
    url=LEETCODE % "copy-list-with-random-pointer", style="solution", function="copyRandomList", params=["head"],
    arg_types=["random_list"], return_type="random_list",
    desc=["A linked list has nodes with a <code>val</code>, a <code>next</code> pointer, and an extra <code>random</code> pointer that may point to any node in the list or to <code>None</code>. Build a deep copy: brand new nodes with the same values, where each new node's <code>next</code> and <code>random</code> point to new nodes only, never to the original ones. Return the head of the copy.",
          RANDOM_NOTE],
    examples=[E(args=[[[7, None], [13, 0], [11, 4], [10, 2], [1, 0]]], expected=[[7, None], [13, 0], [11, 4], [10, 2], [1, 0]], why="The second node's random pointer goes back to the head (index 0); the third node's points to the last node (index 4)."),
              E(args=[[[1, 1], [2, 1]]], expected=[[1, 1], [2, 1]], why="Both random pointers target the second node."),
              E(args=[[[3, None], [3, 0], [3, None]]], expected=[[3, None], [3, 0], [3, None]], why="Equal values do not mean the same node; the copy must keep the exact pointer structure.")],
    constraints=["0 <= length of the list <= 1000", "-10^4 <= Node.val <= 10^4", "random is None or points to a node of the list"],
    hints=["Copying the values and next pointers is a simple walk. The random pointers are the hard part: they refer to nodes that may not have a copy yet.",
           "Do two passes with a dictionary: first create a copy of every node (original to copy), then walk again and set next and random using the dictionary.",
           "To avoid the dictionary, weave each copy right after its original (A, A', B, B', ...). Then copy.random = original.random.next, and finally unweave the two lists."],
    starter="# Definition for a Node (provided by the judge):\n# class Node:\n#     def __init__(self, val=0, next=None, random=None):\n#         self.val = val\n#         self.next = next\n#         self.random = random\n\nclass Solution:\n    def copyRandomList(self, head: Optional['Node']) -> Optional['Node']:\n        pass\n",
    edges=edge_randoms(), oracle=random_oracle, gen=gen_random, n_random=22,
    solutions=[
        sol("Two passes with a dictionary", "O(n)", "O(n)",
            "Pass 1 creates a copy of every node and stores original-to-copy in a dictionary. Pass 2 sets each copy's next and random by looking up the targets in the dictionary (None maps to None).",
            """
class Solution:
    def copyRandomList(self, head):
        copies = {None: None}
        cur = head
        while cur:
            copies[cur] = Node(cur.val)
            cur = cur.next
        cur = head
        while cur:
            copies[cur].next = copies[cur.next]
            copies[cur].random = copies[cur.random]
            cur = cur.next
        return copies[head]
"""),
        sol("Interleave copies in place", "O(n)", "O(1) extra", 
            "Insert each copy right after its original. Then every copy's random is original.random.next (the copy of the random target). Finally split the woven list into the original and the copy lists, restoring the original.",
            """
class Solution:
    def copyRandomList(self, head):
        if head is None:
            return None
        cur = head
        while cur:
            twin = Node(cur.val)
            twin.next = cur.next
            cur.next = twin
            cur = twin.next
        cur = head
        while cur:
            if cur.random:
                cur.next.random = cur.random.next
            cur = cur.next.next
        new_head = head.next
        cur = head
        while cur:
            twin = cur.next
            cur.next = twin.next
            twin.next = twin.next.next if twin.next else None
            cur = cur.next
        return new_head
"""),
    ])

PROBLEMS = [CLONE, COPY_RANDOM]

if __name__ == "__main__":
    from seedlib import write_problem
    for p in PROBLEMS:
        print(p["slug"], write_problem(p), "tests")
