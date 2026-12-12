"""Debugger pictures: real traces from the runner are rendered through viz.js in Node."""
import json
import os
import re
import shutil
import subprocess

import pytest
from conftest import REPO, load_server, post

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")

OBJ_TRIE = '''class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        cur = self.root
        for ch in word:
            if ch not in cur.children:
                cur.children[ch] = TrieNode()
            cur = cur.children[ch]
        cur.is_end = True

    def search(self, word: str) -> bool:
        cur = self.root
        for ch in word:
            if ch not in cur.children:
                return False
            cur = cur.children[ch]
        return cur.is_end

    def startsWith(self, prefix: str) -> bool:
        cur = self.root
        for ch in prefix:
            if ch not in cur.children:
                return False
            cur = cur.children[ch]
        return True
'''


def trace_of(tmp_path, slug, code, test_id="o0"):
    server = load_server(tmp_path, auth=False)
    if not (tmp_path / "root" / slug).exists():
        shutil.copytree(os.path.join(REPO, "seed", slug), tmp_path / "root" / slug)
        server.problems.init()  # the app reads problems from its database, so load the copied folder
    r = post(server.app.test_client(), "/api/problems/%s/trace" % slug, {"code": code, "test_id": test_id})
    assert r.status_code == 200, r.get_json()
    return r.get_json()


def render(tmp_path, trace, step):
    f = tmp_path / "trace.json"
    f.write_text(json.dumps(trace), encoding="utf-8")
    out = subprocess.run(["node", os.path.join(REPO, "tests", "viz_render.js"), str(f), str(step)],
                         capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    return out.stdout


def last_with(trace, name):
    return max(i for i, st in enumerate(trace["steps"]) if name in st["v"])


def reference(slug):
    with open(os.path.join(REPO, "seed", slug, "problem.json"), encoding="utf-8") as f:
        return json.load(f)["solutions"][0]["code"]


def test_dict_trie_is_drawn_as_a_tree(tmp_path):
    t = trace_of(tmp_path, "0208-implement-trie-prefix-tree", reference("0208-implement-trie-prefix-tree"))
    html = render(tmp_path, t, last_with(t, "self.root"))
    assert "self.root (trie)" in html
    assert re.search(r"6 nodes, 2 word ends", html), re.findall(r"\d+ nodes?, \d+ word ends?", html)  # apple + app: 6 nodes with the root


def test_cursor_variable_labels_the_trie_node(tmp_path):
    t = trace_of(tmp_path, "0208-implement-trie-prefix-tree", reference("0208-implement-trie-prefix-tree"))
    labelled = [i for i in range(len(t["steps"])) if '<text class="nm"' in render(tmp_path, t, i) and "(trie)" in render(tmp_path, t, i)]
    assert labelled, "no step labels a node with the walking variable"


def test_new_nodes_are_highlighted_while_inserting(tmp_path):
    t = trace_of(tmp_path, "0208-implement-trie-prefix-tree", reference("0208-implement-trie-prefix-tree"))
    htmls = [render(tmp_path, t, i) for i in range(0, 40)]
    assert any(re.search(r'class="tn[^"]* new', h) for h in htmls)


def test_object_trie_is_drawn_too(tmp_path):
    t = trace_of(tmp_path, "0208-implement-trie-prefix-tree", OBJ_TRIE)
    assert t["status"] == "pass"
    html = render(tmp_path, t, last_with(t, "self.root"))
    assert "(trie)" in html and "word end" in html


def test_a_variable_inside_the_trie_does_not_get_its_own_card(tmp_path):
    t = trace_of(tmp_path, "0208-implement-trie-prefix-tree", OBJ_TRIE)
    for i in range(0, len(t["steps"]), 5):
        assert render(tmp_path, t, i).count("(trie)") <= 1


def test_self_attributes_show_up_for_design_problems(tmp_path):
    code = ("class MinStack:\n    def __init__(self):\n        self.stack = []\n        self.mins = []\n\n"
            "    def push(self, val: int) -> None:\n        self.stack.append(val)\n"
            "        self.mins.append(val if not self.mins else min(val, self.mins[-1]))\n\n"
            "    def pop(self) -> None:\n        self.stack.pop()\n        self.mins.pop()\n\n"
            "    def top(self) -> int:\n        return self.stack[-1]\n\n"
            "    def getMin(self) -> int:\n        return self.mins[-1]\n")
    t = trace_of(tmp_path, "0155-min-stack", code)
    html = render(tmp_path, t, last_with(t, "self.stack"))
    assert "self.stack" in html and "self.mins" in html


def test_plain_problems_unchanged(tmp_path):
    t = trace_of(tmp_path, "0001-two-sum", "class Solution:\n    def twoSum(self, nums, target):\n        d = {}\n"
                 "        for i, x in enumerate(nums):\n            if target - x in d:\n                return [d[target - x], i]\n            d[x] = i\n")
    html = render(tmp_path, t, "last")
    assert "(trie)" not in html and "nums" in html


def test_counter_dict_is_not_mistaken_for_a_trie(tmp_path):
    from_json = {"steps": [{"e": "line", "ln": 1, "fn": "f", "d": 1, "o": 0,
                            "v": {"cnt": {"k": "dict", "r": "{}", "i": 1, "v": [["a", 2], ["b", 1]]},
                                  "w": {"k": "dict", "r": "{}", "i": 2, "v": [["A", {"k": "dict", "r": "", "i": 3, "v": [["B", 4]]}]]}}}]}
    html = render(tmp_path, from_json, 0)
    assert "(trie)" not in html
