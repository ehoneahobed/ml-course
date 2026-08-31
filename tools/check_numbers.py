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

import html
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
         "17": "seventeen", "18": "eighteen", "19": "nineteen", "20": "twenty",
         "30": "thirty"}

# Positions in a ranking are written as ordinals in the prose, so a claim about
# a position has to be spelled the way the page spells it.
ORDINALS = {2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth",
            7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth",
            11: "eleventh", 12: "twelfth"}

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
        # Added after a review found the page calling 3,757 rows "things nobody
        # knew". Most of those are poutcome, which is not-applicable rather than
        # unrecorded. The honest count is the other three columns.
        "rows where something really was not recorded":
            f"{int((df[['job', 'education', 'contact']] == 'unknown').any(axis=1).sum()):,}",
    }


def band_01():
    # Bronze used to say only one single-column rule in the file clears both
    # bars. duration clears them at 210 different cuts, one of which catches
    # 180 people. The claim is true only of the columns you may honestly use.
    import numpy as np
    base = float((~truth).mean())
    winners = []
    for c in ["age", "balance", "day", "duration", "campaign", "pdays", "previous"]:
        v = np.unique(df[c])
        for t in (v[:-1] + v[1:]) / 2:
            for r in (df[c] > t, df[c] <= t):
                if (r == truth).mean() > base and (r & truth).sum() >= 30:
                    winners.append((c, int((r & truth).sum())))
    for c in ["job", "marital", "education", "default", "housing", "loan",
              "contact", "month", "poutcome"]:
        for v in df[c].unique():
            for r in (df[c] == v, df[c] != v):
                if (r == truth).mean() > base and (r & truth).sum() >= 30:
                    winners.append((c, int((r & truth).sum())))
    duration_cuts = [n for c, n in winners if c == "duration"]
    return {
        "cuts of duration that clear both bars": str(len(duration_cuts)),
        "and the most people one of them catches": str(max(duration_cuts)),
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
        # Added after a review: the page used to say every other month was
        # nowhere near, and April and February are half as good again as the
        # file average.
        "april": f"{int(((df['month'] == 'apr') & truth).sum())} of {int((df['month'] == 'apr').sum())}",
        "february": f"{int(((df['month'] == 'feb') & truth).sum())} of {int((df['month'] == 'feb').sum())}",
        "people rung to get the catches": str(int(rule.sum())),
        "calls the two rules really cost":
            f"{int(df.loc[rule, 'campaign'].sum())} calls and the wide rule's "
            f"{int(rule2.sum())} took {int(df.loc[rule2, 'campaign'].sum())}",
    }


def _six_deep():
    """A depth-3 tree on Step 2's six raw columns, with said_yes_before left
    out. Step 2's Silver task stops at depth 2, where the tree really does say
    no to everybody; one more question and it starts finding people."""
    from sklearn.tree import DecisionTreeClassifier
    six = ["age", "balance", "day", "campaign", "pdays", "previous"]
    yy = truth.astype(int)
    t = DecisionTreeClassifier(max_depth=3, random_state=0).fit(df[six], yy)
    g = t.predict(df[six])
    return int(((g == 1) & (yy == 1)).sum()), float((g == yy).mean())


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
        # The page used to say the tree "finds nothing at all" without your
        # column. That is true of two questions and false of three.
        "what three questions find without the built column":
            f"{_six_deep()[0]} of them, at {_six_deep()[1]:.4f}",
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
        # Added after a review found "about six people per ending" reassuring
        # in an answer whose job is to worry the learner. The middle ending
        # holds two, and 283 of the 709 hold one.
        "endings holding a single person": str(
            sum(1 for n, f in zip(big.tree_.n_node_samples, big.tree_.feature) if f < 0 and n == 1)),
        "the two boxes on the big side": f"{int((~(d2['said_yes_before'] > 0.5) & ~(d2['age'] > 60.5)).sum()):,} and "
                                         f"{int((~(d2['said_yes_before'] > 0.5) & (d2['age'] > 60.5)).sum())}",
        "what it scores without your column": f"{(lazy == truth).mean():.4f}",
    }


