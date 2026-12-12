"""Seed pack H4: whole-program (stdin) problems in the style of Codeforces and AtCoder."""
import itertools
import re
from collections import deque

from seedlib import E, sol

CF = "https://codeforces.com/problemset/problem/%s/%s"


def S(slug, platform, code, title, diff, tags, url, **kw):
    spec = dict(slug=slug, platform=platform, code=code, title=title, difficulty=diff, tags=tags, url=url, style="stdin")
    spec.update(kw)
    return spec


def cf(num, letter, kebab, title, diff, tags, **kw):
    return S("cf-%d%s-%s" % (num, letter.lower(), kebab), "Codeforces", "%d%s" % (num, letter), title, diff, tags, CF % (num, letter), **kw)


def lines(*rows):
    return "\n".join(str(r) for r in rows) + "\n"


# ------------------------------------------------------------ CF 231A Team
def o231a(text):
    rows = text.split("\n")[1:]
    return "%d\n" % sum(1 for r in rows if r.strip() and r.count("1") >= 2)


def g231a(rng):
    n = rng.randint(1, 10)
    return lines(n, *[" ".join(str(rng.randint(0, 1)) for _ in range(3)) for _ in range(n)])


CF231A = cf(231, "A", "team", "Team", "Easy", ["implementation", "greedy"],
            desc=["Three friends enter a programming contest as one team. The contest has <code>n</code> problems. For every problem, each friend says whether he is sure about the solution (<code>1</code>) or not (<code>0</code>). The team writes a problem only when <b>at least two</b> of the three friends are sure.",
                  "Print how many problems the team will solve."],
            examples=[E(input="3\n1 1 0\n1 1 1\n1 0 0\n", expected="2\n", why="Problems 1 and 2 have at least two sure friends."), E(input="2\n0 0 0\n1 0 0\n", expected="0\n")],
            constraints=["1 <= n <= 1000", "Each opinion is 0 or 1", "Input: n, then n lines with three integers each"],
            hints=["Read the three numbers of every line.", "A line counts when the sum of its three numbers is 2 or 3.", "Keep a counter and print it at the end."],
            starter="n = int(input())\n# read n lines of three 0/1 values and count those with at least two ones\n",
            edges=["1\n0 0 0\n", "1\n1 1 1\n", "1\n1 0 1\n", "3\n1 0 0\n0 1 0\n0 0 1\n", "4\n1 1 0\n0 1 1\n1 0 1\n1 1 1\n"], oracle=o231a, gen=g231a,
            solutions=[sol("Count lines with sum >= 2", "O(n)", "O(1)", "Add the three numbers of each line and count the lines where the sum is at least 2.",
                           "n = int(input())\nprint(sum(1 for _ in range(n) if sum(map(int, input().split())) >= 2))\n"),
                       sol("Count ones as characters", "O(n)", "O(1)", "Count the '1' characters of each line instead of parsing numbers.",
                           "n = int(input())\nsolved = 0\nfor _ in range(n):\n    if input().count('1') >= 2:\n        solved += 1\nprint(solved)\n")])


# ------------------------------------------------------------ CF 50A Domino piling
def o50a(text):
    m, n = map(int, text.split())
    cells = [(i, j) for i in range(m) for j in range(n)]
    black = [c for c in cells if (c[0] + c[1]) % 2 == 0]
    match = {}

    def aug(u, seen):
        i, j = u
        for v in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= v[0] < m and 0 <= v[1] < n and v not in seen:
                seen.add(v)
                if v not in match or aug(match[v], seen):
                    match[v] = u
                    return True
        return False

    return "%d\n" % sum(1 for u in black if aug(u, set()))


def g50a(rng):
    return "%d %d\n" % (rng.randint(1, 14), rng.randint(1, 14))


CF50A = cf(50, "A", "domino-piling", "Domino Piling", "Easy", ["math", "greedy"],
           desc=["You have an unlimited supply of domino tiles of size <code>2 x 1</code>. They may be rotated, may not overlap, and every tile must lie completely inside a rectangular board of <code>M</code> rows and <code>N</code> columns.",
                 "Print the largest number of tiles that fit on the board."],
           examples=[E(input="2 4\n", expected="4\n", why="Two rows of two horizontal tiles each cover all eight cells."), E(input="3 3\n", expected="4\n", why="Nine cells hold at most four tiles; one cell stays empty.")],
           constraints=["1 <= M, N <= 16", "Input: one line with M and N"],
           hints=["Each tile covers exactly two cells, so you can never use more than M * N / 2 tiles (rounded down).",
                  "Can you always reach that bound? Fill the board row by row with horizontal tiles, and use vertical ones where a row has an odd length.",
                  "The answer is floor(M * N / 2)."],
           starter="m, n = map(int, input().split())\n# print the maximum number of dominoes\n",
           edges=["1 1\n", "1 2\n", "2 2\n", "1 16\n", "16 16\n", "5 1\n", "7 7\n"], oracle=o50a, gen=g50a,
           solutions=[sol("Area formula", "O(1)", "O(1)", "Every domino covers two cells and a perfect packing always exists up to one leftover cell, so the answer is floor(M * N / 2).",
                          "m, n = map(int, input().split())\nprint(m * n // 2)\n"),
                      sol("Count by rows", "O(1)", "O(1)", "Each row can hold n // 2 horizontal tiles; if m is odd, the last row's leftover cells are paired up vertically with a neighbour only through the same count, giving the same total.",
                          "m, n = map(int, input().split())\ntotal = (m // 2) * n\nif m % 2:\n    total += n // 2\nprint(total)\n")])


# ------------------------------------------------------------ CF 158A Next Round
def o158a(text):
    first, second = text.strip().split("\n")
    n, k = map(int, first.split())
    a = list(map(int, second.split()))
    cut = a[k - 1]
    return "%d\n" % len([x for x in a if x >= cut and x > 0])


def g158a(rng):
    n = rng.randint(1, 10)
    a = sorted((rng.randint(0, 5) for _ in range(n)), reverse=True)
    return lines("%d %d" % (n, rng.randint(1, n)), " ".join(map(str, a)))


CF158A = cf(158, "A", "next-round", "Next Round", "Easy", ["implementation"],
            desc=["After a qualifying round, <code>n</code> contestants have scores listed from the best to the worst (non-increasing order). The organisers let into the next round every contestant whose score is <b>at least</b> the score of the contestant in place <code>k</code>, but only if that score is positive.",
                  "Print how many contestants advance."],
            examples=[E(input="8 5\n10 9 8 7 7 7 5 5\n", expected="6\n", why="The 5th score is 7, so everyone with 7 or more advances: six people."), E(input="4 2\n0 0 0 0\n", expected="0\n", why="The cut-off score is 0, and zero scores never advance.")],
            constraints=["1 <= k <= n <= 50", "0 <= score <= 100", "Scores are given in non-increasing order"],
            hints=["Take the k-th score as the cut-off value.", "A contestant advances when score >= cut-off and score > 0.", "Count the scores that satisfy both conditions."],
            starter="n, k = map(int, input().split())\nscores = list(map(int, input().split()))\n# count contestants that advance\n",
            edges=["1 1\n5\n", "1 1\n0\n", "3 3\n5 5 5\n", "3 1\n9 3 0\n", "5 2\n4 4 4 0 0\n"], oracle=o158a, gen=g158a,
            solutions=[sol("Compare with the k-th score", "O(n)", "O(n)", "Read the cut-off a[k-1] and count the scores that are at least that and positive.",
                           "n, k = map(int, input().split())\na = list(map(int, input().split()))\ncut = a[k - 1]\nprint(sum(1 for x in a if x >= cut and x > 0))\n"),
                       sol("Scan until the scores drop", "O(n)", "O(n)", "Because the list is sorted, walk from the left and stop at the first score below the cut-off or equal to zero.",
                           "n, k = map(int, input().split())\na = list(map(int, input().split()))\ncut = a[k - 1]\ncount = 0\nfor x in a:\n    if x < cut or x <= 0:\n        break\n    count += 1\nprint(count)\n")])


# ------------------------------------------------------------ CF 282A Bit++
def o282a(text):
    stmts = text.split("\n")[1:]
    x = 0
    for s in stmts:
        if not s.strip():
            continue
        x += 1 if s.count("+") == 2 else -1
    return "%d\n" % x


def g282a(rng):
    n = rng.randint(1, 10)
    return lines(n, *[rng.choice(["++X", "X++", "--X", "X--"]) for _ in range(n)])


CF282A = cf(282, "A", "bit-plus-plus", "Bit++", "Easy", ["implementation"],
            desc=["A tiny language has one variable <code>x</code>, which starts at <code>0</code>, and only two operations: <code>++</code> adds one to <code>x</code> and <code>--</code> subtracts one. A statement is one operation together with the variable, written either before or after it, for example <code>++X</code>, <code>X++</code>, <code>--X</code> or <code>X--</code> (the variable is always the capital letter X).",
                  "A program consists of <code>n</code> statements executed in order. Print the final value of <code>x</code>."],
            examples=[E(input="1\n++X\n", expected="1\n"), E(input="2\nX++\n--X\n", expected="0\n")],
            constraints=["1 <= n <= 150", "Every statement is one of ++X, X++, --X, X--"],
            hints=["The position of the variable does not matter, only the operation does.", "Look at one character that tells the operation, for example the middle character of the three-character statement.",
                   "Add 1 for '+', subtract 1 for '-'."],
            starter="n = int(input())\nx = 0\n# read n statements and update x\n",
            edges=["1\n--X\n", "1\nX--\n", "3\n++X\n++X\nX++\n", "4\n--X\nX--\n--X\nX--\n"], oracle=o282a, gen=g282a,
            solutions=[sol("Check the middle character", "O(n)", "O(1)", "In all four forms the middle character is '+' for an increment and '-' for a decrement.",
                           "n = int(input())\nx = 0\nfor _ in range(n):\n    s = input()\n    x += 1 if s[1] == '+' else -1\nprint(x)\n"),
                       sol("Count plus signs", "O(n)", "O(1)", "An increment statement contains the character '+' twice, a decrement contains '-' twice.",
                           "n = int(input())\nx = 0\nfor _ in range(n):\n    x += 1 if '+' in input() else -1\nprint(x)\n")])


# ------------------------------------------------------------ CF 112A Petya and Strings
def o112a(text):
    a, b = text.split()
    for x, y in zip(a, b):
        x, y = x.lower(), y.lower()
        if x != y:
            return "-1\n" if x < y else "1\n"
    return "0\n"


def g112a(rng):
    n = rng.randint(1, 8)
    a = "".join(rng.choice("abAB" if rng.random() < 0.5 else "aAbBcC") for _ in range(n))
    b = "".join(rng.choice("abAB") for _ in range(n)) if rng.random() < 0.6 else "".join(c.swapcase() if rng.random() < 0.5 else c for c in a)
    return lines(a, b)


