"""Worker process: runs a solution against test cases, or traces it line by line.

Protocol: reads ONE JSON request from stdin, writes JSON lines to stdout
(one object per line, flushed). The parent (server.py) enforces timeouts and
restarts this worker after a per-case timeout.

Problem styles
  solution : class Solution with a method          (LeetCode)
  function : plain top-level function              (GeeksforGeeks, Codewars, HackerRank functions)
  design   : class + list of operations            (LeetCode "design" problems, e.g. LRU Cache)
  stdin    : whole program reading stdin / printing (Codeforces, HackerRank, AtCoder, ...)
"""
import io
import json
import math
import os
import sys
import threading
import time
import traceback

MAX_REPR = 300
MAX_OUT = 4000
SOLUTION_FILE = "<solution>"


# ---------------------------------------------------------------- helpers
GRAPH_MODE = False  # set when the problem passes graph nodes, so even a lone vertex is drawn as a graph
EMIT_HOOK = None
IN_BROWSER = sys.platform == "emscripten"


class _NoTimer:
    def start(self):
        pass

    def cancel(self):
        pass


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __repr__(self):
        parts, node, seen = [], self, set()
        while node is not None and id(node) not in seen and len(parts) < 60:
            seen.add(id(node))
            parts.append(repr(node.val))
            node = node.next
        if node is not None:
            parts.append("...")
        return "->".join(parts)


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self):
        return "Tree" + repr(tree_to_list(self))


def from_list(values, cls=ListNode):
    head = None
    for v in reversed(values):
        head = cls(v, head)
    return head


def to_list(node):
    out, seen = [], set()
    while node is not None and id(node) not in seen and len(out) < 10000:
        seen.add(id(node))
        out.append(node.val)
        node = node.next
    return out