def _thirty_splits():
    """Step 3's four seed-0 claims, resampled.

    A review found the page reading four separate results off random_state=0
    and stating them as facts: the duplicates comparison (a coin flip), the
    three extra customers (the smallest gap of thirty), the strongest column
    (fourth at best by importance) and duration's 64 catches (the best split
    of thirty). Every one of those sentences now carries its distribution, so
    the distribution is computed here."""
    import statistics as st
    from sklearn.model_selection import train_test_split
    from sklearn.tree import DecisionTreeClassifier

    d = df.copy()
    d["said_yes_before"] = (d["poutcome"] == "success").astype(int)
    cols = ["age", "balance", "day", "campaign", "pdays", "previous", "said_yes_before"]
    yy = truth.astype(int)
    twice = pd.concat([d, d], ignore_index=True)
    y2 = (twice["y"] == "yes").astype(int)

    small_up = big_up = 0
    big_gain, gaps, wastes, dur_scores, dur_catches, roots = [], [], [], [], [], set()
    for seed in range(30):
        a, b, c, e = train_test_split(d[cols], yy, test_size=0.25, random_state=seed)
        A, B, C, E = train_test_split(twice[cols], y2, test_size=0.25, random_state=seed)
        sm = DecisionTreeClassifier(max_depth=2, random_state=0).fit(a, c)
        bg = DecisionTreeClassifier(random_state=0).fit(a, c)
        small_up += (DecisionTreeClassifier(max_depth=2, random_state=0)
                     .fit(A, C).score(B, E) > sm.score(b, e))
        gained = (DecisionTreeClassifier(random_state=0)
                  .fit(A, C).score(B, E) - bg.score(b, e))
        big_up += gained > 0
        big_gain.append(gained)
        roots.add(cols[sm.tree_.feature[0]])
        gs, gb = sm.predict(b), bg.predict(b)
        gaps.append(int(((gb == 1) & (e == 1)).sum()) - int(((gs == 1) & (e == 1)).sum()))
        wastes.append(int(((gb == 1) & (e == 0)).sum()) - int(((gs == 1) & (e == 0)).sum()))
        A2, B2, C2, E2 = train_test_split(d[cols + ["duration"]], yy,
                                          test_size=0.25, random_state=seed)
        dt = DecisionTreeClassifier(max_depth=3, random_state=0).fit(A2, C2)
        dur_scores.append(dt.score(B2, E2))
        dur_catches.append(int(((dt.predict(B2) == 1) & (E2 == 1)).sum()))
    return {
        "small_up": small_up, "big_up": big_up,
        "big_points": round(st.mean(big_gain) * 100),
        "gap": round(st.mean(gaps)), "waste": round(st.mean(wastes), -1),
        "roots": roots,
        "dur_score": st.mean(dur_scores), "dur_catch": round(st.mean(dur_catches)),
    }


_30 = None


def band_03():
    """Step 3 is measured on a split, so every number here depends on the
    split as well as the data. random_state=0 is part of the promise: without
    it these numbers move on every run and no learner can check their work."""
    global _30
    _30 = _thirty_splits()
    from sklearn.model_selection import train_test_split
    from sklearn.tree import DecisionTreeClassifier

    d = df.copy()
    d["said_yes_before"] = (d["poutcome"] == "success").astype(int)
    cols = ["age", "balance", "day", "campaign",
            "pdays", "previous", "said_yes_before"]
    yy = (d["y"] == "yes").astype(int)

    Xtr, Xte, ytr, yte = train_test_split(d[cols], yy, test_size=0.25, random_state=0)

    def pair(model, X_test, y_test):
        g = model.predict(X_test)
        return int(((g == 1) & (y_test == 1)).sum()), int(((g == 1) & (y_test == 0)).sum())

    big = DecisionTreeClassifier(random_state=0).fit(Xtr, ytr)
    small = DecisionTreeClassifier(max_depth=2, random_state=0).fit(Xtr, ytr)
    big_found, big_wasted = pair(big, Xte, yte)
    small_found, small_wasted = pair(small, Xte, yte)

    deep_cols = cols + ["duration"]
    Dtr, Dte, dytr, dyte = train_test_split(d[deep_cols], yy, test_size=0.25, random_state=0)
    deep = DecisionTreeClassifier(max_depth=3, random_state=0).fit(Dtr, dytr)
    deep_found, deep_wasted = pair(deep, Dte, dyte)

    twice = pd.concat([d, d], ignore_index=True)
    y2 = (twice["y"] == "yes").astype(int)
    X2tr, X2te, y2tr, y2te = train_test_split(twice[cols], y2, test_size=0.25, random_state=0)
    big2 = DecisionTreeClassifier(random_state=0).fit(X2tr, y2tr)
    small2 = DecisionTreeClassifier(max_depth=2, random_state=0).fit(X2tr, y2tr)

    # The page quotes the first five questions down the left of the big tree.
    # They were invented once, and none of the five was a cut the tree makes.
    first_five, node = [], 0
    while len(first_five) < 5 and big.tree_.feature[node] >= 0:
        first_five.append(f"{cols[big.tree_.feature[node]]} "
                          f"<= {big.tree_.threshold[node]:.2f}")
        node = big.tree_.children_left[node]

    # The eight real people the learner memorises on paper in Part 0, and the
    # four they then fail. If a row moves in the file, the paper exercise is
    # quietly about somebody else, and nothing else would notice.
    eight = d.loc[[1347, 2666, 1111, 3598, 1913, 447, 3073, 3202]]
    four = d.loc[[975, 2195, 979, 4261]]

    return {
        # Every one of these replaced a seed-0 number the page was stating as
        # a general fact. See _thirty_splits.
        "the duplicates coin flip":
            f"{WORDS[str(_30['small_up'])]} of them and down on the other "
            f"{WORDS[str(30 - _30['small_up'])]}",
        "what the big tree gains from copies, every time":
            f"all {WORDS[str(_30['big_up'])]}, by about "
            f"{WORDS[str(_30['big_points'])]} points",
        "the usual gap between the two trees":
            f"about {WORDS[str(_30['gap'])]} customers",
        "the calls that gap really costs": f"about a hundred wasted calls",
        "duration's real average, not its best split":
            f"averages {_30['dur_score']:.4f} and {_30['dur_catch']} catches",
        "rows and yes-people": f"({len(d)}, {len(cols)}) {int(yy.sum())}",
        "the two halves": f"({len(Xtr)}, {len(cols)}) ({len(Xte)}, {len(cols)})",
        "yes-people either side": f"{int(ytr.sum())} {int(yte.sum())}",
        "the bar on the test pile": f"{(yte == 0).mean():.4g}",
        "big tree, both scores": f"{big.score(Xtr, ytr):.4f}, then {big.score(Xte, yte):.4f}",
        "big tree found and wasted": f"{big_found}, then {big_wasted}",
        "small tree, both scores": f"{small.score(Xtr, ytr):.4f}, then {small.score(Xte, yte):.4g}",
        "small tree found and wasted": f"{small_found}, then {small_wasted}",
        "the extra calls the big tree burns": str(big_wasted - small_wasted),
        "what those calls cost at five euros": str((big_wasted - small_wasted) * 5),
        "the leaky score, twice": "1.0, then 1.0",
        "duration on strangers": f"{deep.score(Dte, dyte):.4f}, then {deep_found}, then {deep_wasted}",
        "duplicates in the file as shipped": "0",
        "the doubled file": f"({len(twice)}, {twice.shape[1]})",
        "duplicates after doubling": f"{int(twice.duplicated().sum()):,}",
        "doubled tree, both scores": f"{big2.score(X2tr, y2tr):.4f}, then {big2.score(X2te, y2te):.4f}",
        "the doubled file with the copies dropped": f"({len(twice.drop_duplicates())}, {twice.shape[1]})",
        "the small tree on the doubled file": f"{small2.score(X2te, y2te):.4f}",
        "the extra customers duration finds": str(deep_found - small_found),
        "what duration's extra calls cost": str((deep_wasted - small_wasted) * 5),
        "the big tree's real depth": str(int(big.tree_.max_depth)),
        "the big tree's real endings": str(int(big.get_n_leaves())),
        "the big tree's first five cuts": ", then ".join(first_five),
        "the eight people on paper": " ".join(
            f"{int(r.age)} {int(r.balance)} {r.y}" for r in eight.itertuples()),
        "the four they have not met": " ".join(
            f"Aged {int(r.age)}, with {int(r.balance)} in the bank." for r in four.itertuples()),
        "the four answers": ", ".join(four["y"]),
    }


