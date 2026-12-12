"""Seed pack H1: graph problems (bipartite, union-find, MST, shortest paths, topological order, 0-1 BFS, bridges)."""
import heapq
import itertools
import random
from collections import deque

from seedlib import E, LEETCODE, sol

MOD = 10 ** 9 + 7


def mk(num, kebab, title, diff, tags, fn, params, sig, **kw):
    spec = dict(slug="%04d-%s" % (num, kebab), number=num, title=title, difficulty=diff, tags=tags,
                url=LEETCODE % kebab, style="solution", function=fn, params=params,
                starter="class Solution:\n    def %s(self, %s:\n        pass\n" % (fn, sig))
    spec.update(kw)
    return spec


def sym_graph(rng, n, p, bip=None):
    """Random undirected graph as an adjacency list. bip=True forces a bipartite graph."""
    side = [rng.randint(0, 1) for _ in range(n)]
    adj = [[] for _ in range(n)]
    for a in range(n):
        for b in range(a + 1, n):
            if bip and side[a] == side[b]:
                continue
            if rng.random() < p:
                adj[a].append(b)
                adj[b].append(a)
    return adj


def two_colorable_brute(n, edges):
    for col in itertools.product((0, 1), repeat=n):
        if all(col[a] != col[b] for a, b in edges):
            return True
    return False


def bipartite_graph_edges(adj):
    return [(a, b) for a in range(len(adj)) for b in adj[a] if a < b]


# ------------------------------------------------------------ 785 Is Graph Bipartite?
def o785(graph):
    return two_colorable_brute(len(graph), bipartite_graph_edges(graph))


def g785(rng):
    n = rng.randint(1, 9)
    bip = rng.random() < 0.35
    return [sym_graph(rng, n, rng.choice([0.2, 0.4]) if bip else rng.choice([0.4, 0.6, 0.8]), bip=bip)]


P785 = mk(785, "is-graph-bipartite", "Is Graph Bipartite?", "Medium", ["graph", "bfs", "dfs", "union-find"],
          "isBipartite", ["graph"], "graph: list[list[int]]) -> bool",
          desc=["An undirected graph has <code>n</code> nodes numbered <code>0</code> to <code>n - 1</code>. It is given as an adjacency list: <code>graph[i]</code> holds the nodes joined to node <code>i</code>. There are no self-loops, no repeated neighbours, and edges are symmetric (if <code>b</code> is in <code>graph[a]</code> then <code>a</code> is in <code>graph[b]</code>). The graph may be split into several disconnected parts.",
                "Return <code>True</code> if the nodes can be divided into two groups so that every edge connects a node of one group to a node of the other, otherwise return <code>False</code>."],
          examples=[E(args=[[[1, 2, 3], [0, 2], [0, 1, 3], [0, 2]]], expected=False, why="Nodes 0, 1, 2 form a triangle; a triangle cannot be split into two groups without an edge inside one group."),
                    E(args=[[[1, 3], [0, 2], [1, 3], [0, 2]]], expected=True, why="Groups {0, 2} and {1, 3} work.")],
          constraints=["1 <= n <= 100", "0 <= graph[i][j] < n", "graph[i] has no i and no duplicates", "The adjacency list is symmetric"],
          hints=["Think of colouring every node with one of two colours so that neighbours always differ.",
                 "Start at an uncoloured node, give it colour 0, and colour its neighbours with the opposite colour while you traverse. Repeat for every component.",
                 "If you ever meet a neighbour that already has the same colour as the current node, the answer is False."],
          edges=[[[[]]], [[[], []]], [[[1], [0]]], [[[1, 2], [0, 2], [0, 1]]], [[[1, 4], [0, 2], [1, 3], [2, 4], [3, 0]]], [[[1], [0], [3], [2], []]],
                 [[[1, 2, 3, 4], [0], [0], [0], [0]]], [[[1, 3], [0, 2], [1, 3], [0, 2, 4], [3]]]],
          oracle=o785, gen=g785, n_random=24,
          solutions=[
              sol("BFS two-colouring", "O(n + e)", "O(n)", "Colour each unvisited node, then spread colours through a queue giving each neighbour the opposite colour. A clash means an odd cycle exists.",
                  """
from collections import deque


class Solution:
    def isBipartite(self, graph: list[list[int]]) -> bool:
        color = [-1] * len(graph)
        for s in range(len(graph)):
            if color[s] != -1:
                continue
            color[s] = 0
            q = deque([s])
            while q:
                u = q.popleft()
                for v in graph[u]:
                    if color[v] == -1:
                        color[v] = 1 - color[u]
                        q.append(v)
                    elif color[v] == color[u]:
                        return False
        return True
"""),
              sol("Union-find", "O(n + e) * alpha", "O(n)", "All neighbours of a node must be in the same group, so union them together. If a node ever ends up in the same group as one of its own neighbours, the graph is not bipartite.",
                  """
class Solution:
    def isBipartite(self, graph: list[list[int]]) -> bool:
        parent = list(range(len(graph)))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for u, nbrs in enumerate(graph):
            for v in nbrs:
                if find(u) == find(v):
                    return False
                parent[find(v)] = find(nbrs[0])
        return True
"""),
          ])


# ------------------------------------------------------------ 886 Possible Bipartition
def o886(n, dislikes):
    return two_colorable_brute(n, [(a - 1, b - 1) for a, b in dislikes])


def g886(rng):
    n = rng.randint(1, 9)
    pairs = [[a, b] for a in range(1, n + 1) for b in range(a + 1, n + 1)]
    k = rng.randint(0, min(len(pairs), 2 * n))
    if rng.random() < 0.4:  # a guaranteed-bipartite instance
        side = [rng.randint(0, 1) for _ in range(n + 1)]
        pairs = [p for p in pairs if side[p[0]] != side[p[1]]]
        k = rng.randint(0, len(pairs))
    return [n, rng.sample(pairs, k)]


P886 = mk(886, "possible-bipartition", "Possible Bipartition", "Medium", ["graph", "dfs", "bfs", "union-find"],
          "possibleBipartition", ["n", "dislikes"], "n: int, dislikes: list[list[int]]) -> bool",
          desc=["A group of <code>n</code> people, numbered <code>1</code> to <code>n</code>, must be split into two teams (a team may be empty). Some pairs of people refuse to be on the same team: <code>dislikes[i] = [a, b]</code> means <code>a</code> and <code>b</code> cannot share a team.",
                "Return <code>True</code> if a valid split exists, otherwise <code>False</code>."],
          examples=[E(args=[4, [[1, 2], [1, 3], [2, 4]]], expected=True, why="Teams {1, 4} and {2, 3} separate every disliking pair."),
                    E(args=[3, [[1, 2], [1, 3], [2, 3]]], expected=False, why="Three people who all dislike each other cannot fit in two teams.")],
          constraints=["1 <= n <= 2000", "0 <= dislikes.length <= 10^4", "1 <= a < b <= n", "All pairs are distinct"],
          hints=["Every dislike is an edge; you are asking whether this graph can be coloured with two colours.",
                 "Build an adjacency list, then colour each component with a DFS or BFS, giving neighbours the opposite colour.",
                 "A conflict (a neighbour already holding your colour) means the answer is False. People with no dislikes never cause a conflict."],
          edges=[[1, []], [2, [[1, 2]]], [3, [[1, 2], [2, 3], [1, 3]]], [5, [[1, 2], [3, 4], [4, 5], [3, 5]]], [6, [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [1, 6]]],
                 [5, [[1, 2], [1, 3], [1, 4], [1, 5]]]],
          oracle=o886, gen=g886, n_random=24,
          solutions=[
              sol("DFS colouring", "O(n + e)", "O(n + e)", "Treat dislikes as edges, then try to colour each component with two colours using DFS; a clash proves the split is impossible.",
                  """
class Solution:
    def possibleBipartition(self, n: int, dislikes: list[list[int]]) -> bool:
        adj = [[] for _ in range(n + 1)]
        for a, b in dislikes:
            adj[a].append(b)
            adj[b].append(a)
        color = [0] * (n + 1)
        for s in range(1, n + 1):
            if color[s]:
                continue
            color[s] = 1
            stack = [s]
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if color[v] == color[u]:
                        return False
                    if not color[v]:
                        color[v] = -color[u]
                        stack.append(v)
        return True
"""),
              sol("Union-find with an enemy slot", "O(n + e) * alpha", "O(n)", "For each person remember one 'enemy'. Everyone a person dislikes must end up on the same team (the opposite one), so union all of a person's enemies together; if a person is united with one of their own enemies, fail.",
                  """
class Solution:
    def possibleBipartition(self, n: int, dislikes: list[list[int]]) -> bool:
        parent = list(range(n + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        enemy = [0] * (n + 1)
        for a, b in dislikes:
            for x, y in ((a, b), (b, a)):
                if enemy[x]:
                    parent[find(enemy[x])] = find(y)
                else:
                    enemy[x] = y
            if find(a) == find(b):
                return False
        return True
"""),
          ])


# ------------------------------------------------------------ 721 Accounts Merge
def o721(accounts):
    groups = [(a[0], set(a[1:])) for a in accounts]
    changed = True
    while changed:
        changed = False
        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                if groups[i][1] & groups[j][1]:
                    groups[i] = (groups[i][0], groups[i][1] | groups[j][1])
                    del groups[j]
                    changed = True
                    break
            if changed:
                break
    return [[name] + sorted(em) for name, em in groups]


def g721(rng):
    people = [(rng.choice(["Ann", "Bo", "Cy", "Di"]), ["%s%d@m.com" % (chr(97 + p), k) for k in range(rng.randint(1, 4))]) for p in range(rng.randint(1, 4))]
    accounts = []
    for _ in range(rng.randint(1, 7)):
        name, pool = rng.choice(people)
        accounts.append([name] + rng.sample(pool, rng.randint(1, len(pool))))
    return [accounts]


P721 = mk(721, "accounts-merge", "Accounts Merge", "Medium", ["union-find", "hash-table", "string", "graph"],
          "accountsMerge", ["accounts"], "accounts: list[list[str]]) -> list[list[str]]", compare="unordered",
          desc=["Each entry of <code>accounts</code> is a list whose first item is a person's name and whose remaining items are email addresses of that account. Two accounts belong to the same person if they share at least one email address, directly or through a chain of other accounts. Different people may have the same name, but accounts that share no emails (even transitively) are different people.",
                "Merge the accounts. Return a list in which each entry starts with the name followed by all distinct emails of that merged account <b>sorted in ascending order</b>. The merged accounts may be returned in any order."],
          examples=[E(args=[[["Ann", "a1@m.com", "a2@m.com"], ["Bo", "b1@m.com"], ["Ann", "a2@m.com", "a3@m.com"]]],
                      expected=[["Ann", "a1@m.com", "a2@m.com", "a3@m.com"], ["Bo", "b1@m.com"]], why="The two Ann accounts share a2@m.com, so they merge."),
                    E(args=[[["Cy", "x@m.com"], ["Cy", "y@m.com"]]], expected=[["Cy", "x@m.com"], ["Cy", "y@m.com"]], why="No shared email, so these are two different people who happen to have the same name.")],
          constraints=["1 <= accounts.length <= 1000", "2 <= accounts[i].length <= 10", "Accounts that share an email have the same name"],
          hints=["Emails are the glue: any two accounts that mention the same email are the same person.",
                 "Give each account an index and use union-find (or a graph search) to join accounts through shared emails, remembering which account first claimed each email.",
                 "After the unions, bucket all emails by the root of their account, sort each bucket and put the name in front."],
          edges=[[[["A", "a@x"]]], [[["A", "a@x"], ["A", "a@x"]]], [[["A", "a@x", "b@x"], ["B", "c@x"], ["A", "b@x", "d@x"], ["A", "e@x"], ["A", "d@x", "e@x"]]],
                 [[["Z", "m@x", "m@x"]]]],
          oracle=o721, gen=g721, n_random=24,
          solutions=[
              sol("Union-find over accounts", "O(N log N)", "O(N)", "Walk the accounts and the first account index that owns each email is remembered. When an email is seen again, union the two account indices. Finally gather emails per root, sort and prepend the name.",
                  """
class Solution:
    def accountsMerge(self, accounts: list[list[str]]) -> list[list[str]]:
        parent = list(range(len(accounts)))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        owner = {}
        for i, acc in enumerate(accounts):
            for email in acc[1:]:
                if email in owner:
                    parent[find(i)] = find(owner[email])
                else:
                    owner[email] = i
        groups = {}
        for email, i in owner.items():
            groups.setdefault(find(i), []).append(email)
        return [[accounts[r][0]] + sorted(em) for r, em in groups.items()]
"""),
              sol("Graph search over emails", "O(N log N)", "O(N)", "Connect the first email of an account to all its other emails. Each connected component of emails is one person; run DFS on each component and sort what you find.",
                  """
class Solution:
    def accountsMerge(self, accounts: list[list[str]]) -> list[list[str]]:
        adj, name = {}, {}
        for acc in accounts:
            first = acc[1]
            for email in acc[1:]:
                adj.setdefault(email, set()).add(first)
                adj.setdefault(first, set()).add(email)
                name[email] = acc[0]
        seen, result = set(), []
        for email in adj:
            if email in seen:
                continue
            seen.add(email)
            stack, comp = [email], []
            while stack:
                u = stack.pop()
                comp.append(u)
                for v in adj[u]:
                    if v not in seen:
                        seen.add(v)
                        stack.append(v)
            result.append([name[email]] + sorted(comp))
        return result
"""),
          ])


# ------------------------------------------------------------ 990 Satisfiability of Equality Equations
def o990(equations):
    letters = sorted({c for e in equations for c in (e[0], e[3])})
    for vals in itertools.product(range(len(letters)), repeat=len(letters)):
        d = dict(zip(letters, vals))
        if all((d[e[0]] == d[e[3]]) == (e[1] == "=") for e in equations):
            return True
    return False


def g990(rng):
    L = "abcdef"[:rng.randint(2, 5)]
    return [[rng.choice(L) + rng.choice(["==", "==", "!="]) + rng.choice(L) for _ in range(rng.randint(1, 7))]]