def tree_from_list(values, cls=TreeNode):
    if not values or values[0] is None:
        return None
    root = cls(values[0])
    queue, i = [root], 1
    while queue and i < len(values):
        node = queue.pop(0)
        if i < len(values) and values[i] is not None:
            node.left = cls(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = cls(values[i])
            queue.append(node.right)
        i += 1
    return root


def tree_to_list(root):
    if root is None:
        return []
    out, queue = [], [root]
    while queue and len(out) < 10000:
        node = queue.pop(0)
        if node is None:
            out.append(None)
        else:
            out.append(node.val)
            queue.append(node.left)
            queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


_CHAIN = []
_ORIG = set()


class Node:
    """Graph node (Clone Graph) or list node with a random pointer (Copy List with Random Pointer)."""
    def __init__(self, val=0, neighbors=None, next=None, random=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []
        self.next = next
        self.random = random

    def __repr__(self):
        return "Node(%r)" % (self.val,)


def convert_in(value, kind, g):
    if kind == "list_node":
        return from_list(value, g.get("ListNode", ListNode))
    if kind == "graph_node":  # adjacency list: adj[i] = neighbours of node i+1 (node values are 1..n)
        cls = g.get("Node", Node)
        nodes = [cls(i + 1) for i in range(len(value))]
        for n, nb in zip(nodes, value):
            n.neighbors = [nodes[j - 1] for j in nb]
        _ORIG.clear(); _ORIG.update(id(n) for n in nodes)
        return nodes[0] if nodes else None
    if kind == "random_list":  # [[val, random_index_or_null], ...]
        cls = g.get("Node", Node)
        nodes = [cls(v) for v, _ in value]
        for i, (_, r) in enumerate(value):
            if i + 1 < len(nodes):
                nodes[i].next = nodes[i + 1]
            nodes[i].random = nodes[r] if r is not None else None
        _ORIG.clear(); _ORIG.update(id(n) for n in nodes)
        return nodes[0] if nodes else None
    if kind == "list_node_list":  # a list of lists -> list of heads (e.g. Merge k Sorted Lists)
        return [from_list(v, g.get("ListNode", ListNode)) for v in value]
    if kind == "list_node_cycle":  # {"list": [...], "pos": i}: the tail points back to index i (-1 = no cycle)
        if isinstance(value, dict):
            vals, pos = value.get("list", []), value.get("pos", -1)
        else:
            vals, pos = value[0], value[1]
        cls = g.get("ListNode", ListNode)
        nodes = [cls(v) for v in vals]
        for a, b in zip(nodes, nodes[1:]):
            a.next = b
        if nodes and pos is not None and 0 <= pos < len(nodes):
            nodes[-1].next = nodes[pos]
        _CHAIN[:] = nodes
        return nodes[0] if nodes else None
    if kind == "tree_node":
        return tree_from_list(value, g.get("TreeNode", TreeNode))
    return value


def convert_out(value, kind):
    if kind == "list_node":
        return to_list(value)
    if kind == "graph_node":  # back to an adjacency list; also reports nodes shared with the input as a failure signal
        if value is None:
            return []
        seen, order, stack = {}, [], [value]
        while stack:
            n = stack.pop()
            if id(n) in seen:
                continue
            seen[id(n)] = n
            order.append(n)
            stack.extend(n.neighbors)
        order.sort(key=lambda n: n.val)
        if any(id(n) in _ORIG for n in order):
            return "SHARED_NODE: you returned the original nodes, not copies"
        return [sorted(x.val for x in n.neighbors) for n in order]
    if kind == "random_list":
        out, seen, n = [], {}, value
        while n is not None and len(out) < 10000:
            seen[id(n)] = len(out)
            out.append(n)
            n = n.next
        if any(id(n) in _ORIG for n in out):
            return "SHARED_NODE: you returned the original nodes, not copies"
        return [[n.val, seen.get(id(n.random)) if n.random is not None else None] for n in out]
    if kind == "list_node_pos":  # a returned node -> its index in the list built by list_node_cycle, or -1
        for i, n in enumerate(_CHAIN):
            if n is value:
                return i
        return -1
    if kind == "tree_node":
        return tree_to_list(value)
    return value


def canon(x, nested):
    if nested and isinstance(x, (list, tuple)):
        return json.dumps(sorted(canon(i, True) for i in x), sort_keys=True, default=repr)
    return json.dumps(x, sort_keys=True, default=repr)


def same(a, b, mode="exact"):
    if mode in ("unordered", "unordered_nested") and isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        nested = mode == "unordered_nested"
        return sorted(canon(i, nested) for i in a) == sorted(canon(i, nested) for i in b)
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b or (type(a) == type(b) and a == b)
    if isinstance(a, float) or isinstance(b, float):
        try:
            return math.isclose(a, b, rel_tol=1e-5, abs_tol=1e-5)
        except TypeError:
            return False
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(same(x, y, mode) for x, y in zip(a, b))
    return a == b


def same_text(a, b, mode):
    if mode == "tokens":
        return a.split() == b.split()
    la = [ln.rstrip() for ln in a.strip("\n").split("\n")]
    lb = [ln.rstrip() for ln in b.strip("\n").split("\n")]
    while la and not la[-1]:
        la.pop()
    while lb and not lb[-1]:
        lb.pop()
    return la == lb


MAX_NEST = 30      # how deep nested dicts / objects are serialised (tries), under SNAP_BUDGET
SNAP_BUDGET = 300  # container entries per step


def short(text, n=MAX_REPR):
    text = str(text)
    return text if len(text) <= n else text[: n - 1] + "…"


def make_globals():
    g = {"__name__": "solution", "__builtins__": __builtins__}
    exec(
        "from typing import *\n"
        "import collections, heapq, bisect, math, itertools, functools, string, re, random, sys\n"
        "from collections import defaultdict, deque, Counter, OrderedDict\n"
        "from heapq import heappush, heappop, heapify, heappushpop, heapreplace, nlargest, nsmallest\n"
        "from bisect import bisect_left, bisect_right, insort, insort_left, insort_right\n"
        "from functools import cache, lru_cache, reduce\n"
        "from itertools import accumulate, combinations, permutations, product, zip_longest, chain, groupby\n"
        "from math import inf, gcd, sqrt, ceil, floor, comb, factorial\n",
        g,
    )
    g["ListNode"] = ListNode
    g["Node"] = Node
    g["TreeNode"] = TreeNode
    return g


# ---------------------------------------------------------- value snapshots
class Snap:
    """Serialises values for the debugger. Primitives (int, bool, None, str) are raw JSON;
    everything else is {"k": kind, "r": repr, "v": children?}. Linked-list / tree style
    objects become {"k": "node", "n": id} and are described once per step in a node graph."""

    def __init__(self):
        self.ids = {}      # id(obj) -> n
        self.keep = []     # keep objects alive so ids are not reused
        self.seen = set()  # node ids referenced by the current step
        self.oids = {}     # id(container or object) -> stable small int, so the UI can tell which variable points where
        self.okeep = []
        self.left = 0      # how many more container entries this step may serialise (keeps deep structures bounded)

    def oid(self, v):
        n = self.oids.get(id(v))
        if n is None:
            n = len(self.okeep) + 1
            self.oids[id(v)] = n
            self.okeep.append(v)
        return n

    @staticmethod
    def is_node(v):
        return (not isinstance(v, (str, bytes, int, float, list, tuple, dict, set)) and hasattr(v, "val")
                and (hasattr(v, "next") or hasattr(v, "left") or hasattr(v, "right") or hasattr(v, "neighbors")))

    @staticmethod
    def attrs(v):
        """Attributes of an instance of a class the learner wrote (not a function, module or built-in type)."""
        if isinstance(v, type) or callable(v) or isinstance(v, type(sys)):
            return None
        if getattr(type(v), "__module__", "") in ("builtins", "collections", "typing"):
            return None
        d = getattr(v, "__dict__", None)
        return d if isinstance(d, dict) and d else None

    def node_id(self, v):
        n = self.ids.get(id(v))
        if n is None:
            n = len(self.keep) + 1
            self.ids[id(v)] = n
            self.keep.append(v)
        self.seen.add(n)
        return n

    def ser(self, v, depth=0):
        if v is None or isinstance(v, (bool, int)):
            return v
        if isinstance(v, str):
            return v if len(v) <= 200 else v[:199] + "…"
        if isinstance(v, float):
            return {"k": "float", "r": repr(v)}
        try:
            if self.is_node(v):
                return {"k": "node", "n": self.node_id(v), "t": type(v).__name__}
            if isinstance(v, (list, tuple, set, frozenset)) or type(v).__name__ == "deque":
                kind = type(v).__name__
                if kind not in ("list", "tuple", "set", "frozenset", "deque"):
                    kind = "list"
                items = list(v)
                if isinstance(v, (set, frozenset)):
                    try:
                        items = sorted(items)
                    except TypeError:
                        pass
                node = {"k": kind, "r": short(repr(v), 160)}
                if depth < 3:
                    node["v"] = [self.ser(i, depth + 1) for i in items[:60]]
                    if len(items) > 60:
                        node["more"] = len(items) - 60
                return node
            if isinstance(v, dict):
                node = {"k": "dict", "r": short(repr(v), 160), "i": self.oid(v)}
                # nested dicts (a trie) may go deeper than lists do, as long as the per-step budget lasts
                if depth < 3 or (depth < MAX_NEST and self.left > 0):
                    items = list(v.items())[:40]
                    self.left -= len(items)
                    node["v"] = [[self.ser(k, depth + 1), self.ser(x, depth + 1)] for k, x in items]
                    if len(v) > 40:
                        node["more"] = len(v) - 40
                return node
            attrs = self.attrs(v)
            if attrs is not None and depth < MAX_NEST and self.left > 0:
                items = list(attrs.items())[:12]
                self.left -= len(items)
                return {"k": "obj", "r": short(repr(v), 120), "t": type(v).__name__, "i": self.oid(v),
                        "a": {name: self.ser(x, depth + 1) for name, x in items if not name.startswith("__")}}
            return {"k": "obj", "r": short(repr(v), 120), "t": type(v).__name__}
        except Exception:
            return {"k": "obj", "r": "<unprintable " + type(v).__name__ + ">", "t": type(v).__name__}

    def graph(self):
        """Describe every node reachable from the nodes referenced this step (max 80)."""
        out, queue, done = {}, list(self.seen), set()
        while queue and len(out) < 80:
            n = queue.pop(0)
            if n in done:
                continue
            done.add(n)
            obj = self.keep[n - 1]
            entry = {"v": self.ser(getattr(obj, "val", None), 2), "k": "l" if hasattr(obj, "next") else "t"}
            nbrs = getattr(obj, "neighbors", None)
            if (isinstance(nbrs, list) and (nbrs or GRAPH_MODE) and getattr(obj, "next", None) is None
                    and getattr(obj, "random", None) is None):
                entry["k"] = "g"  # a graph vertex: draw it as a graph, with an edge to each neighbour
                entry["nb"] = []
                for nb in nbrs[:20]:
                    if self.is_node(nb):
                        cn = self.node_id(nb)
                        entry["nb"].append(cn)
                        queue.append(cn)
                out[n] = entry
                continue
            rnd = getattr(obj, "random", None)
            if rnd is not None and self.is_node(rnd):
                cn = self.node_id(rnd)
                entry["q"] = cn  # the extra "random" pointer of a list node
                queue.append(cn)
            for key, attr in (("x", "next"), ("l", "left"), ("r", "right"), ("p", "prev")):
                child = getattr(obj, attr, None) if hasattr(obj, attr) else None
                if child is not None and self.is_node(child):
                    cn = self.node_id(child)
                    entry[key] = cn
                    queue.append(cn)
            out[n] = entry
        self.seen = set()
        return out


# ------------------------------------------------------------------ errors
class StopTrace(BaseException):
    pass


def format_error(exc, src_lines):
    frames = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename == SOLUTION_FILE]
    lines = []
    eline = None
    for f in frames:
        src = src_lines[f.lineno - 1].strip() if 0 < f.lineno <= len(src_lines) else ""
        lines.append("  line %d, in %s\n    %s" % (f.lineno, f.name, src))
        eline = f.lineno
    head = "Traceback (most recent call last):\n" if lines else ""
    tail = "%s: %s" % (type(exc).__name__, exc)
    return head + "\n".join(lines) + ("\n" if lines else "") + tail, eline


# ------------------------------------------------------------------- main
def main():
    req = json.loads(sys.stdin.read())
    real_out = sys.stdout
    real_in = sys.stdin
    style = req.get("style") or "solution"
    tracing = req["mode"] == "trace"
    sys.setrecursionlimit(3000 if tracing else (2500 if IN_BROWSER else 20000))

    def emit(obj):
        if EMIT_HOOK is not None:  # browser (Pyodide) mode: events go straight to the page
            EMIT_HOOK(json.dumps(obj))
            return
        real_out.write(json.dumps(obj) + "\n")
        real_out.flush()

    src = req["code"]
    src_lines = src.split("\n")
    code_obj = None
    try:
        code_obj = compile(src, SOLUTION_FILE, "exec")
    except SyntaxError as e:
        emit({"type": "fatal", "error": "SyntaxError: %s (line %s)" % (e.msg, e.lineno), "eline": e.lineno})
        return

    base_g = make_globals()
    method = None
    names = req.get("param_names") or []
    if style != "stdin":
        cap = io.StringIO()
        sys.stdout = cap
        try:
            exec(code_obj, base_g)
        except BaseException as e:
            sys.stdout = real_out
            msg, eline = format_error(e, src_lines)
            emit({"type": "fatal", "error": msg, "eline": eline})
            return
        sys.stdout = real_out
        try:
            if style == "solution":
                cls = base_g.get("Solution")
                if cls is None:
                    emit({"type": "fatal", "error": "No class named Solution found in your code.", "eline": None})
                    return
                method = getattr(cls(), req["function"])
            elif style == "function":
                method = base_g[req["function"]]
            elif style == "design":
                method = None
        except (AttributeError, KeyError):
            emit({"type": "fatal", "error": "Cannot find %s in your code. Keep the name from the starter code."
                  % req["function"], "eline": None})
            return
        if method is not None and not names:
            import inspect

            try:
                names = list(inspect.signature(method).parameters)
            except (TypeError, ValueError):
                names = []

    arg_types = req.get("arg_types") or []
    ret_type = req.get("return_type")
    global GRAPH_MODE
    GRAPH_MODE = "graph_node" in arg_types or ret_type == "graph_node"
    mode = req.get("compare") or "exact"
    case_seconds = float(req.get("case_seconds") or 3)

    check_helpers = {
        "to_list": to_list, "from_list": lambda v: from_list(v, base_g.get("ListNode", ListNode)),
        "tree_to_list": tree_to_list, "tree_from_list": lambda v: tree_from_list(v, base_g.get("TreeNode", TreeNode)),
        "same": same,
    }

    def execute(index, case):
        # Each stdin case gets a fresh namespace; other styles reuse the already-executed module.
        g = make_globals() if style == "stdin" else base_g
        if style == "stdin":
            g["__name__"] = "__main__"  # whole programs expect to be the main module (`if __name__ == "__main__":`)
        steps, stack = [], []
        trace_state = {"truncated": None}
        snap = Snap() if tracing else None
        cap = io.StringIO()
        cur_op = [None]
        result, error, eline = None, None, None
        deadline = time.time() + case_seconds
        args = []
        if style in ("solution", "function"):
            args = [convert_in(a, arg_types[i] if i < len(arg_types) else None, g) for i, a in enumerate(case["args"])]

        def snapshot(frame):
            vars_ = {}
            snap.left = SNAP_BUDGET
            me = frame.f_locals.get("self")
            if me is not None:
                # the object being designed (Trie, LRUCache, MinStack ...): show its attributes like variables
                for an, av in list((Snap.attrs(me) or {}).items())[:12]:
                    if not an.startswith("__"):
                        vars_["self." + an] = snap.ser(av)
            for k, v in frame.f_locals.items():
                if k == "self" or k.startswith("__"):
                    continue
                if style == "stdin" and frame.f_code.co_name == "<module>" and (
                        isinstance(v, type(sys)) or callable(v) and not isinstance(v, (list, dict, set))):
                    continue
                vars_[k] = snap.ser(v)
            return vars_

        def register_frame_nodes(frame):
            """Make every linked-list/tree node reachable from ANY solution frame (and self.*) part of the graph."""
            depth = 0
            f = frame
            while f is not None and f.f_code.co_filename == SOLUTION_FILE and depth < 40:
                for k, v in list(f.f_locals.items()):
                    if Snap.is_node(v):
                        snap.node_id(v)
                    elif k == "self" and hasattr(v, "__dict__"):
                        for a in list(vars(v).values())[:20]:
                            if Snap.is_node(a):
                                snap.node_id(a)
                f = f.f_back
                depth += 1

        def add(event, frame, **extra):
            if len(steps) >= int(req.get("max_steps") or 3000):
                trace_state["truncated"] = "steps"
                raise StopTrace()
            if (len(steps) & 127) == 0 and time.time() > deadline + 6:
                trace_state["truncated"] = "time"
                raise StopTrace()
            step = {"e": event, "ln": frame.f_lineno, "fn": frame.f_code.co_name, "d": len(stack),
                    "v": snapshot(frame), "o": cap.tell()}
            register_frame_nodes(frame)
            if snap.seen:
                step["g"] = snap.graph()
            if cur_op[0] is not None:
                step["op"] = cur_op[0]
            step.update(extra)
            steps.append(step)

        def local_trace(frame, event, arg):
            if event == "line":
                add("line", frame)
            elif event == "return":
                add("return", frame, r=snap.ser(arg))
                if stack:
                    stack.pop()
            elif event == "exception":
                add("exception", frame, x=short("%s: %s" % (arg[0].__name__, arg[1]), 120))
            return local_trace

        def global_trace(frame, event, arg):
            if frame.f_code.co_filename != SOLUTION_FILE:
                return None
            name = frame.f_code.co_name
            if name.startswith("<") and not (name == "<module>" and style == "stdin"):
                return None
            stack.append(name)
            add("call", frame)
            return local_trace

        def invoke():
            if style in ("solution", "function"):
                return method(*args)
            if style == "design":
                ops, argl = case["ops"], case["args"]
                obj, outs = None, []
                for k, (op, a) in enumerate(zip(ops, argl)):
                    cur_op[0] = k
                    if k == 0:
                        obj = g[op](*a)
                        outs.append(None)
                    else:
                        outs.append(getattr(obj, op)(*a))
                return outs
            # stdin program
            try:
                exec(code_obj, g)
            except SystemExit as e:
                if e.code not in (None, 0):  # exit(0) is a normal early finish; anything else is a crash on a real judge
                    raise RuntimeError("Program exited with status %s" % (e.code,))
            return cap.getvalue()

        def on_timeout():
            emit({"type": "timeout", "i": index})
            os._exit(3)

        if IN_BROWSER:  # no threads in the browser: the page terminates this worker when a case runs too long
            timer = _NoTimer()
        else:
            timer = threading.Timer(case_seconds + (12 if tracing else 0), on_timeout)
            timer.daemon = True
        sys.stdout = cap
        if style == "stdin":
            sys.stdin = io.StringIO(case.get("input", ""))
        t0 = time.perf_counter()
        timer.start()
        try:
            if tracing:
                sys.settrace(global_trace)
            result = invoke()
        except StopTrace:
            error = "Trace stopped: reached the %s limit, so the steps shown are partial." % trace_state["truncated"]
        except Exception as e:
            error, eline = format_error(e, src_lines)
        finally:
            sys.settrace(None)
            timer.cancel()
            sys.stdout = real_out
            sys.stdin = real_in
        ms = int((time.perf_counter() - t0) * 1000)

        got, status, detail = None, "pass", None
        if error is not None:
            status = "error" if trace_state["truncated"] is None else "partial"
        else:
            try:
                if style == "stdin":
                    got = result
                    ok = same_text(got, case["expected"], mode) if "expected" in case else True
                else:
                    got = convert_out(result, ret_type)
                    ok = same(got, case["expected"], mode) if "expected" in case else True
                    if ok and case.get("check"):
                        scope = dict(g)
                        scope.update(zip(names, args))
                        scope.update(check_helpers)
                        scope.update({"result": got, "expected": case.get("expected")})
                        ok = bool(eval(case["check"], scope))
                        if not ok:
                            detail = "check failed: " + case["check"]
                if not ok:
                    status = "fail"
            except Exception as e:
                status = "error"
                error = "Could not judge this case: %s: %s" % (type(e).__name__, e)

        shown_got = None
        if error is None:
            shown_got = short(got, MAX_OUT) if style == "stdin" else short(repr(got))
        shown_exp = None
        if "expected" in case:
            shown_exp = short(case["expected"], MAX_OUT) if style == "stdin" else short(repr(case["expected"]))
        out = {"type": "case", "i": index, "status": status, "ms": ms, "got": shown_got, "expected": shown_exp,
               "stdout": short(cap.getvalue(), MAX_OUT) if style != "stdin" else "", "error": error,
               "eline": eline, "detail": detail}
        if tracing:
            out["type"] = "trace"
            out["steps"] = steps
            out["truncated"] = trace_state["truncated"]
            out["stdout_full"] = cap.getvalue()[:MAX_OUT]
            out["names"] = names
        emit(out)

    for index, case in enumerate(req["cases"]):
        execute(case.get("index", index), case)
    emit({"type": "done"})


def run_request(req_json, hook):
    """Entry point for the browser: run one request, sending every event to `hook(json_text)`."""
    global EMIT_HOOK
    EMIT_HOOK = hook
    real_in = sys.stdin
    sys.stdin = io.StringIO(req_json)
    try:
        main()
    finally:
        sys.stdin = real_in
        EMIT_HOOK = None


# ---------------------------------------------------------------- sandbox (server-side runs only)
def _limit_memory(mb):
    """Cap what this process may allocate, so one submission cannot eat the machine's memory."""
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        class Basic(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                        ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                        ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                        ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD), ("SchedulingClass", wintypes.DWORD)]

        class IoCounters(ctypes.Structure):
            _fields_ = [(n, ctypes.c_uint64) for n in ("ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
                                                       "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]

        class Extended(ctypes.Structure):
            _fields_ = [("Basic", Basic), ("Io", IoCounters), ("ProcessMemoryLimit", ctypes.c_size_t),
                        ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                        ("PeakJobMemoryUsed", ctypes.c_size_t)]

        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.CreateJobObjectW.restype = wintypes.HANDLE
        k.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
        k.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
        k.GetCurrentProcess.restype = wintypes.HANDLE
        k.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
        job = k.CreateJobObjectW(None, None)
        info = Extended()
        info.Basic.LimitFlags = 0x100 | 0x2000  # limit memory per process; kill anything left when the job closes
        info.ProcessMemoryLimit = mb * 1024 * 1024
        ok = job and k.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)) \
            and k.AssignProcessToJobObject(job, k.GetCurrentProcess())
        if not ok:
            raise OSError("could not set the memory limit")
    else:
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (mb * 1024 * 1024, mb * 1024 * 1024))


