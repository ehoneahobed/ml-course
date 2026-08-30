"""sync_page_copies.py

Keeps bands/band-NN/index.html an exact copy of bands/band-NN/band-NN.html.

Why this exists. The site is deployed with cleanUrls turned on, and a folder
that contains an index.html gets served from that file in preference to any
rewrite rule. So if the copy is stale, a learner following /bands/band-00 can be
served an old version of the page while every check in this repo passes, because
every check reads the band-NN.html file.

That is exactly what happened once: the copies still said "Band 0 of 9" a whole
rename after the pages had moved to "Step 0 of 27".

Run with no arguments to copy. Run with --check to fail instead of fixing,
which is what CI does.

    python3 tools/sync_page_copies.py
    python3 tools/sync_page_copies.py --check
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK = "--check" in sys.argv

pairs = []
for folder in sorted((ROOT / "bands").iterdir()):
    source = folder / f"{folder.name}.html"
    if source.exists():
        pairs.append((source, folder / "index.html"))

if not pairs:
    print("No band pages found. That is a vacuous pass, so it fails.")
    sys.exit(1)

stale = 0
for source, copy in pairs:
    want = source.read_text(encoding="utf-8")
    have = copy.read_text(encoding="utf-8") if copy.exists() else None
    rel = copy.relative_to(ROOT)
    if have == want:
        print(f"  [ok  ] {rel}")
        continue
    stale += 1
    if CHECK:
        why = "missing" if have is None else "does not match the page beside it"
        print(f"  [FAIL] {rel} {why}")
    else:
        copy.write_text(want, encoding="utf-8")
        print(f"  [wrote] {rel}")

print(f"\n{len(pairs) - stale} of {len(pairs)} copies were already in step.")
if stale and CHECK:
    print("Run python3 tools/sync_page_copies.py to fix them.")
    sys.exit(1)
