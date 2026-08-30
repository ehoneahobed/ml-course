"""verify_spine.py

Re-runs every number claimed about the data spine in the foundation document.
Each claim is an assertion. If a library version changes the answer, this fails
loudly instead of leaving a wrong number sitting in the prose.

Run:  python3 verify_spine.py data/bank.csv
"""

import sys
import pandas as pd

try:
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.model_selection import train_test_split
except ImportError:
    print("This one needs scikit-learn, which the learner's path does not.")
    print("Install it with:  pip install -r requirements.txt")
    sys.exit(2)

PATH = sys.argv[1] if len(sys.argv) > 1 else "data/bank.csv"

checks = []


def claim(label, got, want, tol=0.0):
    ok = abs(got - want) <= tol if isinstance(want, float) else got == want
    checks.append(ok)
    mark = "ok  " if ok else "FAIL"
    print(f"  [{mark}] {label:<52} got {got!r:<12} want {want!r}")


df = pd.read_csv(PATH, sep=";")
target = (df["y"] == "yes").astype(int)

print("\nBand 0 -- the data is not the truth")
claim("row count", len(df), 4521)
claim("column count", df.shape[1], 17)
claim("pandas sees no missing values at all", int(df.isna().sum().sum()), 0)
claim("poutcome is the string 'unknown'", int((df["poutcome"] == "unknown").sum()), 3705)
claim("contact is the string 'unknown'", int((df["contact"] == "unknown").sum()), 1324)
claim("mean pdays, sentinel included", round(float(df["pdays"].mean()), 2), 39.77, 0.005)
claim("mean pdays, sentinel removed",
      round(float(df.loc[df["pdays"] != -1, "pdays"].mean()), 2), 224.87, 0.005)

print("\nBand 1 -- a score means nothing without a baseline")
claim("yes rows", int(target.sum()), 521)
claim("baseline, always say no", round(float((target == 0).mean()), 4), 0.8848, 5e-5)

rule_a = (df["poutcome"] == "success").astype(int)
claim("hand rule accuracy", round(float((rule_a == target).mean()), 4), 0.8929, 5e-5)
claim("hand rule catches", int(((rule_a == 1) & (target == 1)).sum()), 83)
claim("hand rule wrong calls", int(((rule_a == 1) & (target == 0)).sum()), 46)

rule_b = ((df["poutcome"] == "success") |
          (df["month"].isin(["mar", "sep", "oct", "dec"]))).astype(int)
claim("wider rule accuracy (worse)", round(float((rule_b == target).mean()), 4), 0.8821, 5e-5)
claim("wider rule catches (better)", int(((rule_b == 1) & (target == 1)).sum()), 141)
claim("wider rule wrong calls", int(((rule_b == 1) & (target == 0)).sum()), 153)

print("\nBands 2 and 3 -- the tree, and the lie")
X = pd.get_dummies(df.drop(columns=["y", "duration"]))
Xtr, Xte, ytr, yte = train_test_split(
    X, target, test_size=0.2, random_state=0, stratify=target)
claim("baseline on the test rows", round(float((yte == 0).mean()), 4), 0.8851, 5e-5)

shallow = DecisionTreeClassifier(max_depth=3, random_state=0).fit(Xtr, ytr)
claim("depth-3 tree, test", round(float(shallow.score(Xte, yte)), 4), 0.8906, 5e-5)

full = DecisionTreeClassifier(random_state=0).fit(Xtr, ytr)
claim("full tree, train", round(float(full.score(Xtr, ytr)), 4), 1.0, 5e-5)
claim("full tree, test (below baseline)", round(float(full.score(Xte, yte)), 4), 0.8298, 5e-5)
claim("duplicate rows as shipped", int(df.duplicated().sum()), 0)

X2 = X.copy()
X2["balance"] = X2["balance"] * 1000
Xtr2, Xte2, _, _ = train_test_split(
    X2, target, test_size=0.2, random_state=0, stratify=target)
rescaled = DecisionTreeClassifier(max_depth=3, random_state=0).fit(Xtr2, ytr)
claim("rescaled balance, same score", round(float(rescaled.score(Xte2, yte)), 4), 0.8906, 5e-5)
claim("rescaled balance, same tree",
      bool((shallow.tree_.feature == rescaled.tree_.feature).all()), True)

print("\nBand 4 -- the column that cheats")
by_y = df.groupby("y")["duration"].mean().round(1)
claim("mean call length, said yes", float(by_y["yes"]), 552.7, 0.05)
claim("mean call length, said no", float(by_y["no"]), 226.3, 0.05)

failed = checks.count(False)
print(f"\n{len(checks) - failed} of {len(checks)} claims hold. {failed} failed.\n")
sys.exit(1 if failed else 0)