P990 = mk(990, "satisfiability-of-equality-equations", "Satisfiability of Equality Equations", "Medium", ["union-find", "graph", "string"],
          "equationsPossible", ["equations"], "equations: list[str]) -> bool",
          desc=["You get a list of strings, each exactly four characters long and shaped like <code>\"a==b\"</code> or <code>\"a!=b\"</code>, where <code>a</code> and <code>b</code> are lowercase letters (possibly the same letter). Each letter stands for an unknown integer.",
                "Return <code>True</code> if integers can be assigned to the letters so that every equation holds. <code>==</code> means the two values are equal, <code>!=</code> means they differ."],
          examples=[E(args=[["a==b", "b!=a"]], expected=False, why="The first equation makes a and b equal, the second says they differ."),
                    E(args=[["a==b", "b==c", "a==c"]], expected=True),
                    E(args=[["a==b", "b!=c", "c==a"]], expected=False, why="a == b and c == a force b == c.")],
          constraints=["1 <= equations.length <= 500", "equations[i].length == 4", "equations[i][1] is '=' or '!' and equations[i][2] is '='", "equations[i][0] and equations[i][3] are lowercase letters"],
          hints=["Equalities are transitive, so letters that are linked by == form groups.",
                 "First process all == equations with union-find. Only then look at the != equations.",
                 "A != equation is impossible exactly when both its letters ended up in the same group (this includes a!=a)."],
          edges=[[["a!=a"]], [["a==a"]], [["a==b", "b==c", "c!=a"]], [["a!=b", "b!=c", "c!=a"]], [["a==b", "c==d", "b!=c"]], [["a!=b", "a==b"]], [["a==b", "b==c", "c==d", "d==e", "e!=a"]]],
          oracle=o990, gen=g990, n_random=26,
          solutions=[
              sol("Union-find in two passes", "O(n * alpha)", "O(1)", "Union the two letters of every == equation. Then each != equation must connect two letters with different roots.",
                  """
class Solution:
    def equationsPossible(self, equations: list[str]) -> bool:
        parent = list(range(26))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for e in equations:
            if e[1] == '=':
                parent[find(ord(e[0]) - 97)] = find(ord(e[3]) - 97)
        return all(find(ord(e[0]) - 97) != find(ord(e[3]) - 97) for e in equations if e[1] == '!')
"""),
              sol("Graph components by DFS", "O(n + 26)", "O(1)", "Build a graph from the == equations, label each letter with a component id by DFS, then check that no != equation lies inside one component.",
                  """
class Solution:
    def equationsPossible(self, equations: list[str]) -> bool:
        adj = {c: [] for c in 'abcdefghijklmnopqrstuvwxyz'}
        for e in equations:
            if e[1] == '=':
                adj[e[0]].append(e[3])
                adj[e[3]].append(e[0])
        comp = {}
        for c in adj:
            if c in comp:
                continue
            comp[c] = c
            stack = [c]
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if v not in comp:
                        comp[v] = c
                        stack.append(v)
        return all(comp[e[0]] != comp[e[3]] for e in equations if e[1] == '!')
"""),
          ])


# ------------------------------------------------------------ 1135 Connecting Cities With Minimum Cost
def connected(n, edges):
    seen, stack = {1}, [1]
    while stack:
        u = stack.pop()
        for a, b in edges:
            for x, y in ((a, b), (b, a)):
                if x == u and y not in seen:
                    seen.add(y)
                    stack.append(y)
    return len(seen) == n


def o1135(n, connections):
    best = -1
    m = len(connections)
    for mask in range(1 << m):
        chosen = [connections[i] for i in range(m) if mask >> i & 1]
        if connected(n, [(a, b) for a, b, _ in chosen]):
            c = sum(w for _, _, w in chosen)
            if best == -1 or c < best:
                best = c
    return best


def g1135(rng):
    n = rng.randint(1, 6)
    pairs = [(a, b) for a in range(1, n + 1) for b in range(a + 1, n + 1)]
    es = rng.sample(pairs, rng.randint(0, min(len(pairs), 10)))
    return [n, [[a, b, rng.randint(1, 9)] for a, b in es]]


P1135 = mk(1135, "connecting-cities-with-minimum-cost", "Connecting Cities With Minimum Cost", "Medium", ["graph", "union-find", "minimum-spanning-tree", "heap-priority-queue"],
           "minimumCost", ["n", "connections"], "n: int, connections: list[list[int]]) -> int",
           desc=["There are <code>n</code> cities labelled <code>1</code> to <code>n</code>. Each entry <code>connections[i] = [x, y, cost]</code> says a road between cities <code>x</code> and <code>y</code> can be built for <code>cost</code>.",
                 "Return the smallest total cost of roads that makes every city reachable from every other city, or <code>-1</code> if that is impossible."],
           examples=[E(args=[3, [[1, 2, 5], [1, 3, 6], [2, 3, 1]]], expected=6, why="Build roads 2-3 (cost 1) and 1-2 (cost 5)."),
                     E(args=[4, [[1, 2, 3], [3, 4, 4]]], expected=-1, why="Cities {1, 2} and {3, 4} can never be joined.")],
           constraints=["1 <= n <= 10^4", "0 <= connections.length <= 10^4", "1 <= x, y <= n, x != y", "1 <= cost <= 10^5"],
           hints=["You want a minimum spanning tree: n - 1 roads that connect everything with the least total cost.",
                  "Kruskal: sort the roads by cost and add a road only when its two cities are not already connected (union-find).",
                  "If you could add fewer than n - 1 roads, the cities cannot all be connected, so return -1."],
           edges=[[1, []], [2, []], [2, [[1, 2, 7]]], [3, [[1, 2, 1], [2, 3, 1], [1, 3, 1]]], [4, [[1, 2, 5], [1, 2, 2], [2, 3, 4], [3, 4, 1], [1, 4, 9]]], [3, [[1, 2, 4]]]],
           oracle=o1135, gen=g1135, n_random=24,
           solutions=[
               sol("Kruskal", "O(E log E)", "O(n)", "Process roads from cheapest to most expensive, keeping a road when it joins two different components. Stop after n - 1 roads.",
                   """
class Solution:
    def minimumCost(self, n: int, connections: list[list[int]]) -> int:
        parent = list(range(n + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        total = used = 0
        for x, y, c in sorted(connections, key=lambda e: e[2]):
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[rx] = ry
                total += c
                used += 1
        return total if used == n - 1 else -1
"""),
               sol("Prim with a heap", "O(E log E)", "O(n + E)", "Grow a tree from city 1, repeatedly taking the cheapest road that leaves the tree.",
                   """
import heapq


class Solution:
    def minimumCost(self, n: int, connections: list[list[int]]) -> int:
        adj = [[] for _ in range(n + 1)]
        for x, y, c in connections:
            adj[x].append((c, y))
            adj[y].append((c, x))
        seen, heap, total = set(), [(0, 1)], 0
        while heap and len(seen) < n:
            c, u = heapq.heappop(heap)
            if u in seen:
                continue
            seen.add(u)
            total += c
            for item in adj[u]:
                if item[1] not in seen:
                    heapq.heappush(heap, item)
        return total if len(seen) == n else -1
"""),
           ])


# ------------------------------------------------------------ 1168 Optimize Water Distribution in a Village
def o1168(n, wells, pipes):
    edges = [(0, i + 1, w) for i, w in enumerate(wells)] + [(a, b, c) for a, b, c in pipes]
    best = None
    for mask in range(1 << len(edges)):
        chosen = [e for i, e in enumerate(edges) if mask >> i & 1]
        seen, stack = {0}, [0]
        while stack:
            u = stack.pop()
            for a, b, _ in chosen:
                for x, y in ((a, b), (b, a)):
                    if x == u and y not in seen:
                        seen.add(y)
                        stack.append(y)
        if len(seen) == n + 1:
            c = sum(e[2] for e in chosen)
            if best is None or c < best:
                best = c
    return best


def g1168(rng):
    n = rng.randint(1, 5)
    pairs = [(a, b) for a in range(1, n + 1) for b in range(a + 1, n + 1)]
    ps = rng.sample(pairs, rng.randint(0, min(len(pairs), 8 - n)))
    return [n, [rng.randint(1, 9) for _ in range(n)], [[a, b, rng.randint(1, 9)] for a, b in ps]]


P1168 = mk(1168, "optimize-water-distribution-in-a-village", "Optimize Water Distribution in a Village", "Hard", ["graph", "union-find", "minimum-spanning-tree"],
           "minCostToSupplyWater", ["n", "wells", "pipes"], "n: int, wells: list[int], pipes: list[list[int]]) -> int",
           desc=["A village has <code>n</code> houses numbered <code>1</code> to <code>n</code>. Each house can get water in one of two ways: dig its own well, which costs <code>wells[i - 1]</code> for house <code>i</code>, or be connected by pipes to a house that has water. <code>pipes[j] = [a, b, cost]</code> lets you lay a two-way pipe between houses <code>a</code> and <code>b</code> for <code>cost</code>.",
                 "Return the minimum total cost to give every house water."],
           examples=[E(args=[3, [1, 2, 2], [[1, 2, 1], [2, 3, 1]]], expected=3, why="Dig one well at house 1 (cost 1), then pipe 1-2 and 2-3 (cost 1 each)."),
                     E(args=[2, [1, 1], [[1, 2, 1]]], expected=2, why="Either two wells, or one well plus the pipe, both cost 2.")],
           constraints=["1 <= n <= 10^4", "wells.length == n", "0 <= wells[i] <= 10^5", "1 <= pipes.length <= 10^4", "1 <= a, b <= n, a != b", "0 <= cost <= 10^5"],
           hints=["Imagine an extra node 0 that stands for 'the water source'. Digging a well at house i is the same as an edge 0 - i with cost wells[i - 1].",
                  "After adding those edges, every house must be connected to node 0 through some path: that is a minimum spanning tree problem.",
                  "Run Kruskal or Prim on the n + 1 nodes with pipe edges and well edges together."],
           edges=[[1, [5], []], [2, [3, 4], [[1, 2, 2]]], [3, [5, 5, 5], [[1, 2, 1], [2, 3, 1], [1, 3, 1]]], [3, [0, 0, 0], [[1, 2, 5]]], [4, [9, 9, 9, 1], [[1, 2, 1], [2, 3, 1], [3, 4, 1]]]],
           oracle=o1168, gen=g1168, n_random=24,
           solutions=[
               sol("Kruskal with a virtual source", "O((n + m) log(n + m))", "O(n + m)", "Add an edge from a virtual node 0 to every house with the cost of its well, then run Kruskal on all edges.",
                   """
class Solution:
    def minCostToSupplyWater(self, n: int, wells: list[int], pipes: list[list[int]]) -> int:
        edges = [(c, 0, i + 1) for i, c in enumerate(wells)] + [(c, a, b) for a, b, c in pipes]
        edges.sort()
        parent = list(range(n + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        total = 0
        for c, a, b in edges:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                total += c
        return total
"""),
               sol("Prim from the source", "O((n + m) log(n + m))", "O(n + m)", "Start from the virtual source and always buy the cheapest edge that reaches a new house, using a heap.",
                   """
import heapq


class Solution:
    def minCostToSupplyWater(self, n: int, wells: list[int], pipes: list[list[int]]) -> int:
        adj = [[] for _ in range(n + 1)]
        for i, c in enumerate(wells):
            adj[0].append((c, i + 1))
            adj[i + 1].append((c, 0))
        for a, b, c in pipes:
            adj[a].append((c, b))
            adj[b].append((c, a))
        seen, heap, total = set(), [(0, 0)], 0
        while heap and len(seen) <= n:
            c, u = heapq.heappop(heap)
            if u in seen:
                continue
            seen.add(u)
            total += c
            for item in adj[u]:
                if item[1] not in seen:
                    heapq.heappush(heap, item)
        return total
"""),
           ])


# ------------------------------------------------------------ 1319 Number of Operations to Make Network Connected
def _reach(start, edges):
    seen, stack = {start}, [start]
    while stack:
        u = stack.pop()
        for a, b in edges:
            for x, y in ((a, b), (b, a)):
                if x == u and y not in seen:
                    seen.add(y)
                    stack.append(y)
    return seen


def o1319(n, connections):
    edges = [tuple(e) for e in connections]
    if len(edges) < n - 1:
        return -1
    moves = 0
    while True:
        comp = _reach(0, edges)
        if len(comp) == n:
            return moves
        spare = None
        for i, (a, b) in enumerate(edges):
            if b in _reach(a, edges[:i] + edges[i + 1:]):
                spare = i
                break
        if spare is None:
            return -1
        outside = next(v for v in range(n) if v not in comp)
        edges[spare] = (0, outside)
        moves += 1


def g1319(rng):
    n = rng.randint(1, 7)
    pairs = [[a, b] for a in range(n) for b in range(a + 1, n)]
    return [n, rng.sample(pairs, rng.randint(0, min(len(pairs), 9)))]


P1319 = mk(1319, "number-of-operations-to-make-network-connected", "Number of Operations to Make Network Connected", "Medium", ["graph", "union-find", "dfs", "bfs"],
           "makeConnected", ["n", "connections"], "n: int, connections: list[list[int]]) -> int",
           desc=["A network has <code>n</code> computers numbered <code>0</code> to <code>n - 1</code>, joined by cables: <code>connections[i] = [a, b]</code> is a cable between computers <code>a</code> and <code>b</code>. No pair is joined twice. In one operation you may unplug any cable and plug it in between any two computers that are not directly joined.",
                 "Return the minimum number of operations needed so that every computer can reach every other one, or <code>-1</code> if it cannot be done."],
           examples=[E(args=[4, [[0, 1], [0, 2], [1, 2]]], expected=1, why="Move the spare cable of the triangle (for example 1-2) to connect computer 3."),
                     E(args=[6, [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3]]], expected=2, why="Two spare cables are moved to reach computers 4 and 5."),
                     E(args=[6, [[0, 1], [0, 2], [0, 3], [1, 2]]], expected=-1, why="Only 4 cables exist but 5 are needed to join 6 computers.")],
           constraints=["1 <= n <= 10^5", "0 <= connections.length <= min(n * (n - 1) / 2, 10^5)", "0 <= a, b < n, a != b", "No repeated cables"],
           hints=["Joining n computers into one network needs at least n - 1 cables. Check that first.",
                  "If you have enough cables, every separate group of computers needs exactly one moved cable to be joined to the rest.",
                  "Count the connected components with union-find or DFS; the answer is components - 1."],
           edges=[[1, []], [2, []], [2, [[0, 1]]], [3, [[0, 1], [1, 2], [0, 2]]], [5, [[0, 1], [0, 2], [1, 2], [3, 4]]], [4, [[0, 1], [1, 2], [2, 3]]], [5, [[0, 1], [0, 2], [1, 2], [0, 3], [1, 3], [2, 3]]]],
           oracle=o1319, gen=g1319, n_random=24,
           solutions=[
               sol("Union-find component count", "O(n + e) * alpha", "O(n)", "If there are fewer than n - 1 cables, return -1. Otherwise union the cables and count the components; each extra component needs one moved cable.",
                   """
class Solution:
    def makeConnected(self, n: int, connections: list[list[int]]) -> int:
        if len(connections) < n - 1:
            return -1
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        comps = n
        for a, b in connections:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                comps -= 1
        return comps - 1
"""),
               sol("DFS component count", "O(n + e)", "O(n + e)", "Same observation, counting components with an explicit-stack DFS over an adjacency list.",
                   """
class Solution:
    def makeConnected(self, n: int, connections: list[list[int]]) -> int:
        if len(connections) < n - 1:
            return -1
        adj = [[] for _ in range(n)]
        for a, b in connections:
            adj[a].append(b)
            adj[b].append(a)
        seen = [False] * n
        comps = 0
        for s in range(n):
            if seen[s]:
                continue
            comps += 1
            seen[s] = True
            stack = [s]
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if not seen[v]:
                        seen[v] = True
                        stack.append(v)
        return comps - 1
"""),
           ])


