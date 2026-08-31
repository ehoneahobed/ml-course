"""check_pages.py

Runs every code block on every step page, in order, in one namespace, and
checks that each "You should see" box tells the truth.

check_snippets.py does this for the home page, where each block stands alone.
The step pages are different: a block on a step page depends on every block
above it, exactly as the learner's notebook does. So this one keeps a single
namespace per page and feeds the blocks through it in document order.

Why it exists. Three steps shipped with roughly fifty "You should see" claims
in them and nothing was checking any of them. check_numbers.py looks for the
numbers in the prose, which catches a number the data stopped producing, but it
cannot catch a number attached to the wrong cell, and it strips code blocks on
purpose so it cannot see the code at all. That is the same blind spot that made
check_snippets.py necessary, one level up.

What counts as a claim: a <pre class="mini"> block inside a see box, and any
paragraph in that box made of nothing but <code> bits joined by "then". Those
numbers must appear in the real output, in that order. Prose in a box is not
checked, because prose is for people and may quote a number on purpose that the
cell did not print.

A block written <pre class="wrong"> is code the page is showing as a mistake.
It is required to raise. If one of those ever runs clean, the page is teaching a
mistake that is not a mistake any more, and this fails too.

Run from the repo root:

    python3 tools/check_pages.py
    python3 tools/check_pages.py bands/band-03/band-03.html
"""

import html
import io
import os
import re
import sys
import traceback
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAGES = sys.argv[1:] or [
    "bands/band-00/band-00.html",
    "bands/band-01/band-01.html",
    "bands/band-02/band-02.html",
    "bands/band-03/band-03.html",
    "bands/band-04/band-04.html",
    "bands/band-05/band-05.html",
    "bands/band-06/band-06.html",
]

# A runnable block is exactly <pre><code>. The expected-output block inside a
# see box is <pre class="mini">, which must never be executed.
BLOCK = re.compile(r'<pre(?P<mark> class="wrong")?><code>(?P<code>.*?)</code></pre>', re.S)
SEE = re.compile(r'<div class="see">(?P<box>.*?)</div>', re.S)
CODE_IN = re.compile(r"<code>(?P<bit>.*?)</code>", re.S)
PARA = re.compile(r"<p>(?P<p>.*?)</p>", re.S)
MINI = re.compile(r'<pre class="mini"><code>(?P<mini>.*?)</code></pre>', re.S)
NUMBER = re.compile(r"-?\d[\d,]*(?:\.\d+)?")

# A block that is a shell command, not Python. The pages show a few.
SHELL = re.compile(r"^\s*(python3?|pip3?|jupyter|cd|ls|git|mkdir|source|conda|py) ")

# Code the page shows in order to say "do not do this" is marked class="wrong"
# and must raise where it stands. It is run against a copy of the namespace, so
# a mistake cannot damage the cells below it.


def numbers(text):
    return [n.replace(",", "") for n in NUMBER.findall(text)]


def claimed(box):
    """The numbers a see box promises, in order.

    Only two things in a box are a promise. A <pre class="mini"> block, which is
    output quoted exactly. And a paragraph that is nothing but <code> bits
    joined by "then" or a comma, which is the convention these pages use for
    "this appears, then this".

    Everything else in the box is prose written for a person, and prose may
    quote a number that the cell did not print. Step 2 says the cut "now reads
    1053750.00 instead of 10537.50", and only one of those two is on screen.
    Treating that as a promise would make the checker cry wolf, and a checker
    that cries wolf gets switched off.

    The two kinds are collected in document order, not minis first. A box that
    says "0.9036, then" above a quoted table is claiming the score prints
    before the table, and it does. Gathering all minis first would have made
    that true box look like a lie, which is the same cry-wolf failure."""
    out = []
    for m in sorted(list(MINI.finditer(box)) + list(PARA.finditer(box)),
                    key=lambda m: m.start()):
        if m.re is MINI:
            out += numbers(html.unescape(m.group("mini")))
            continue
        body = m.group("p")
        bits = CODE_IN.findall(body)
        if not bits:
            continue
        rest = CODE_IN.sub(" ", body)
        rest = re.sub(r"<[^>]+>", " ", rest)
        if re.sub(r"[\s,.]|then|and", "", rest, flags=re.I):
            continue          # the paragraph says something, so it is prose
        for bit in bits:
            out += numbers(html.unescape(re.sub(r"<[^>]+>", " ", bit)))
    return out


def as_notebook(code):
    """Run it the way a notebook cell runs it: the last line, if it is a bare
    expression, has its value shown even without print."""
    import ast
    tree = ast.parse(code)
    if tree.body and isinstance(tree.body[-1], ast.Expr):
        last = ast.Expression(tree.body.pop().value)
        return compile(tree, "<page>", "exec"), compile(last, "<page>", "eval")
    return compile(tree, "<page>", "exec"), None


def subsequence(want, got):
    """Every claimed number appears in the output, in the order claimed."""
    i = 0
    for token in got:
        if i < len(want) and token == want[i]:
            i += 1
    return i == len(want)


def run_page(rel):
    page = (ROOT / rel).read_text(encoding="utf-8")
    space = {"__name__": "__main__"}
    checked = failed = 0
    print(f"\n{rel}")

    pos = 0
    for block in BLOCK.finditer(page):
        code = html.unescape(block.group("code")).strip()
        pos = block.end()

        if SHELL.match(code):
            continue

        first = code.split("\n")[0][:52]

        if block.group("mark"):
            # Shown as a mistake, so it has to be one, here, with the names the
            # learner has at this point in the page.
            try:
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    exec(compile(code, rel, "exec"), dict(space))
                print(f"  [FAIL] {first:<52} is shown as a mistake but runs clean")
                failed += 1
            except Exception as exc:
                print(f"  [ok  ] {first:<52} fails with {type(exc).__name__}, as the page says")
            checked += 1
            continue

        buf, err = io.StringIO(), io.StringIO()
        try:
            body, tail = as_notebook(code)
            with redirect_stdout(buf), redirect_stderr(err):
                exec(body, space)
                if tail is not None:
                    value = eval(tail, space)
                    if value is not None:
                        print(value)
            crash = None
        except Exception:
            crash = traceback.format_exc().strip().split("\n")[-1]
        got = buf.getvalue()

        if crash:
            # A page may show a cell that raises on purpose, but it must say so.
            print(f"  [FAIL] {first:<52} raised {crash[:40]}")
            failed += 1
            checked += 1
            continue

        # Is the next thing on the page a see box, before any other code block?
        nxt = SEE.search(page, pos)
        following = BLOCK.search(page, pos)
        if not nxt or (following and following.start() < nxt.start()):
            continue

        want = claimed(nxt.group("box"))
        if not want:
            continue

        checked += 1
        ok = subsequence(want, numbers(got))
        failed += not ok
        print(f"  [{'ok  ' if ok else 'FAIL'}] {first:<52} {' '.join(want)[:38]}")
        if not ok:
            print(f"         the cell actually printed: {got.strip()[:90]!r}")

    if not checked:
        print("  no claims found on this page, which is a vacuous pass")
        return False
    print(f"  {checked - failed} of {checked} boxes tell the truth")
    return failed == 0


os.chdir(ROOT)
results = [run_page(p) for p in PAGES]
print()
if all(results):
    print(f"Every code block on {len(results)} pages prints what the page says it prints.")
    sys.exit(0)
print(f"{results.count(False)} of {len(results)} pages have a box that lies.")
sys.exit(1)
