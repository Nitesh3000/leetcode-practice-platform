"""Seed problems from other platforms: stdin programs (HackerRank, Codeforces) and plain functions (GfG, Codewars)."""
from seedlib import E, sol


# --------------------------------------------------------- HackerRank: Solve Me First
def smf_oracle(text):
    a, b = text.split()
    return "%d\n" % (int(a) + int(b))


def smf_gen(rng):
    return "%d\n%d\n" % (rng.randint(-1000, 1000), rng.randint(-1000, 1000))


HR_SOLVE_ME_FIRST = dict(
    slug="hr-solve-me-first", platform="HackerRank", code="solve-me-first", title="Solve Me First", difficulty="Easy",
    tags=["warmup", "implementation"], url="https://www.hackerrank.com/challenges/solve-me-first/problem", style="stdin",
    desc=["A warm-up to learn how input and output work. Read two integers, <code>a</code> and <code>b</code>, each on its own line of standard input, and print their sum on one line."],
    examples=[
        E(input="2\n3\n", expected="5\n", why="2 + 3 = 5."),
        E(input="-4\n10\n", expected="6\n"),
    ],
    constraints=["-1000 <= a, b <= 1000"],
    hints=["input() reads one line as a string.", "Convert with int(...) before adding.", "print(a + b) writes the answer followed by a newline."],
    starter="# Read two integers (one per line) and print their sum.\na = int(input())\nb = int(input())\n",
    edges=["0\n0\n", "1000\n1000\n", "-1000\n-1000\n", "7\n-7\n"],
    oracle=smf_oracle, gen=smf_gen, n_random=18,
    solutions=[
        sol("Two input() calls", "O(1)", "O(1)", "Read each line with input(), convert to int, and print the sum.",
            """
a = int(input())
b = int(input())
print(a + b)
"""),
        sol("Read all of stdin", "O(1)", "O(1)", "Read the whole input at once, split on whitespace and add the first two numbers.",
            """
import sys

numbers = sys.stdin.read().split()
print(int(numbers[0]) + int(numbers[1]))
"""),
    ],
)


# ------------------------------------------------------- HackerRank: Simple Array Sum
def sas_oracle(text):
    lines = text.strip().split("\n")
    n = int(lines[0])
    nums = [int(x) for x in lines[1].split()]
    assert len(nums) == n
    total = 0
    for x in nums:
        total += x
    return "%d\n" % total


def sas_gen(rng):
    n = rng.randint(1, 15)
    return "%d\n%s\n" % (n, " ".join(str(rng.randint(1, 1000)) for _ in range(n)))


HR_SIMPLE_ARRAY_SUM = dict(
    slug="hr-simple-array-sum", platform="HackerRank", code="simple-array-sum", title="Simple Array Sum", difficulty="Easy",
    tags=["warmup", "arrays"], url="https://www.hackerrank.com/challenges/simple-array-sum/problem", style="stdin",
    desc=["The first line contains an integer <code>n</code>, the length of an array. The second line contains the <code>n</code> array elements separated by spaces. Print the sum of the elements."],
    examples=[
        E(input="6\n1 2 3 4 10 11\n", expected="31\n", why="1 + 2 + 3 + 4 + 10 + 11 = 31."),
        E(input="1\n5\n", expected="5\n"),
    ],
    constraints=["1 <= n <= 1000", "1 <= element <= 1000"],
    hints=["The first line only tells you how many numbers follow.", "input().split() gives the numbers on the second line as strings.",
           "Convert each token with int() and use sum()."],
    starter="n = int(input())\nvalues = list(map(int, input().split()))\n# print the sum of values\n",
    edges=["1\n1000\n", "3\n1 1 1\n", "2\n1000 1000\n"],
    oracle=sas_oracle, gen=sas_gen, n_random=18,
    solutions=[
        sol("sum with map", "O(n)", "O(n)", "Read the second line, convert every token to int and sum them.",
            """
n = int(input())
values = list(map(int, input().split()))
print(sum(values))
"""),
        sol("Explicit loop over all tokens", "O(n)", "O(n)", "Read all input, skip the first token (n) and add the next n numbers in a loop.",
            """
import sys

tokens = sys.stdin.read().split()
n = int(tokens[0])
total = 0
for token in tokens[1:1 + n]:
    total += int(token)
print(total)
"""),
    ],
)


# ------------------------------------------------------------ Codeforces 4A Watermelon
def watermelon_oracle(text):
    w = int(text.strip())
    ok = any(a % 2 == 0 and (w - a) % 2 == 0 for a in range(1, w))
    return "YES\n" if ok else "NO\n"


def watermelon_gen(rng):
    return "%d\n" % rng.randint(1, 100)