# ------------------------------------------------------------ 1334 City With the Smallest Number of Neighbors at a Threshold Distance
def o1334(n, edges, distanceThreshold):
    best_city, best_cnt = -1, None
    for s in range(n):
        dist = [float("inf")] * n
        dist[s] = 0
        for _ in range(n):  # Bellman-Ford style relaxation
            for u, v, w in edges:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                if dist[v] + w < dist[u]:
                    dist[u] = dist[v] + w
        cnt = sum(1 for t in range(n) if t != s and dist[t] <= distanceThreshold)
        if best_cnt is None or cnt <= best_cnt:
            best_city, best_cnt = s, cnt
    return best_city


def g1334(rng):
    n = rng.randint(2, 6)
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
    es = rng.sample(pairs, rng.randint(1, len(pairs)))
    return [n, [[a, b, rng.randint(1, 6)] for a, b in es], rng.randint(1, 10)]


P1334 = mk(1334, "find-the-city-with-the-smallest-number-of-neighbors-at-a-threshold-distance", "Find the City With the Smallest Number of Neighbors at a Threshold Distance", "Medium",
           ["graph", "dijkstra", "floyd-warshall", "shortest-path"],
           "findTheCity", ["n", "edges", "distanceThreshold"], "n: int, edges: list[list[int]], distanceThreshold: int) -> int",
           desc=["There are <code>n</code> cities numbered <code>0</code> to <code>n - 1</code>. Each <code>edges[i] = [a, b, w]</code> is a two-way road of length <code>w</code> between cities <code>a</code> and <code>b</code>.",
                 "A city <code>t</code> is a <i>neighbour</i> of city <code>s</code> if the shortest travelling distance from <code>s</code> to <code>t</code> is at most <code>distanceThreshold</code>. Return the city that has the fewest neighbours. If several cities tie, return the one with the largest number."],
           examples=[E(args=[4, [[0, 1, 3], [1, 2, 1], [1, 3, 4], [2, 3, 1]], 4], expected=3, why="City 0 reaches {1, 2}, city 1 reaches {0, 2, 3}, city 2 reaches {0, 1, 3}, city 3 reaches {1, 2}. The minimum is 2 neighbours, shared by cities 0 and 3; the larger number, 3, wins the tie.")],
           constraints=["2 <= n <= 100", "1 <= edges.length <= n * (n - 1) / 2", "0 <= a < b < n", "1 <= w, distanceThreshold <= 10^4", "All pairs (a, b) are distinct"],
           hints=["You need the shortest distance between every pair of cities, so think all-pairs shortest paths.",
                  "Floyd-Warshall is short to write for n up to 100. Running Dijkstra from every city is the alternative.",
                  "For each city count the others at distance <= threshold. Scan cities in order and use <= when comparing so that later cities win ties."],
           edges=[[2, [[0, 1, 5]], 4], [2, [[0, 1, 5]], 5], [3, [[0, 1, 1], [1, 2, 1], [0, 2, 5]], 1], [3, [[0, 1, 1], [1, 2, 1], [0, 2, 5]], 2], [4, [[0, 1, 1], [2, 3, 1]], 10], [5, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [3, 4, 1]], 2]],
           oracle=o1334, gen=g1334, n_random=24,
           solutions=[
               sol("Floyd-Warshall", "O(n^3)", "O(n^2)", "Compute every pairwise shortest distance by allowing each city in turn as an intermediate stop, then count neighbours per city.",
                   """
class Solution:
    def findTheCity(self, n: int, edges: list[list[int]], distanceThreshold: int) -> int:
        INF = float('inf')
        d = [[INF] * n for _ in range(n)]
        for i in range(n):
            d[i][i] = 0
        for a, b, w in edges:
            d[a][b] = d[b][a] = min(d[a][b], w)
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if d[i][k] + d[k][j] < d[i][j]:
                        d[i][j] = d[i][k] + d[k][j]
        best, best_cnt = -1, INF
        for i in range(n):
            cnt = sum(1 for j in range(n) if j != i and d[i][j] <= distanceThreshold)
            if cnt <= best_cnt:
                best, best_cnt = i, cnt
        return best
"""),
               sol("Dijkstra from every city", "O(n * e log n)", "O(n + e)", "Run Dijkstra with a heap from each city and count how many other cities have distance within the threshold.",
                   """
import heapq


class Solution:
    def findTheCity(self, n: int, edges: list[list[int]], distanceThreshold: int) -> int:
        adj = [[] for _ in range(n)]
        for a, b, w in edges:
            adj[a].append((b, w))
            adj[b].append((a, w))
        best, best_cnt = -1, n + 1
        for s in range(n):
            dist = {s: 0}
            heap = [(0, s)]
            while heap:
                d, u = heapq.heappop(heap)
                if d > dist.get(u, float('inf')):
                    continue
                for v, w in adj[u]:
                    nd = d + w
                    if nd <= distanceThreshold and nd < dist.get(v, float('inf')):
                        dist[v] = nd
                        heapq.heappush(heap, (nd, v))
            cnt = len(dist) - 1
            if cnt <= best_cnt:
                best, best_cnt = s, cnt
        return best
"""),
           ])


# ------------------------------------------------------------ 1631 Path With Minimum Effort
def o1631(heights):
    r, c = len(heights), len(heights[0])
    diffs = {0}
    for i in range(r):
        for j in range(c):
            if i + 1 < r:
                diffs.add(abs(heights[i][j] - heights[i + 1][j]))
            if j + 1 < c:
                diffs.add(abs(heights[i][j] - heights[i][j + 1]))
    for t in sorted(diffs):
        seen, stack = {(0, 0)}, [(0, 0)]
        while stack:
            i, j = stack.pop()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < r and 0 <= b < c and (a, b) not in seen and abs(heights[a][b] - heights[i][j]) <= t:
                    seen.add((a, b))
                    stack.append((a, b))
        if (r - 1, c - 1) in seen:
            return t


def g1631(rng):
    r, c = rng.randint(1, 4), rng.randint(1, 4)
    hi = rng.choice([3, 9, 30])
    return [[[rng.randint(1, hi) for _ in range(c)] for _ in range(r)]]


P1631 = mk(1631, "path-with-minimum-effort", "Path With Minimum Effort", "Medium", ["graph", "dijkstra", "binary-search", "union-find", "matrix"],
           "minimumEffortPath", ["heights"], "heights: list[list[int]]) -> int",
           desc=["A hiker stands at the top-left cell of a grid <code>heights</code> and wants to reach the bottom-right cell. Every step moves one cell up, down, left or right. The <i>effort</i> of a route is the largest absolute difference in height between two consecutive cells on it.",
                 "Return the smallest effort over all routes from the top-left to the bottom-right cell."],
           examples=[E(args=[[[1, 2, 2], [3, 8, 2], [5, 3, 5]]], expected=2, why="The route 1, 3, 5, 3, 5 has largest step 2."),
                     E(args=[[[1, 2, 3], [3, 8, 4], [5, 3, 5]]], expected=1, why="The route 1, 2, 3, 4, 5 changes by 1 at each step.")],
           constraints=["1 <= rows, columns <= 100", "1 <= heights[i][j] <= 10^6"],
           hints=["The cost of a route is its worst step, not the sum of steps. That changes what 'shortest' means.",
                  "Dijkstra still works if the distance to a cell is the minimum possible largest step needed to reach it: new = max(old, step).",
                  "Alternative: binary search the effort E and test with BFS whether a route using only steps <= E exists."],
           edges=[[[[7]]], [[[1, 10]]], [[[1], [10]]], [[[1, 1, 1], [1, 1, 1]]], [[[1, 100, 1], [1, 100, 1], [1, 1, 1]]], [[[5, 1], [1, 5]]]],
           oracle=o1631, gen=g1631, n_random=24,
           solutions=[
               sol("Dijkstra with max-edge cost", "O(rc log(rc))", "O(rc)", "Keep, for each cell, the smallest possible effort to reach it. Pop the cell with the smallest effort and relax neighbours with max(current effort, height difference).",
                   """
import heapq


class Solution:
    def minimumEffortPath(self, heights: list[list[int]]) -> int:
        r, c = len(heights), len(heights[0])
        best = [[float('inf')] * c for _ in range(r)]
        best[0][0] = 0
        heap = [(0, 0, 0)]
        while heap:
            e, i, j = heapq.heappop(heap)
            if (i, j) == (r - 1, c - 1):
                return e
            if e > best[i][j]:
                continue
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < r and 0 <= b < c:
                    ne = max(e, abs(heights[a][b] - heights[i][j]))
                    if ne < best[a][b]:
                        best[a][b] = ne
                        heapq.heappush(heap, (ne, a, b))
        return 0
"""),
               sol("Binary search on the effort + BFS", "O(rc log H)", "O(rc)", "If effort E is enough, so is any larger effort. Binary search E and use a flood fill that only crosses steps of height difference <= E.",
                   """
from collections import deque


class Solution:
    def minimumEffortPath(self, heights: list[list[int]]) -> int:
        r, c = len(heights), len(heights[0])

        def ok(limit):
            seen = [[False] * c for _ in range(r)]
            seen[0][0] = True
            q = deque([(0, 0)])
            while q:
                i, j = q.popleft()
                if (i, j) == (r - 1, c - 1):
                    return True
                for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if 0 <= a < r and 0 <= b < c and not seen[a][b] and abs(heights[a][b] - heights[i][j]) <= limit:
                        seen[a][b] = True
                        q.append((a, b))
            return False

        lo, hi = 0, 10 ** 6
        while lo < hi:
            mid = (lo + hi) // 2
            if ok(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo
"""),
           ])


# ------------------------------------------------------------ 1976 Number of Ways to Arrive at Destination
def o1976(n, roads):
    adj = [[] for _ in range(n)]
    for a, b, w in roads:
        adj[a].append((b, w))
        adj[b].append((a, w))
    best, cnt = [None], [0]

    def dfs(u, seen, length):
        if u == n - 1:
            if best[0] is None or length < best[0]:
                best[0], cnt[0] = length, 1
            elif length == best[0]:
                cnt[0] += 1
            return
        for v, w in adj[u]:
            if v not in seen:
                seen.add(v)
                dfs(v, seen, length + w)
                seen.discard(v)

    dfs(0, {0}, 0)
    return cnt[0] % MOD


def g1976(rng):
    n = rng.randint(1, 8)
    edges = {}
    for v in range(1, n):
        edges[(rng.randrange(v), v)] = rng.randint(1, 2)
    for _ in range(rng.randint(0, 2 * n)):
        a, b = sorted(rng.sample(range(n), 2)) if n > 1 else (0, 0)
        if a != b:
            edges.setdefault((a, b), rng.randint(1, 2))
    return [n, [[a, b, w] for (a, b), w in edges.items()]]


P1976 = mk(1976, "number-of-ways-to-arrive-at-destination", "Number of Ways to Arrive at Destination", "Medium", ["graph", "dijkstra", "dynamic-programming", "shortest-path"],
           "countPaths", ["n", "roads"], "n: int, roads: list[list[int]]) -> int",
           desc=["A city has <code>n</code> intersections numbered <code>0</code> to <code>n - 1</code> and two-way roads <code>roads[i] = [u, v, time]</code>. Between any two intersections there is at most one road, and you can get from any intersection to any other.",
                 "Count how many different routes lead from intersection <code>0</code> to intersection <code>n - 1</code> in the <b>shortest possible total time</b>. Return the count modulo <code>10^9 + 7</code>."],
           examples=[E(args=[4, [[0, 1, 1], [1, 3, 1], [0, 2, 1], [2, 3, 1]]], expected=2, why="Both 0-1-3 and 0-2-3 take 2 minutes."),
                     E(args=[2, [[0, 1, 10]]], expected=1)],
           constraints=["1 <= n <= 200", "n - 1 <= roads.length <= n * (n - 1) / 2", "0 <= u, v < n, u != v", "1 <= time <= 10^9"],
           hints=["First find the shortest time to every intersection. Roads have positive times, so Dijkstra applies.",
                  "While running Dijkstra keep ways[v]: when you find a strictly shorter time to v, copy ways[u]; when you find an equal time, add ways[u].",
                  "Take the counts modulo 10^9 + 7 each time you add."],
           edges=[[1, []], [2, [[0, 1, 5]]], [3, [[0, 1, 1], [1, 2, 1], [0, 2, 2]]], [4, [[0, 1, 1], [1, 3, 1], [0, 2, 1], [2, 3, 1], [1, 2, 1]]], [5, [[0, 1, 2], [1, 4, 2], [0, 2, 1], [2, 3, 1], [3, 4, 2]]]],
           oracle=o1976, gen=g1976, n_random=24,
           solutions=[
               sol("Dijkstra with path counting", "O(e log n)", "O(n + e)", "Run Dijkstra, keeping a count of shortest routes to each node. A strictly better distance replaces the count; an equal distance adds to it.",
                   """
import heapq


class Solution:
    def countPaths(self, n: int, roads: list[list[int]]) -> int:
        MOD = 10 ** 9 + 7
        adj = [[] for _ in range(n)]
        for u, v, t in roads:
            adj[u].append((v, t))
            adj[v].append((u, t))
        dist = [float('inf')] * n
        ways = [0] * n
        dist[0], ways[0] = 0, 1
        heap = [(0, 0)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, t in adj[u]:
                nd = d + t
                if nd < dist[v]:
                    dist[v] = nd
                    ways[v] = ways[u]
                    heapq.heappush(heap, (nd, v))
                elif nd == dist[v]:
                    ways[v] = (ways[v] + ways[u]) % MOD
        return ways[n - 1] % MOD
"""),
               sol("Distances first, then count in distance order", "O(e log n)", "O(n + e)", "Compute all shortest distances with Dijkstra. Then process nodes in increasing distance and add the counts of predecessors u with dist[u] + t == dist[v].",
                   """
import heapq


class Solution:
    def countPaths(self, n: int, roads: list[list[int]]) -> int:
        MOD = 10 ** 9 + 7
        adj = [[] for _ in range(n)]
        for u, v, t in roads:
            adj[u].append((v, t))
            adj[v].append((u, t))
        dist = [float('inf')] * n
        dist[0] = 0
        heap = [(0, 0)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, t in adj[u]:
                if d + t < dist[v]:
                    dist[v] = d + t
                    heapq.heappush(heap, (dist[v], v))
        order = sorted(range(n), key=lambda x: dist[x])
        ways = [0] * n
        ways[0] = 1
        for v in order:
            for u, t in adj[v]:
                if dist[u] + t == dist[v]:
                    ways[v] = (ways[v] + ways[u]) % MOD
        return ways[n - 1] % MOD
"""),
           ])