CF112A = cf(112, "A", "petya-and-strings", "Petya and Strings", "Easy", ["strings", "implementation"],
            desc=["Two words of the same length consist of English letters in mixed upper and lower case. Compare them <b>ignoring case</b> in dictionary order.",
                  "Print <code>-1</code> if the first word is smaller, <code>1</code> if it is larger, and <code>0</code> if they are equal."],
            examples=[E(input="aaaa\naaaA\n", expected="0\n"), E(input="abs\nAbz\n", expected="-1\n", why="'s' comes before 'z'."), E(input="abcdefg\nAbCdEfF\n", expected="1\n", why="The first difference is 'g' versus 'f'.")],
            constraints=["1 <= length <= 100", "Both words have the same length and contain only Latin letters"],
            hints=["Convert both words to the same case first.", "Then compare them with ordinary string comparison.", "Map the result of the comparison to -1, 0 or 1."],
            starter="a = input()\nb = input()\n# print -1, 0 or 1\n",
            edges=["a\nA\n", "a\nB\n", "b\nA\n", "Abc\naBd\n", "zzZ\nZzz\n"], oracle=o112a, gen=g112a,
            solutions=[sol("Lower-case and compare", "O(n)", "O(n)", "Lower-case both words and compare them directly.",
                           "a = input().lower()\nb = input().lower()\nprint(-1 if a < b else 1 if a > b else 0)\n"),
                       sol("Compare character codes", "O(n)", "O(1)", "Walk the two words together and stop at the first position where the lower-case letters differ.",
                           "a = input()\nb = input()\nans = 0\nfor x, y in zip(a, b):\n    x, y = ord(x.lower()), ord(y.lower())\n    if x != y:\n        ans = -1 if x < y else 1\n        break\nprint(ans)\n")])


# ------------------------------------------------------------ CF 96A Football
def o96a(text):
    s = text.strip()
    return "YES\n" if max(len(list(g)) for _, g in itertools.groupby(s)) >= 7 else "NO\n"


def g96a(rng):
    parts = []
    for _ in range(rng.randint(1, 6)):
        parts.append(rng.choice("01") * rng.randint(1, 9))
    return "".join(parts)[:100] + "\n"


CF96A = cf(96, "A", "football", "Football", "Easy", ["strings", "implementation"],
           desc=["A coach lines up football players in a row. Every player belongs to one of two teams, written as <code>0</code> and <code>1</code>. The coach calls a position <i>dangerous</i> if there are <b>at least seven</b> players of the same team standing next to each other.",
                 "Print <code>YES</code> if the row contains a dangerous situation and <code>NO</code> otherwise."],
           examples=[E(input="1001001\n", expected="NO\n"), E(input="1000000001\n", expected="YES\n", why="Eight zeros in a row.")],
           constraints=["1 <= length of the string <= 100", "The string contains only the characters 0 and 1"],
           hints=["You need the length of the longest block of equal characters.", "Walk through the string and keep the length of the current run.", "Alternatively check whether the string contains seven zeros or seven ones as a substring."],
           starter="row = input()\n# print YES or NO\n",
           edges=["0\n", "0000000\n", "000000\n", "1111111111\n", "0101010101\n", "00000001111111\n", "1000000\n"], oracle=o96a, gen=g96a,
           solutions=[sol("Substring check", "O(n)", "O(1)", "Seven equal neighbours means the string contains '0000000' or '1111111'.",
                          "s = input()\nprint('YES' if '0000000' in s or '1111111' in s else 'NO')\n"),
                      sol("Run length scan", "O(n)", "O(1)", "Track how long the current run of equal characters is and remember the longest.",
                          "s = input()\nbest = run = 1\nfor i in range(1, len(s)):\n    run = run + 1 if s[i] == s[i - 1] else 1\n    best = max(best, run)\nprint('YES' if best >= 7 else 'NO')\n")])


# ------------------------------------------------------------ CF 118A String Task
def o118a(text):
    s = text.strip()
    return "".join("." + c.lower() for c in s if c.lower() not in "aoyeui") + "\n"


def g118a(rng):
    return "".join(rng.choice("aAbBcCdeEyYzZiIoOuUxX") for _ in range(rng.randint(1, 12))) + "\n"


CF118A = cf(118, "A", "string-task", "String Task", "Easy", ["strings", "implementation"],
            desc=["Transform a word in three steps: (1) delete every vowel, where the vowels are the letters <code>A, O, Y, E, U, I</code> in either case; (2) put a dot <code>.</code> in front of each remaining letter; (3) write every letter in lower case.",
                  "Print the resulting string (an empty line if every letter was a vowel)."],
            examples=[E(input="tour\n", expected=".t.r\n"), E(input="Codeforces\n", expected=".c.d.f.r.c.s\n"), E(input="aBAcAba\n", expected=".b.c.b\n")],
            constraints=["1 <= length <= 100", "The word contains only uppercase and lowercase Latin letters"],
            hints=["Lower-case the word first so that the vowel test is simple.", "Skip a character when it is one of 'aoyeui'.", "For every other character output '.' followed by the character."],
            starter="word = input()\n# build and print the transformed string\n",
            edges=["a\n", "b\n", "AEIOUY\n", "yYbB\n", "XYZ\n", "bcdfg\n"], oracle=o118a, gen=g118a,
            solutions=[sol("Filter and join", "O(n)", "O(n)", "Lower-case, drop vowels, and prefix each remaining consonant with a dot.",
                           "s = input().lower()\nprint(''.join('.' + c for c in s if c not in 'aoyeui'))\n"),
                       sol("Regular expression", "O(n)", "O(n)", "Remove the vowels with a regex substitution, then insert a dot before every character.",
                           "import re\ns = re.sub('[aoyeui]', '', input().lower())\nprint(re.sub('(.)', r'.\\1', s))\n")])


# ------------------------------------------------------------ CF 263A Beautiful Matrix
def o263a(text):
    g = [list(map(int, ln.split())) for ln in text.strip().split("\n")]
    start = next((i, j) for i in range(5) for j in range(5) if g[i][j] == 1)
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in ((u[0] + 1, u[1]), (u[0] - 1, u[1]), (u[0], u[1] + 1), (u[0], u[1] - 1)):
            if 0 <= v[0] < 5 and 0 <= v[1] < 5 and v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return "%d\n" % dist[(2, 2)]


def g263a(rng):
    i, j = rng.randrange(5), rng.randrange(5)
    return "".join(" ".join("1" if (a, b) == (i, j) else "0" for b in range(5)) + "\n" for a in range(5))


CF263A = cf(263, "A", "beautiful-matrix", "Beautiful Matrix", "Easy", ["implementation", "math"],
            desc=["A <code>5 x 5</code> matrix contains twenty-four zeros and a single <code>1</code>. In one move you may swap two <b>neighbouring rows</b> or two <b>neighbouring columns</b>. The matrix is called beautiful when the <code>1</code> sits in the exact centre (third row, third column).",
                  "Print the minimum number of moves needed to make the matrix beautiful."],
            examples=[E(input="0 0 0 0 0\n0 0 0 0 1\n0 0 0 0 0\n0 0 0 0 0\n0 0 0 0 0\n", expected="3\n", why="The 1 is in row 2, column 5 (counting from 1): it needs one row swap and two column swaps to reach row 3, column 3."),
                      E(input="0 0 0 0 0\n0 0 0 0 0\n0 0 1 0 0\n0 0 0 0 0\n0 0 0 0 0\n", expected="0\n")],
            constraints=["The input is five lines with five integers each", "Exactly one of the 25 numbers is 1, the others are 0"],
            hints=["A row swap moves the 1 one row up or down; a column swap moves it one column left or right.", "So the number of moves is the distance of the 1 from the centre measured in rows plus columns.",
                   "Find the row and column of the 1 and print |row - 2| + |col - 2| (0-based)."],
            starter="matrix = [list(map(int, input().split())) for _ in range(5)]\n# find the 1 and print the number of moves\n",
            edges=["1 0 0 0 0\n0 0 0 0 0\n0 0 0 0 0\n0 0 0 0 0\n0 0 0 0 0\n", "0 0 0 0 0\n0 0 0 0 0\n0 0 0 0 0\n0 0 0 0 0\n0 0 0 0 1\n", "0 0 0 0 0\n0 0 0 0 0\n0 1 0 0 0\n0 0 0 0 0\n0 0 0 0 0\n"], oracle=o263a, gen=g263a,
            solutions=[sol("Manhattan distance to the centre", "O(1)", "O(1)", "Each move changes either the row or the column of the 1 by one, so the answer is the Manhattan distance to cell (2, 2).",
                           "for i in range(5):\n    row = input().split()\n    if '1' in row:\n        print(abs(i - 2) + abs(row.index('1') - 2))\n")])


# ------------------------------------------------------------ CF 339A Helpful Maths
def o339a(text):
    return "+".join(map(str, sorted(map(int, text.strip().split("+"))))) + "\n"


def g339a(rng):
    return "+".join(str(rng.randint(1, 3)) for _ in range(rng.randint(1, 8))) + "\n"


CF339A = cf(339, "A", "helpful-maths", "Helpful Maths", "Easy", ["strings", "sorting", "implementation"],
            desc=["A student can only add numbers that appear in non-decreasing order. You are given a sum such as <code>3+2+1</code>, made of the numbers <code>1</code>, <code>2</code> and <code>3</code> joined by plus signs, in arbitrary order.",
                  "Rearrange the terms so that they are in non-decreasing order and print the new sum in the same format."],
            examples=[E(input="3+2+1\n", expected="1+2+3\n"), E(input="1+1+3+1+3\n", expected="1+1+1+3+3\n"), E(input="2\n", expected="2\n")],
            constraints=["The string has at most 100 characters", "It contains only the digits 1, 2, 3 and plus signs", "No plus sign is first or last"],
            hints=["Split the string on '+' to get the terms.", "Sort the terms.", "Join them back together with '+'."],
            starter="s = input()\n# sort the terms\n",
            edges=["1\n", "3+3+3\n", "1+2+3\n", "3+1\n", "2+1+2+1+2+1\n"], oracle=o339a, gen=g339a,
            solutions=[sol("Split, sort, join", "O(n log n)", "O(n)", "Split on plus signs, sort the digits and join again.",
                           "print('+'.join(sorted(input().split('+'))))\n"),
                       sol("Counting sort over three values", "O(n)", "O(1)", "There are only the digits 1, 2 and 3, so count them and print them in order.",
                           "s = input().split('+')\nout = []\nfor d in '123':\n    out += [d] * s.count(d)\nprint('+'.join(out))\n")])


# ------------------------------------------------------------ CF 266A Stones on the Table
def o266a(text):
    _, s = text.split()
    best = {c: 0 for c in "RGB"}
    # best[c] = longest subsequence with no equal neighbours that ends with colour c
    for ch in s:
        cand = max([best[c] for c in "RGB" if c != ch] + [0]) + 1
        best[ch] = max(best[ch], cand)
    return "%d\n" % (len(s) - max(best.values()))


def g266a(rng):
    n = rng.randint(1, 12)
    return "%d\n%s\n" % (n, "".join(rng.choice("RGB"[:rng.randint(2, 3)]) for _ in range(n)))


