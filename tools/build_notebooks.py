"""build_notebooks.py

Builds and executes every learner notebook in the course.

Notebooks are generated from this file and never edited by hand. That is
deliberate: a hand-edited notebook can carry state from a cell somebody ran out
of order, and a learner then sees an output nobody can reproduce. Generating
them means the stored outputs are always the outputs of a clean top-to-bottom
run in a fresh kernel.

If any notebook raises, or writes to stderr, this script exits 1 and the course
does not ship.

Run from the repo root:  python3 tools/build_notebooks.py
"""

import sys
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent

md = lambda s: nbf.v4.new_markdown_cell(s.strip())
code = lambda s: nbf.v4.new_code_cell(s.strip())

PREAMBLE = """
import sys
import pandas as pd

print(sys.version.split()[0])
print(pd.__version__)
"""

LOAD = """
df = pd.read_csv("data/bank.csv", sep=";")

print(df.shape)
"""


def band_00():
    return [
        md("""
# Band 0 · The table is not the truth

Run every cell from the top. Do not skip any.

Write your predictions in this notebook **before** you run the cell below them.
A prediction you did not write down is not a prediction.
"""),
        md("""
## Part 2 · Open it and count

The cell below is a health check. It prints which Python and which pandas you
have. You are not meant to read it. You are checking that two version numbers
appear underneath it.
"""),
        code(PREAMBLE),
        code(LOAD),
        code("print(list(df.columns))"),
        code("df.head(3)"),
        code("""
print(round(df["age"].mean(), 2))
print(df["age"].min(), df["age"].max())
"""),

        md("""
## Part 3 · The average that lies

**Predict first.** What do you think the average of `pdays` is? `pdays` is how
many days ago this client was last called.

Write one number here before you run the next cell:

> My prediction:
"""),
        code('print(round(df["pdays"].mean(), 2))'),
        md("""
One of the code cells below is wrong on purpose. It prints something that is not
a number, and it does not crash. Find it.
"""),
        code('print(df["pdays"].mean)'),
        code("""
print(df["pdays"].min(), df["pdays"].max())
print((df["pdays"] == -1).sum())
"""),
        code("""
notes = open("data/bank-names.txt").read()

for line in notes.split("\\n"):
    if "pdays" in line:
        print(line)
"""),
        code("""
called_before = df["pdays"] != -1

print(called_before.sum())
print(round(df.loc[called_before, "pdays"].mean(), 2))
"""),
        md("""
> What my 39.77 was actually an average of:
"""),

        md("## Part 4 · Missing that is not missing"),
        code('print(df["job"].value_counts())'),
        code("print(df.isna().sum().sum())"),
        code("""
for name in df.columns:
    hits = (df[name] == "unknown").sum()
    if hits > 0:
        print(name, hits)
"""),
        code("""
has_unknown = (df[["job", "education", "contact", "poutcome"]] == "unknown").any(axis=1)

print(has_unknown.sum())
"""),

        md("## Part 5 · Odd is not always wrong"),
        code("""
print(df["balance"].min(), df["balance"].max())
print((df["balance"] < 0).sum())
"""),
        code("""
print(df["campaign"].max())
print((df["campaign"] > 10).sum())
"""),
        md("""
> The person who was rung 50 times:
"""),

        md("## Part 6 · The thing you cannot fix"),
        code("""
print(df["day"].min(), df["day"].max())
print(sorted(df["month"].unique()))
"""),
        code('print([name for name in df.columns if "year" in name])'),
        md("""
> One question this table can never answer:
"""),

        md("""
## Part 7 · Sign up your own table

No code is given here. Find a real table about something near you, run the
checker on it, and write the one page.

    python3 tools/check_my_table.py path/to/your.csv name_of_the_column_to_guess

**Use new names.** Call your table `mine`, not `df`.

> Where my table came from, and who collected it:
"""),
        code("# mine = pd.read_csv(...)\n"),
        code("# The three faults I found, one line of code each.\n"),
        code("# Fault two.\n"),
        code("# Fault three.\n"),
        md("""
### Spare cell

The setup page asks you to break something on purpose. Use the empty cell below.
"""),
        code(""),
    ]


