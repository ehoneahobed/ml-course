"""make_stores.py

Builds data/stores.csv, the small table Step 5 uses to show what a model can
and cannot work out for itself.

Why a made-up table at all. The rest of the course runs on one real file, on
purpose. But the point of Step 5 is a relationship a tree cannot express, and
the bank file does not contain one: every column in it can be used on its own,
and the one gap that would matter, how long since the campaign began, needs a
year that the file does not have. Step 0 proved that.

So this table is built to hold exactly one such relationship and nothing else.
It is made from real numbers out of the bank file rather than from a random
generator, so that everybody who runs this gets the same table, on any version
of numpy, forever. The answer column is written into the file rather than
derived on the page, because a learner who watches the answer being built from
the two columns has been told the ending.

Run from the repo root:  python3 tools/make_stores.py
"""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "stores.csv"

ROWS = 600
SPAN = 72          # months, so six years of them
CUT = 24           # a shop is doing well once it has been open two years


def build():
    bank = pd.read_csv(ROOT / "data" / "bank.csv", sep=";").head(ROWS)

    # rank turns a column into its position in order, 1 upwards, which spreads
    # the values evenly. Two different real columns give two even but unrelated
    # spreads, which is what makes the boundary a diagonal rather than a box.
    opened = (bank["balance"].rank(method="first") % SPAN).astype(int)
    since = (bank["age"].rank(method="first") % SPAN).astype(int)

    stores = pd.DataFrame({
        "opened_month": opened.values,
        "sold_month": (opened + since).values,
    })
    stores["big_sale"] = (stores["sold_month"] - stores["opened_month"] > CUT).astype(int)
    return stores


if __name__ == "__main__":
    stores = build()
    if "--check" in sys.argv:
        have = pd.read_csv(OUT)
        same = have.equals(stores)
        print("data/stores.csv is what this script builds" if same
              else "data/stores.csv has drifted from tools/make_stores.py")
        sys.exit(0 if same else 1)
    OUT.write_text(stores.to_csv(index=False), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(stores)} rows, "
          f"{stores['big_sale'].mean():.3f} of them a big sale")
