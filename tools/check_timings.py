"""check_timings.py

The header of a page promises two things: how long it takes and how many parts
it has. Both were wrong on every page in the course at once.

Steps 0, 1 and 2 each said "About 2 hours" in the header while their own part
timings added up to three and a half. Nobody noticed, because the header is
written once at the top and the timings are edited one part at a time, months
apart. A learner who sits down with the two hours the page asked for gets
ambushed somewhere around Part 7, and blames themselves for being slow.

So: the header total must be within ten minutes of the sum of the parts, and
the part count must be the number of parts.

Run from the repo root:

    python3 tools/check_timings.py
    python3 tools/check_timings.py --check
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["setup.html", "bands/band-00/band-00.html", "bands/band-01/band-01.html",
         "bands/band-02/band-02.html", "bands/band-03/band-03.html", "bands/band-04/band-04.html",
         "bands/band-05/band-05.html"]

SLACK = 10   # minutes


def header_minutes(text):
    hours = re.search(r"(\d+)\s*hours?", text)
    mins = re.search(r"(\d+)\s*minutes?", text)
    if not hours and not mins:
        return None
    return (int(hours.group(1)) * 60 if hours else 0) + (int(mins.group(1)) if mins else 0)


def check(rel):
    page = (ROOT / rel).read_text(encoding="utf-8")
    body = re.sub(r"<!--progress-->.*?<!--/progress-->", " ", page, flags=re.S)

    meta = re.search(r'<div class="meta">(.*?)</div>', body, re.S)
    if not meta:
        print(f"  [FAIL] {rel}: no header to check")
        return False
    spans = [re.sub(r"<[^>]+>", "", s).strip()
             for s in re.findall(r"<span[^>]*>(.*?)</span>", meta.group(1), re.S)]

    said = next((header_minutes(s) for s in spans if header_minutes(s)), None)
    real = sum(int(n) for n in re.findall(r"<span>(\d+)\s*min</span>", body))
    parts_said = next((int(m.group(1)) for s in spans
                       if (m := re.match(r"(\d+) parts?$", s))), None)
    parts_real = len(re.findall(r"<span>Part \d+</span>", body))

    problems = []
    if said is None:
        problems.append("the header does not say how long it takes")
    elif abs(said - real) > SLACK:
        problems.append(f"header says {said} min, the parts add up to {real} min")
    if parts_said is None:
        problems.append("the header does not say how many parts")
    elif parts_said != parts_real:
        problems.append(f"header says {parts_said} parts, the page has {parts_real}")

    if problems:
        print(f"  [FAIL] {rel}")
        for p in problems:
            print(f"         {p}")
        return False
    print(f"  [ok  ] {rel:<34} {real} min over {parts_real} parts")
    return True


print("Does the top of each page describe the page underneath it?\n")
ok = [check(p) for p in PAGES]
print(f"\n{sum(ok)} of {len(ok)} headers tell the truth.")
sys.exit(0 if all(ok) else 1)