def band_01():
    return [
        md("""
# Band 1 · A rule you wrote yourself

Run every cell from the top. Do not skip any.

Write your predictions in this notebook **before** you run the cell below them.
A prediction you did not write down is not a prediction.
"""),
        md("## Part 2 · Look at the table first"),
        code(PREAMBLE),
        code(LOAD),
        code('print(open("data/bank-names.txt").read()[:1500])'),
        code("df.head(3)"),
        code('print(df["y"].value_counts())'),

        md("""
### Write this down

- How many rows say yes? How many say no?
- Out of every 100 calls, roughly how many end in a yes?
- With no clues at all, what would you guess for one row?
"""),

        md("""
## Part 3 · The lazy rule

**Predict first.** Out of 4,521 rows, how many will "say no to everything" get right?

Write one number here before you run the next cell:

> My prediction:
"""),
        code("""
truth = df["y"] == "yes"
lazy = pd.Series(False, index=df.index)

lazy_right = (lazy == truth).sum()
lazy_catches = (lazy & truth).sum()

print(lazy_right)
print(round(lazy_right / len(df), 4))
print(lazy_catches)
"""),
        md("""
That 0.8848 is your **baseline**. Write it at the top of a fresh page.

Any rule that scores below it is worse than not thinking.

> The gap between my prediction and 4,000 was:
"""),

        md("## Part 4 · Read a rule you did not write"),
        code('print(df["poutcome"].value_counts())'),
        code('print(df.groupby("poutcome")["previous"].mean().round(2))'),
        code("""
rule = df["poutcome"] == "success"

print(rule.sum())
print(rule.dtype, len(rule))
"""),
        md("""
### Write this down

- What does `rule.sum()` count, and why does adding True and False give a number?
- Even if all 129 were right, how many real yes rows must this rule still miss **at fewest**?
- In plain words, what does this rule believe about people?
"""),

        md("""
## Part 5 · Score it honestly

One of the cells below is wrong on purpose. It prints 0 where it should print
521, and it does not crash. The fix is one character. Deleting the cell does not
count.
"""),
        code("print(truth.sum())"),
        code("""
# Does this agree with the cell above? It should.
check = df["y"] == "Yes"

print(check.sum())
"""),
        code("""
rule_right = (rule == truth).sum()

print(rule_right)
print(round(rule_right / len(df), 4))
"""),
        code("""
catches = (rule & truth).sum()
bad_calls = (rule & ~truth).sum()
missed = (~rule & truth).sum()

print(catches, bad_calls, missed)
"""),

        md("""
### Copy this table into your notes by hand

| rule | score | catches |
|---|---|---|
| say no to everything | 0.8848 | 0 of 521 |
| poutcome is success | 0.8929 | 83 of 521 |
"""),

        md("## Part 6 · Change one thing"),
        code("""
year = ["jan", "feb", "mar", "apr", "may", "jun",
        "jul", "aug", "sep", "oct", "nov", "dec"]

for m in year:
    rows = df[df["month"] == m]
    print(m, len(rows), (rows["y"] == "yes").sum())
"""),
        md("""
**Predict first.** The old rule scored 0.8929 and caught 83.

Write two numbers here before you run the next cell: the new score, and the new catches.

> My prediction:
"""),
        code("""
months = ["mar", "sep", "oct", "dec"]
rule2 = (df["poutcome"] == "success") | (df["month"].isin(months))

right2 = (rule2 == truth).sum()
catches2 = (rule2 & truth).sum()
bad2 = (rule2 & ~truth).sum()

print(right2, round(right2 / len(df), 4))
print(catches2, bad2)
"""),

        md("""
### Put a price on it

The prices below are made up. Say so whenever you show anybody the answer.
"""),
        code("""
call_cost = 1
client_worth = 50

narrow = catches * client_worth - rule.sum() * call_cost
wide = catches2 * client_worth - rule2.sum() * call_cost

print(narrow, wide)
"""),
        md("""
Now change `call_cost` to 10 and `client_worth` to 12. Run the cell again.

> Which rule wins at the new prices, and why:
"""),

        md("""
### Watch it go wrong

Here is the version I wrote first. It does not work.

The cell below catches the error and prints it as ordinary text, so the rest of
the notebook still runs. The words after `TypeError:` are exactly what you would
have seen in red.
"""),
        code("""
try:
    broken = df["poutcome"] == "success" | df["month"].isin(months)
except TypeError as error:
    print("TypeError:", error)

# Python does the | before the ==. Each side needs its own brackets.
"""),

        md("""
## Part 7 · Your own rule, your own table

No code is given here. You have done every piece already.

**Use new names.** Call your table `mine`, not `df`. Call your rule `my_rule`, not
`rule`. If you reuse the old names, the cells above will still run and will print
numbers that look fine and are wrong.

> My rule in plain words:
"""),
        code("# mine = pd.read_csv(...)\n"),
        code("# my_truth = ...\n# my baseline goes here\n"),
        code("# my_rule = ...\n"),
        code("# my_catches, my_bad, my_missed go here\n"),
        code("# The three checks from the page go here.\n"),
    ]


BANDS = {"band-00": band_00, "band-01": band_01}


def build(name, make_cells):
    # Notebooks sit at the repo root on purpose. A learner opens JupyterLab in
    # the course folder and sees them straight away, and the path to the data
    # is "data/bank.csv", which is exactly what they see in the file list.
    # Nesting them cost two dots and a paragraph of explanation.
    folder = ROOT
    target = folder / f"{name}.ipynb"

    nb = nbf.v4.new_notebook(cells=make_cells())
    nb.metadata.kernelspec = {"name": "python3", "display_name": "Python 3",
                              "language": "python"}

    client = NotebookClient(nb, timeout=180, kernel_name="python3",
                            resources={"metadata": {"path": str(folder)}})
    try:
        client.execute()
    except Exception as exc:
        print(f"  {name}: FAILED to run clean\n    {exc}")
        return False

    problems = []
    for i, cell in enumerate(nb.cells):
        for out in cell.get("outputs", []):
            if out.get("output_type") == "error":
                problems.append(f"cell {i} raised {out['ename']}")
            if out.get("name") == "stderr":
                problems.append(f"cell {i} wrote to stderr: {out['text'][:70]}")

    if problems:
        print(f"  {name}: {len(problems)} problems")
        for p in problems:
            print(f"    {p}")
        return False

    nbf.write(nb, target)
    print(f"  {name}: clean run, {len(nb.cells)} cells -> {target.relative_to(ROOT)}")
    return True


if __name__ == "__main__":
    wanted = sys.argv[1:] or sorted(BANDS)
    print("Building notebooks. Every one must run clean or nothing ships.\n")
    results = [build(name, BANDS[name]) for name in wanted]
    print()
    if all(results):
        print(f"{len(results)} notebooks built, all clean.")
    else:
        print(f"{results.count(False)} of {len(results)} notebooks failed.")
        sys.exit(1)