CF266A = cf(266, "A", "stones-on-the-table", "Stones on the Table", "Easy", ["implementation", "greedy"],
            desc=["There are <code>n</code> stones in a row, each coloured red (<code>R</code>), green (<code>G</code>) or blue (<code>B</code>). You may take stones away; the remaining stones close up. You want no two neighbouring stones to have the same colour.",
                  "Print the minimum number of stones to remove."],
            examples=[E(input="3\nRRG\n", expected="1\n"), E(input="5\nRRRRR\n", expected="4\n"), E(input="4\nBRBG\n", expected="0\n")],
            constraints=["1 <= n <= 50", "The string has length n and uses only R, G, B"],
            hints=["Only stones that touch a stone of the same colour are a problem.", "In every block of equal colours, exactly one stone can stay.", "So the answer is the number of positions i where s[i] == s[i - 1]."],
            starter="n = int(input())\ns = input()\n# print the number of stones to remove\n",
            edges=["1\nR\n", "2\nRR\n", "2\nRG\n", "6\nRGBRGB\n", "6\nBBBGGG\n"], oracle=o266a, gen=g266a,
            solutions=[sol("Count equal neighbours", "O(n)", "O(1)", "Each stone equal to its left neighbour has to go.",
                           "n = int(input())\ns = input()\nprint(sum(1 for i in range(1, n) if s[i] == s[i - 1]))\n"),
                       sol("Count runs", "O(n)", "O(1)", "The stones that remain are one per block of equal colours, so the answer is n minus the number of blocks.",
                           "from itertools import groupby\nn = int(input())\ns = input()\nprint(n - sum(1 for _ in groupby(s)))\n")])


# ------------------------------------------------------------ CF 69A Young Physicist
def o69a(text):
    rows = [list(map(int, ln.split())) for ln in text.strip().split("\n")[1:]]
    return "YES\n" if all(sum(col) == 0 for col in zip(*rows)) else "NO\n"


def g69a(rng):
    n = rng.randint(1, 6)
    vs = [[rng.randint(-5, 5) for _ in range(3)] for _ in range(n)]
    if rng.random() < 0.5:
        vs[-1] = [-sum(v[k] for v in vs[:-1]) for k in range(3)]
    return lines(n, *[" ".join(map(str, v)) for v in vs])


CF69A = cf(69, "A", "young-physicist", "Young Physicist", "Easy", ["math", "implementation"],
           desc=["A body in space is pulled by <code>n</code> forces. Every force is a vector given by three integer components <code>x y z</code>. The body stays in equilibrium exactly when the sum of all force vectors is the zero vector.",
                 "Print <code>YES</code> if the body is in equilibrium and <code>NO</code> otherwise."],
           examples=[E(input="3\n4 1 7\n-2 4 -1\n1 -5 -3\n", expected="NO\n"), E(input="3\n3 -1 7\n-5 2 -4\n2 -1 -3\n", expected="YES\n")],
           constraints=["1 <= n <= 100", "-100 <= x, y, z <= 100"],
           hints=["Add the vectors component by component.", "Keep three running sums, one per axis.", "Print YES only if all three sums are zero."],
           starter="n = int(input())\n# sum the three components over all forces\n",
           edges=["1\n0 0 0\n", "1\n1 0 0\n", "2\n1 2 3\n-1 -2 -3\n", "2\n5 5 5\n-5 -5 -4\n"], oracle=o69a, gen=g69a,
           solutions=[sol("Three running sums", "O(n)", "O(1)", "Maintain the sum of the x, y and z components and check that all are zero.",
                          "n = int(input())\nsx = sy = sz = 0\nfor _ in range(n):\n    x, y, z = map(int, input().split())\n    sx += x\n    sy += y\n    sz += z\nprint('YES' if sx == sy == sz == 0 else 'NO')\n"),
                      sol("Transpose and sum", "O(n)", "O(n)", "Read all vectors, transpose them with zip and sum each coordinate list.",
                          "n = int(input())\nrows = [list(map(int, input().split())) for _ in range(n)]\nprint('YES' if all(sum(c) == 0 for c in zip(*rows)) else 'NO')\n")])


# ------------------------------------------------------------ CF 160A Twins
def o160a(text):
    _, line = text.strip().split("\n")
    coins = list(map(int, line.split()))
    total = sum(coins)
    for k in range(1, len(coins) + 1):
        if any(sum(c) * 2 > total for c in itertools.combinations(coins, k)):
            return "%d\n" % k


def g160a(rng):
    n = rng.randint(1, 9)
    return lines(n, " ".join(str(rng.randint(1, 10)) for _ in range(n)))


CF160A = cf(160, "A", "twins", "Twins", "Easy", ["greedy", "sortings"],
            desc=["You have <code>n</code> coins with given values and you want to split them between yourself and your twin. You take some coins, and the rest go to your twin. To feel fair you want the total value you take to be <b>strictly greater</b> than the total value left for your twin, but you also want to take as <b>few coins</b> as possible.",
                  "Print the minimum number of coins you must take."],
            examples=[E(input="2\n3 3\n", expected="2\n", why="One coin gives 3 against 3, which is not strictly more."), E(input="3\n2 1 2\n", expected="2\n", why="Take both 2s: 4 against 1.")],
            constraints=["1 <= n <= 100", "1 <= value <= 100"],
            hints=["To reach a strict majority with as few coins as possible, which coins should you take first?", "Sort the coins from largest to smallest and keep taking while your sum is not larger than the rest.",
                   "Stop as soon as your sum is greater than total - your sum."],
            starter="n = int(input())\ncoins = list(map(int, input().split()))\n# print the minimum number of coins\n",
            edges=["1\n1\n", "2\n1 1\n", "2\n5 1\n", "4\n1 1 1 1\n", "5\n9 1 1 1 1\n"], oracle=o160a, gen=g160a,
            solutions=[sol("Greedy on the largest coins", "O(n log n)", "O(n)", "Always take the biggest remaining coin until your total exceeds half of the overall total.",
                           "n = int(input())\ncoins = sorted(map(int, input().split()), reverse=True)\ntotal = sum(coins)\nmine = 0\nfor k, c in enumerate(coins, 1):\n    mine += c\n    if mine * 2 > total:\n        print(k)\n        break\n"),
                       sol("Sorted prefix check", "O(n log n)", "O(n)", "Build prefix sums of the descending coins and find the first prefix with a sum greater than the suffix.",
                           "from itertools import accumulate\nn = int(input())\ncoins = sorted(map(int, input().split()), reverse=True)\ntotal = sum(coins)\nprint(next(k for k, s in enumerate(accumulate(coins), 1) if 2 * s > total))\n")])


# ------------------------------------------------------------ CF 1A Theatre Square
def o1a(text):
    n, m, a = map(int, text.split())
    tx = sum(1 for x in range(0, n, a))
    ty = sum(1 for y in range(0, m, a))
    return "%d\n" % (tx * ty)


def g1a(rng):
    return "%d %d %d\n" % (rng.randint(1, 60), rng.randint(1, 60), rng.randint(1, 12))


CF1A = cf(1, "A", "theatre-square", "Theatre Square", "Easy", ["math"],
          desc=["A rectangular square in a city measures <code>n</code> by <code>m</code> metres and must be paved with square flagstones of size <code>a</code> by <code>a</code>. Flagstones may extend beyond the edge of the square, but they cannot be broken, every point of the square must be covered, and the sides of the stones must be parallel to the sides of the square.",
                "Print the least number of flagstones needed."],
          examples=[E(input="6 6 4\n", expected="4\n", why="Two stones are needed along each side."), E(input="7 5 3\n", expected="6\n")],
          constraints=["1 <= n, m, a <= 10^9", "The answer can exceed 32-bit integers (Python has no such problem)"],
          hints=["The two dimensions are independent: how many stones fit along one side of length n?", "Along a side of length n you need ceil(n / a) stones.", "The answer is the product ceil(n / a) * ceil(m / a). Use integer arithmetic: (n + a - 1) // a."],
          starter="n, m, a = map(int, input().split())\n# print the number of flagstones\n",
          edges=["1 1 1\n", "1 1 5\n", "10 10 10\n", "10 10 3\n", "59 1 7\n"], oracle=o1a, gen=g1a,
          solutions=[sol("Ceiling division", "O(1)", "O(1)", "(n + a - 1) // a is the ceiling of n / a. Multiply the counts for both sides.",
                         "n, m, a = map(int, input().split())\nprint(((n + a - 1) // a) * ((m + a - 1) // a))\n"),
                     sol("Using math.ceil", "O(1)", "O(1)", "The same with floating point ceil; for the small values of these tests this is exact.",
                         "import math\nn, m, a = map(int, input().split())\nprint(math.ceil(n / a) * math.ceil(m / a))\n")])


# ------------------------------------------------------------ CF 131A cAPS lOCK
def o131a(text):
    w = text.strip()
    if w.isupper() or (w[0].islower() and w[1:] == w[1:].upper()):
        return w.swapcase() + "\n"
    return w + "\n"


def g131a(rng):
    n = rng.randint(1, 7)
    w = "".join(rng.choice("abcxyz") for _ in range(n))
    r = rng.random()
    if r < 0.25:
        return w.upper() + "\n"
    if r < 0.5:
        return w[0].lower() + w[1:].upper() + "\n"
    if r < 0.65:
        return w.capitalize() + "\n"
    return "".join(c.upper() if rng.random() < 0.5 else c for c in w) + "\n"


CF131A = cf(131, "A", "caps-lock", "cAPS lOCK", "Easy", ["strings", "implementation"],
            desc=["A word was typed with the Caps Lock key accidentally on. We say this has happened if either (a) <b>all</b> letters of the word are uppercase, or (b) all letters except the first one are uppercase and the first letter is lowercase (a one-letter lowercase word also counts).",
                  "If the word was typed with Caps Lock on, print it with the case of every letter flipped. Otherwise print the word unchanged."],
            examples=[E(input="cAPS\n", expected="Caps\n"), E(input="Lock\n", expected="Lock\n"), E(input="hELLO\n", expected="Hello\n"), E(input="HTTP\n", expected="http\n"), E(input="z\n", expected="Z\n")],
            constraints=["1 <= length <= 100", "The word consists of English letters"],
            hints=["Write the two conditions as separate tests.", "Condition (a): word.isupper(). Condition (b): the first letter is lowercase and word[1:] is uppercase (an empty remainder also qualifies).",
                   "When a condition holds, flip all letters with swapcase()."],
            starter="word = input()\n# print the corrected word\n",
            edges=["a\n", "A\n", "ab\n", "aB\n", "Ab\n", "AB\n", "aBC\n", "AbC\n"], oracle=o131a, gen=g131a,
            solutions=[sol("Two conditions", "O(n)", "O(n)", "Check both cases of the mistake with string methods and swap case when one applies.",
                           "w = input()\nif w.isupper() or (w[0].islower() and w[1:] == w[1:].upper()):\n    w = w.swapcase()\nprint(w)\n"),
                       sol("Compare with the flipped word", "O(n)", "O(n)", "The word is a Caps Lock mistake exactly when it equals its own flipped version in the 'Capitalised' or 'lower' pattern: either flip(w) is all lower, or flip(w) is a capitalised word.",
                           "w = input()\nf = w.swapcase()\nprint(f if f.islower() or f == f.capitalize() else w)\n")])


# ------------------------------------------------------------ CF 546A Soldier and Bananas
def o546a(text):
    k, n, w = map(int, text.split())
    cost = sum(i * k for i in range(1, w + 1))
    return "%d\n" % max(0, cost - n)


def g546a(rng):
    return "%d %d %d\n" % (rng.randint(1, 6), rng.randint(0, 60), rng.randint(1, 9))


