"""check_my_table.py

The gate between Step 0 and Step 1.

A learner signs up their own table in Step 0 and carries it through every step
after it. A table that is too small, too big, or has no answer worth guessing
will not fail today. It will fail four steps in, after they have put a fortnight
into it, and they will think the failure is theirs.

So this checks the table before that happens.

Five of the six tests are mechanical. The sixth is about permission, which no
script can check, so it asks you to say it out loud instead.

Run from the repo root:

    python3 tools/check_my_table.py path/to/your.csv the_column_to_guess
    python3 tools/check_my_table.py path/to/your.csv the_column_to_guess --i-may-use-this
"""

import sys
from pathlib import Path

import pandas as pd

MIN_ROWS, MAX_ROWS = 200, 50_000
MIN_OTHER_COLUMNS = 4
MIN_MINORITY = 30
STAND_INS = {"unknown", "n/a", "na", "none", "null", "-", "?", ""}

results = []


def test(passed, label, detail):
    results.append(passed)
    print(f"  [{'ok' if passed else 'no'}] {label}")
    if detail:
        print(f"       {detail}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}

    if len(args) < 2:
        print(__doc__)
        return 2

    path, target = Path(args[0]), args[1]

    if not path.exists():
        print(f"  [no] I cannot find {path}")
        print("       Check the path. It is relative to where you are standing.")
        return 1

    try:
        sep = ";" if path.read_text(errors="replace")[:2000].count(";") > \
                     path.read_text(errors="replace")[:2000].count(",") else ","
        df = pd.read_csv(path, sep=sep)
    except Exception as exc:
        print(f"  [no] pandas could not read {path.name}")
        print(f"       {type(exc).__name__}: {exc}")
        print("       If it is a spreadsheet, save it as CSV first.")
        return 1

    print(f"\nChecking {path.name}, guessing the column '{target}'\n")

    test(MIN_ROWS <= len(df) <= MAX_ROWS,
         f"Between {MIN_ROWS} and {MAX_ROWS:,} rows",
         f"you have {len(df):,}" + (
             ". Too few to learn anything from." if len(df) < MIN_ROWS else
             ". Too many for a plain laptop later on. Cut it down." if len(df) > MAX_ROWS else ""))

    if target not in df.columns:
        test(False, f"A column called '{target}'",
             "not in this file. The columns are: " + ", ".join(map(str, df.columns[:12])))
        print("\nNOT YET. Fix the column name and run this again.\n")
        return 1

    test(True, f"A column called '{target}'", "found it")

    others = len(df.columns) - 1
    test(others >= MIN_OTHER_COLUMNS,
         f"At least {MIN_OTHER_COLUMNS} other columns to guess from",
         f"you have {others}" + ("" if others >= MIN_OTHER_COLUMNS else
                                 ". A rule needs something to look at."))

    counts = df[target].value_counts(dropna=False)
    distinct = len(counts)
    minority = int(counts.min()) if distinct >= 2 else 0

    if distinct < 2:
        test(False, "At least two different answers to guess between",
             f"'{target}' holds only one value. There is nothing to predict.")
    elif distinct > 20:
        test(False, "At least two different answers to guess between",
             f"'{target}' has {distinct} different values. That is a number to "
             "predict, not an answer to choose. The early steps need two, or a few.")
    else:
        test(True, "At least two different answers to guess between",
             f"{distinct} values: " + ", ".join(f"{v} ({n})" for v, n in counts.head(4).items()))

    test(minority >= MIN_MINORITY,
         f"At least {MIN_MINORITY} rows holding the less common answer",
         f"the smallest group has {minority}" + ("" if minority >= MIN_MINORITY else
             ". Too few. Your scores will jump around and mean nothing."))

    test("--i-may-use-this" in flags,
         "You are allowed to use this data",
         "confirmed" if "--i-may-use-this" in flags else
         "not confirmed. If this data is about named people, somebody has to have "
         "said yes in writing. When that is true, run this again with "
         "--i-may-use-this on the end.")

    # Not pass or fail. This is material for the one page you have to write.
    print("\n  Things to look at while you write your one page:\n")
    found = 0
    for name in df.columns:
        column = df[name]
        if column.dtype == object or str(column.dtype).startswith("str"):
            hits = int(column.astype(str).str.strip().str.lower().isin(STAND_INS).sum())
            if hits:
                print(f"       {name}: {hits} rows hold a stand-in word like unknown or n/a")
                found += 1
        else:
            blanks = int(column.isna().sum())
            zeros = int((column == 0).sum())
            negs = int((column < 0).sum())
            if zeros > len(df) * 0.1:
                print(f"       {name}: {zeros} rows are zero. Is that a real zero, or a blank somebody filled?")
                found += 1
            if negs:
                print(f"       {name}: {negs} rows are negative. Can that happen in the world?")
                found += 1
            if blanks:
                print(f"       {name}: {blanks} rows are empty")
                found += 1
    if not found:
        print("       Nothing jumped out. That does not mean the table is clean.")
        print("       Run value_counts() on every word column yourself. Every real table has three faults.")

    failed = results.count(False)
    print()
    if failed:
        print(f"NOT YET. {failed} of {len(results)} checks did not pass. "
              "Fix them, or find a different table.\n")
        return 1
    print(f"PASSED. All {len(results)} checks. This table can carry you to the end.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
