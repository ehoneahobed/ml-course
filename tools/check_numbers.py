"""check_numbers.py

Ties the prose to the code, for every band.

Every number a band promises a learner is computed here from the data, and then
looked for in the page. A claim fails if the data stops producing it, and it
also fails if somebody edits the number out of the page. Both directions matter.

Two rules learned the hard way:

* Never promise a rate that lands on a rounding tie. October is 37 of 80, which
  is 0.4625 exactly, so `.round(3)` gives 0.462 while every hand check gives
  0.463. Promise counts instead.
* A single small number can pass by appearing somewhere else on the page. Where
  a cell prints several numbers on one line, check the whole line.

Run from the repo root:

    python3 tools/check_numbers.py                 # every band
    python3 tools/check_numbers.py band-01         # one band
"""

import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "bank.csv"

WORDS = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four",
         "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine",
         "10": "ten", "11": "eleven", "12": "twelve", "13": "thirteen",
         "14": "fourteen", "15": "fifteen", "16": "sixteen",
         "17": "seventeen", "18": "eighteen", "19": "nineteen", "20": "twenty"}

df = pd.read_csv(DATA, sep=";")
truth = df["y"] == "yes"
lazy = pd.Series(False, index=df.index)
rule = df["poutcome"] == "success"
months = ["mar", "sep", "oct", "dec"]
rule2 = rule | df["month"].isin(months)
by_month = df.groupby("month")["y"].agg(calls="size", yes=lambda s: (s == "yes").sum())
called_before = df["pdays"] != -1
unknown_cols = ["job", "education", "contact", "poutcome"]
unknown_counts = {c: int((df[c] == "unknown").sum()) for c in unknown_cols}
narrow_profit = int((rule & truth).sum()) * 50 - int(rule.sum())
wide_profit = int((rule2 & truth).sum()) * 50 - int(rule2.sum())


def band_00():
    return {
        "row count": f"{len(df):,}",
        "column count": str(df.shape[1]),
        "mean age": f"{df['age'].mean():.2f}",
        "youngest and oldest": f"{df['age'].min()} {df['age'].max()}",
        "pdays mean, the lie": f"{df['pdays'].mean():.2f}",
        "pdays range": f"{df['pdays'].min()} {df['pdays'].max()}",
        "rows holding minus one": f"{int((~called_before).sum()):,}",
        "rows called before": str(int(called_before.sum())),
        "pdays mean, honest": f"{df.loc[called_before, 'pdays'].mean():.2f}",
        "top job": f"{df['job'].value_counts().index[0]}",
        "top job count": str(int(df["job"].value_counts().iloc[0])),
        "second job count": str(int(df["job"].value_counts().iloc[1])),
        "third job count": str(int(df["job"].value_counts().iloc[2])),
        "missing values pandas finds": str(int(df.isna().sum().sum())),
        "job unknown": f"job {unknown_counts['job']}",
        "education unknown": f"education {unknown_counts['education']}",
        "contact unknown": f"contact {unknown_counts['contact']}",
        "poutcome unknown": f"poutcome {unknown_counts['poutcome']}",
        "unknown cells in total": f"{sum(unknown_counts.values()):,}",
        "rows with any unknown": str(int((df[unknown_cols] == "unknown").any(axis=1).sum())),
        "balance range": f"{df['balance'].min()} {df['balance'].max()}",
        "negative balances": str(int((df["balance"] < 0).sum())),
        "most calls to one person": str(int(df["campaign"].max())),
        "people rung over ten times": str(int((df["campaign"] > 10).sum())),
        "day range": f"{df['day'].min()} {df['day'].max()}",
        "months present": str(df["month"].nunique()),
    }