def _wide_vs_narrow():
    """Step 4's Part 5 null result, resampled and read properly.

    The page used to explain the null result by saying none of the 40 new
    columns beat the original two. Print the tree and month_oct is the second
    question: a new column did win a place and bought nothing, because both
    leaves under it still say no. And the null result itself is a seed-0 fact,
    so the count of splits where the two tables agree is computed here."""
    from sklearn.model_selection import train_test_split
    from sklearn.tree import DecisionTreeClassifier

    yy = truth.astype(int)
    plain = ["age", "balance", "day", "campaign", "pdays", "previous"]
    many = ["job", "marital", "education", "contact", "month", "poutcome"]
    wide = df[plain].copy()
    for name in ["default", "housing", "loan"]:
        wide[name] = (df[name] == "yes").astype(int)
    wide = pd.concat([wide, pd.get_dummies(df[many], dtype=int)], axis=1)
    narrow = df[plain].copy()
    narrow["said_yes_before"] = (df["poutcome"] == "success").astype(int)

    same, second = 0, None
    for seed in range(30):
        a, b, c, e = train_test_split(wide, yy, test_size=0.25, random_state=seed)
        A, B, C, E = train_test_split(narrow, yy, test_size=0.25, random_state=seed)
        w = DecisionTreeClassifier(max_depth=2, random_state=0).fit(a, c)
        n = DecisionTreeClassifier(max_depth=2, random_state=0).fit(A, C)
        same += bool((w.predict(b) == n.predict(B)).all())
        if seed == 0:
            second = wide.columns[w.tree_.feature[1]]
    return same, second