# ------------------------------------------------------------ 1129 Shortest Path with Alternating Colors
def o1129(n, redEdges, blueEdges):
    dist = [-1] * n
    dist[0] = 0
    frontier = {(0, "R"), (0, "B")}
    for step in range(1, 2 * n + 3):
        nxt = set()
        for u, last in frontier:
            if last == "R":
                nxt |= {(v, "B") for a, v in blueEdges if a == u}
            else:
                nxt |= {(v, "R") for a, v in redEdges if a == u}
        for v, _ in nxt:
            if dist[v] == -1:
                dist[v] = step
        frontier = nxt
    return dist


def g1129(rng):
    n = rng.randint(1, 6)
    pairs = [[a, b] for a in range(n) for b in range(n)]
    return [n, rng.sample(pairs, rng.randint(0, min(len(pairs), 6))), rng.sample(pairs, rng.randint(0, min(len(pairs), 6)))]


P1129 = mk(1129, "shortest-path-with-alternating-colors", "Shortest Path with Alternating Colors", "Medium", ["graph", "bfs", "shortest-path"],
           "shortestAlternatingPaths", ["n", "redEdges", "blueEdges"], "n: int, redEdges: list[list[int]], blueEdges: list[list[int]]) -> list[int]",
           desc=["A directed graph has nodes <code>0</code> to <code>n - 1</code>. Every edge is coloured red or blue: <code>redEdges[i] = [a, b]</code> is a red edge from <code>a</code> to <code>b</code>, and <code>blueEdges</code> likewise. Self-loops and parallel edges can occur.",
                 "Return a list <code>answer</code> of length <code>n</code> where <code>answer[x]</code> is the length of the shortest path from node <code>0</code> to node <code>x</code> whose edge colours <b>alternate</b> (red, blue, red, ... or blue, red, blue, ...), or <code>-1</code> if no such path exists. <code>answer[0]</code> is always <code>0</code>."],
           examples=[E(args=[3, [[0, 1], [1, 2]], []], expected=[0, 1, -1], why="Node 2 needs two red edges in a row."),
                     E(args=[3, [[0, 1]], [[2, 1]]], expected=[0, 1, -1])],
           constraints=["1 <= n <= 100", "0 <= redEdges.length, blueEdges.length <= 400", "0 <= a, b < n"],
           hints=["Reaching a node by a red edge and reaching it by a blue edge are different situations: the next edge must have the other colour.",
                  "Do a BFS over states (node, colour of the last edge). Start with both (0, red) and (0, blue) at distance 0 so that either colour may come first.",
                  "The answer for a node is the smaller distance of its two states, or -1 if neither was reached."],
           edges=[[1, [], []], [1, [[0, 0]], [[0, 0]]], [2, [[0, 1]], [[0, 1]]], [4, [[0, 1], [1, 2], [2, 3]], [[0, 1], [1, 2], [2, 3]]], [4, [[0, 1], [2, 3]], [[1, 2]]], [3, [[0, 1], [1, 1]], [[1, 2]]]],
           oracle=o1129, gen=g1129, n_random=26,
           solutions=[
               sol("BFS over (node, last colour)", "O(n + e)", "O(n)", "Each node has two states depending on the colour used to enter it. BFS spreads along edges of the opposite colour and records the first time each state is reached.",
                   """
from collections import deque


class Solution:
    def shortestAlternatingPaths(self, n: int, redEdges: list[list[int]], blueEdges: list[list[int]]) -> list[int]:
        adj = [[[] for _ in range(n)] for _ in range(2)]
        for a, b in redEdges:
            adj[0][a].append(b)
        for a, b in blueEdges:
            adj[1][a].append(b)
        dist = [[-1, -1] for _ in range(n)]
        dist[0] = [0, 0]
        q = deque([(0, 0), (0, 1)])
        while q:
            u, c = q.popleft()
            nc = 1 - c
            for v in adj[nc][u]:
                if dist[v][nc] == -1:
                    dist[v][nc] = dist[u][c] + 1
                    q.append((v, nc))
        out = []
        for a, b in dist:
            cands = [x for x in (a, b) if x != -1]
            out.append(min(cands) if cands else -1)
        return out
"""),
               sol("Layer-by-layer frontier sets", "O(n * (n + e))", "O(n)", "Keep the set of (node, colour) states reachable in exactly k steps. Compute layer k + 1 from layer k and record the first layer in which each node appears.",
                   """
class Solution:
    def shortestAlternatingPaths(self, n: int, redEdges: list[list[int]], blueEdges: list[list[int]]) -> list[int]:
        answer = [-1] * n
        answer[0] = 0
        frontier = {(0, 'R'), (0, 'B')}
        seen = set(frontier)
        step = 0
        while frontier:
            step += 1
            nxt = set()
            for u, last in frontier:
                edges, color = (blueEdges, 'B') if last == 'R' else (redEdges, 'R')
                for a, b in edges:
                    if a == u and (b, color) not in seen:
                        nxt.add((b, color))
            for b, color in nxt:
                seen.add((b, color))
                if answer[b] == -1:
                    answer[b] = step
            frontier = nxt
        return answer
"""),
           ])


# ------------------------------------------------------------ 802 Find Eventual Safe States
def o802(graph):
    n = len(graph)
    reach = [set(g) for g in graph]
    changed = True
    while changed:
        changed = False
        for u in range(n):
            new = set(reach[u])
            for v in reach[u]:
                new |= reach[v]
            if new != reach[u]:
                reach[u] = new
                changed = True
    return [u for u in range(n) if all(v not in reach[v] for v in reach[u] | {u})]


def g802(rng):
    n = rng.randint(1, 8)
    return [[sorted(rng.sample(range(n), rng.randint(0, min(n, 2)))) for _ in range(n)]]


P802 = mk(802, "find-eventual-safe-states", "Find Eventual Safe States", "Medium", ["graph", "dfs", "topological-sort"],
          "eventualSafeNodes", ["graph"], "graph: list[list[int]]) -> list[int]",
          desc=["A directed graph has nodes <code>0</code> to <code>n - 1</code>; <code>graph[i]</code> lists the nodes that node <code>i</code> points to. A <i>terminal</i> node has no outgoing edges. A node is <i>safe</i> if every route that starts at it, however you choose your steps, ends in a terminal node after a finite number of steps (so a route that can circle forever disqualifies it).",
                "Return all safe nodes as a list sorted in ascending order."],
          examples=[E(args=[[[1, 2], [2, 3], [5], [0], [5], [], []]], expected=[2, 4, 5, 6], why="Nodes 0, 1 and 3 can walk around the cycle 0 -> 1 -> 3 -> 0 forever."),
                    E(args=[[[1, 2, 3, 4], [1, 2], [3, 4], [0, 4], []]], expected=[4])],
          constraints=["1 <= n <= 10^4", "0 <= graph[i].length <= n", "graph[i] is sorted and has no duplicates", "0 <= graph[i][j] <= n - 1"],
          hints=["A node is unsafe when it can reach a cycle (including a self-loop) or lies on one.",
                 "Run a DFS with three colours: unvisited, in the current path, done. Reaching an in-path node means a cycle.",
                 "Or work backwards: repeatedly remove nodes with no outgoing edges (they are safe) and decrease the out-degree of their predecessors."],
          edges=[[[[]]], [[[0]]], [[[1], []]], [[[1], [0]]], [[[1], [2], [0], [0]]], [[[], [0], [1], [2], [3]]], [[[1, 2], [2], [1], []]]],
          oracle=o802, gen=g802, n_random=26,
          solutions=[
              sol("DFS with colours", "O(n + e)", "O(n)", "Mark nodes while they are on the current DFS path. If a path returns to a marked node there is a cycle, so none of the nodes on it is safe. Nodes whose whole subtree is fine are cached as safe.",
                  """
class Solution:
    def eventualSafeNodes(self, graph: list[list[int]]) -> list[int]:
        state = [0] * len(graph)  # 0 unvisited, 1 on path, 2 safe

        def safe(u):
            if state[u]:
                return state[u] == 2
            state[u] = 1
            for v in graph[u]:
                if not safe(v):
                    return False
            state[u] = 2
            return True

        return [u for u in range(len(graph)) if safe(u)]
"""),
              sol("Reverse graph and peel terminals", "O(n + e)", "O(n + e)", "Reverse every edge. Start from terminal nodes, and whenever a node's out-degree drops to zero (all successors are safe) it becomes safe too. This is Kahn's algorithm on the reversed graph.",
                  """
from collections import deque


class Solution:
    def eventualSafeNodes(self, graph: list[list[int]]) -> list[int]:
        n = len(graph)
        rev = [[] for _ in range(n)]
        out = [len(g) for g in graph]
        for u, nbrs in enumerate(graph):
            for v in nbrs:
                rev[v].append(u)
        q = deque(u for u in range(n) if out[u] == 0)
        safe = [False] * n
        while q:
            v = q.popleft()
            safe[v] = True
            for u in rev[v]:
                out[u] -= 1
                if out[u] == 0:
                    q.append(u)
        return [u for u in range(n) if safe[u]]
"""),
          ])


# ------------------------------------------------------------ 934 Shortest Bridge
def _islands(grid):
    n = len(grid)
    seen, out = set(), []
    for i in range(n):
        for j in range(n):
            if grid[i][j] and (i, j) not in seen:
                comp, stack = [], [(i, j)]
                seen.add((i, j))
                while stack:
                    a, b = stack.pop()
                    comp.append((a, b))
                    for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if 0 <= x < n and 0 <= y < n and grid[x][y] and (x, y) not in seen:
                            seen.add((x, y))
                            stack.append((x, y))
                out.append(comp)
    return out


def o934(grid):
    A, B = _islands(grid)
    return min(abs(a - c) + abs(b - d) for a, b in A for c, d in B) - 1


def g934(rng):
    while True:
        n = rng.randint(3, 8)
        g = [[1 if rng.random() < rng.choice([0.12, 0.2, 0.3]) else 0 for _ in range(n)] for _ in range(n)]
        if len(_islands(g)) == 2:
            return [g]


P934 = mk(934, "shortest-bridge", "Shortest Bridge", "Medium", ["graph", "bfs", "dfs", "matrix"],
          "shortestBridge", ["grid"], "grid: list[list[int]]) -> int",
          desc=["An <code>n x n</code> grid contains <code>0</code> (water) and <code>1</code> (land). An island is a group of land cells joined up, down, left or right. The grid has <b>exactly two</b> islands.",
                "You may turn water cells into land. Return the smallest number of water cells you must flip so that the two islands become one."],
          examples=[E(args=[[[0, 1], [1, 0]]], expected=1, why="Flip either water cell."),
                    E(args=[[[0, 1, 0], [0, 0, 0], [0, 0, 1]]], expected=2),
                    E(args=[[[1, 1, 1, 1, 1], [1, 0, 0, 0, 1], [1, 0, 1, 0, 1], [1, 0, 0, 0, 1], [1, 1, 1, 1, 1]]], expected=1, why="The centre cell touches the ring after one flip.")],
          constraints=["2 <= n <= 100", "grid[i][j] is 0 or 1", "The grid contains exactly two islands"],
          hints=["Find one island first with a DFS or BFS and collect all of its cells.",
                 "Now start a BFS from all cells of that island at once and expand through water, one ring per step.",
                 "The first time the BFS touches a land cell that is not part of the first island, the number of rings you expanded is the answer."],
          edges=[[[[1, 0], [0, 1]]], [[[1, 0, 1], [0, 0, 0], [0, 0, 0]]], [[[1, 0, 0, 1]] * 4], [[[1, 1, 0, 0, 0], [1, 0, 0, 0, 0], [0, 0, 0, 1, 1], [0, 0, 0, 0, 1], [0, 0, 0, 0, 0]]], [[[0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1]]]],
          oracle=o934, gen=g934, n_random=24,
          solutions=[
              sol("DFS one island, multi-source BFS", "O(n^2)", "O(n^2)", "Flood fill the first island and mark its cells. Seed a BFS queue with all of them and grow outward over water. The first land cell outside the island found at ring d means d water cells were flipped.",
                  """
from collections import deque


class Solution:
    def shortestBridge(self, grid: list[list[int]]) -> int:
        n = len(grid)
        start = next((i, j) for i in range(n) for j in range(n) if grid[i][j])
        seen = {start}
        stack = [start]
        while stack:
            i, j = stack.pop()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < n and 0 <= b < n and grid[a][b] and (a, b) not in seen:
                    seen.add((a, b))
                    stack.append((a, b))
        q = deque((i, j, 0) for i, j in seen)
        visited = set(seen)
        while q:
            i, j, d = q.popleft()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < n and 0 <= b < n and (a, b) not in visited:
                    if grid[a][b]:
                        return d
                    visited.add((a, b))
                    q.append((a, b, d + 1))
        return -1
"""),
              sol("Closest pair of cells", "O(k1 * k2)", "O(n^2)", "Split the land cells into two islands, then the answer is the smallest Manhattan distance between a cell of one and a cell of the other, minus one (the cells strictly between them are all water).",
                  """
class Solution:
    def shortestBridge(self, grid: list[list[int]]) -> int:
        n = len(grid)
        comp = {}
        islands = []
        for i in range(n):
            for j in range(n):
                if grid[i][j] and (i, j) not in comp:
                    cells, stack = [], [(i, j)]
                    comp[(i, j)] = len(islands)
                    while stack:
                        a, b = stack.pop()
                        cells.append((a, b))
                        for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                            if 0 <= x < n and 0 <= y < n and grid[x][y] and (x, y) not in comp:
                                comp[(x, y)] = len(islands)
                                stack.append((x, y))
                    islands.append(cells)
        A, B = islands
        return min(abs(a - c) + abs(b - d) for a, b in A for c, d in B) - 1
"""),
          ])


# ------------------------------------------------------------ 1192 Critical Connections in a Network
def o1192(n, connections):
    out = []
    for i, e in enumerate(connections):
        rest = connections[:i] + connections[i + 1:]
        seen, stack = {0}, [0]
        while stack:
            u = stack.pop()
            for a, b in rest:
                for x, y in ((a, b), (b, a)):
                    if x == u and y not in seen:
                        seen.add(y)
                        stack.append(y)
        if len(seen) < n:
            out.append(list(e))
    return out


def g1192(rng):
    n = rng.randint(2, 8)
    edges = {(rng.randrange(v), v) for v in range(1, n)}
    for _ in range(rng.randint(0, n - 1)):
        a, b = sorted(rng.sample(range(n), 2))
        edges.add((a, b))
    es = [[a, b] if rng.random() < 0.5 else [b, a] for a, b in sorted(edges)]
    rng.shuffle(es)
    return [n, es]


