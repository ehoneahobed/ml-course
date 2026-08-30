"""check_ladder.py

The ladder on the home page and the ladder in the README must be the same
ladder. They drifted once: twenty-one of the twenty-seven steps had different
names in the two places, and two of them had drifted far enough to describe a
different subject. Nobody noticed, because nothing was watching.

Run from the repo root:  python3 tools/check_ladder.py
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

home = dict(
    (int(m.group(1)), m.group(2).rstrip("."))
    for m in re.finditer(r'<li><b>(\d+)</b><span><em>([^<]+)</em>',
                         (ROOT / "index.html").read_text(encoding="utf-8"))
)
readme = dict(
    (int(m.group(1)), m.group(2).strip())
    for m in re.finditer(r"^\| (\d+) \| (.+?) \| ",
                         (ROOT / "README.md").read_text(encoding="utf-8"), re.M)
)

if not home or not readme:
    print("Found no ladder in one of the two files. That is a vacuous pass, so it fails.")
    sys.exit(1)

failed = 0
for n in sorted(set(home) | set(readme)):
    a, b = home.get(n), readme.get(n)
    ok = a is not None and a == b
    failed += not ok
    print(f"  [{'ok  ' if ok else 'FAIL'}] step {n:<2} {a!r}")
    if not ok:
        print(f"         README has {b!r}")

print(f"\n{len(home) - failed} of {len(home)} steps have the same name in both places.")
sys.exit(1 if failed else 0)