def band_01():
    return {
        "row count": f"{len(df):,}",
        "column count": str(df.shape[1]),
        "rows saying no": f"{int((~truth).sum()):,}",
        "rows saying yes": str(int(truth.sum())),
        "baseline": f"{(lazy == truth).mean():.4f}",
        "lazy catches": str(int((lazy & truth).sum())),
        "poutcome unknown": f"{unknown_counts['poutcome']:,}",
        "poutcome failure": str(int((df["poutcome"] == "failure").sum())),
        "poutcome other": str(int((df["poutcome"] == "other").sum())),
        "poutcome success": str(int((df["poutcome"] == "success").sum())),
        "rule rows right": f"{int((rule == truth).sum()):,}",
        "rule accuracy": f"{(rule == truth).mean():.4f}",
        "rule catches": str(int((rule & truth).sum())),
        "rule bad calls": str(int((rule & ~truth).sum())),
        "rule missed": str(int((~rule & truth).sum())),
        "fewest possible misses": str(int(truth.sum()) - int(rule.sum())),
        "wide rule rows right": f"{int((rule2 == truth).sum()):,}",
        "wide rule accuracy": f"{(rule2 == truth).mean():.4f}",
        "wide rule says yes to": str(int(rule2.sum())),
        "october": f"{by_month.loc['oct', 'yes']} yes out of {by_month.loc['oct', 'calls']}",
        "december": f"{by_month.loc['dec', 'yes']} out of {by_month.loc['dec', 'calls']}",
        "march": f"{by_month.loc['mar', 'yes']} out of {by_month.loc['mar', 'calls']}",
        "september": f"{by_month.loc['sep', 'yes']} out of {by_month.loc['sep', 'calls']}",
        "the three counts, as printed": f"{int((rule & truth).sum())} "
                                        f"{int((rule & ~truth).sum())} "
                                        f"{int((~rule & truth).sum())}",
        "wide rule's two counts": f"{int((rule2 & truth).sum())} {int((rule2 & ~truth).sum())}",
        "wide rule right and rate": f"{int((rule2 == truth).sum())} {(rule2 == truth).mean():.4f}",
        "the two profits": f"{narrow_profit} {wide_profit}",
        "age trap accuracy": f"{((df['age'] > 83) == truth).mean():.4f}",
        "age trap catches": str(int(((df["age"] > 83) & truth).sum())),
        "duration rule catches": str(int(((df["duration"] > 500) & truth).sum())),
    }


def band_02():
    """Step 2 trains on every row on purpose. There is no split until Step 3,
    and the suspiciously good scores that produces are the point of the step."""
    try:
        from sklearn.tree import DecisionTreeClassifier
    except ImportError:
        print("\n  Step 2's numbers need scikit-learn and it is not installed here.")
        print("  Install it with:  pip install -r requirements.txt")
        print("  Skipping would be a vacuous pass, so this counts as a failure.")
        sys.exit(2)
    d2 = df.copy()
    d2["said_yes_before"] = (d2["poutcome"] == "success").astype(int)
    cols = ["age", "balance", "day", "campaign", "pdays", "previous", "said_yes_before"]
    X, yy = d2[cols], truth.astype(int)

    def fit(depth):
        return DecisionTreeClassifier(max_depth=depth, random_state=0).fit(X, yy)

    t1, t2, big = fit(1), fit(2), fit(None)
    g1, g2, g3 = t1.predict(X), t2.predict(X), big.predict(X)
    older = (d2["said_yes_before"] == 0) & (d2["age"] > 60.5)
    thresh = float(t2.tree_.threshold[list(t2.tree_.feature).index(cols.index("balance"))])

    return {
        "row count": f"{len(df):,}",
        "column count": str(df.shape[1]),
        "rule column ones": str(int(d2["said_yes_before"].sum())),
        "rule column zeros": f"{int((d2['said_yes_before'] == 0).sum()):,}",
        "real yes answers": str(int(yy.sum())),
        "shape and target, as printed": f"({len(X)}, {len(cols)}) {int(yy.sum())}",
        "depth 1 score": f"{t1.score(X, yy):.4f}",
        "depth 1 says yes": str(int(g1.sum())),
        "depth 1 catches": str(int(((g1 == 1) & (yy == 1)).sum())),
        "depth 1 bad calls": str(int(((g1 == 1) & (yy == 0)).sum())),
        "depth 2 score": f"{t2.score(X, yy):.4f}",
        "depth 2 says yes": str(int(g2.sum())),
        "depth 2 bad calls": str(int(((g2 == 1) & (yy == 0)).sum())),
        "the money cut": f"{thresh:.2f}",
        "the money cut in cents": f"{thresh * 100:.2f}",
        "the age cut": "60.50",
        "older leaf size": str(int(older.sum())),
        "older leaf yes count": str(int(yy[older].sum())),
        "leaf sizes, drawn on paper": f"{int((d2['said_yes_before'] == 0).sum()) - int(older.sum()):,}",
        "leaf counts, left line": f"{int((~(d2['said_yes_before'] > 0.5) & ~(d2['age'] > 60.5)).sum())} "
                                  f"{int((~(d2['said_yes_before'] > 0.5) & (d2['age'] > 60.5)).sum())}",
        "leaf counts, right line": f"{int(((d2['said_yes_before'] > 0.5) & ~(d2['balance'] > 10537.5)).sum())} "
                                   f"{int(((d2['said_yes_before'] > 0.5) & (d2['balance'] > 10537.5)).sum())}",
        "unlimited score": f"{big.score(X, yy):.4f}",
        "unlimited leaves": str(int(big.get_n_leaves())),
        "unlimited depth": str(int(big.tree_.max_depth)),
        "unlimited catches": str(int(((g3 == 1) & (yy == 1)).sum())),
        "baseline it must beat": f"{(lazy == truth).mean():.4f}",
        "the hand rule it matched": f"{(rule == truth).mean():.4f}",
    }