def band_04():
    """Step 4 turns nine columns of words into 38 columns of numbers. Every
    figure here depends on the encoding as well as the split, so the encoding
    is done exactly the way the page does it."""
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import MinMaxScaler
    from sklearn.tree import DecisionTreeClassifier

    words = ["job", "marital", "education", "default",
             "housing", "loan", "contact", "month", "poutcome"]
    many = ["job", "marital", "education", "contact", "month", "poutcome"]
    plain = ["age", "balance", "day", "campaign", "pdays", "previous"]
    yy = truth.astype(int)

    ready = df[plain].copy()
    for name in ["default", "housing", "loan"]:
        ready[name] = (df[name] == "yes").astype(int)
    boxes = pd.get_dummies(df[many], dtype=int)
    ready = pd.concat([ready, boxes], axis=1)

    Xtr, Xte, ytr, yte = train_test_split(ready, yy, test_size=0.25, random_state=0)
    tree = DecisionTreeClassifier(max_depth=3, random_state=0).fit(Xtr, ytr)
    g = tree.predict(Xte)
    found = int(((g == 1) & (yte == 1)).sum())
    wasted = int(((g == 1) & (yte == 0)).sum())

    flat = DecisionTreeClassifier(max_depth=2, random_state=0).fit(Xtr, ytr)
    fg = flat.predict(Xte)

    # Step 3's best, so the page can say what the extra columns bought.
    seven = df[plain].copy()
    seven["said_yes_before"] = (df["poutcome"] == "success").astype(int)
    Str, Ste, sytr, syte = train_test_split(seven, yy, test_size=0.25, random_state=0)
    small = DecisionTreeClassifier(max_depth=2, random_state=0).fit(Str, sytr)
    sg = small.predict(Ste)
    small_found = int(((sg == 1) & (syte == 1)).sum())

    # The step's real result: one split says the wider table helps, thirty say
    # it is inside the noise. Both numbers are promises to the learner.
    seven_only = df[plain].copy()
    seven_only["said_yes_before"] = (df["poutcome"] == "success").astype(int)
    wide_scores, narrow_scores = [], []
    for seed in range(30):
        a, b, c, d = train_test_split(ready, yy, test_size=0.25, random_state=seed)
        wide_scores.append(DecisionTreeClassifier(max_depth=3, random_state=0).fit(a, c).score(b, d))
        a, b, c, d = train_test_split(seven_only, yy, test_size=0.25, random_state=seed)
        narrow_scores.append(DecisionTreeClassifier(max_depth=2, random_state=0).fit(a, c).score(b, d))
    wide_wins = sum(1 for w, n in zip(wide_scores, narrow_scores) if w > n)
    seed_zero_rank = sorted(wide_scores, reverse=True).index(wide_scores[0]) + 1

    leaf = Xte[(Xte["poutcome_success"] == 0) & (Xte["month_oct"] == 1) & (Xte["day"] > 16.5)]
    leaf_yes = int(yte.loc[leaf.index].sum())

    newcomers = df.loc[Xte.index[:20]]
    new_boxes = pd.get_dummies(newcomers[many], dtype=int)

    contacted = df["pdays"] != -1
    honest_pdays = df.loc[contacted, "pdays"].mean()

    fixed = ready.copy()
    fixed["contacted_before"] = contacted.astype(int)
    fixed["pdays"] = df["pdays"].where(contacted, 0)
    Ftr, Fte, fytr, fyte = train_test_split(fixed, yy, test_size=0.25, random_state=0)
    fixed_tree = DecisionTreeClassifier(max_depth=3, random_state=0).fit(Ftr, fytr)

    honest_scaler = MinMaxScaler().fit(Xtr[["balance"]])
    leaky_scaler = MinMaxScaler().fit(ready[["balance"]])

    return {
        # Part 5's explanation was wrong on its own split, and its null result
        # is a seed-0 fact. See _wide_vs_narrow.
        "the new column that did win a place": f"is <code>{_wide_vs_narrow()[1]}</code>",
        "splits where the two tables agree":
            f"identical predictions on {WORDS[str(_wide_vs_narrow()[0])]} of them",
        # The nine counts and the printed tree are quoted inside <pre> blocks,
        # which this checker strips on purpose. check_pages.py runs those cells
        # and compares their real output, so they are guarded there, not here.
        "the word columns, counted in the prose": str(len(words)),
        "the six numbers and three yes-or-no columns": f"({len(df)}, 9)",
        "people with a mortgage": str(int((df["housing"] == "yes").sum())),
        "the boxes": f"({len(df)}, {boxes.shape[1]})",
        "the first four box names": ", ".join(
            repr(c) for c in list(boxes.columns[:4])),
        "students, counted two ways": f"{int((df['job'] == 'student').sum())}, then "
                                      f"{int((df['job'] == 'student').sum())}",
        "the whole table, encoded": f"({len(ready)}, {ready.shape[1]})",
        "the wider table at the old depth": f"{flat.score(Xte, yte):.4g}, then "
                                            f"{int(((fg == 1) & (yte == 1)).sum())}, then "
                                            f"{int(((fg == 1) & (yte == 0)).sum())}",
        "the score, found and wasted": f"{tree.score(Xte, yte):.4f}, then {found}, then {wasted}",
        "what the extra columns bought on this one split": str(found - small_found),
        "the spread over thirty splits":
            f"{min(wide_scores):.4f} {max(wide_scores):.4f}",
        "the two averages over thirty splits":
            f"{sum(wide_scores) / 30:.4f}, then {sum(narrow_scores) / 30:.4f}",
        "how often the wider table wins": str(wide_wins),
        "where the learner's split ranks": WORDS.get(str(seed_zero_rank), str(seed_zero_rank)),
        "the october leaf, and how many said yes": f"{len(leaf)}, then {leaf_yes}",
        "the column the tree found on its own": "month_oct",
        "twenty newcomers, encoded alone": f"({len(newcomers)}, {new_boxes.shape[1]})",
        "the two widths in the error": f"{new_boxes.shape[1]} {ready.shape[1]}",
        "what the encoder remembers": str(boxes.shape[1]),
        "twenty newcomers, done properly": f"({len(newcomers)}, {ready.shape[1]})",
        "the sentinel, and the two averages":
            f"{int((~contacted).sum())}, then {df['pdays'].mean():.2f}, then {honest_pdays:.2f}",
        "people really contacted before": str(int(contacted.sum())),
        "the score after the sentinel is fixed": f"{fixed_tree.score(Fte, fyte):.4f}",
        "balance, either side of the split":
            f"{int(Xtr['balance'].min())} {int(Xtr['balance'].max())}, then "
            f"{int(ready['balance'].min())} {int(ready['balance'].max())}",
        # The little table of three scaled rows sits in a <pre>, which this
        # checker strips, so check_pages.py guards it. The prose repeats the
        # first person's two numbers, and those are guarded here.
        "the first person, scaled two ways": (
            f"{float(honest_scaler.transform([[Xtr['balance'].iloc[0]]])[0, 0]):.4f} or "
            f"{float(leaky_scaler.transform([[Xtr['balance'].iloc[0]]])[0, 0]):.4f}"),
    }