def _install_guard(workdir):
    """Refuse writing files, reading outside the Python library, network use, and starting or killing processes.
    This stops casual mischief; it is not a substitute for running untrusted code in a container."""
    def norm(p):
        return os.path.normcase(os.path.realpath(p))

    read_roots = {sys.prefix, sys.base_prefix, sys.exec_prefix, getattr(sys, "base_exec_prefix", sys.prefix),
                  os.path.dirname(os.__file__)}
    read_roots = tuple(norm(r) + os.sep for r in read_roots if r)
    nothing = ("nul", "/dev/null", ":memory:", "")

    def inside(path, roots):
        n = norm(path) + os.sep
        return any(n.startswith(r) for r in roots) if isinstance(roots, tuple) else n.startswith(roots)

    def as_path(x):
        if isinstance(x, int) or x is None:
            return None
        return os.fsdecode(x) if isinstance(x, (bytes, os.PathLike)) else str(x)

    def refuse(what):
        raise PermissionError("Blocked: %s is not allowed when your code runs on this server" % what)

    deny = ("subprocess.", "socket.", "ctypes.", "_winapi.", "winreg.", "webbrowser.", "urllib.", "http.client.", "ftplib.",
            "smtplib.", "telnetlib.", "imaplib.", "poplib.", "sqlite3.", "os.exec", "os.spawn", "os.posix_spawn", "os.fork",
            "os.system", "os.startfile", "os.kill", "os.killpg", "os.add_dll_directory", "pty.", "msvcrt.")
    write_paths = {"os.remove": (0,), "os.rmdir": (0,), "os.mkdir": (0,), "os.chmod": (0,), "os.truncate": (0,),
                   "os.rename": (0, 1), "os.link": (0, 1), "os.symlink": (0, 1), "os.utime": (0,),
                   "shutil.rmtree": (0,), "shutil.copyfile": (0, 1), "shutil.copymode": (0, 1), "shutil.copystat": (0, 1),
                   "shutil.copytree": (0, 1), "shutil.move": (0, 1)}
    read_paths = {"os.listdir": (0,), "os.scandir": (0,), "os.chdir": (0,), "glob.glob": (0,), "os.walk": (0,)}

    def hook(event, args):
        if event == "open":
            path = as_path(args[0])
            if path is None or path.lower() in nothing:
                return
            mode, flags = args[1], args[2]
            writing = bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC)) if isinstance(flags, int) \
                else any(c in str(mode or "") for c in "wax+")
            if writing or not inside(path, read_roots):  # nothing a submission needs involves writing a file
                refuse("writing files" if writing else "reading files outside the Python library")
            return
        if event.startswith(deny):
            refuse(event.split(".")[0] + " access")
        spec = write_paths.get(event)
        roots = ()  # no file may be created, changed or removed
        if spec is None:
            spec = read_paths.get(event)
            roots = read_roots
        if spec is not None:
            for i in spec:
                path = as_path(args[i]) if i < len(args) else None
                if path is None:
                    continue
                if path.lower() not in nothing and not inside(path, roots):
                    refuse("changing files or looking at folders outside the Python library")

    sys.addaudithook(hook)


def _enter_sandbox():
    _limit_memory(int(os.environ.get("LC_WORKER_MEMORY_MB") or 1024))
    _install_guard(os.getcwd())
    # Low-level modules that could reach files or processes without raising an audit event: make `import` fail.
    for name in list(sys.modules):
        if name.split(".")[0] in ("ctypes", "_ctypes", "_winapi", "msvcrt", "_posixsubprocess", "_overlapped"):
            sys.modules[name] = None
    for name in ("ctypes", "_ctypes", "_winapi", "msvcrt", "_posixsubprocess", "_overlapped", "gc"):
        sys.modules[name] = None  # gc would let a submission find and rewrite the guard function


def run_big_stack():
    try:
        threading.stack_size(128 * 1024 * 1024)
    except (ValueError, RuntimeError):
        pass
    t = threading.Thread(target=main)
    t.start()
    t.join()


if __name__ == "__main__":
    if os.environ.get("LC_SANDBOX") == "1":
        _enter_sandbox()
    run_big_stack()