P1192 = mk(1192, "critical-connections-in-a-network", "Critical Connections in a Network", "Hard", ["graph", "dfs", "biconnected-component", "tarjan"],
           "criticalConnections", ["n", "connections"], "n: int, connections: list[list[int]]) -> list[list[int]]", compare="unordered_nested",
           desc=["A network has <code>n</code> servers numbered <code>0</code> to <code>n - 1</code> and undirected links <code>connections[i] = [a, b]</code>. Any server can reach any other through the links.",
                 "A link is <i>critical</i> if removing it leaves some servers unable to reach others. Return all critical links, in any order (each link may be written in either direction)."],
           examples=[E(args=[4, [[0, 1], [1, 2], [2, 0], [1, 3]]], expected=[[1, 3]], why="Only link 1-3 disconnects server 3 when removed; the triangle 0-1-2 stays connected after losing any one of its links."),
                     E(args=[2, [[0, 1]]], expected=[[0, 1]])],
           constraints=["2 <= n <= 10^5", "n - 1 <= connections.length <= 10^5", "0 <= a, b < n, a != b", "No repeated links; the network is connected"],
           hints=["A link is critical exactly when it is not on any cycle. These links are also called bridges.",
                  "Run a DFS that records for every node the time you first entered it, and the smallest entry time reachable through a back edge from its subtree (its low value).",
                  "A tree edge (u, v) is critical when low[v] > disc[u]: nothing in v's subtree can climb above u without using that edge."],
           edges=[[2, [[0, 1]]], [3, [[0, 1], [1, 2]]], [3, [[0, 1], [1, 2], [2, 0]]], [5, [[0, 1], [1, 2], [2, 0], [1, 3], [3, 4], [4, 1]]], [4, [[0, 1], [0, 2], [0, 3]]], [6, [[0, 1], [1, 2], [2, 0], [2, 3], [3, 4], [4, 5], [5, 3]]]],
           oracle=o1192, gen=g1192, n_random=26,
           solutions=[
               sol("Remove each link and test", "O(E * (V + E))", "O(V + E)", "For every link, pretend it is gone and flood-fill from server 0. If some server is no longer reached, the link is critical. Easy to trust but too slow for the largest inputs.",
                   """
class Solution:
    def criticalConnections(self, n: int, connections: list[list[int]]) -> list[list[int]]:
        out = []
        for i, e in enumerate(connections):
            adj = [[] for _ in range(n)]
            for j, (a, b) in enumerate(connections):
                if j != i:
                    adj[a].append(b)
                    adj[b].append(a)
            seen = {0}
            stack = [0]
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if v not in seen:
                        seen.add(v)
                        stack.append(v)
            if len(seen) < n:
                out.append(e)
        return out
"""),
               sol("Tarjan low-link DFS", "O(V + E)", "O(V + E)", "Number the nodes in DFS order (disc) and track low, the earliest disc reachable from the subtree via at most one back edge. A tree edge u-v with low[v] > disc[u] is a bridge.",
                   """
import sys


class Solution:
    def criticalConnections(self, n: int, connections: list[list[int]]) -> list[list[int]]:
        sys.setrecursionlimit(10000)
        adj = [[] for _ in range(n)]
        for a, b in connections:
            adj[a].append(b)
            adj[b].append(a)
        disc = [-1] * n
        low = [0] * n
        out = []
        timer = [0]

        def dfs(u, parent):
            disc[u] = low[u] = timer[0]
            timer[0] += 1
            for v in adj[u]:
                if v == parent:
                    continue
                if disc[v] == -1:
                    dfs(v, u)
                    low[u] = min(low[u], low[v])
                    if low[v] > disc[u]:
                        out.append([u, v])
                else:
                    low[u] = min(low[u], disc[v])

        dfs(0, -1)
        return out
"""),
           ])


# ------------------------------------------------------------ 847 Shortest Path Visiting All Nodes
def o847(graph):
    n = len(graph)
    INF = 10 ** 9
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
        for j in graph[i]:
            d[i][j] = 1
    for k in range(n):
        for i in range(n):
            for j in range(n):
                d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    return min(sum(d[p[i]][p[i + 1]] for i in range(n - 1)) for p in itertools.permutations(range(n)))


def g847(rng):
    n = rng.randint(1, 7)
    edges = {(rng.randrange(v), v) for v in range(1, n)}
    for _ in range(rng.randint(0, n)):
        if n > 1:
            a, b = sorted(rng.sample(range(n), 2))
            edges.add((a, b))
    adj = [[] for _ in range(n)]
    for a, b in sorted(edges):
        adj[a].append(b)
        adj[b].append(a)
    return [adj]


P847 = mk(847, "shortest-path-visiting-all-nodes", "Shortest Path Visiting All Nodes", "Hard", ["graph", "bfs", "bitmask", "dynamic-programming"],
          "shortestPathLength", ["graph"], "graph: list[list[int]]) -> int",
          desc=["An undirected connected graph has <code>n</code> nodes labelled <code>0</code> to <code>n - 1</code>, given as an adjacency list <code>graph</code>. A walk may start at any node, may finish at any node, and may revisit nodes and reuse edges as often as it wants.",
                "Return the smallest number of edges in a walk that visits every node at least once."],
          examples=[E(args=[[[1, 2, 3], [0], [0], [0]]], expected=4, why="One walk is 1 -> 0 -> 2 -> 0 -> 3."),
                    E(args=[[[1], [0, 2, 4], [1, 3, 4], [2], [1, 2]]], expected=4, why="Walk 0 -> 1 -> 4 -> 2 -> 3.")],
          constraints=["1 <= n <= 12", "0 <= graph[i].length < n", "graph[i] does not contain i and has no repeats", "The adjacency list is symmetric and the graph is connected"],
          hints=["With at most 12 nodes the set of visited nodes fits into a bitmask.",
                 "A state is (set of visited nodes, current node). Moving along an edge costs 1, so BFS over states finds the shortest walk.",
                 "Start the BFS from every node at once, with state (1 << i, i) at distance 0, and stop at the first state whose mask is all ones."],
          edges=[[[[]]], [[[1], [0]]], [[[1], [0, 2], [1]]], [[[1, 2], [0, 2], [0, 1]]], [[[1, 2, 3, 4], [0], [0], [0], [0]]], [[[1], [0, 2], [1, 3], [2, 4], [3]]]],
          oracle=o847, gen=g847, n_random=24,
          solutions=[
              sol("BFS over (mask, node)", "O(2^n * n * deg)", "O(2^n * n)", "Every state is a visited-set bitmask plus the node you stand on. BFS from all start nodes simultaneously; the first state with a full mask gives the answer.",
                  """
from collections import deque


class Solution:
    def shortestPathLength(self, graph: list[list[int]]) -> int:
        n = len(graph)
        full = (1 << n) - 1
        q = deque((1 << i, i, 0) for i in range(n))
        seen = {(1 << i, i) for i in range(n)}
        while q:
            mask, u, d = q.popleft()
            if mask == full:
                return d
            for v in graph[u]:
                state = (mask | (1 << v), v)
                if state not in seen:
                    seen.add(state)
                    q.append((state[0], v, d + 1))
        return 0
"""),
              sol("All-pairs distances + bitmask DP", "O(n^3 + 2^n * n^2)", "O(2^n * n)", "Compute all shortest distances with Floyd-Warshall. Then solve a travelling-salesman style DP: dp[mask][last] is the cheapest way to visit the nodes of mask ending at last.",
                  """
class Solution:
    def shortestPathLength(self, graph: list[list[int]]) -> int:
        n = len(graph)
        INF = 10 ** 9
        d = [[INF] * n for _ in range(n)]
        for i in range(n):
            d[i][i] = 0
            for j in graph[i]:
                d[i][j] = 1
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if d[i][k] + d[k][j] < d[i][j]:
                        d[i][j] = d[i][k] + d[k][j]
        dp = [[INF] * n for _ in range(1 << n)]
        for i in range(n):
            dp[1 << i][i] = 0
        for mask in range(1 << n):
            for last in range(n):
                if dp[mask][last] == INF:
                    continue
                for nxt in range(n):
                    if not mask >> nxt & 1:
                        nm = mask | (1 << nxt)
                        dp[nm][nxt] = min(dp[nm][nxt], dp[mask][last] + d[last][nxt])
        return min(dp[(1 << n) - 1])
"""),
          ])


# ------------------------------------------------------------ 329 Longest Increasing Path in a Matrix
def o329(matrix):
    r, c = len(matrix), len(matrix[0])

    def go(i, j):
        best = 1
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < r and 0 <= b < c and matrix[a][b] > matrix[i][j]:
                best = max(best, 1 + go(a, b))
        return best

    return max(go(i, j) for i in range(r) for j in range(c))


def g329(rng):
    r, c = rng.randint(1, 4), rng.randint(1, 4)
    hi = rng.choice([3, 8, 16])
    return [[[rng.randint(0, hi) for _ in range(c)] for _ in range(r)]]


P329 = mk(329, "longest-increasing-path-in-a-matrix", "Longest Increasing Path in a Matrix", "Hard", ["dynamic-programming", "dfs", "memoization", "topological-sort", "matrix"],
          "longestIncreasingPath", ["matrix"], "matrix: list[list[int]]) -> int",
          desc=["Given an integer grid <code>matrix</code>, find the length of the longest path in which each next cell has a strictly larger value than the previous one. From a cell you may move up, down, left or right; you may not leave the grid, and diagonal moves are not allowed.",
                "Return the number of cells on the longest such path."],
          examples=[E(args=[[[9, 9, 4], [6, 6, 8], [2, 1, 1]]], expected=4, why="The path 1, 2, 6, 9 has four cells."),
                    E(args=[[[3, 4, 5], [3, 2, 6], [2, 2, 1]]], expected=4, why="The path 3, 4, 5, 6."),
                    E(args=[[[1]]], expected=1)],
          constraints=["1 <= rows, columns <= 200", "0 <= matrix[i][j] <= 2^31 - 1"],
          hints=["Because values must strictly increase, a path can never revisit a cell: the cells form a directed acyclic graph.",
                 "Let longest(i, j) be the longest path that starts at cell (i, j). It is 1 + the best longest() among larger neighbours.",
                 "Memoise longest(i, j) so that each cell is solved once, or process the cells in decreasing order of value."],
          edges=[[[[5]]], [[[1, 2, 3, 4]]], [[[4], [3], [2], [1]]], [[[7, 7], [7, 7]]], [[[1, 2], [4, 3]]], [[[1, 2, 3], [8, 9, 4], [7, 6, 5]]]],
          oracle=o329, gen=g329, n_random=26,
          solutions=[
              sol("DFS with memoisation", "O(rc)", "O(rc)", "Cache the longest increasing path that starts at each cell. A cell's value is one more than the best of its strictly larger neighbours.",
                  """
class Solution:
    def longestIncreasingPath(self, matrix: list[list[int]]) -> int:
        r, c = len(matrix), len(matrix[0])
        memo = {}

        def go(i, j):
            if (i, j) in memo:
                return memo[(i, j)]
            best = 1
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < r and 0 <= b < c and matrix[a][b] > matrix[i][j]:
                    best = max(best, 1 + go(a, b))
            memo[(i, j)] = best
            return best

        return max(go(i, j) for i in range(r) for j in range(c))
"""),
              sol("Process cells from largest to smallest", "O(rc log(rc))", "O(rc)", "Sort the cells by value in decreasing order. When a cell is handled, all of its larger neighbours already hold their final path lengths.",
                  """
class Solution:
    def longestIncreasingPath(self, matrix: list[list[int]]) -> int:
        r, c = len(matrix), len(matrix[0])
        cells = sorted(((matrix[i][j], i, j) for i in range(r) for j in range(c)), reverse=True)
        best = [[1] * c for _ in range(r)]
        ans = 1
        for v, i, j in cells:
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < r and 0 <= b < c and matrix[a][b] > v:
                    best[i][j] = max(best[i][j], 1 + best[a][b])
            ans = max(ans, best[i][j])
        return ans
"""),
          ])


def cu(kebab, title, diff, tags, fn, params, sig, **kw):
    spec = dict(slug="cu-" + kebab, platform="Custom", code=kebab, title=title, difficulty=diff, tags=tags, url="", style="function",
                function=fn, params=params, starter="def %s(%s:\n    pass\n" % (fn, sig))
    spec.update(kw)
    return spec


def rand_dag(rng, n, p):
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    return [[perm[i], perm[j]] for i in range(n) for j in range(i + 1, n) if rng.random() < p]


def closure(n, edges, base=1):
    reach = [set() for _ in range(n + base)]
    for a, b in edges:
        reach[a].add(b)
    changed = True
    while changed:
        changed = False
        for u in range(n + base):
            new = set(reach[u])
            for v in reach[u]:
                new |= reach[v]
            if new != reach[u]:
                reach[u], changed = new, True
    return reach


# ------------------------------------------------------------ 685 Redundant Connection II
def _rooted_tree(n, edges):
    indeg = {v: 0 for v in range(1, n + 1)}
    for a, b in edges:
        indeg[b] += 1
    roots = [v for v in indeg if indeg[v] == 0]
    if len(edges) != n - 1 or len(roots) != 1 or any(d > 1 for d in indeg.values()):
        return False
    seen, stack = {roots[0]}, [roots[0]]
    while stack:
        u = stack.pop()
        for a, b in edges:
            if a == u and b not in seen:
                seen.add(b)
                stack.append(b)
    return len(seen) == n


def o685(edges):
    n = len(edges)
    for i in range(n - 1, -1, -1):
        if _rooted_tree(n, edges[:i] + edges[i + 1:]):
            return edges[i]


def g685(rng):
    n = rng.randint(2, 7)
    order = list(range(1, n + 1))
    rng.shuffle(order)
    edges = [[order[rng.randrange(i)], order[i]] for i in range(1, n)]
    while True:
        a, b = rng.sample(range(1, n + 1), 2)
        if [a, b] not in edges:
            break
    edges.insert(rng.randint(0, len(edges)), [a, b])
    return [edges]