CF_WATERMELON = dict(
    slug="cf-4a-watermelon", platform="Codeforces", code="4A", title="Watermelon", difficulty="Easy",
    tags=["brute-force", "math"], url="https://codeforces.com/problemset/problem/4/A", style="stdin",
    desc=["Two friends want to share a watermelon that weighs <code>w</code> kilos. Each of them insists on an <b>even</b> number of kilos, and each must get a positive amount (the pieces do not have to be equal).",
          "Print <code>YES</code> if the watermelon can be split this way, otherwise <code>NO</code>."],
    examples=[
        E(input="8\n", expected="YES\n", why="2 + 6 or 4 + 4: both parts are even."),
        E(input="2\n", expected="NO\n", why="The only split is 1 + 1, and 1 is odd."),
    ],
    constraints=["1 <= w <= 100"],
    hints=["The sum of two even numbers is always even, so w must be even.", "Even is not enough: w = 2 can only be 1 + 1.",
           "The answer is YES exactly when w is even and w > 2."],
    starter="w = int(input())\n# print YES or NO\n",
    edges=["1\n", "2\n", "3\n", "4\n", "99\n", "100\n"],
    oracle=watermelon_oracle, gen=watermelon_gen, n_random=20,
    solutions=[
        sol("Parity check", "O(1)", "O(1)", "w must be even and at least 4.",
            """
w = int(input())
print("YES" if w % 2 == 0 and w > 2 else "NO")
"""),
        sol("Brute force over the first part", "O(w)", "O(1)", "Try every even size for the first part and check that the rest is a positive even number.",
            """
w = int(input())
answer = "NO"
for first in range(2, w, 2):
    second = w - first
    if second > 0 and second % 2 == 0:
        answer = "YES"
        break
print(answer)
"""),
    ],
)


# ------------------------------------------------- Codeforces 71A Way Too Long Words
def abbreviate(word):
    return word if len(word) <= 10 else word[0] + str(len(word) - 2) + word[-1]


def wtl_oracle(text):
    lines = text.strip().split("\n")
    n = int(lines[0])
    words = lines[1:1 + n]
    assert len(words) == n
    return "".join(abbreviate(w) + "\n" for w in words)


def wtl_gen(rng):
    n = rng.randint(1, 6)
    words = ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(rng.choice([1, 2, 9, 10, 11, 12, rng.randint(1, 25)])))
             for _ in range(n)]
    return "%d\n%s\n" % (n, "\n".join(words))


CF_WAY_TOO_LONG = dict(
    slug="cf-71a-way-too-long-words", platform="Codeforces", code="71A", title="Way Too Long Words", difficulty="Easy",
    tags=["strings", "implementation"], url="https://codeforces.com/problemset/problem/71/A", style="stdin",
    desc=["A word is <b>too long</b> if it has more than 10 characters. Such a word is replaced by an abbreviation: its first letter, then the number of letters between the first and last letter, then its last letter. Words of 10 characters or fewer stay unchanged.",
          "The first line has the number of words <code>n</code>; then come <code>n</code> lines with one word each. Print the (possibly abbreviated) words, one per line, in the same order."],
    examples=[
        E(input="3\nhello\ntranscription\nanthropomorphization\n", expected="hello\nt11n\na18n\n",
          why='"transcription" has 13 letters: t + 11 + n. "anthropomorphization" has 20 letters: a + 18 + n.'),
    ],
    constraints=["1 <= n <= 100", "Each word has 1 to 100 lowercase Latin letters."],
    hints=["Use len(word) to decide whether to abbreviate.", "The middle part has len(word) - 2 letters.",
           "Build the result with word[0] + str(len(word) - 2) + word[-1]."],
    starter="n = int(input())\nfor _ in range(n):\n    word = input()\n    # print word or its abbreviation\n",
    edges=["1\na\n", "2\nabcdefghij\nabcdefghijk\n", "1\npneumonoultramicroscopicsilicovolcanoconiosis\n", "3\nxy\nlocalization\nword\n"],
    oracle=wtl_oracle, gen=wtl_gen, n_random=20,
    solutions=[
        sol("Line by line", "O(total length)", "O(1)", "Read each word, abbreviate when longer than 10 and print it.",
            """
n = int(input())
for _ in range(n):
    word = input().strip()
    if len(word) > 10:
        print(word[0] + str(len(word) - 2) + word[-1])
    else:
        print(word)
"""),
        sol("Read all tokens and join", "O(total length)", "O(total length)", "Read every token at once, transform each word with a helper function and print the lines joined together.",
            """
import sys


def short(word):
    return word if len(word) <= 10 else f"{word[0]}{len(word) - 2}{word[-1]}"


tokens = sys.stdin.read().split()
n = int(tokens[0])
print("\\n".join(short(w) for w in tokens[1:1 + n]))
"""),
    ],
)


# ---------------------------------------------------- GeeksforGeeks: Kadane's Algorithm
def kadane_oracle(arr):
    return max(sum(arr[i:j + 1]) for i in range(len(arr)) for j in range(i, len(arr)))


def kadane_gen(rng):
    return [[rng.randint(-10, 10) for _ in range(rng.randint(1, 12))]]