CF546A = cf(546, "A", "soldier-and-bananas", "Soldier and Bananas", "Easy", ["implementation", "math", "brute-force"],
            desc=["A soldier wants to buy <code>w</code> bananas in a shop. The first banana costs <code>k</code> dollars, the second costs <code>2k</code>, the third <code>3k</code>, and so on: the <code>i</code>-th banana costs <code>i * k</code> dollars.",
                  "The soldier has <code>n</code> dollars. Print how many dollars he has to borrow from a friend to buy all <code>w</code> bananas (print <code>0</code> if he has enough)."],
            examples=[E(input="3 17 4\n", expected="13\n", why="The bananas cost 3 + 6 + 9 + 12 = 30 and he has 17.")],
            constraints=["1 <= k, w <= 1000", "0 <= n <= 10^9"],
            hints=["Compute the total price with a loop over i = 1..w.", "The sum 1 + 2 + ... + w equals w * (w + 1) / 2.", "Borrow max(0, total - n)."],
            starter="k, n, w = map(int, input().split())\n# print the amount to borrow\n",
            edges=["1 0 1\n", "1 100 1\n", "5 30 3\n", "5 90 3\n", "6 1 9\n"], oracle=o546a, gen=g546a,
            solutions=[sol("Loop over the bananas", "O(w)", "O(1)", "Add up i * k for every banana and subtract the money he has.",
                           "k, n, w = map(int, input().split())\ntotal = sum(i * k for i in range(1, w + 1))\nprint(max(0, total - n))\n"),
                       sol("Triangular number formula", "O(1)", "O(1)", "The price is k * w * (w + 1) / 2.",
                           "k, n, w = map(int, input().split())\nprint(max(0, k * w * (w + 1) // 2 - n))\n")])


# ------------------------------------------------------------ CF 734A Anton and Danik
def o734a(text):
    _, s = text.split()
    a, d = s.count("A"), s.count("D")
    return ("Anton" if a > d else "Danik" if d > a else "Friendship") + "\n"


def g734a(rng):
    n = rng.randint(1, 10)
    return "%d\n%s\n" % (n, "".join(rng.choice("AD") for _ in range(n)))


CF734A = cf(734, "A", "anton-and-danik", "Anton and Danik", "Easy", ["implementation", "strings"],
            desc=["Anton and Danik played <code>n</code> games. For every game the record says who won: <code>A</code> for Anton or <code>D</code> for Danik. There were no draws.",
                  "Print <code>Anton</code> if he won more games, <code>Danik</code> if she won more, and <code>Friendship</code> if both won the same number."],
            examples=[E(input="6\nADAAAA\n", expected="Anton\n"), E(input="7\nDDDAADA\n", expected="Danik\n"), E(input="6\nDADADA\n", expected="Friendship\n")],
            constraints=["1 <= n <= 100000", "The record has exactly n characters, each A or D"],
            hints=["Count the A's and the D's.", "Compare the two counts.", "Print the matching word."],
            starter="n = int(input())\nrecord = input()\n# print the winner\n",
            edges=["1\nA\n", "1\nD\n", "2\nAD\n", "5\nAAAAA\n", "4\nDDAA\n"], oracle=o734a, gen=g734a,
            solutions=[sol("Count characters", "O(n)", "O(1)", "Count both letters and compare.",
                           "n = int(input())\ns = input()\na, d = s.count('A'), s.count('D')\nprint('Anton' if a > d else 'Danik' if d > a else 'Friendship')\n"),
                       sol("Balance counter", "O(n)", "O(1)", "Add 1 for each A and subtract 1 for each D; the sign of the balance decides.",
                           "n = int(input())\nbalance = sum(1 if c == 'A' else -1 for c in input())\nprint('Anton' if balance > 0 else 'Danik' if balance < 0 else 'Friendship')\n")])


# ------------------------------------------------------------ CF 116A Tram
def o116a(text):
    rows = [tuple(map(int, ln.split())) for ln in text.strip().split("\n")[1:]]
    cur = best = 0
    for out, inn in rows:
        cur = cur - out + inn
        best = max(best, cur)
    return "%d\n" % best


def g116a(rng):
    n = rng.randint(2, 8)
    cur, rows = 0, []
    for i in range(n):
        out = cur if i == n - 1 else rng.randint(0, cur)
        inn = 0 if i == n - 1 else rng.randint(0, 6)
        rows.append("%d %d" % (out, inn))
        cur = cur - out + inn
    return lines(n, *rows)


CF116A = cf(116, "A", "tram", "Tram", "Easy", ["implementation"],
            desc=["A tram line has <code>n</code> stops. At stop <code>i</code> first <code>a</code> passengers get off and then <code>b</code> passengers get on. The tram is empty before the first stop (so <code>a = 0</code> there) and empty after the last stop (everyone gets off and nobody boards at the last stop).",
                  "Print the smallest tram capacity that is enough to carry all passengers, that is, the largest number of passengers inside the tram at any moment."],
            examples=[E(input="4\n0 3\n2 5\n4 2\n4 0\n", expected="6\n", why="After the stops the tram holds 3, 6, 4 and 0 passengers.")],
            constraints=["2 <= n <= 1000", "0 <= a, b <= 1000", "The data is consistent: nobody leaves who is not on board"],
            hints=["Keep the current number of passengers.", "At each stop subtract those who leave, then add those who enter.", "Record the maximum after boarding."],
            starter="n = int(input())\n# simulate the tram\n",
            edges=["2\n0 5\n5 0\n", "2\n0 0\n0 0\n", "3\n0 4\n4 4\n8 0\n", "3\n0 7\n7 1\n1 0\n"], oracle=o116a, gen=g116a,
            solutions=[sol("Simulate", "O(n)", "O(1)", "Update the passenger count stop by stop and remember its maximum.",
                           "n = int(input())\ncur = best = 0\nfor _ in range(n):\n    a, b = map(int, input().split())\n    cur += b - a\n    best = max(best, cur)\nprint(best)\n"),
                       sol("Prefix sums of net change", "O(n)", "O(n)", "The count after each stop is a prefix sum of (b - a); the answer is the largest prefix sum.",
                           "from itertools import accumulate\nn = int(input())\nnet = []\nfor _ in range(n):\n    a, b = map(int, input().split())\n    net.append(b - a)\nprint(max(accumulate(net)))\n")])


# ------------------------------------------------------------ CF 144A Arrival of the General
def o144a(text):
    _, line = text.strip().split("\n")
    a = tuple(map(int, line.split()))
    hi, lo = max(a), min(a)
    start = a
    dist = {start: 0}
    q = deque([start])
    while q:
        cur = q.popleft()
        if cur[0] == hi and cur[-1] == lo:
            return "%d\n" % dist[cur]
        for i in range(len(cur) - 1):
            nxt = cur[:i] + (cur[i + 1], cur[i]) + cur[i + 2:]
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                q.append(nxt)


def g144a(rng):
    n = rng.randint(2, 6)
    return lines(n, " ".join(str(rng.randint(1, 6)) for _ in range(n)))


CF144A = cf(144, "A", "arrival-of-the-general", "Arrival of the General", "Easy", ["implementation", "greedy"],
            desc=["<code>n</code> soldiers stand in a line, with the given heights. A general is coming and wants the <b>first</b> soldier in the line to be one of the tallest and the <b>last</b> soldier to be one of the shortest. In one second two <b>neighbouring</b> soldiers can swap places.",
                  "Print the minimum number of seconds needed to arrange the line as the general wants. The remaining soldiers can stand in any order."],
            examples=[E(input="4\n33 44 11 22\n", expected="2\n", why="Swap 33 and 44, then swap 11 and 22."), E(input="7\n10 10 58 31 63 40 76\n", expected="10\n")],
            constraints=["2 <= n <= 100", "1 <= height <= 100"],
            hints=["Only one soldier must end up in front and one at the back. Pick the leftmost tallest soldier and the rightmost shortest soldier.",
                   "Moving the tallest to the front takes (its index) swaps; moving the shortest to the back takes (n - 1 - its index) swaps.",
                   "If the tallest stands to the right of the shortest, one swap serves both (they cross), so subtract 1 in that case."],
            starter="n = int(input())\nheights = list(map(int, input().split()))\n# print the number of swaps\n",
            edges=["2\n1 1\n", "2\n1 2\n", "2\n2 1\n", "3\n5 5 5\n", "4\n1 2 3 4\n", "4\n4 3 2 1\n"], oracle=o144a, gen=g144a,
            solutions=[sol("Index arithmetic", "O(n)", "O(1)", "Take the first index of the maximum and the last index of the minimum; the answer is i + (n - 1 - j), minus 1 if i > j.",
                           "n = int(input())\na = list(map(int, input().split()))\ni = a.index(max(a))\nj = n - 1 - a[::-1].index(min(a))\nprint(i + (n - 1 - j) - (1 if i > j else 0))\n"),
                       sol("Simulate the swaps", "O(n^2)", "O(n)", "Bubble the first tallest soldier to the front with real swaps, then bubble the last shortest soldier to the back.",
                           "n = int(input())\na = list(map(int, input().split()))\nsteps = 0\ni = a.index(max(a))\nwhile i > 0:\n    a[i], a[i - 1] = a[i - 1], a[i]\n    i -= 1\n    steps += 1\nj = n - 1 - a[::-1].index(min(a))\nwhile j < n - 1:\n    a[j], a[j + 1] = a[j + 1], a[j]\n    j += 1\n    steps += 1\nprint(steps)\n")])


# ------------------------------------------------------------ CF 148A Insomnia cure
def o148a(text):
    k, l, m, n, d = map(int, text.split())
    return "%d\n" % sum(1 for i in range(1, d + 1) if any(i % x == 0 for x in (k, l, m, n)))


def g148a(rng):
    return "%d %d %d %d %d\n" % (rng.randint(1, 10), rng.randint(1, 10), rng.randint(1, 10), rng.randint(1, 10), rng.randint(1, 100))


CF148A = cf(148, "A", "insomnia-cure", "Insomnia Cure", "Easy", ["math", "brute-force"],
            desc=["A princess cannot sleep and counts <code>d</code> dragons that run away in order, numbered from 1 to <code>d</code>. She hits every <code>k</code>-th dragon, every <code>l</code>-th, every <code>m</code>-th and every <code>n</code>-th dragon (a dragon hit several times is still one damaged dragon).",
                  "The input is one line with the five integers <code>k l m n d</code>. Print how many of the <code>d</code> dragons are damaged."],
            examples=[E(input="1 2 3 4 12\n", expected="12\n", why="Every dragon is a multiple of 1."), E(input="2 3 4 5 24\n", expected="17\n")],
            constraints=["1 <= k, l, m, n <= 10", "1 <= d <= 10^5"],
            hints=["For each dragon number from 1 to d check whether it is divisible by at least one of the four numbers.", "Use a loop and a counter, or a generator expression with any().",
                   "For very large d you could use inclusion-exclusion, but a simple loop is enough here."],
            starter="k, l, m, n, d = map(int, input().split())\n# print the number of damaged dragons\n",
            edges=["1 1 1 1 1\n", "10 10 10 10 5\n", "2 4 6 8 100\n", "3 5 7 9 50\n"], oracle=o148a, gen=g148a,
            solutions=[sol("Test each dragon", "O(d)", "O(1)", "Check divisibility of every dragon number by the four periods.",
                           "k, l, m, n, d = map(int, input().split())\nprint(sum(1 for i in range(1, d + 1) if i % k == 0 or i % l == 0 or i % m == 0 or i % n == 0))\n"),
                       sol("Mark multiples in an array", "O(d)", "O(d)", "Mark every multiple of each period in a boolean list and count the marked entries.",
                           "k, l, m, n, d = map(int, input().split())\nhit = [False] * (d + 1)\nfor p in (k, l, m, n):\n    for x in range(p, d + 1, p):\n        hit[x] = True\nprint(sum(hit))\n")])