P685 = mk(685, "redundant-connection-ii", "Redundant Connection II", "Hard", ["graph", "union-find", "tree"],
          "findRedundantDirectedConnection", ["edges"], "edges: list[list[int]]) -> list[int]",
          desc=["A <i>rooted tree</i> here is a directed graph where one node (the root) has no incoming edge, every other node has exactly one incoming edge, and every node can be reached from the root by following edge directions.",
                "You are given the edges of such a tree on nodes <code>1</code> to <code>n</code> with <b>one extra directed edge</b> added, so <code>edges</code> has <code>n</code> entries <code>[parent, child]</code>. Return an edge that can be removed to turn the graph back into a rooted tree. If several edges work, return the one that appears <b>last</b> in the input."],
          examples=[E(args=[[[1, 2], [1, 3], [2, 3]]], expected=[2, 3], why="Node 3 has two parents. Removing 2 -> 3 (the later of the two candidates) leaves a rooted tree."),
                    E(args=[[[1, 2], [2, 3], [3, 4], [4, 1], [1, 5]]], expected=[4, 1], why="The extra edge closes the cycle 1 -> 2 -> 3 -> 4 -> 1; every node still has at most one parent. Removing 4 -> 1 keeps all nodes reachable from 1.")],
          constraints=["n == edges.length", "3 <= n <= 1000", "edges[i].length == 2", "1 <= parent, child <= n, parent != child", "No edge appears twice; removing exactly one edge can always restore a rooted tree"],
          hints=["The extra edge causes one of two situations (or both): some node has two parents, or there is a cycle.",
                 "If a node has two parents, the answer is one of those two edges. Try to ignore the later one and check whether the rest forms a valid tree (union-find with no cycle).",
                 "If no node has two parents, the extra edge made a cycle: it is the last edge of the input whose union-find join finds both ends already connected."],
          edges=[[[[1, 2], [1, 3], [2, 3]]], [[[1, 2], [2, 3], [3, 1]]], [[[2, 1], [3, 1], [4, 2], [1, 4]]], [[[1, 2], [2, 3], [3, 4], [4, 1], [1, 5]]], [[[1, 2], [1, 3], [2, 3], [3, 4]]]],
          oracle=o685, gen=g685, n_random=26,
          solutions=[
              sol("Try removing edges from the end", "O(n^2)", "O(n)", "Scan the edges from last to first. Remove one, and check whether the remaining n - 1 edges form a rooted tree (one root, every other node has one parent, everything reachable). The first removal that works is the answer.",
                  """
class Solution:
    def findRedundantDirectedConnection(self, edges: list[list[int]]) -> list[int]:
        n = len(edges)

        def is_tree(es):
            parent = {}
            for a, b in es:
                if b in parent:
                    return False
                parent[b] = a
            roots = [v for v in range(1, n + 1) if v not in parent]
            if len(roots) != 1:
                return False
            for v in range(1, n + 1):
                seen, u = set(), v
                while u in parent:
                    if u in seen:
                        return False
                    seen.add(u)
                    u = parent[u]
            return True

        for i in range(n - 1, -1, -1):
            if is_tree(edges[:i] + edges[i + 1:]):
                return edges[i]
        return []
"""),
              sol("Union-find with a two-parent candidate", "O(n * alpha)", "O(n)", "Find a node with two incoming edges (candidates c1 earlier, c2 later). Run union-find ignoring c2. If a cycle appears, the culprit is c1 when there were two parents, otherwise the edge that closed the cycle. If there is no cycle, c2 is the answer.",
                  """
class Solution:
    def findRedundantDirectedConnection(self, edges: list[list[int]]) -> list[int]:
        n = len(edges)
        parent_of = [0] * (n + 1)
        c1 = c2 = None
        for a, b in edges:
            if parent_of[b]:
                c1, c2 = [parent_of[b], b], [a, b]
            else:
                parent_of[b] = a
        uf = list(range(n + 1))

        def find(x):
            while uf[x] != x:
                uf[x] = uf[uf[x]]
                x = uf[x]
            return x

        for a, b in edges:
            if c2 and [a, b] == c2:
                continue
            ra, rb = find(a), find(b)
            if ra == rb:
                return c1 if c2 else [a, b]
            uf[rb] = ra
        return c2
"""),
          ])


# ------------------------------------------------------------ 1368 Minimum Cost to Make at Least One Valid Path in a Grid
DIRS = {1: (0, 1), 2: (0, -1), 3: (1, 0), 4: (-1, 0)}


def o1368(grid):
    r, c = len(grid), len(grid[0])
    INF = 10 ** 9
    dist = [[INF] * c for _ in range(r)]
    dist[0][0] = 0
    changed = True
    while changed:
        changed = False
        for i in range(r):
            for j in range(c):
                if dist[i][j] == INF:
                    continue
                for d, (di, dj) in DIRS.items():
                    a, b = i + di, j + dj
                    if 0 <= a < r and 0 <= b < c:
                        nd = dist[i][j] + (0 if grid[i][j] == d else 1)
                        if nd < dist[a][b]:
                            dist[a][b] = nd
                            changed = True
    return dist[r - 1][c - 1]


def g1368(rng):
    r, c = rng.randint(1, 4), rng.randint(1, 5)
    return [[[rng.randint(1, 4) for _ in range(c)] for _ in range(r)]]


P1368 = mk(1368, "minimum-cost-to-make-at-least-one-valid-path-in-a-grid", "Minimum Cost to Make at Least One Valid Path in a Grid", "Hard", ["graph", "bfs", "deque", "shortest-path", "matrix"],
           "minCost", ["grid"], "grid: list[list[int]]) -> int",
           desc=["Every cell of <code>grid</code> holds a sign that tells where you go next if you stand on it: <code>1</code> means right, <code>2</code> left, <code>3</code> down, <code>4</code> up. You start on the top-left cell and want to arrive at the bottom-right cell by repeatedly following the sign of the current cell. Signs may point outside the grid.",
                 "You may change the sign of any cell, but each cell can be changed <b>at most once</b> and every change costs <code>1</code>. Return the minimum total cost to make at least one valid path from the top-left to the bottom-right cell."],
           examples=[E(args=[[[1, 1, 1, 1], [2, 2, 2, 2], [1, 1, 1, 1], [2, 2, 2, 2]]], expected=3, why="Rows alternate between pointing right and pointing left, so three signs must be changed to let the path snake down to the corner."),
                     E(args=[[[1, 2], [4, 3]]], expected=1),
                     E(args=[[[2, 2, 2], [2, 2, 2]]], expected=3)],
           constraints=["1 <= rows, columns <= 100", "1 <= grid[i][j] <= 4"],
           hints=["Model every cell as a node with edges to its four neighbours: cost 0 if that edge follows the cell's sign, cost 1 otherwise.",
                  "Edge costs are only 0 or 1, so Dijkstra works but a deque is enough: push 0-cost moves to the front and 1-cost moves to the back (0-1 BFS).",
                  "Changing a cell at most once never hurts: the cheapest path would never need to change a cell twice."],
           edges=[[[[1]]], [[[2]]], [[[1, 1, 3]]], [[[1], [1]]], [[[4, 4], [4, 4]]], [[[3, 2], [4, 1]]]],
           oracle=o1368, gen=g1368, n_random=26,
           solutions=[
               sol("0-1 BFS", "O(rc)", "O(rc)", "Treat the grid as a graph whose edges cost 0 (follow the arrow) or 1 (change the arrow). A deque processes cheaper moves first: zero-cost neighbours go to the front, one-cost neighbours to the back.",
                   """
from collections import deque


class Solution:
    def minCost(self, grid: list[list[int]]) -> int:
        r, c = len(grid), len(grid[0])
        dirs = {1: (0, 1), 2: (0, -1), 3: (1, 0), 4: (-1, 0)}
        dist = [[float('inf')] * c for _ in range(r)]
        dist[0][0] = 0
        dq = deque([(0, 0)])
        while dq:
            i, j = dq.popleft()
            for d, (di, dj) in dirs.items():
                a, b = i + di, j + dj
                if 0 <= a < r and 0 <= b < c:
                    w = 0 if grid[i][j] == d else 1
                    if dist[i][j] + w < dist[a][b]:
                        dist[a][b] = dist[i][j] + w
                        if w:
                            dq.append((a, b))
                        else:
                            dq.appendleft((a, b))
        return dist[r - 1][c - 1]
"""),
               sol("Dijkstra", "O(rc log(rc))", "O(rc)", "The same graph solved with a standard heap-based Dijkstra.",
                   """
import heapq


class Solution:
    def minCost(self, grid: list[list[int]]) -> int:
        r, c = len(grid), len(grid[0])
        dirs = {1: (0, 1), 2: (0, -1), 3: (1, 0), 4: (-1, 0)}
        dist = [[float('inf')] * c for _ in range(r)]
        dist[0][0] = 0
        heap = [(0, 0, 0)]
        while heap:
            d, i, j = heapq.heappop(heap)
            if d > dist[i][j]:
                continue
            for k, (di, dj) in dirs.items():
                a, b = i + di, j + dj
                if 0 <= a < r and 0 <= b < c:
                    nd = d + (0 if grid[i][j] == k else 1)
                    if nd < dist[a][b]:
                        dist[a][b] = nd
                        heapq.heappush(heap, (nd, a, b))
        return dist[r - 1][c - 1]
"""),
           ])


# ------------------------------------------------------------ 2290 Minimum Obstacle Removal to Reach Corner
def o2290(grid):
    r, c = len(grid), len(grid[0])
    INF = 10 ** 9
    dist = [[INF] * c for _ in range(r)]
    dist[0][0] = 0
    changed = True
    while changed:
        changed = False
        for i in range(r):
            for j in range(c):
                if dist[i][j] == INF:
                    continue
                for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if 0 <= a < r and 0 <= b < c and dist[i][j] + grid[a][b] < dist[a][b]:
                        dist[a][b] = dist[i][j] + grid[a][b]
                        changed = True
    return dist[r - 1][c - 1]


def g2290(rng):
    r, c = rng.randint(1, 5), rng.randint(1, 5)
    p = rng.choice([0.2, 0.4, 0.6])
    g = [[1 if rng.random() < p else 0 for _ in range(c)] for _ in range(r)]
    g[0][0] = g[r - 1][c - 1] = 0
    return [g]


P2290 = mk(2290, "minimum-obstacle-removal-to-reach-corner", "Minimum Obstacle Removal to Reach Corner", "Hard", ["graph", "bfs", "deque", "shortest-path", "matrix"],
           "minimumObstacles", ["grid"], "grid: list[list[int]]) -> int",
           desc=["A grid contains empty cells (<code>0</code>) and obstacles (<code>1</code>). You start at the top-left cell and want to reach the bottom-right cell, moving up, down, left or right. You may walk through empty cells freely, and you may remove an obstacle to walk through its cell.",
                 "Return the smallest number of obstacles that must be removed. The start and end cells are always empty."],
           examples=[E(args=[[[0, 1, 1], [1, 1, 0], [1, 1, 0]]], expected=2, why="Any route has to cross at least two obstacles."),
                     E(args=[[[0, 1, 0, 0, 0], [0, 1, 0, 1, 0], [0, 0, 0, 1, 0]]], expected=0, why="There is an obstacle-free path around the walls.")],
           constraints=["1 <= rows, columns <= 100", "rows * columns <= 10^5", "grid[i][j] is 0 or 1", "grid[0][0] == grid[rows - 1][columns - 1] == 0"],
           hints=["Think of the cost of entering a cell as its value: 0 for empty, 1 for an obstacle. You want the cheapest route.",
                  "All edge costs are 0 or 1, so a deque-based BFS (push cost-0 moves to the front, cost-1 moves to the back) is enough.",
                  "A plain Dijkstra with a heap also works, only with an extra log factor."],
           edges=[[[[0]]], [[[0, 0]]], [[[0, 1, 0]]], [[[0, 1], [1, 0]]], [[[0, 1, 1, 1, 0]]], [[[0, 1, 1], [1, 1, 1], [1, 1, 0]]]],
           oracle=o2290, gen=g2290, n_random=26,
           solutions=[
               sol("0-1 BFS", "O(rc)", "O(rc)", "Cells with value 0 cost nothing to enter, obstacles cost 1. Pop from the left of a deque, push zero-cost neighbours to the left and cost-1 neighbours to the right.",
                   """
from collections import deque


class Solution:
    def minimumObstacles(self, grid: list[list[int]]) -> int:
        r, c = len(grid), len(grid[0])
        dist = [[float('inf')] * c for _ in range(r)]
        dist[0][0] = 0
        dq = deque([(0, 0)])
        while dq:
            i, j = dq.popleft()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < r and 0 <= b < c:
                    nd = dist[i][j] + grid[a][b]
                    if nd < dist[a][b]:
                        dist[a][b] = nd
                        if grid[a][b]:
                            dq.append((a, b))
                        else:
                            dq.appendleft((a, b))
        return dist[r - 1][c - 1]
"""),
               sol("Dijkstra", "O(rc log(rc))", "O(rc)", "Standard Dijkstra where the weight of an edge is the value of the cell being entered.",
                   """
import heapq


class Solution:
    def minimumObstacles(self, grid: list[list[int]]) -> int:
        r, c = len(grid), len(grid[0])
        dist = [[float('inf')] * c for _ in range(r)]
        dist[0][0] = 0
        heap = [(0, 0, 0)]
        while heap:
            d, i, j = heapq.heappop(heap)
            if (i, j) == (r - 1, c - 1):
                return d
            if d > dist[i][j]:
                continue
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < r and 0 <= b < c and d + grid[a][b] < dist[a][b]:
                    dist[a][b] = d + grid[a][b]
                    heapq.heappush(heap, (dist[a][b], a, b))
        return 0
"""),
           ])


# ------------------------------------------------------------ 2050 Parallel Courses III
def o2050(n, relations, time):
    fin = [0] * (n + 1)
    changed = True
    while changed:
        changed = False
        for v in range(1, n + 1):
            want = time[v - 1] + max([fin[a] for a, b in relations if b == v], default=0)
            if want != fin[v]:
                fin[v] = want
                changed = True
    return max(fin)


def g2050(rng):
    n = rng.randint(1, 7)
    return [n, rand_dag(rng, n, rng.choice([0.1, 0.25, 0.4])), [rng.randint(1, 6) for _ in range(n)]]