def home():
    """The home page makes numeric promises too. Guard them the same way."""
    return {
        "row count": f"{len(df):,}",
        "pdays mean, the lie": f"{df['pdays'].mean():.2f}",
        "the sentinel": str(int(df["pdays"].min())),
        "rows holding it": f"{int((~called_before).sum()):,}",
        "rows called before": str(int(called_before.sum())),
        "pdays mean, honest": f"{df.loc[called_before, 'pdays'].mean():.2f}",
    }


BANDS = {"band-00": band_00, "band-01": band_01, "band-02": band_02}
PAGES = {"index.html": home}


def check(name, claims, page=None):
    page = page or ROOT / "bands" / name / f"{name}.html"
    if not page.exists():
        print(f"  {name}: no page at {page.relative_to(ROOT)}")
        return False
    # The prose is what we check. Code blocks are the learner's, not a claim.
    raw = page.read_text(encoding="utf-8")
    # Scripts and styles are machinery, not promises. Numbers inside them must
    # not be able to satisfy a claim the prose no longer makes.
    raw = re.sub(r"<(script|style)\b.*?</\1>", " ", raw, flags=re.S)
    prose = re.sub(r"<pre\b.*?</pre>", " ", raw, flags=re.S)

    print(f"\n{name}")
    failed = 0
    for label, value in claims.items():
        spellings = {value, value.replace(",", "")}
        # A page may reasonably write a small number as a word. "twelve short
        # month names" is better prose than "12 short month names", and the
        # claim is guarded just as well either way.
        if value in WORDS:
            spellings.add(WORDS[value])
        found = any(v in prose for v in spellings)
        print(f"  [{'ok  ' if found else 'FAIL'}] {label:<28} {value:>22}"
              f"{'' if found else '   not found in the prose'}")
        failed += not found
    print(f"  {len(claims) - failed} of {len(claims)} promised numbers appear in the page.")
    return failed == 0


if __name__ == "__main__":
    wanted = sys.argv[1:] or sorted(BANDS) + sorted(PAGES)
    ok = []
    for name in wanted:
        if name in PAGES:
            ok.append(check(name, PAGES[name](), ROOT / name))
        else:
            ok.append(check(name, BANDS[name]()))
    print()
    if all(ok):
        print("Every promised number holds.")
    else:
        print(f"{ok.count(False)} band(s) have prose the data does not support.")
        sys.exit(1)