# ------------------------------------------------------------ CF 478A Initial Bet
def o478a(text):
    c = list(map(int, text.split()))
    for b in range(1, 101):
        if 5 * b == sum(c):
            return "%d\n" % b
    return "-1\n"


def g478a(rng):
    if rng.random() < 0.5:
        b = rng.randint(1, 20)
        c = [0] * 5
        for _ in range(5 * b):
            c[rng.randrange(5)] += 1
        return " ".join(map(str, c)) + "\n"
    return " ".join(str(rng.randint(0, 6)) for _ in range(5)) + "\n"


CF478A = cf(478, "A", "initial-bet", "Initial Bet", "Easy", ["implementation"],
            desc=["Five players each start with the same positive number of coins <code>b</code> as an initial bet. They play a game in which coins pass from player to player, but no coin is ever created or destroyed. At the end the five players hold <code>c1 ... c5</code> coins.",
                  "Print the initial bet <code>b</code>, or <code>-1</code> if no positive <code>b</code> could lead to these final holdings."],
            examples=[E(input="2 5 4 0 4\n", expected="3\n", why="Total 15 coins shared by 5 players: 3 each."), E(input="4 5 9 2 1\n", expected="-1\n", why="The total is 21, which is not divisible by 5.")],
            constraints=["0 <= c_i <= 100", "The five numbers are on one line"],
            hints=["The total number of coins stays constant, so total = 5 * b.", "Compute the sum of the five numbers.", "If the sum is a positive multiple of 5 the answer is sum / 5, otherwise -1."],
            starter="c = list(map(int, input().split()))\n# print the initial bet or -1\n",
            edges=["0 0 0 0 0\n", "1 1 1 1 1\n", "5 0 0 0 0\n", "100 100 100 100 100\n", "1 2 3 4 5\n"], oracle=o478a, gen=g478a,
            solutions=[sol("Divisibility check", "O(1)", "O(1)", "The sum must be a positive multiple of five.",
                           "c = list(map(int, input().split()))\ns = sum(c)\nprint(s // 5 if s > 0 and s % 5 == 0 else -1)\n"),
                       sol("Try every bet", "O(100)", "O(1)", "Try each b from 1 to 100 and compare 5 * b with the total.",
                           "c = list(map(int, input().split()))\nans = -1\nfor b in range(1, 101):\n    if 5 * b == sum(c):\n        ans = b\nprint(ans)\n")])


# ------------------------------------------------------------ CF 427A Police Recruits
def o427a(text):
    ev = list(map(int, text.strip().split("\n")[1].split()))
    free = untreated = 0
    for e in ev:
        if e > 0:
            free += e
        elif free:
            free -= 1
        else:
            untreated += 1
    return "%d\n" % untreated


def g427a(rng):
    n = rng.randint(1, 12)
    return lines(n, " ".join(str(rng.choice([-1, -1, -1, 1, 1, 2, 3])) for _ in range(n)))


CF427A = cf(427, "A", "police-recruits", "Police Recruits", "Easy", ["implementation"],
            desc=["A police department hires recruits and fights crimes. The events happen in order. A positive number <code>x</code> means that <code>x</code> new officers join; a crime is written as <code>-1</code>. One officer investigates at most one crime in his whole life. A crime that happens when no free officer is available stays <b>untreated</b>, and officers who join later do not take over old crimes.",
                  "Print the number of untreated crimes."],
            examples=[E(input="3\n-1 -1 1\n", expected="2\n"), E(input="8\n1 -1 1 -1 -1 1 1 1\n", expected="1\n"), E(input="11\n-1 -1 2 -1 -1 -1 -1 -1 -1 -1 -1\n", expected="8\n", why="The first two crimes happen before anyone is hired. The two new officers then handle two of the next eight crimes and the other six stay untreated: 2 + 6 = 8.")],
            constraints=["1 <= n <= 10^5", "Each event is -1 or an integer from 1 to 10"],
            hints=["Keep the number of free officers.", "A positive event adds to it. A crime uses one free officer if there is one.", "Otherwise increase the untreated counter."],
            starter="n = int(input())\nevents = list(map(int, input().split()))\n# print the number of untreated crimes\n",
            edges=["1\n-1\n", "1\n5\n", "2\n1 -1\n", "2\n-1 1\n", "5\n1 1 -1 -1 -1\n"], oracle=o427a, gen=g427a,
            solutions=[sol("Free officers counter", "O(n)", "O(1)", "Track free officers; a crime consumes one when available, otherwise it is untreated.",
                           "n = int(input())\nfree = bad = 0\nfor e in map(int, input().split()):\n    if e > 0:\n        free += e\n    elif free:\n        free -= 1\n    else:\n        bad += 1\nprint(bad)\n"),
                       sol("Balance with a floor", "O(n)", "O(1)", "Keep a running balance of officers minus crimes and let it dip below zero only as a counter: whenever the balance would go negative, count a missed crime and reset it to 0.",
                           "n = int(input())\nbalance = bad = 0\nfor e in map(int, input().split()):\n    balance += e\n    if balance < 0:\n        bad += 1\n        balance = 0\nprint(bad)\n")])


# ------------------------------------------------------------ CF 122A Lucky Division
def _lucky_numbers(limit):
    out = []
    for length in range(1, 5):
        for digits in itertools.product("47", repeat=length):
            v = int("".join(digits))
            if v <= limit:
                out.append(v)
    return out


def o122a(text):
    n = int(text)
    return "YES\n" if any(n % l == 0 for l in _lucky_numbers(n)) else "NO\n"


def g122a(rng):
    return "%d\n" % rng.randint(1, 1000)


CF122A = cf(122, "A", "lucky-division", "Lucky Division", "Easy", ["brute-force", "number-theory"],
            desc=["A <i>lucky number</i> is a positive integer whose decimal digits are only <code>4</code> and <code>7</code>, such as 4, 47, 744. A number is <i>almost lucky</i> if it can be divided evenly by at least one lucky number.",
                  "Given <code>n</code>, print <code>YES</code> if it is almost lucky and <code>NO</code> otherwise."],
            examples=[E(input="47\n", expected="YES\n", why="47 is lucky itself."), E(input="16\n", expected="YES\n", why="16 is divisible by 4."), E(input="78\n", expected="NO\n")],
            constraints=["1 <= n <= 1000"],
            hints=["There are only a few lucky numbers up to 1000: 4, 7, 44, 47, 74, 77, 444, 447, 474, 477, 744, 747, 774, 777.", "Test n against each of them.",
                   "You can also test every divisor d of n and check whether all its digits are 4 or 7."],
            starter="n = int(input())\n# print YES or NO\n",
            edges=["1\n", "4\n", "7\n", "28\n", "1000\n", "777\n", "13\n"], oracle=o122a, gen=g122a,
            solutions=[sol("Check all divisors", "O(n)", "O(1)", "For every divisor d of n, test whether d consists only of the digits 4 and 7.",
                           "n = int(input())\nok = any(n % d == 0 and set(str(d)) <= {'4', '7'} for d in range(1, n + 1))\nprint('YES' if ok else 'NO')\n"),
                       sol("Generate the lucky numbers", "O(1)", "O(1)", "Generate all lucky numbers up to 1000 by building them digit by digit and test divisibility.",
                           "n = int(input())\nlucky = [4, 7]\nfor x in lucky:\n    for d in (4, 7):\n        y = x * 10 + d\n        if y <= 1000:\n            lucky.append(y)\nprint('YES' if any(n % x == 0 for x in lucky) else 'NO')\n")])


# ------------------------------------------------------------ CF 58A Chat room
def o58a(text):
    return "YES\n" if re.search("h.*e.*l.*l.*o", text.strip()) else "NO\n"


def g58a(rng):
    if rng.random() < 0.5:
        s = "".join(c + "".join(rng.choice("hxlo") for _ in range(rng.randint(0, 2))) for c in "hello")
        if rng.random() < 0.4:
            s = s[:rng.randint(1, len(s))]
        return s + "\n"
    return "".join(rng.choice("helo") for _ in range(rng.randint(1, 12))) + "\n"


CF58A = cf(58, "A", "chat-room", "Chat Room", "Easy", ["strings", "greedy"],
           desc=["A chat bot greets a user only if a message contains the word <code>hello</code> as a subsequence: its letters must appear in the message in the order h, e, l, l, o, but other letters may be between them.",
                 "Given a message, print <code>YES</code> if the bot will greet the user and <code>NO</code> otherwise."],
           examples=[E(input="ahhellllloou\n", expected="YES\n"), E(input="hlelo\n", expected="NO\n")],
           constraints=["1 <= length <= 100", "The message consists of lowercase letters"],
           hints=["You only need to know how many letters of 'hello' you have matched so far.", "Scan the message once; whenever the current character equals the next unmatched letter of 'hello', advance.",
                  "If all five letters were matched, print YES."],
           starter="s = input()\n# print YES or NO\n",
           edges=["hello\n", "h\n", "helo\n", "hheelllloo\n", "ohlle\n", "xxhxxexxlxxlxxoxx\n"], oracle=o58a, gen=g58a,
           solutions=[sol("Greedy pointer", "O(n)", "O(1)", "Walk through the message and move a pointer in 'hello' each time its next letter is found.",
                          "s = input()\ni = 0\nfor c in s:\n    if i < 5 and c == 'hello'[i]:\n        i += 1\nprint('YES' if i == 5 else 'NO')\n"),
                      sol("Iterator trick", "O(n)", "O(1)", "Use one shared iterator over the message: 'every letter of hello is found in the remaining characters'.",
                          "s = iter(input())\nprint('YES' if all(c in s for c in 'hello') else 'NO')\n")])


# ------------------------------------------------------------ CF 466C Number of Ways
def o466c(text):
    a = list(map(int, text.strip().split("\n")[1].split()))
    n = len(a)
    cnt = 0
    for i in range(1, n - 1):
        for j in range(i + 1, n):
            if sum(a[:i]) == sum(a[i:j]) == sum(a[j:]):
                cnt += 1
    return "%d\n" % cnt


def g466c(rng):
    if rng.random() < 0.6:
        t = rng.randint(-3, 3)
        a = []
        for _ in range(3):
            part = [rng.randint(-2, 3) for _ in range(rng.randint(0, 3))]
            a += part + [t - sum(part)]
        return lines(len(a), " ".join(map(str, a)))
    n = rng.randint(1, 12)
    return lines(n, " ".join(str(rng.randint(-2, 3)) for _ in range(n)))