P2050 = mk(2050, "parallel-courses-iii", "Parallel Courses III", "Hard", ["graph", "topological-sort", "dynamic-programming"],
           "minimumTime", ["n", "relations", "time"], "n: int, relations: list[list[int]], time: list[int]) -> int",
           desc=["A student must take <code>n</code> courses numbered <code>1</code> to <code>n</code>. Course <code>i</code> takes <code>time[i - 1]</code> months. Each <code>relations[j] = [a, b]</code> means course <code>a</code> must be fully finished before course <code>b</code> can start. The prerequisites contain no cycle.",
                 "The student can take any number of courses at the same time, and starts any course the moment all its prerequisites are done. Return the minimum number of months needed to finish every course."],
           examples=[E(args=[3, [[1, 3], [2, 3]], [3, 2, 5]], expected=8, why="Courses 1 and 2 run in parallel (done at month 3 and 2); course 3 starts at month 3 and ends at month 8."),
                     E(args=[5, [[1, 5], [2, 5], [3, 5], [3, 4], [4, 5]], [1, 2, 3, 4, 5]], expected=12, why="The longest chain is 3 -> 4 -> 5 which takes 3 + 4 + 5 months.")],
           constraints=["1 <= n <= 5 * 10^4", "0 <= relations.length <= 5 * 10^4", "1 <= a, b <= n, a != b", "1 <= time[i] <= 10^4", "The prerequisite graph is acyclic"],
           hints=["With unlimited parallelism, only the chain of prerequisites matters: a course cannot end before its slowest prerequisite ends.",
                  "finish[v] = time[v] + max(finish[u] for every prerequisite u of v), with 0 if there are none.",
                  "Compute finish in topological order (Kahn's algorithm) or with a memoised DFS. The answer is the largest finish value."],
           edges=[[1, [], [4]], [2, [], [3, 9]], [2, [[1, 2]], [3, 9]], [3, [[1, 2], [2, 3]], [1, 1, 1]], [4, [[1, 4], [2, 4], [3, 4]], [5, 2, 7, 1]], [4, [[4, 3], [3, 2], [2, 1]], [1, 2, 3, 4]]],
           oracle=o2050, gen=g2050, n_random=26,
           solutions=[
               sol("Kahn's topological order", "O(n + e)", "O(n + e)", "Process courses in topological order. When a course is popped its finish time is final, so push it into the best start time of each course that follows.",
                   """
from collections import deque


class Solution:
    def minimumTime(self, n: int, relations: list[list[int]], time: list[int]) -> int:
        adj = [[] for _ in range(n + 1)]
        indeg = [0] * (n + 1)
        for a, b in relations:
            adj[a].append(b)
            indeg[b] += 1
        start = [0] * (n + 1)
        q = deque(v for v in range(1, n + 1) if indeg[v] == 0)
        ans = 0
        while q:
            u = q.popleft()
            end = start[u] + time[u - 1]
            ans = max(ans, end)
            for v in adj[u]:
                start[v] = max(start[v], end)
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return ans
"""),
               sol("Memoised DFS on prerequisites", "O(n + e)", "O(n + e)", "Define finish(v) = time[v] + max(finish(prerequisite)). Cache every result so each course is computed once.",
                   """
import sys


class Solution:
    def minimumTime(self, n: int, relations: list[list[int]], time: list[int]) -> int:
        sys.setrecursionlimit(100000)
        pre = [[] for _ in range(n + 1)]
        for a, b in relations:
            pre[b].append(a)
        memo = {}

        def finish(v):
            if v not in memo:
                memo[v] = time[v - 1] + max((finish(u) for u in pre[v]), default=0)
            return memo[v]

        return max(finish(v) for v in range(1, n + 1))
"""),
           ])


# ------------------------------------------------------------ 1136 Parallel Courses
def o1136(n, relations):
    reach = closure(n, relations)
    if any(v in reach[v] for v in range(1, n + 1)):
        return -1

    def depth(v):
        return 1 + max([depth(a) for a, b in relations if b == v], default=0)

    return max(depth(v) for v in range(1, n + 1))


def g1136(rng):
    n = rng.randint(1, 7)
    rel = rand_dag(rng, n, rng.choice([0.1, 0.25, 0.4]))
    if rng.random() < 0.3 and n > 1:
        a, b = rng.sample(range(1, n + 1), 2)
        if [a, b] not in rel:
            rel.append([a, b])
    return [n, rel]


P1136 = mk(1136, "parallel-courses", "Parallel Courses", "Medium", ["graph", "topological-sort"],
           "minimumSemesters", ["n", "relations"], "n: int, relations: list[list[int]]) -> int",
           desc=["A student must take <code>n</code> courses labelled <code>1</code> to <code>n</code>. Each <code>relations[i] = [a, b]</code> says course <code>a</code> must be taken in an earlier semester than course <code>b</code>.",
                 "In one semester the student can take any number of courses, provided that every prerequisite was completed in a previous semester. Return the minimum number of semesters needed to take all courses, or <code>-1</code> if the prerequisites contain a cycle and it is impossible."],
           examples=[E(args=[3, [[1, 3], [2, 3]]], expected=2, why="Take courses 1 and 2 together, then course 3."),
                     E(args=[3, [[1, 2], [2, 3], [3, 1]]], expected=-1, why="The three courses wait for each other.")],
           constraints=["1 <= n <= 5000", "1 <= relations.length <= 5000", "1 <= a, b <= n, a != b", "All pairs are distinct"],
           hints=["A course can be taken as soon as all of its prerequisites are done. The courses with no prerequisites form semester 1.",
                  "Run Kahn's algorithm level by level: the number of levels equals the number of semesters.",
                  "If you cannot finish all n courses (some never reach indegree 0), there is a cycle: return -1."],
           edges=[[1, []], [2, []], [2, [[1, 2]]], [2, [[1, 2], [2, 1]]], [4, [[1, 2], [2, 3], [3, 4]]], [4, [[1, 4], [2, 4], [3, 4]]], [4, [[1, 2], [3, 4], [2, 3], [1, 3]]]],
           oracle=o1136, gen=g1136, n_random=26,
           solutions=[
               sol("Level-by-level Kahn", "O(n + e)", "O(n + e)", "Repeatedly take every course whose prerequisites are done; each round is one semester. If fewer than n courses get taken, there is a cycle.",
                   """
class Solution:
    def minimumSemesters(self, n: int, relations: list[list[int]]) -> int:
        adj = [[] for _ in range(n + 1)]
        indeg = [0] * (n + 1)
        for a, b in relations:
            adj[a].append(b)
            indeg[b] += 1
        level = [v for v in range(1, n + 1) if indeg[v] == 0]
        taken = semesters = 0
        while level:
            semesters += 1
            nxt = []
            for u in level:
                taken += 1
                for v in adj[u]:
                    indeg[v] -= 1
                    if indeg[v] == 0:
                        nxt.append(v)
            level = nxt
        return semesters if taken == n else -1
"""),
               sol("DFS: longest chain with cycle detection", "O(n + e)", "O(n + e)", "The answer is the number of courses on the longest prerequisite chain. A DFS memoises that depth per course and returns -1 if it ever re-enters a course that is still being explored.",
                   """
import sys


class Solution:
    def minimumSemesters(self, n: int, relations: list[list[int]]) -> int:
        sys.setrecursionlimit(20000)
        adj = [[] for _ in range(n + 1)]
        for a, b in relations:
            adj[a].append(b)
        state = [0] * (n + 1)  # 0 new, 1 exploring, 2 done
        depth = [1] * (n + 1)

        def dfs(u):
            if state[u]:
                return state[u] == 2
            state[u] = 1
            for v in adj[u]:
                if not dfs(v):
                    return False
                depth[u] = max(depth[u], 1 + depth[v])
            state[u] = 2
            return True

        for v in range(1, n + 1):
            if not dfs(v):
                return -1
        return max(depth[1:])
"""),
           ])


# ------------------------------------------------------------ 2115 Find All Possible Recipes from Given Supplies
def o2115(recipes, ingredients, supplies):
    have = set(supplies)
    changed = True
    while changed:
        changed = False
        for r, ing in zip(recipes, ingredients):
            if r not in have and all(x in have for x in ing):
                have.add(r)
                changed = True
    return [r for r in recipes if r in have]


def g2115(rng):
    k = rng.randint(1, 5)
    recipes = ["dish%d" % i for i in range(k)]
    raw = ["flour", "egg", "milk", "salt", "rice"][:rng.randint(2, 5)]
    pool = raw + recipes
    ingredients = []
    for i in range(k):
        cand = [x for x in pool if x != recipes[i]]
        ingredients.append(rng.sample(cand, rng.randint(1, min(3, len(cand)))))
    return [recipes, ingredients, rng.sample(raw, rng.randint(0, len(raw)))]


P2115 = mk(2115, "find-all-possible-recipes-from-given-supplies", "Find All Possible Recipes from Given Supplies", "Medium", ["graph", "topological-sort", "hash-table", "string"],
           "findAllRecipes", ["recipes", "ingredients", "supplies"], "recipes: list[str], ingredients: list[list[str]], supplies: list[str]) -> list[str]", compare="unordered",
           desc=["A kitchen knows <code>n</code> recipes. Recipe <code>recipes[i]</code> needs every item of <code>ingredients[i]</code>. An ingredient can be a raw supply or the product of another recipe. The kitchen has an unlimited amount of every item in <code>supplies</code>.",
                 "Return the names of all recipes that can be made, in any order. Recipes may depend on each other in a cycle, in which case none of the recipes in that cycle can be produced (unless a supply breaks the cycle some other way)."],
           examples=[E(args=[["bread"], [["yeast", "flour"]], ["yeast", "flour", "corn"]], expected=["bread"]),
                     E(args=[["bread", "sandwich"], [["yeast", "flour"], ["bread", "meat"]], ["yeast", "flour", "meat"]], expected=["bread", "sandwich"], why="Once bread is made it can be used for the sandwich."),
                     E(args=[["a", "b"], [["b"], ["a"]], ["x"]], expected=[], why="a needs b and b needs a: neither can start.")],
           constraints=["1 <= recipes.length <= 100", "1 <= ingredients[i].length <= 100", "All recipe names are different", "A name never appears twice in the same ingredient list", "Strings are lowercase letters and digits"],
           hints=["Treat each recipe as a node that depends on its ingredients. A recipe is ready when all its ingredients are available.",
                  "Count missing ingredients per recipe. Start from the supplies; every time an item becomes available, decrease the counter of the recipes that need it.",
                  "When a counter reaches 0 the recipe is made and becomes an available item itself. Cycles never reach 0."],
           edges=[[["a"], [["x"]], []], [["a"], [["x"]], ["x"]], [["a", "b", "c"], [["b"], ["c"], ["a"]], ["a"]], [["a", "b"], [["x", "b"], ["x"]], ["x"]], [["r1", "r2", "r3"], [["r2", "s"], ["r3", "s"], ["s"]], ["s"]]],
           oracle=o2115, gen=g2115, n_random=26,
           solutions=[
               sol("Kahn's algorithm from the supplies", "O(total ingredients)", "O(total ingredients)", "For each recipe count how many ingredients are still missing and index recipes by ingredient. Start a queue with the supplies; each processed item lowers the counters of the recipes that use it, and a recipe whose counter hits zero is made and queued.",
                   """
from collections import deque


class Solution:
    def findAllRecipes(self, recipes: list[str], ingredients: list[list[str]], supplies: list[str]) -> list[str]:
        need = {}
        users = {}
        for r, ing in zip(recipes, ingredients):
            need[r] = len(ing)
            for x in ing:
                users.setdefault(x, []).append(r)
        q = deque(supplies)
        made = []
        while q:
            item = q.popleft()
            for r in users.get(item, []):
                need[r] -= 1
                if need[r] == 0:
                    made.append(r)
                    q.append(r)
        return made
"""),
               sol("DFS with memo and cycle guard", "O(total ingredients)", "O(total ingredients)", "Ask 'can I get item x?': supplies are yes, unknown names are no, a recipe is yes if all its ingredients are yes. Mark a recipe as in progress while exploring it so that a cycle answers no.",
                   """
class Solution:
    def findAllRecipes(self, recipes: list[str], ingredients: list[list[str]], supplies: list[str]) -> list[str]:
        sup = set(supplies)
        ing = dict(zip(recipes, ingredients))
        state = {}

        def can(x):
            if x in sup:
                return True
            if x not in ing:
                return False
            if x in state:
                return state[x] is True
            state[x] = None  # in progress
            ok = all(can(y) for y in ing[x])
            state[x] = ok
            return ok

        return [r for r in recipes if can(r)]
"""),
           ])


# ------------------------------------------------------------ 1857 Largest Color Value in a Directed Graph
def o1857(colors, edges):
    n = len(colors)
    reach = closure(n, edges, base=0)
    if any(v in reach[v] for v in range(n)):
        return -1
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
    best = 0

    def walk(u, cnt):
        nonlocal best
        cnt[colors[u]] = cnt.get(colors[u], 0) + 1
        best = max(best, max(cnt.values()))
        for v in adj[u]:
            walk(v, cnt)
        cnt[colors[u]] -= 1

    for s in range(n):
        walk(s, {})
    return best


def g1857(rng):
    n = rng.randint(1, 7)
    colors = "".join(rng.choice("abc"[:rng.randint(1, 3)]) for _ in range(n))
    perm = list(range(n))
    rng.shuffle(perm)
    edges = [[perm[i], perm[j]] for i in range(n) for j in range(i + 1, n) if rng.random() < 0.3]
    if rng.random() < 0.2 and n > 1:
        a, b = rng.sample(range(n), 2)
        if [a, b] not in edges:
            edges.append([a, b])
    return [colors, edges]


P1857 = mk(1857, "largest-color-value-in-a-directed-graph", "Largest Color Value in a Directed Graph", "Hard", ["graph", "topological-sort", "dynamic-programming", "hash-table"],
           "largestPathValue", ["colors", "edges"], "colors: str, edges: list[list[int]]) -> int",
           desc=["A directed graph has nodes <code>0</code> to <code>n - 1</code>. <code>colors[i]</code> is a lowercase letter, the colour of node <code>i</code>, and each <code>edges[j] = [a, b]</code> is a directed edge from <code>a</code> to <code>b</code>.",
                 "The <i>colour value</i> of a path is the number of times its most frequent colour occurs on the path. Return the largest colour value over all paths of the graph, or <code>-1</code> if the graph contains a cycle (then paths can be arbitrarily long)."],
           examples=[E(args=["abaca", [[0, 1], [0, 2], [2, 3], [3, 4]]], expected=3, why="Path 0 -> 2 -> 3 -> 4 has colours a, a, c, a: colour a appears 3 times."),
                     E(args=["a", [[0, 0]]], expected=-1, why="Node 0 points to itself.")],
           constraints=["1 <= n <= 10^5", "0 <= edges.length <= 10^5", "colors has n lowercase letters", "0 <= a, b < n"],
           hints=["First decide whether a cycle exists: Kahn's algorithm that fails to take every node proves one.",
                  "Along a topological order, let count[v][c] be the maximum number of nodes of colour c on any path that ends at v.",
                  "When you pop u, push its counts to each successor v with count[v][c] = max(count[v][c], count[u][c]); add 1 for v's own colour when v is processed. The answer is the largest value anywhere."],
           edges=[["a", []], ["a", [[0, 0]]], ["ab", [[0, 1], [1, 0]]], ["aaa", [[0, 1], [1, 2]]], ["abc", [[0, 1], [1, 2]]], ["abab", [[0, 1], [0, 2], [1, 3], [2, 3]]]],
           oracle=o1857, gen=g1857, n_random=26,
           solutions=[
               sol("Topological order + colour counts", "O((n + e) * 26)", "O(n * 26)", "Process nodes by Kahn's algorithm. Each node holds 26 counters: the best number of nodes of each colour on a path ending there. Updating a node adds one to its own colour, then passes the table on to successors by taking maxima.",
                   """
from collections import deque


class Solution:
    def largestPathValue(self, colors: str, edges: list[list[int]]) -> int:
        n = len(colors)
        adj = [[] for _ in range(n)]
        indeg = [0] * n
        for a, b in edges:
            adj[a].append(b)
            indeg[b] += 1
        cnt = [[0] * 26 for _ in range(n)]
        q = deque(v for v in range(n) if indeg[v] == 0)
        seen = best = 0
        while q:
            u = q.popleft()
            seen += 1
            cnt[u][ord(colors[u]) - 97] += 1
            best = max(best, max(cnt[u]))
            for v in adj[u]:
                for c in range(26):
                    if cnt[u][c] > cnt[v][c]:
                        cnt[v][c] = cnt[u][c]
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return best if seen == n else -1
"""),
               sol("DFS with memo per colour", "O((n + e) * 26)", "O(n * 26)", "Memoise, for every node, the best path length starting there for each colour. A node that is reached again while still on the DFS stack proves a cycle.",
                   """
import sys


class Solution:
    def largestPathValue(self, colors: str, edges: list[list[int]]) -> int:
        sys.setrecursionlimit(200000)
        n = len(colors)
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
        state = [0] * n
        down = [None] * n  # down[u][c] = most nodes of colour c on a path starting at u

        def dfs(u):
            if state[u] == 2:
                return True
            if state[u] == 1:
                return False
            state[u] = 1
            best = [0] * 26
            for v in adj[u]:
                if not dfs(v):
                    return False
                for c in range(26):
                    best[c] = max(best[c], down[v][c])
            best[ord(colors[u]) - 97] += 1
            down[u] = best
            state[u] = 2
            return True

        for u in range(n):
            if not dfs(u):
                return -1
        return max(max(d) for d in down)
"""),
           ])