GFG_KADANE = dict(
    slug="gfg-kadanes-algorithm", platform="GeeksforGeeks", code="kadanes-algorithm", title="Kadane's Algorithm", difficulty="Medium",
    tags=["arrays", "dynamic-programming", "kadane"], url="https://www.geeksforgeeks.org/problems/kadanes-algorithm-1587115620/1",
    style="function", function="maxSubarraySum", params=["arr"],
    desc=["Given an integer array <code>arr</code>, return the maximum sum of any non-empty contiguous subarray.",
          "This is a plain function problem: write the top-level function <code>maxSubarraySum(arr)</code> (no class needed)."],
    examples=[
        E(args=[[1, 2, 3, -2, 5]], expected=9, why="The whole array sums to 9."),
        E(args=[[-1, -2, -3, -4]], expected=-1, why="All numbers are negative, so the best subarray is the single largest element."),
        E(args=[[5, 4, -1, 7, 8]], expected=23),
    ],
    constraints=["1 <= arr.length <= 10^6", "-10^7 <= arr[i] <= 10^7"],
    hints=["A negative running sum can never help the next subarray.",
           "Keep best_ending_here: either extend with the current element or start fresh.",
           "Initialise both variables with arr[0] so all-negative arrays work, then scan the rest."],
    starter="def maxSubarraySum(arr: list[int]) -> int:\n    pass\n",
    edges=[[[-1]], [[0, 0, 0]], [[-5, 3, -1, 4, -9]], [[2, -1, 2, -1, 2]]],
    oracle=kadane_oracle, gen=kadane_gen, n_random=22,
    solutions=[
        sol("All subarrays", "O(n^2)", "O(1)", "Extend every start index to the right with a running sum and keep the largest sum seen.",
            """
def maxSubarraySum(arr: list[int]) -> int:
    best = arr[0]
    for i in range(len(arr)):
        total = 0
        for j in range(i, len(arr)):
            total += arr[j]
            best = max(best, total)
    return best
"""),
        sol("Kadane's algorithm", "O(n)", "O(1)", "At each element choose between continuing the previous subarray or starting a new one here; remember the best value seen.",
            """
def maxSubarraySum(arr: list[int]) -> int:
    current = best = arr[0]
    for x in arr[1:]:
        current = max(x, current + x)
        best = max(best, current)
    return best
"""),
    ],
)


# ------------------------------------------------ Codewars: Are You Playing Banjo?
def banjo_oracle(name):
    return name + (" plays banjo" if name.lower().startswith("r") else " does not play banjo")


def banjo_gen(rng):
    letters = "abcdefghijklmnopqrstuvwxyz"
    first = rng.choice(letters + "RRRR")
    return [rng.choice([first, first.upper()]) + "".join(rng.choice(letters) for _ in range(rng.randint(0, 6)))]


CW_BANJO = dict(
    slug="cw-are-you-playing-banjo", platform="Codewars", code="8kyu", title="Are You Playing Banjo?", difficulty="Easy",
    tags=["strings", "fundamentals"], url="https://www.codewars.com/kata/53af2b8861023f1d88000832", style="function",
    function="are_you_playing_banjo", params=["name"],
    desc=["Everyone whose name starts with the letter R (upper or lower case) plays the banjo. Write a function that takes a <code>name</code> and returns a sentence saying whether that person plays.",
          "Return <code>\"&lt;name&gt; plays banjo\"</code> if the name starts with <code>r</code> or <code>R</code>, otherwise <code>\"&lt;name&gt; does not play banjo\"</code>. Keep the name exactly as it was given."],
    examples=[
        E(args=["Martin"], expected="Martin does not play banjo"),
        E(args=["Rikke"], expected="Rikke plays banjo"),
        E(args=["bravo"], expected="bravo does not play banjo", why="The first letter is b, not r."),
        E(args=["rolf"], expected="rolf plays banjo", why="Lower case r counts too."),
    ],
    constraints=["name is a non-empty string of letters."],
    hints=["Look only at the first character of the name.", "Compare it case-insensitively, e.g. name[0].lower() == 'r'.",
           "Build the answer with name + ' plays banjo' or name + ' does not play banjo'."],
    starter="def are_you_playing_banjo(name: str) -> str:\n    pass\n",
    edges=[["R"], ["r"], ["Ron"], ["a"], ["Ralph"], ["Mr"]],
    oracle=banjo_oracle, gen=banjo_gen, n_random=22,
    solutions=[
        sol("lower() and startswith", "O(1)", "O(1)", "Lower-case the name, test whether it starts with r, and build the sentence from the original name.",
            """
def are_you_playing_banjo(name: str) -> str:
    if name.lower().startswith("r"):
        return name + " plays banjo"
    return name + " does not play banjo"
"""),
        sol("Check the first character in a set", "O(1)", "O(1)", "Test whether name[0] is in the string 'rR' and pick the matching ending.",
            """
def are_you_playing_banjo(name: str) -> str:
    verb = "plays" if name[0] in "rR" else "does not play"
    return f"{name} {verb} banjo"
"""),
    ],
)


PROBLEMS = [HR_SOLVE_ME_FIRST, HR_SIMPLE_ARRAY_SUM, CF_WATERMELON, CF_WAY_TOO_LONG, GFG_KADANE, CW_BANJO]