CF466C = cf(466, "C", "number-of-ways", "Number of Ways", "Medium", ["prefix-sums", "counting", "two-pointers"],
            desc=["You are given an array of <code>n</code> integers. Count the ways to cut it into <b>three non-empty contiguous parts</b> so that all three parts have the same sum. Two ways are different when they use different cut positions.",
                  "Print the number of such ways."],
            examples=[E(input="5\n1 2 3 0 3\n", expected="2\n", why="[1,2] [3] [0,3] and [1,2] [3,0] [3]."), E(input="4\n0 1 -1 0\n", expected="1\n"), E(input="2\n4 1\n", expected="0\n", why="Two elements cannot form three parts.")],
            constraints=["1 <= n <= 500000", "-10^9 <= a_i <= 10^9", "The answer can be large; use 64-bit integers in compiled languages"],
            hints=["Let S be the total sum. Each part must sum to S / 3, so S must be divisible by 3.", "Use prefix sums: the first cut must come after a prefix with sum S / 3 and the second cut after a prefix with sum 2S / 3.",
                   "Scan once. At each index i, when the prefix equals 2S / 3 (and i is not the last element), add the number of earlier indices whose prefix equals S / 3."],
            starter="n = int(input())\na = list(map(int, input().split()))\n# count the ways\n",
            edges=["1\n5\n", "3\n0 0 0\n", "4\n0 0 0 0\n", "6\n1 1 1 1 1 1\n", "5\n1 -1 1 -1 0\n", "3\n1 2 3\n"], oracle=o466c, gen=g466c, n_random=24,
            solutions=[sol("Prefix sums, one pass", "O(n)", "O(1)", "Count prefixes equal to S/3 so far; whenever a later prefix equals 2S/3 (before the last element) add that count.",
                           "n = int(input())\na = list(map(int, input().split()))\ns = sum(a)\nif s % 3:\n    print(0)\nelse:\n    third = s // 3\n    pref = ones = ways = 0\n    for i in range(n - 1):\n        pref += a[i]\n        if pref == 2 * third and i >= 1:\n            ways += ones\n        if pref == third:\n            ones += 1\n    print(ways)\n"),
                       sol("Brute force over both cuts", "O(n^2)", "O(n)", "Try every pair of cut positions with prefix sums. Correct but too slow for the largest inputs.",
                           "n = int(input())\na = list(map(int, input().split()))\npre = [0]\nfor x in a:\n    pre.append(pre[-1] + x)\ntotal = pre[n]\nways = 0\nfor i in range(1, n - 1):\n    for j in range(i + 1, n):\n        if pre[i] == pre[j] - pre[i] == total - pre[j]:\n            ways += 1\nprint(ways)\n")])


