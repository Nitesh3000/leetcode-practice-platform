"""Tag problems with their SSSIHL Problem Solving Lab week (and graded star).
Usage: python tools/apply_lab.py [root]   (default: ../seed next to this file, else the problems root)
Writes "lab": {"week": N, "star": bool} into each matching problem.json. Week 0 = Bonus hard problems."""
import json, os, re, sys

WEEKS = {
 1: "217* 268 448 136 70* 121* 303 338 141* 876* 206 234* 203 83 21*",
 2: "252* 704 744* 637* 111* 100 112* 104* 543* 617* 572 226* 1* 977 844 1065 169 2022 283 392",
 3: "257* 643* 238 287* 442 73 54 48* 79 128* 784 78* 90 46* 47*",
 4: "77* 39 40* 216 22* 494* 131 17 320 198 53* 213 322* 152* 300*",
 5: "5* 139 377 91 62* 55 647 673* 416* 698 309 142* 2 19* 148",
 6: "143 133 417 200* 261* 323* 92 61* 24* 328 378* 373 56* 986* 435*",
 7: "253 621 452 57 852* 153* 162 33* 81 74 240 658* 209* 904 567",
 8: "424 3* 230* 973 347 451 215* 767 207* 210 310* 444 107* 102 103",
 9: "116 117 199* 863* 235* 113* 437 236* 654 662* 105 98 208* 15* 16",
 10: "713* 75 11* 720 421 254 1593 1456 1004* 1493 41* 37 51 25* 23*",
 0: "632 759 327 239 995 828 76 30 358 630 895 269 124 297 212 295 480 42 472 745 336 642 425 1203 4",
}
# the manual's week 1 item 7 / week 2 items map to these LeetCode numbers; "Binary Search" is 704
MAP = {}
for wk, s in WEEKS.items():
    for tok in s.split():
        MAP[int(tok.rstrip("*"))] = (wk, tok.endswith("*"))

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), "seed")
    n = 0
    for name in sorted(os.listdir(root)):
        p = os.path.join(root, name, "problem.json")
        m = re.match(r"^(\d{4,5})-", name)
        if not (m and os.path.isfile(p)):
            continue
        num = int(m.group(1))
        if num not in MAP:
            continue
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        d["lab"] = {"week": MAP[num][0], "star": MAP[num][1]}
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, indent=2, ensure_ascii=False); f.write("\n")
        n += 1
    have = {int(re.match(r"^(\d+)-", x).group(1)) for x in os.listdir(root) if re.match(r"^\d{4,5}-", x)}
    missing = sorted(set(MAP) - have)
    print("tagged", n, "| lab problems not present:", missing)

if __name__ == "__main__":
    main()
