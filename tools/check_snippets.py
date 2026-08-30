"""check_snippets.py

Runs the code the pages show, and checks it prints what the pages claim.

This exists because of a real mistake. The home page showed
`print(df["pdays"] == -1)` and claimed it printed 3705. It does not. It prints
a column of True and False, thousands of lines long. The number 3705 was right,
the code beside it was wrong, and check_numbers.py could not see it because
that checker strips code blocks on purpose.

So: any code block immediately followed by an "on screen" claim gets executed
against the real data, and its output is compared to the claim.

Run from the repo root:  python3 tools/check_snippets.py
"""

import html
import io
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["index.html"]

# The pattern the pages use: a code block, then a line claiming what appears.
PAIR = re.compile(
    r"<pre><code>(?P<code>.*?)</code></pre>.*?"
    r'<p class="out"><i>On screen</i>\s*(?P<want>.*?)</p>',
    re.S,
)


def env():
    """The same names the learner has at that point in the page."""
    df = pd.read_csv(ROOT / "data" / "bank.csv", sep=";")
    return {"df": df, "pd": pd}


def run(code):
    buf = io.StringIO()
    with redirect_stdout(buf):
        exec(code, env())
    return buf.getvalue().strip()


failed = 0
checked = 0
for name in PAGES:
    page = (ROOT / name).read_text(encoding="utf-8")
    print(f"\n{name}")
    for m in PAIR.finditer(page):
        code = html.unescape(m.group("code")).strip()
        want = html.unescape(re.sub(r"<[^>]+>", "", m.group("want"))).strip()
        one_line = code.replace("\n", " ; ")
        try:
            got = run(code)
        except Exception as exc:
            got = f"{type(exc).__name__}: {exc}"
        ok = got == want
        checked += 1
        failed += not ok
        print(f"  [{'ok  ' if ok else 'FAIL'}] {one_line[:58]:<58} -> {got[:28]!r}")
        if not ok:
            print(f"         the page claims {want!r}")

if not checked:
    print("\nNo snippet and claim pairs found. That is a vacuous pass, so it fails.")
    sys.exit(1)

print(f"\n{checked - failed} of {checked} snippets print what the page says they print.")
sys.exit(1 if failed else 0)