# ------------------------------------------------------------ CF 189A Cut Ribbon
def o189a(text):
    n, a, b, c = map(int, text.split())
    best = -1
    for x in range(n // a + 1):
        for y in range(n // b + 1):
            rest = n - x * a - y * b
            if rest >= 0 and rest % c == 0:
                best = max(best, x + y + rest // c)
    return "%d\n" % best


def g189a(rng):
    while True:
        a, b, c = rng.randint(1, 8), rng.randint(1, 8), rng.randint(1, 8)
        n = rng.randint(1, 40)
        if o189a("%d %d %d %d" % (n, a, b, c)) != "-1\n":
            return "%d %d %d %d\n" % (n, a, b, c)


CF189A = cf(189, "A", "cut-ribbon", "Cut Ribbon", "Medium", ["dynamic-programming", "brute-force"],
            desc=["A ribbon has length <code>n</code>. You must cut it into pieces so that <b>every piece has length exactly</b> <code>a</code>, <code>b</code> or <code>c</code> and nothing is left over. You want as many pieces as possible.",
                  "The input is one line <code>n a b c</code>. At least one valid way to cut is guaranteed to exist. Print the maximum number of pieces."],
            examples=[E(input="5 5 3 2\n", expected="2\n", why="3 + 2 = 5 gives two pieces."), E(input="7 5 5 2\n", expected="2\n", why="5 + 2 = 7.")],
            constraints=["1 <= n, a, b, c <= 4000", "A valid cutting always exists"],
            hints=["Let f(x) be the largest number of pieces for a ribbon of length x, or -infinity if impossible. f(0) = 0.", "f(x) = 1 + max(f(x - a), f(x - b), f(x - c)) over the choices that keep x non-negative and valid.",
                   "Alternatively loop over how many pieces of lengths a and b you use; the rest must be a multiple of c."],
            starter="n, a, b, c = map(int, input().split())\n# print the maximum number of pieces\n",
            edges=["3 1 1 1\n", "4 2 4 6\n", "10 3 4 5\n", "12 5 7 2\n"], oracle=o189a, gen=g189a,
            solutions=[sol("Unbounded-knapsack DP", "O(n)", "O(n)", "best[x] is the maximum number of pieces for length x (or -1 when impossible), built from x - a, x - b and x - c.",
                           "n, a, b, c = map(int, input().split())\nbest = [0] + [-1] * n\nfor x in range(1, n + 1):\n    for p in (a, b, c):\n        if x >= p and best[x - p] >= 0:\n            best[x] = max(best[x], best[x - p] + 1)\nprint(best[n])\n"),
                       sol("Two loops and a remainder", "O((n / a) * (n / b))", "O(1)", "Try every count x of length-a pieces and y of length-b pieces; the leftover must split into whole pieces of length c.",
                           "n, a, b, c = map(int, input().split())\nbest = -1\nfor x in range(n // a + 1):\n    for y in range((n - x * a) // b + 1):\n        rest = n - x * a - y * b\n        if rest % c == 0:\n            best = max(best, x + y + rest // c)\nprint(best)\n")])


# ============================================================ AtCoder
def abc(contest, letter, kebab, title, diff, tags, **kw):
    return S("abc-%03d%s-%s" % (contest, letter.lower(), kebab), "AtCoder", "ABC%03d%s" % (contest, letter), title, diff, tags,
             "https://atcoder.jp/contests/abc%03d/tasks" % contest, **kw)


# ------------------------------------------------------------ ABC 086 A Product
def o_abc086a(text):
    a, b = map(int, text.split())
    return ("Even" if (a * b) % 2 == 0 else "Odd") + "\n"


def g_abc086a(rng):
    if rng.random() < 0.5:
        return "%d %d\n" % (rng.randrange(1, 10000, 2), rng.randrange(1, 10000, 2))
    return "%d %d\n" % (rng.randint(1, 10000), rng.randint(1, 10000))


ABC086A = abc(86, "A", "product", "Product", "Easy", ["math", "parity"],
              desc=["Two positive integers <code>a</code> and <code>b</code> are given. Decide whether their product <code>a * b</code> is even or odd.", "Print <code>Even</code> or <code>Odd</code>."],
              examples=[E(input="3 4\n", expected="Even\n"), E(input="1 21\n", expected="Odd\n")],
              constraints=["1 <= a, b <= 10000"],
              hints=["A product is even as soon as one factor is even.", "You can compute a * b and test the remainder modulo 2.", "Print 'Even' when (a * b) % 2 == 0."],
              starter="a, b = map(int, input().split())\n# print Even or Odd\n",
              edges=["1 1\n", "2 2\n", "9999 10000\n", "9999 9999\n", "1 2\n"], oracle=o_abc086a, gen=g_abc086a, n_random=22,
              solutions=[sol("Multiply and test", "O(1)", "O(1)", "Compute the product and look at its parity.",
                             "a, b = map(int, input().split())\nprint('Even' if a * b % 2 == 0 else 'Odd')\n"),
                         sol("Parity of the factors", "O(1)", "O(1)", "The product is odd only when both numbers are odd.",
                             "a, b = map(int, input().split())\nprint('Odd' if a % 2 and b % 2 else 'Even')\n")])


# ------------------------------------------------------------ ABC 081 B Shift only
def o_abc081b(text):
    nums = list(map(int, text.strip().split("\n")[1].split()))
    ops = 0
    while all(x % 2 == 0 for x in nums):
        nums = [x // 2 for x in nums]
        ops += 1
    return "%d\n" % ops


def g_abc081b(rng):
    n = rng.randint(1, 6)
    return lines(n, " ".join(str(rng.randint(1, 40) * 2 ** rng.randint(0, 5)) for _ in range(n)))


ABC081B = abc(81, "B", "shift-only", "Shift Only", "Easy", ["math", "bit-manipulation", "simulation"],
              desc=["A blackboard shows <code>n</code> positive integers. One operation can be done only if <b>every</b> number on the board is even; it replaces every number by its half.",
                    "Print the maximum number of times the operation can be performed."],
              examples=[E(input="3\n8 12 40\n", expected="2\n", why="8 12 40 -> 4 6 20 -> 2 3 10, then 3 is odd."), E(input="4\n5 6 8 10\n", expected="0\n"), E(input="2\n1000000000 1000000000\n", expected="9\n")],
              constraints=["1 <= n <= 200", "1 <= a_i <= 10^9"],
              hints=["Simulate: while all numbers are even, halve them all and count.", "The answer is limited by the number that can be halved the fewest times.",
                     "That is the minimum over all numbers of the exponent of 2 in the number."],
              starter="n = int(input())\na = list(map(int, input().split()))\n# print the number of operations\n",
              edges=["1\n1\n", "1\n1024\n", "2\n2 3\n", "3\n16 16 16\n", "3\n7 14 28\n"], oracle=o_abc081b, gen=g_abc081b,
              solutions=[sol("Simulate", "O(n log A)", "O(n)", "Keep halving while all numbers are even.",
                             "n = int(input())\na = list(map(int, input().split()))\nops = 0\nwhile all(x % 2 == 0 for x in a):\n    a = [x // 2 for x in a]\n    ops += 1\nprint(ops)\n"),
                         sol("Minimum power of two", "O(n log A)", "O(1)", "Count the trailing zero bits of each number; the smallest count is the answer.",
                             "n = int(input())\na = list(map(int, input().split()))\nprint(min((x & -x).bit_length() - 1 for x in a))\n")])


# ------------------------------------------------------------ ABC 087 B Coins
def o_abc087b(text):
    a, b, c, x = map(int, text.split())
    return "%d\n" % sum(1 for p in range(a + 1) for q in range(b + 1) for r in range(c + 1) if 500 * p + 100 * q + 50 * r == x)


def g_abc087b(rng):
    return "%d\n%d\n%d\n%d\n" % (rng.randint(0, 6), rng.randint(0, 6), rng.randint(0, 6), 50 * rng.randint(1, 60))


ABC087B = abc(87, "B", "coins", "Coins", "Easy", ["brute-force", "math"],
              desc=["You own <code>A</code> coins worth 500 yen, <code>B</code> coins worth 100 yen and <code>C</code> coins worth 50 yen. Coins of the same value cannot be told apart.",
                    "Count the ways to choose some of the coins so that their total value is exactly <code>X</code> yen. Two ways differ when the numbers of coins of some value differ.",
                    "Input: four lines containing A, B, C and X."],
              examples=[E(input="2\n2\n2\n100\n", expected="2\n", why="One 100-yen coin, or two 50-yen coins."), E(input="5\n1\n0\n150\n", expected="0\n")],
              constraints=["0 <= A, B, C <= 50", "A + B + C >= 1", "50 <= X <= 20000", "X is a multiple of 50"],
              hints=["Choose how many 500-yen, 100-yen and 50-yen coins you take: three nested loops.", "That is at most 51^3 combinations, fast enough.",
                     "Count a combination when 500 * p + 100 * q + 50 * r equals X."],
              starter="a = int(input())\nb = int(input())\nc = int(input())\nx = int(input())\n# count the ways\n",
              edges=["0\n0\n1\n50\n", "1\n0\n0\n500\n", "3\n3\n3\n50\n", "0\n0\n6\n300\n", "6\n6\n6\n1650\n"], oracle=o_abc087b, gen=g_abc087b,
              solutions=[sol("Three nested loops", "O(ABC)", "O(1)", "Try every number of coins of each kind and test the total.",
                             "a = int(input())\nb = int(input())\nc = int(input())\nx = int(input())\nprint(sum(1 for p in range(a + 1) for q in range(b + 1) for r in range(c + 1) if 500 * p + 100 * q + 50 * r == x))\n"),
                         sol("Two loops and a remainder", "O(AB)", "O(1)", "Choose the 500- and 100-yen coins; the rest must be paid with 50-yen coins, so check that the remaining amount is a multiple of 50 within the supply.",
                             "a = int(input())\nb = int(input())\nc = int(input())\nx = int(input())\ncount = 0\nfor p in range(a + 1):\n    for q in range(b + 1):\n        rest = x - 500 * p - 100 * q\n        if rest >= 0 and rest % 50 == 0 and rest // 50 <= c:\n            count += 1\nprint(count)\n")])


# ------------------------------------------------------------ ABC 083 B Some Sums
def o_abc083b(text):
    n, a, b = map(int, text.split())
    return "%d\n" % sum(x for x in range(1, n + 1) if a <= sum(map(int, str(x))) <= b)


def g_abc083b(rng):
    a = rng.randint(1, 15)
    return "%d %d %d\n" % (rng.randint(1, 500), a, rng.randint(a, 25))


ABC083B = abc(83, "B", "some-sums", "Some Sums", "Easy", ["math", "brute-force"],
              desc=["For an integer, its <i>digit sum</i> is the sum of its decimal digits (for example the digit sum of 1234 is 10). Given <code>N</code>, <code>A</code> and <code>B</code>, add up all integers between 1 and <code>N</code> (inclusive) whose digit sum is at least <code>A</code> and at most <code>B</code>.",
                    "Print that total."],
              examples=[E(input="20 2 5\n", expected="84\n", why="The qualifying numbers are 2, 3, 4, 5, 11, 12, 13, 14, 20."), E(input="10 1 2\n", expected="13\n"), E(input="100 4 16\n", expected="4554\n")],
              constraints=["1 <= N <= 10000", "1 <= A <= B <= 36"],
              hints=["N is small, so check every number from 1 to N.", "Compute the digit sum with a loop of % 10 and // 10, or by summing the digits of str(x).", "Add x to the answer when A <= digit sum <= B."],
              starter="n, a, b = map(int, input().split())\n# print the sum\n",
              edges=["1 1 1\n", "9 10 36\n", "100 1 1\n", "999 27 27\n", "500 3 7\n"], oracle=o_abc083b, gen=g_abc083b,
              solutions=[sol("Digit sums via strings", "O(N log N)", "O(1)", "Convert each number to a string and add its digits.",
                             "n, a, b = map(int, input().split())\nprint(sum(x for x in range(1, n + 1) if a <= sum(map(int, str(x))) <= b))\n"),
                         sol("Digit sums by arithmetic", "O(N log N)", "O(1)", "Peel off digits with divmod.",
                             "n, a, b = map(int, input().split())\ntotal = 0\nfor x in range(1, n + 1):\n    s, y = 0, x\n    while y:\n        y, d = divmod(y, 10)\n        s += d\n    if a <= s <= b:\n        total += x\nprint(total)\n")])


# ------------------------------------------------------------ ABC 088 B Card Game for Two
def o_abc088b(text):
    cards = list(map(int, text.strip().split("\n")[1].split()))
    from functools import lru_cache

    @lru_cache(None)
    def best(mask):  # best (mover - other) advantage when the cards of mask remain
        if mask == 0:
            return 0
        return max(cards[i] - best(mask & ~(1 << i)) for i in range(len(cards)) if mask >> i & 1)

    return "%d\n" % best((1 << len(cards)) - 1)


def g_abc088b(rng):
    n = rng.randint(1, 9)
    return lines(n, " ".join(str(rng.randint(1, 100)) for _ in range(n)))


ABC088B = abc(88, "B", "card-game-for-two", "Card Game for Two", "Easy", ["greedy", "sorting", "game-theory"],
              desc=["Alice and Bob play with <code>N</code> cards, each showing a number. They take turns removing <b>one card</b> of their choice, Alice first, until no cards remain. A player's score is the sum of the numbers on his or her cards. Both players play to maximise their own score.",
                    "Print Alice's score minus Bob's score."],
              examples=[E(input="2\n3 1\n", expected="2\n"), E(input="3\n2 7 4\n", expected="5\n", why="Alice takes 7, Bob takes 4, Alice takes 2: 9 - 4 = 5."), E(input="4\n20 18 2 18\n", expected="18\n")],
              constraints=["1 <= N <= 100", "1 <= a_i <= 100"],
              hints=["Taking the largest remaining card is always best for the player whose turn it is.", "Sort the cards in descending order. Alice gets the cards at even positions, Bob at odd positions.",
                     "Subtract Bob's sum from Alice's sum."],
              starter="n = int(input())\ncards = list(map(int, input().split()))\n# print Alice's score minus Bob's score\n",
              edges=["1\n5\n", "2\n5 5\n", "3\n1 1 1\n", "4\n1 2 3 4\n", "5\n100 1 100 1 100\n"], oracle=o_abc088b, gen=g_abc088b,
              solutions=[sol("Sort and alternate", "O(n log n)", "O(n)", "Sort descending; the players alternately get the largest remaining card.",
                             "n = int(input())\na = sorted(map(int, input().split()), reverse=True)\nprint(sum(a[0::2]) - sum(a[1::2]))\n"),
                         sol("Repeatedly remove the maximum", "O(n^2)", "O(n)", "Simulate the game literally: on each turn the mover removes the current maximum.",
                             "n = int(input())\na = list(map(int, input().split()))\ndiff = 0\nsign = 1\nwhile a:\n    m = max(a)\n    a.remove(m)\n    diff += sign * m\n    sign = -sign\nprint(diff)\n")])


# ------------------------------------------------------------ ABC 085 B Kagami Mochi
def o_abc085b(text):
    d = sorted(map(int, text.strip().split("\n")[1:]), reverse=True)
    chain = [1] * len(d)
    for i in range(len(d)):
        for j in range(i):
            if d[j] > d[i]:
                chain[i] = max(chain[i], chain[j] + 1)
    return "%d\n" % max(chain)


def g_abc085b(rng):
    n = rng.randint(1, 10)
    return lines(n, *[rng.randint(1, 8) for _ in range(n)])


ABC085B = abc(85, "B", "kagami-mochi", "Kagami Mochi", "Easy", ["sorting", "sets", "implementation"],
              desc=["A <i>layered rice cake</i> is built by stacking round cakes so that each cake is <b>strictly smaller</b> in diameter than the one below it. You have <code>N</code> round cakes with given diameters (several may share a diameter), and each can be used at most once.",
                    "Print the greatest number of layers you can stack. Input: <code>N</code>, then <code>N</code> lines, each with one diameter."],
              examples=[E(input="4\n10\n8\n8\n6\n", expected="3\n", why="Stack 10, 8 and 6."), E(input="3\n15\n15\n15\n", expected="1\n"), E(input="7\n50\n30\n50\n100\n50\n80\n30\n", expected="4\n")],
              constraints=["1 <= N <= 100", "1 <= d_i <= 100"],
              hints=["Two cakes of the same diameter can never be in the same stack.", "So each distinct diameter can contribute exactly one layer.", "The answer is the number of distinct diameters."],
              starter="n = int(input())\nd = [int(input()) for _ in range(n)]\n# print the maximum number of layers\n",
              edges=["1\n1\n", "2\n1\n2\n", "5\n3\n3\n3\n3\n3\n", "5\n1\n2\n3\n4\n5\n"], oracle=o_abc085b, gen=g_abc085b,
              solutions=[sol("Count distinct diameters", "O(N)", "O(N)", "Each distinct size gives one layer, so use a set.",
                             "n = int(input())\nprint(len({int(input()) for _ in range(n)}))\n"),
                         sol("Sort and build greedily", "O(N log N)", "O(N)", "Sort descending and place a cake whenever it is smaller than the last one placed.",
                             "n = int(input())\nd = sorted((int(input()) for _ in range(n)), reverse=True)\nlayers, last = 0, 10 ** 9\nfor x in d:\n    if x < last:\n        layers += 1\n        last = x\nprint(layers)\n")])


# ------------------------------------------------------------ ABC 085 C Otoshidama
def o_abc085c(text):
    n, y = map(int, text.split())
    for x in range(n, -1, -1):
        for z in range(n - x + 1):
            if 10000 * x + 5000 * (n - x - z) + 1000 * z == y:
                return "%d %d %d\n" % (x, n - x - z, z)
    return "-1 -1 -1\n"


def g_abc085c(rng):
    n = rng.randint(1, 40)
    if rng.random() < 0.6:
        x = rng.randint(0, n)
        yv = rng.randint(0, n - x)
        y = 10000 * x + 5000 * yv + 1000 * (n - x - yv)
    else:
        y = 1000 * rng.randint(1, 10 * n)
    return "%d %d\n" % (n, y)


ABC085C = abc(85, "C", "otoshidama", "Otoshidama", "Medium", ["brute-force", "math"],
              desc=["A new-year envelope holds exactly <code>N</code> bills, each worth 10000, 5000 or 1000 yen, with a total value of <code>Y</code> yen. You do not know how many bills of each kind there are.",
                    "Print three integers <code>x y z</code>: the numbers of 10000-yen, 5000-yen and 1000-yen bills of a possible content. If several contents are possible, print the one with the <b>largest</b> <code>x</code>. If no content is possible print <code>-1 -1 -1</code>."],
              examples=[E(input="9 45000\n", expected="4 0 5\n", why="Also 0 9 0 works, but 4 0 5 has more 10000-yen bills."), E(input="20 196000\n", expected="-1 -1 -1\n")],
              constraints=["1 <= N <= 2000", "1000 <= Y <= 2 * 10^7", "Y is a multiple of 1000"],
              hints=["Choose x and y by two nested loops; then z = N - x - y is determined.", "Check that 10000x + 5000y + 1000z equals Y.",
                     "If you loop x from high to low, the first valid combination you meet has the largest x."],
              starter="n, y = map(int, input().split())\n# print x y z or -1 -1 -1\n",
              edges=["1 1000\n", "1 10000\n", "1 5000\n", "2 3000\n", "3 30000\n", "10 100000\n"], oracle=o_abc085c, gen=g_abc085c,
              solutions=[sol("Two loops", "O(N^2)", "O(1)", "Try all x and y; z follows. Iterate x downwards so the first hit has the largest x.",
                             "n, yen = map(int, input().split())\nfor x in range(n, -1, -1):\n    for y in range(n - x + 1):\n        z = n - x - y\n        if 10000 * x + 5000 * y + 1000 * z == yen:\n            print(x, y, z)\n            raise SystemExit\nprint(-1, -1, -1)\n"),
                         sol("One loop and algebra", "O(N)", "O(1)", "For a fixed x, the other two counts satisfy y + z = N - x and 5y + z = Y/1000 - 10x, so y is determined by a division.",
                             "n, yen = map(int, input().split())\nk = yen // 1000\nfor x in range(n, -1, -1):\n    rem = n - x\n    extra = k - 10 * x - rem  # equals 4 * y\n    if extra >= 0 and extra % 4 == 0 and extra // 4 <= rem:\n        y = extra // 4\n        print(x, y, rem - y)\n        break\nelse:\n    print(-1, -1, -1)\n")])


# ------------------------------------------------------------ ABC 086 C Traveling
def o_abc086c(text):
    rows = [tuple(map(int, ln.split())) for ln in text.strip().split("\n")[1:]]
    pos, now = {(0, 0)}, 0
    for t, x, y in rows:
        for _ in range(t - now):
            pos = {(a + dx, b + dy) for a, b in pos for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
        now = t
        if (x, y) not in pos:
            return "No\n"
    return "Yes\n"


def g_abc086c(rng):
    n = rng.randint(1, 3)
    t, x, y, rows = 0, 0, 0, []
    for _ in range(n):
        dt = rng.randint(1, 6)
        t += dt
        for _ in range(dt):
            dx, dy = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
            x, y = x + dx, y + dy
        rows.append("%d %d %d" % (t, x, y))
    if rng.random() < 0.4:
        i = rng.randrange(n)
        a, b, c = rows[i].split()
        rows[i] = "%s %d %d" % (a, int(b) + rng.choice([-2, -1, 0, 1, 2]), int(c) + rng.choice([-1, 0, 1]))
    return lines(n, *rows)


ABC086C = abc(86, "C", "traveling", "Traveling", "Medium", ["math", "parity", "implementation"],
              desc=["A traveller starts at the point <code>(0, 0)</code> at time <code>0</code>. In every unit of time he <b>must</b> move exactly one step to one of the four neighbouring points: <code>(x + 1, y)</code>, <code>(x - 1, y)</code>, <code>(x, y + 1)</code> or <code>(x, y - 1)</code>. He may not stay still.",
                    "He has a plan with <code>N</code> check-points: at time <code>t_i</code> he wants to be exactly at <code>(x_i, y_i)</code>. Times are increasing. Print <code>Yes</code> if the plan can be carried out and <code>No</code> otherwise.",
                    "Input: <code>N</code>, then <code>N</code> lines <code>t x y</code>."],
              examples=[E(input="2\n3 1 2\n6 1 1\n", expected="Yes\n"), E(input="1\n2 100 100\n", expected="No\n"), E(input="2\n5 1 1\n100 1 1\n", expected="No\n", why="After 5 steps the parity of x + y is odd, but (1, 1) has even x + y.")],
              constraints=["1 <= N <= 100000", "0 < t_1 < t_2 < ... <= 10^5", "0 <= |x|, |y| <= 10^5"],
              hints=["Between two check-points, with dt time units and distance d = |dx| + |dy|, you need d <= dt.", "Every step changes x + y by exactly one, so dt and d must also have the same parity.",
                     "Check both conditions for each leg, starting from (0, 0, 0)."],
              starter="n = int(input())\n# read the plan and print Yes or No\n",
              edges=["1\n1 0 0\n", "1\n1 1 0\n", "1\n2 0 0\n", "1\n3 0 1\n", "2\n2 1 1\n4 0 0\n", "2\n2 1 1\n3 3 3\n"], oracle=o_abc086c, gen=g_abc086c, n_random=24,
              solutions=[sol("Distance and parity per leg", "O(N)", "O(1)", "A leg of dt steps can end at distance d exactly when d <= dt and dt - d is even.",
                             "n = int(input())\nt0 = x0 = y0 = 0\nok = True\nfor _ in range(n):\n    t, x, y = map(int, input().split())\n    dt, d = t - t0, abs(x - x0) + abs(y - y0)\n    if d > dt or (dt - d) % 2:\n        ok = False\n    t0, x0, y0 = t, x, y\nprint('Yes' if ok else 'No')\n"),
                         sol("Simulate reachable positions", "O(sum of t * area)", "O(area)", "Keep the set of positions reachable at the current time and advance it one step at a time. Only suitable for small times.",
                             "n = int(input())\npos = {(0, 0)}\nnow = 0\nok = True\nfor _ in range(n):\n    t, x, y = map(int, input().split())\n    for _ in range(t - now):\n        pos = {(a + dx, b + dy) for a, b in pos for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}\n    now = t\n    if (x, y) not in pos:\n        ok = False\nprint('Yes' if ok else 'No')\n")])


# ------------------------------------------------------------ ARC/ABC 049 C Daydream
def o_abc049c(text):
    return "YES\n" if re.fullmatch("(dream|dreamer|erase|eraser)*", text.strip()) else "NO\n"


def g_abc049c(rng):
    if rng.random() < 0.55:
        s = "".join(rng.choice(["dream", "dreamer", "erase", "eraser"]) for _ in range(rng.randint(1, 4)))
        if rng.random() < 0.4:
            i = rng.randrange(len(s))
            s = s[:i] + rng.choice("dreamsr") + s[i + 1:]
        return s + "\n"
    return "".join(rng.choice("dreamsr") for _ in range(rng.randint(1, 12))) + "\n"


ABC049C = abc(49, "C", "daydream", "Daydream", "Medium", ["strings", "dynamic-programming", "greedy"],
              desc=["A child can say only four words: <code>dream</code>, <code>dreamer</code>, <code>erase</code> and <code>eraser</code>. Whatever he says is the concatenation of such words, one after another, with no spaces. You hear the lowercase string <code>S</code>.",
                    "Print <code>YES</code> if <code>S</code> can be the child's speech, otherwise print <code>NO</code>."],
              examples=[E(input="erasedream\n", expected="YES\n"), E(input="dreameraser\n", expected="YES\n", why="dream + eraser (dreamer + aser would not work)."), E(input="dreamerer\n", expected="NO\n")],
              constraints=["1 <= |S| <= 100000", "S consists of lowercase English letters"],
              hints=["Greedy matching from the left is risky: 'dreamer' and 'dream' share a prefix, so after 'dream' you do not know yet whether 'er' belongs to it.",
                     "Process from the right end instead. Every word ends in a different way and the suffixes do not conflict.",
                     "Or use dp[i] = can the first i letters be built: dp[i] is true if dp[i - len(w)] is true and S ends there with w."],
              starter="s = input()\n# print YES or NO\n",
              edges=["dream\n", "dreamer\n", "erase\n", "eraser\n", "dreamdreamer\n", "dreamerase\n", "dreameraseer\n", "d\n", "dreamererase\n"], oracle=o_abc049c, gen=g_abc049c, n_random=24,
              solutions=[sol("DP over prefixes", "O(|S|)", "O(|S|)", "dp[i] says whether the first i characters can be split into words; check the four possible final words.",
                             "s = input()\nwords = ['dream', 'dreamer', 'erase', 'eraser']\ndp = [True] + [False] * len(s)\nfor i in range(1, len(s) + 1):\n    for w in words:\n        if i >= len(w) and dp[i - len(w)] and s[i - len(w):i] == w:\n            dp[i] = True\nprint('YES' if dp[-1] else 'NO')\n"),
                         sol("Strip words from the right", "O(|S|)", "O(1)", "Peel off a word from the end whenever the string ends with one; because the endings never overlap ambiguously, this is safe.",
                             "s = input()\nwhile s:\n    for w in ('dreamer', 'eraser', 'dream', 'erase'):\n        if s.endswith(w):\n            s = s[:-len(w)]\n            break\n    else:\n        break\nprint('YES' if not s else 'NO')\n")])


# ------------------------------------------------------------ ABC 087 A Buying Sweets
def o_abc087a(text):
    x, a, b = map(int, text.split())
    left = x - a
    while left >= b:
        left -= b
    return "%d\n" % left


def g_abc087a(rng):
    a = rng.randint(1, 500)
    return "%d %d %d\n" % (a + rng.randint(1, 3000), a, rng.randint(1, 300))


ABC087A = abc(87, "A", "buying-sweets", "Buying Sweets", "Easy", ["math", "implementation"],
              desc=["You have <code>X</code> yen. You first buy one cake costing <code>A</code> yen. With the remaining money you buy as many sweets as you can, each costing <code>B</code> yen.",
                    "Print how many yen are left at the end. Input: one line <code>X A B</code>."],
              examples=[E(input="1234 150 100\n", expected="84\n"), E(input="1000 108 108\n", expected="28\n")],
              constraints=["1 <= A, B <= 1000", "A + B <= X <= 10000"],
              hints=["After the cake you have X - A yen.", "Each sweet costs B, so you can buy (X - A) // B of them.", "What remains is (X - A) % B."],
              starter="x, a, b = map(int, input().split())\n# print the change\n",
              edges=["2 1 1\n", "10000 1 1000\n", "500 100 400\n", "999 5 7\n"], oracle=o_abc087a, gen=g_abc087a, n_random=22,
              solutions=[sol("Modulo", "O(1)", "O(1)", "The change is (X - A) % B.", "x, a, b = map(int, input().split())\nprint((x - a) % b)\n"),
                         sol("Buy one by one", "O(X / B)", "O(1)", "Subtract B while the money is enough.", "x, a, b = map(int, input().split())\nx -= a\nwhile x >= b:\n    x -= b\nprint(x)\n")])


# ------------------------------------------------------------ ABC 088 A Infinite Coins
def o_abc088a(text):
    n, a = map(int, text.split())
    return "Yes\n" if any(0 <= n - 500 * k <= a for k in range(n // 500 + 1)) else "No\n"


def g_abc088a(rng):
    return "%d %d\n" % (rng.randint(1, 10000), rng.randint(0, 600))


ABC088A = abc(88, "A", "infinite-coins", "Infinite Coins", "Easy", ["math", "implementation"],
              desc=["You have an unlimited number of 500-yen coins and exactly <code>A</code> coins of 1 yen. Decide whether you can pay <code>N</code> yen exactly.",
                    "Print <code>Yes</code> or <code>No</code>. Input: one line <code>N A</code>."],
              examples=[E(input="2018 218\n", expected="Yes\n"), E(input="2763 0\n", expected="No\n"), E(input="37 514\n", expected="Yes\n")],
              constraints=["1 <= N <= 10000", "0 <= A <= 1000"],
              hints=["Use as many 500-yen coins as possible without exceeding N; the rest must be paid with 1-yen coins.", "The leftover is N % 500.", "Answer Yes when N % 500 <= A."],
              starter="n, a = map(int, input().split())\n# print Yes or No\n",
              edges=["500 0\n", "499 0\n", "499 499\n", "10000 0\n", "1 1\n"], oracle=o_abc088a, gen=g_abc088a, n_random=22,
              solutions=[sol("Remainder test", "O(1)", "O(1)", "Use as many 500-yen coins as fit; the remainder N % 500 must not exceed A.",
                             "n, a = map(int, input().split())\nprint('Yes' if n % 500 <= a else 'No')\n"),
                         sol("Try every number of big coins", "O(N / 500)", "O(1)", "For each count of 500-yen coins, see whether the rest is between 0 and A.",
                             "n, a = map(int, input().split())\nprint('Yes' if any(0 <= n - 500 * k <= a for k in range(n // 500 + 1)) else 'No')\n")])


PROBLEMS = [v for k, v in list(globals().items()) if k.isupper() and isinstance(v, dict) and "slug" in v]