# ------------------------------------------------------------ Custom: Negative Cycle Detection
def o_negcycle(n, edges):
    adj = [[] for _ in range(n)]
    for a, b, w in edges:
        adj[a].append((b, w))

    def dfs(start, u, total, visited):
        for v, w in adj[u]:
            if v == start and total + w < 0:
                return True
            if v > start and v not in visited:  # each simple cycle is found from its smallest node
                if dfs(start, v, total + w, visited | {v}):
                    return True
        return False

    return any(dfs(s, s, 0, {s}) for s in range(n))


def g_negcycle(rng):
    n = rng.randint(1, 6)
    es = [[rng.randrange(n), rng.randrange(n), rng.randint(-4, 6)] for _ in range(rng.randint(0, 9))]
    return [n, es]


CU_NEG = cu("negative-cycle-detection", "Negative Cycle Detection", "Medium", ["graph", "bellman-ford", "shortest-path"],
            "hasNegativeCycle", ["n", "edges"], "n: int, edges: list[list[int]]) -> bool",
            desc=["A directed graph has <code>n</code> nodes numbered <code>0</code> to <code>n - 1</code>. Each entry <code>edges[i] = [u, v, w]</code> is an edge from <code>u</code> to <code>v</code> with integer weight <code>w</code>, which may be negative. Self-loops and parallel edges are allowed, and the graph does not have to be connected.",
                  "A <i>negative cycle</i> is a closed walk that starts and ends at the same node and whose total weight is below zero. Return <code>True</code> if the graph contains one anywhere, otherwise <code>False</code>.",
                  "This is a plain function problem: write the top-level function <code>hasNegativeCycle(n, edges)</code>."],
            examples=[E(args=[3, [[0, 1, 2], [1, 2, -5], [2, 0, 2]]], expected=True, why="The cycle 0 -> 1 -> 2 -> 0 has total weight 2 - 5 + 2 = -1."),
                      E(args=[3, [[0, 1, 2], [1, 2, -5], [2, 0, 3]]], expected=False, why="The same cycle now sums to exactly 0, which is not negative.")],
            constraints=["1 <= n <= 500", "0 <= edges.length <= 5000", "0 <= u, v < n", "-10^4 <= w <= 10^4"],
            hints=["Shortest distances stop improving after n - 1 rounds of relaxing every edge, unless a negative cycle exists.",
                   "Start every node at distance 0 (as if a hidden source reached all nodes for free) so that cycles in any part of the graph are found.",
                   "Relax all edges up to n times. If the n-th round still improves some distance, return True."],
            edges=[[1, []], [1, [[0, 0, -1]]], [1, [[0, 0, 0]]], [1, [[0, 0, 3]]], [2, [[0, 1, -5], [1, 0, 5]]], [2, [[0, 1, -5], [1, 0, 4]]], [4, [[0, 1, 1], [1, 2, 1], [2, 3, -10]]], [4, [[0, 1, -1], [2, 3, -1], [3, 2, 0]]]],
            oracle=o_negcycle, gen=g_negcycle, n_random=26,
            solutions=[
                sol("Bellman-Ford from a virtual source", "O(n * e)", "O(n)", "Initialise all distances to 0 and relax every edge. A graph without negative cycles settles within n - 1 rounds, so an improvement in round n exposes a negative cycle.",
                    """
def hasNegativeCycle(n: int, edges: list[list[int]]) -> bool:
    dist = [0] * n
    for _ in range(n):
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            return False
    return True
"""),
                sol("Floyd-Warshall diagonal", "O(n^3)", "O(n^2)", "Compute all-pairs shortest walk lengths; a node whose distance to itself becomes negative lies on a negative cycle.",
                    """
def hasNegativeCycle(n: int, edges: list[list[int]]) -> bool:
    INF = float('inf')
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
    for k in range(n):
        for i in range(n):
            if d[i][k] == INF:
                continue
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return any(d[i][i] < 0 for i in range(n))
"""),
            ])


# ------------------------------------------------------------ Custom: Count Strongly Connected Components
def o_scc(n, edges):
    reach = closure(n, [list(e) for e in edges], base=0)
    for v in range(n):
        reach[v].add(v)
    seen, count = set(), 0
    for v in range(n):
        if v not in seen:
            count += 1
            seen |= {u for u in range(n) if u in reach[v] and v in reach[u]}
    return count


def g_scc(rng):
    n = rng.randint(1, 8)
    return [n, [[rng.randrange(n), rng.randrange(n)] for _ in range(rng.randint(0, 12))]]


CU_SCC = cu("count-strongly-connected-components", "Count Strongly Connected Components", "Hard", ["graph", "scc", "tarjan", "kosaraju", "dfs"],
            "countSCC", ["n", "edges"], "n: int, edges: list[list[int]]) -> int",
            desc=["A directed graph has <code>n</code> nodes numbered <code>0</code> to <code>n - 1</code> and edges <code>edges[i] = [u, v]</code> from <code>u</code> to <code>v</code>. Two nodes belong to the same <i>strongly connected component</i> if each can reach the other by following edge directions. A node alone is a component of size one.",
                  "Return the number of strongly connected components. This is a plain function problem: write <code>countSCC(n, edges)</code>."],
            examples=[E(args=[5, [[0, 1], [1, 2], [2, 0], [1, 3], [3, 4]]], expected=3, why="{0, 1, 2} is one component; nodes 3 and 4 are single-node components."),
                      E(args=[3, []], expected=3)],
            constraints=["1 <= n <= 10^5", "0 <= edges.length <= 2 * 10^5", "0 <= u, v < n", "Self-loops and parallel edges may appear"],
            hints=["Nodes in the same component lie on a common cycle. Components condense into a DAG.",
                   "Kosaraju: run a DFS on the graph recording finishing order, then DFS on the reversed graph in decreasing finishing order. Each tree of the second pass is one component.",
                   "Tarjan: one DFS with discovery numbers and low-links; when low[u] == disc[u] on return, pop the stack down to u to emit a component."],
            edges=[[1, []], [1, [[0, 0]]], [2, [[0, 1]]], [2, [[0, 1], [1, 0]]], [4, [[0, 1], [1, 2], [2, 3]]], [4, [[0, 1], [1, 2], [2, 3], [3, 0]]], [6, [[0, 1], [1, 0], [2, 3], [3, 2], [1, 2], [4, 5]]]],
            oracle=o_scc, gen=g_scc, n_random=26,
            solutions=[
                sol("Kosaraju (two DFS passes)", "O(n + e)", "O(n + e)", "The first DFS pass lists nodes by finishing time. The second pass explores the reversed graph in reverse finishing order; every DFS tree of that pass is exactly one strongly connected component.",
                    """
def countSCC(n: int, edges: list[list[int]]) -> int:
    adj = [[] for _ in range(n)]
    radj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        radj[v].append(u)
    seen = [False] * n
    order = []
    for s in range(n):
        if seen[s]:
            continue
        seen[s] = True
        stack = [(s, 0)]
        while stack:
            u, i = stack.pop()
            if i < len(adj[u]):
                stack.append((u, i + 1))
                v = adj[u][i]
                if not seen[v]:
                    seen[v] = True
                    stack.append((v, 0))
            else:
                order.append(u)
    seen = [False] * n
    count = 0
    for s in reversed(order):
        if seen[s]:
            continue
        count += 1
        seen[s] = True
        stack = [s]
        while stack:
            u = stack.pop()
            for v in radj[u]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
    return count
"""),
                sol("Tarjan's algorithm", "O(n + e)", "O(n + e)", "One recursive DFS assigns discovery numbers and low-link values and keeps a stack of open nodes. When a node's low-link equals its discovery number it is the root of a component; pop the stack down to it.",
                    """
import sys


def countSCC(n: int, edges: list[list[int]]) -> int:
    sys.setrecursionlimit(300000)
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
    disc = [-1] * n
    low = [0] * n
    on = [False] * n
    stack = []
    timer = [0]
    count = [0]

    def dfs(u):
        disc[u] = low[u] = timer[0]
        timer[0] += 1
        stack.append(u)
        on[u] = True
        for v in adj[u]:
            if disc[v] == -1:
                dfs(v)
                low[u] = min(low[u], low[v])
            elif on[v]:
                low[u] = min(low[u], disc[v])
        if low[u] == disc[u]:
            count[0] += 1
            while True:
                w = stack.pop()
                on[w] = False
                if w == u:
                    break

    for s in range(n):
        if disc[s] == -1:
            dfs(s)
    return count[0]
"""),
            ])


# ------------------------------------------------------------ Custom: Second Cheapest Spanning Tree
def o_second_mst(n, edges):
    totals = []
    for combo in itertools.combinations(range(len(edges)), n - 1):
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x

        ok = True
        for i in combo:
            a, b, _ = edges[i]
            ra, rb = find(a), find(b)
            if ra == rb:
                ok = False
                break
            parent[ra] = rb
        if ok:
            totals.append(sum(edges[i][2] for i in combo))
    totals.sort()
    return totals[1] if len(totals) >= 2 else -1


def g_second_mst(rng):
    n = rng.randint(2, 6)
    es = {(rng.randrange(v), v) for v in range(1, n)}
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n) if (a, b) not in es]
    es = sorted(es) + rng.sample(pairs, rng.randint(0, min(len(pairs), 9 - len(es), 4)))
    if rng.random() < 0.1:
        es = es[:rng.randint(1, len(es))]
    return [n, [[a, b, rng.randint(1, 6)] for a, b in es]]


CU_SECOND = cu("second-cheapest-spanning-tree", "Second Cheapest Spanning Tree", "Hard", ["graph", "minimum-spanning-tree", "union-find"],
               "secondBestMST", ["n", "edges"], "n: int, edges: list[list[int]]) -> int",
               desc=["An undirected weighted graph has <code>n</code> nodes numbered <code>0</code> to <code>n - 1</code> and edges <code>edges[i] = [a, b, w]</code>. There are no parallel edges and no self-loops. A spanning tree is a set of <code>n - 1</code> edges connecting all nodes without a cycle.",
                     "List the total weights of all spanning trees, counting two trees as different whenever their sets of edges differ (so two different trees may have equal weight). Return the second smallest value of this list: the weight of the cheapest spanning tree that is not the first cheapest one. Return <code>-1</code> if the graph has fewer than two spanning trees.",
                     "This is a plain function problem: write <code>secondBestMST(n, edges)</code>."],
               examples=[E(args=[3, [[0, 1, 1], [1, 2, 2], [0, 2, 4]]], expected=5, why="The trees cost 3 (edges 0-1, 1-2), 5 (0-1, 0-2) and 6 (1-2, 0-2). The second cheapest is 5."),
                         E(args=[3, [[0, 1, 2], [1, 2, 2], [0, 2, 2]]], expected=4, why="All three trees cost 4, so the second in the list is also 4."),
                         E(args=[3, [[0, 1, 1], [1, 2, 1]]], expected=-1, why="Only one spanning tree exists.")],
               constraints=["1 <= n <= 1000", "0 <= edges.length <= 5000", "1 <= w <= 10^6"],
               hints=["The second cheapest tree differs from the cheapest tree T by exactly one swapped edge, so it lacks at least one edge of T.",
                      "Build an MST T with Kruskal. For each of its n - 1 edges, compute the cheapest spanning tree of the graph without that edge (or find none).",
                      "The smallest of those totals is the answer; if none of them yields a spanning tree return -1. For n = 1 there is only the empty tree, so the answer is -1."],
               edges=[[1, []], [2, [[0, 1, 5]]], [2, [[0, 1, 1]]], [3, [[0, 1, 1], [1, 2, 1], [0, 2, 1]]], [4, [[0, 1, 1], [1, 2, 1], [2, 3, 1]]], [4, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 3, 9]]], [3, [[0, 1, 5]]]],
               oracle=o_second_mst, gen=g_second_mst, n_random=26,
               solutions=[
                   sol("Kruskal, then ban each tree edge in turn", "O(n * e log e)", "O(n + e)", "Compute the MST. The second best tree is the cheapest tree that avoids at least one MST edge, so rerun Kruskal n - 1 times, each time forbidding one edge of the MST, and keep the smallest spanning total that appears.",
                       """
def secondBestMST(n: int, edges: list[list[int]]) -> int:
    order = sorted(range(len(edges)), key=lambda i: edges[i][2])

    def kruskal(banned):
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        used, total = [], 0
        for i in order:
            if i == banned:
                continue
            a, b, w = edges[i]
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                used.append(i)
                total += w
        return (total, used) if len(used) == n - 1 else None

    base = kruskal(-1)
    if base is None:
        return -1
    best = -1
    for i in base[1]:
        res = kruskal(i)
        if res is not None and (best == -1 or res[0] < best):
            best = res[0]
    return best
"""),
                   sol("Enumerate every spanning tree", "O(C(e, n - 1) * n)", "O(n)", "Only practical for tiny graphs: try every set of n - 1 edges, keep those that form a tree, sort the totals and read the second. It is the definition turned into code.",
                       """
from itertools import combinations


def secondBestMST(n: int, edges: list[list[int]]) -> int:
    totals = []
    for combo in combinations(edges, n - 1):
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x

        ok = True
        for a, b, w in combo:
            ra, rb = find(a), find(b)
            if ra == rb:
                ok = False
                break
            parent[ra] = rb
        if ok:
            totals.append(sum(w for a, b, w in combo))
    totals.sort()
    return totals[1] if len(totals) > 1 else -1
"""),
               ])


PROBLEMS = [v for k, v in list(globals().items()) if k.isupper() and isinstance(v, dict) and "slug" in v]