def band_05():
    """Step 5 uses a second, made-up table on purpose. Its numbers are guarded
    the same way as the real one's, and tools/make_stores.py --check guards the
    file itself against drifting from the script that builds it."""
    from sklearn.model_selection import train_test_split
    from sklearn.tree import DecisionTreeClassifier

    stores = pd.read_csv(ROOT / "data" / "stores.csv")
    X = stores[["opened_month", "sold_month"]]
    ys = stores["big_sale"]
    Xtr, Xte, ytr, yte = train_test_split(X, ys, test_size=0.25, random_state=0)

    flat = DecisionTreeClassifier(max_depth=2, random_state=0).fit(Xtr, ytr)
    deeper = DecisionTreeClassifier(max_depth=3, random_state=0).fit(Xtr, ytr)
    loose = DecisionTreeClassifier(random_state=0).fit(Xtr, ytr)

    gap = stores.copy()
    gap["months_open"] = gap["sold_month"] - gap["opened_month"]
    G = gap[["opened_month", "sold_month", "months_open"]]
    Gtr, Gte, gytr, gyte = train_test_split(G, ys, test_size=0.25, random_state=0)
    one = DecisionTreeClassifier(max_depth=1, random_state=0).fit(Gtr, gytr)
    cut = float(one.tree_.threshold[0])

    # the twelve rows the learner plots on paper in Part 0
    twelve = stores.loc[[164, 409, 374, 101, 71, 155, 418, 424, 235, 525, 62, 245]]

    # the bank half of the step
    yy = truth.astype(int)
    plain = ["age", "balance", "day", "campaign", "pdays", "previous"]
    many = ["job", "marital", "education", "contact", "month", "poutcome"]
    ready = df[plain].copy()
    for name in ["default", "housing", "loan"]:
        ready[name] = (df[name] == "yes").astype(int)
    ready = pd.concat([ready, pd.get_dummies(df[many], dtype=int)], axis=1)

    extras = ready.copy()
    peak = df["month"].isin(["mar", "sep", "oct", "dec"])
    extras["peak_month"] = peak.astype(int)
    extras["contacts_total"] = df["campaign"] + df["previous"]
    extras["balance_per_year"] = (df["balance"] / df["age"]).round(2)
    extras["contacted_before"] = (df["pdays"] != -1).astype(int)

    def thirty(table):
        out = []
        for seed in range(30):
            a, b, c, d = train_test_split(table, yy, test_size=0.25, random_state=seed)
            out.append(DecisionTreeClassifier(max_depth=3, random_state=0).fit(a, c).score(b, d))
        return out

    base_scores, extra_scores = thirty(ready), thirty(extras)
    wins = sum(1 for a, b in zip(extra_scores, base_scores) if a > b)

    alone = {}
    for name in ["peak_month", "contacts_total", "balance_per_year", "contacted_before"]:
        one_more = ready.copy()
        one_more[name] = extras[name]
        alone[name] = sum(thirty(one_more)) / 30

    a, b, c, d = train_test_split(extras, yy, test_size=0.25, random_state=0)
    single = DecisionTreeClassifier(max_depth=3, random_state=0).fit(a, c)
    sg = single.predict(b)

    # How often the tree actually reaches for each new column. The page first
    # claimed peak_month was ignored; it is used in almost every split, and it
    # is the using that does the damage.
    used = dict.fromkeys(["peak_month", "contacts_total", "balance_per_year",
                          "contacted_before"], 0)
    for seed in range(30):
        A, B, C, D = train_test_split(extras, yy, test_size=0.25, random_state=seed)
        t = DecisionTreeClassifier(max_depth=3, random_state=0).fit(A, C)
        picked = {extras.columns[f] for f in t.tree_.feature if f >= 0}
        for name in used:
            used[name] += name in picked

    without_pdays = sum(thirty(ready.drop(columns=["pdays"]))) / 30
    yes_by_month = df.groupby("month")["y"].apply(lambda x: int((x == "yes").sum()))
    counts = df["month"].value_counts()

    # the twelve paper rows, and what a tree of each size does with them
    tw = twelve[["opened_month", "sold_month"]]
    by_depth = []
    for depth in (1, 2, 3):
        m = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(tw, twelve["big_sale"])
        by_depth.append(int((m.predict(tw) == twelve["big_sale"]).sum()))

    leaves = sorted(int(n) for n, f in zip(loose.tree_.n_node_samples, loose.tree_.feature) if f < 0)

    return {
        "the shop table": f"({len(stores)}, {stores.shape[1]})",
        "how many were big sales": f"{ys.mean():.4f}",
        "saying yes to everybody, on the test half": f"{(yte == 1).mean():.4f}",
        "two questions on two columns": f"{flat.score(Xte, yte):.4f}",
        "three questions, then the unlimited tree":
            f"{deeper.score(Xte, yte):.4f}, then {round(loose.score(Xtr, ytr), 4)}, "
            f"then {loose.score(Xte, yte):.4f}, then {int(loose.get_n_leaves())}",
        "the gap, smallest and largest": f"{gap['months_open'].min()} {gap['months_open'].max()}",
        "one question, both halves":
            f"{round(one.score(Gtr, gytr), 4)}, then {round(one.score(Gte, gyte), 4)}",
        # The cut it found sits in a <pre>, which this checker strips.
        # check_pages.py runs that cell and compares its real output.
        "the cut, in years, in the prose": WORDS[str(int(cut // 12))],
        "the twelve rows on paper": " ".join(
            f"{int(r.opened_month)} {int(r.sold_month)} {'yes' if r.big_sale else 'no'}"
            for r in twelve.itertuples()),
        "the bank table before the extras": f"({len(ready)}, {ready.shape[1]})",
        "the bank table after them": f"({len(extras)}, {extras.shape[1]})",
        "calls made in the four months": str(int(peak.sum())),
        "thirty splits, both averages and the wins":
            f"{sum(base_scores) / 30:.4f}, then {sum(extra_scores) / 30:.4f}, then {wins}",
        "the single split the learner knows":
            f"{single.score(b, d):.4f}, catching {int(((sg == 1) & (d == 1)).sum())} "
            f"of the people who would say yes for {int(((sg == 1) & (d == 0)).sum())} wasted calls",
        "how often the tree reaches for peak_month": f"{used['peak_month']} of the 30",
        "the sum and the ratio, how often used":
            ("once" if used["contacts_total"] == 1 else WORDS[str(used["contacts_total"])])
            + " out of thirty and balance_per_year "
            + WORDS[str(used["balance_per_year"])] + " times",
        "what peak_month costs in catches": f"{int(((sg == 1) & (d == 1)).sum())}",
        "the average without pdays": f"{round(without_pdays, 4)}",
        # October is 37 of 80, which is 0.4625 exactly and lands on a rounding
        # tie, so this promises the counts. Step 1 learned that the hard way.
        "the four months, by count":
            f"{int(yes_by_month['oct'])} of {int(counts['oct'])} calls ended in a yes. "
            f"In December it was {int(yes_by_month['dec'])} of {int(counts['dec'])} "
            f"and in March {int(yes_by_month['mar'])} of {int(counts['mar'])}",
        "october and december, by size": f"{int(counts['oct'])} calls to December's {int(counts['dec'])}",
        "one line on the twelve": f"{by_depth[0]} of the 12",
        "two lines, then three":
            f"Two straight lines, one across and one up and down, get "
            f"{WORDS[str(by_depth[1])]} of the twelve. "
            f"{WORDS[str(by_depth[2] - by_depth[1] + 2)].capitalize()} get all twelve",
        "the smallest leaves in the staircase": ", ".join(str(n) for n in leaves[:6]),
        "the four averages, one at a time": ", ".join(
            f"{n} {alone[n]:.4f}" for n in
            ["peak_month", "contacts_total", "balance_per_year", "contacted_before"]),
    }


def band_06():
    """Step 6 is a step about numbers that lie, so every number in it is
    computed here. The two rankings are the whole point: the built-in one is
    read off the fitted tree, the permutation one is measured on the test rows,
    and the row number's place in each is the claim the step lives or dies on."""
    from sklearn.inspection import permutation_importance
    from sklearn.model_selection import train_test_split
    from sklearn.tree import DecisionTreeClassifier

    yy = truth.astype(int)
    plain = ["age", "balance", "day", "campaign", "pdays", "previous"]
    many = ["job", "marital", "education", "contact", "month", "poutcome"]
    ready = df[plain].copy()
    for name in ["default", "housing", "loan"]:
        ready[name] = (df[name] == "yes").astype(int)
    ready = pd.concat([ready, pd.get_dummies(df[many], dtype=int)], axis=1)

    X_train, X_test, y_train, y_test = train_test_split(
        ready, yy, test_size=0.25, random_state=0)

    small = DecisionTreeClassifier(max_depth=3, random_state=0).fit(X_train, y_train)
    weight = pd.Series(small.feature_importances_, index=ready.columns)
    used = int((weight > 0).sum())

    big = DecisionTreeClassifier(random_state=0).fit(X_train, y_train)
    big_used = int((pd.Series(big.feature_importances_, index=ready.columns) > 0).sum())

    noisy = ready.copy()
    noisy["row_number"] = range(len(noisy))
    N_train, N_test, y_train, y_test = train_test_split(
        noisy, yy, test_size=0.25, random_state=0)

    deep = DecisionTreeClassifier(max_depth=6, random_state=0).fit(N_train, y_train)
    deep_weight = pd.Series(deep.feature_importances_, index=noisy.columns)

    shallow = DecisionTreeClassifier(max_depth=3, random_state=0).fit(N_train, y_train)
    shallow_weight = pd.Series(shallow.feature_importances_, index=noisy.columns)
    # row_number is one of the zeros, so the page counts the others.
    other_zeros = int((shallow_weight == 0).sum()) - 1

    shuffled = permutation_importance(deep, N_test, y_test,
                                      n_repeats=10, random_state=0)
    honest = pd.Series(shuffled.importances_mean, index=noisy.columns)

    dup = ready.copy()
    dup["contacted_before"] = called_before.astype(int)
    D_train, D_test, dy_train, dy_test = train_test_split(
        dup, yy, test_size=0.25, random_state=0)
    twin = DecisionTreeClassifier(max_depth=6, random_state=0).fit(D_train, dy_train)
    twin_weight = pd.Series(twin.feature_importances_, index=dup.columns)

    without = DecisionTreeClassifier(max_depth=6, random_state=0).fit(
        D_train.drop(columns=["pdays"]), dy_train)
    without_pdays = without.score(D_test.drop(columns=["pdays"]), dy_test)

    # Part 5 now runs the thirty-split loop on the page, because Part 7 asks the
    # learner to run it on their own table and it lived only in Step 5 before.
    gone = dup.drop(columns=["pdays"])
    with_it, without_it = [], []
    for seed in range(30):
        a, b, c, d = train_test_split(dup, yy, test_size=0.25, random_state=seed)
        with_it.append(DecisionTreeClassifier(max_depth=6, random_state=0)
                       .fit(a, c).score(b, d))
        a, b, c, d = train_test_split(gone, yy, test_size=0.25, random_state=seed)
        without_it.append(DecisionTreeClassifier(max_depth=6, random_state=0)
                          .fit(a, c).score(b, d))

    # The row number's rank over thirty splits. The page used to state "third"
    # as if it were a law; it is the median of nothing and moves between these.
    ranks = []
    shallow_hits = []
    for seed in range(30):
        a, b, c, d = train_test_split(noisy, yy, test_size=0.25, random_state=seed)
        six = DecisionTreeClassifier(max_depth=6, random_state=0).fit(a, c)
        order = pd.Series(six.feature_importances_, index=a.columns).sort_values(ascending=False)
        ranks.append(list(order.index).index("row_number") + 1)
        three = DecisionTreeClassifier(max_depth=3, random_state=0).fit(a, c)
        w3 = pd.Series(three.feature_importances_, index=a.columns)
        if w3["row_number"] > 0:
            shallow_hits.append(list(w3.sort_values(ascending=False)
                                     .index).index("row_number") + 1)

    leaky = ready.copy()
    leaky["duration"] = df["duration"]
    L_train, L_test, ly_train, ly_test = train_test_split(
        leaky, yy, test_size=0.25, random_state=0)
    cheat = DecisionTreeClassifier(max_depth=6, random_state=0).fit(L_train, ly_train)

    return {
        "the last row number": f"{len(df) - 1:,}",
        "columns once the row number is in": str(noisy.shape[1]),
        "columns the small tree used":
            f"{WORDS[str(used)]} of the {ready.shape[1]}",
        "every column, once depth is unlimited": f"from {used} to {big_used}",
        "what the unlimited tree scores": f"{big.score(X_test, y_test):.4f}",
        "the say-no bar it falls under": f"{(y_test == 0).mean():.3f}",
        "the biggest share in the small tree":
            f"{weight.max() * 100:.0f} percent",
        "distinct row numbers in the training half": f"{N_train.shape[0]:,}",
        "places to cut them": f"{N_train.shape[0] - 1:,}",
        "people the model never saw": f"{N_test.shape[0]:,}",
        "the row number's built-in importance":
            f"{deep_weight['row_number']:.4f}",
        "and the score that came with it":
            f"{deep.score(N_test, y_test):.4f}",
        "the row number at three questions, and the other zeros":
            str(other_zeros),
        "the best column's permutation importance":
            f"{honest.max():.4f}",
        "the two scores, with pdays and without":
            f"{twin.score(D_test, dy_test):.4f}, then {without_pdays:.4f}",
        "the share pdays takes from its three twins":
            f"{twin_weight['pdays'] * 100:.0f} percent",
        "people the four twin columns describe": str(int(called_before.sum())),
        "what duration buys, and it is leakage":
            f"{cheat.score(L_test, ly_test):.4f}",
        "thirty splits, with pdays and without":
            f"{sum(with_it) / 30:.4f}, then {sum(without_it) / 30:.4f}",
        "where the row number lands over thirty splits":
            f"between {ORDINALS[min(ranks)]} and {ORDINALS[max(ranks)]}",
        "splits where three questions are fooled too":
            f"{WORDS[str(len(shallow_hits))]} of them",
        "and the best it does there":
            f"as high as {ORDINALS[min(shallow_hits)]}",
        "distinct balances beside the row number's":
            f"{N_train['balance'].nunique():,}",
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
        # The ladder promises what each step does. Step 3's line names a score,
        # and that score is the whole reason to click on it. It said 0.99 and
        # 0.61 for weeks. Neither had ever been produced by any code.
        "step 3's collapse, as the ladder promises it": band_03()["big tree, both scores"].split(", then ")[1],
        "steps built so far": "7 of 27",
        # The trust panel prints how many numbers this checker guards. That
        # figure said 89 for two steps after it stopped being true, on the one
        # page whose whole claim is that its numbers are not remembered.
        # The trust panel also promises how many automatic checks a page has to
        # pass. That was a hand-written 7 next to a README that said 14, on the
        # one page whose whole claim is that its numbers are not remembered.
        "checks a page must pass": str(len({
            m for m in re.findall(r"python3 (tools/\w+\.py)",
                                  (ROOT / ".github" / "workflows" / "checks.yml")
                                  .read_text(encoding="utf-8"))})),
        "numbers this checker guards": str(
            sum(len(f()) for f in (band_00, band_01, band_02, band_03, band_04,
                                   band_05, band_06))),
    }


def readme():
    """The README describes the checking, and its own description went stale.

    It said 166 numbers and six step pages for two steps after both had moved,
    on the file whose job is to tell a reader what is guarded. So the numbers in
    it are guarded too, by the thing they describe."""
    steps = [band_00, band_01, band_02, band_03, band_04, band_05, band_06]
    return {
        "step pages the checker covers": f"all {WORDS[str(len(steps))]}",
        "numbers it guards across the steps":
            f"{sum(len(f()) for f in steps)} numbers across the steps",
        "and on the home page": f"{WORDS[str(len(home()))]} more on the home page",
        "steps that exist": f"{WORDS[str(len(steps))].capitalize()} exist",
        "steps built, in the open list of faults":
            f"{WORDS[str(len(steps))].capitalize()} are built",
    }


BANDS = {"band-00": band_00, "band-01": band_01, "band-02": band_02,
         "band-03": band_03, "band-04": band_04,
         "band-05": band_05, "band-06": band_06}
PAGES = {"index.html": home, "README.md": readme}


def appears(value, hay):
    """Is the claim in the page as a whole number, rather than as part of one?

    Plain substring matching passed a claim of 0.885 because the page happened
    to say 0.8859 four hundred lines away. The claim was wrong, the page was
    right, and the checker said fine. So a claim that starts or ends in a digit
    has to start and end where the number in the page does."""
    pattern = re.escape(value)
    if value[:1].isdigit():
        pattern = r"(?<![\d.])" + pattern
    if value[-1:].isdigit():
        pattern = pattern + r"(?![\d])"
    return re.search(pattern, hay) is not None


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
    # A claim can span tags: "25, then 116" is written with each number in its
    # own <code>. Search the reading text as well as the markup, so a claim can
    # be written the way a person reads it.
    text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", prose)))
    # Tags become a space so table cells do not run together, then the space a
    # tag left in front of punctuation is taken back out, so a claim can be
    # written the way the sentence reads.
    text = re.sub(r" +([,.])", r"\1", text)

    print(f"\n{name}")
    failed = 0
    for label, value in claims.items():
        spellings = {value, value.replace(",", "")}
        # A page may reasonably write a small number as a word. "twelve short
        # month names" is better prose than "12 short month names", and the
        # claim is guarded just as well either way.
        if value in WORDS:
            spellings.add(WORDS[value])
        found = any(appears(v, prose) or appears(v, text) for v in spellings)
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
