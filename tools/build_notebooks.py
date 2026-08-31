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


# ---------------------------------------------------------------------------
# From Step 4 on, a notebook's code cells are read out of the step page rather
# than typed here a second time.
#
# The old way kept two copies of every cell, one in the page and one in this
# file, with nothing checking that they matched. A review found them identical
# by luck, not by construction. Reading them means a learner's notebook cannot
# say something different from the page they are following.
#
# Markdown is anchored to the first line of the block it goes above, so
# reordering the page moves the headings with it. An anchor that matches no
# block, or more than one, stops the build.
# ---------------------------------------------------------------------------

import html as _html
import re as _re


def cells_from_page(rel, notes):
    page = (ROOT / rel).read_text(encoding="utf-8")
    blocks = [_html.unescape(m.group(1)).strip()
              for m in _re.finditer(r"<pre><code>(.*?)</code></pre>", page, _re.S)]
    if not blocks:
        raise SystemExit(f"{rel}: no code blocks found, so this would build an empty notebook")

    for anchor in notes:
        hits = [b for b in blocks if b.startswith(anchor)]
        if len(hits) != 1:
            raise SystemExit(f"{rel}: the anchor {anchor!r} matches {len(hits)} blocks, not 1")

    cells = []
    for block in blocks:
        for anchor, note in notes.items():
            if block.startswith(anchor):
                cells.append(md(note))
        cells.append(code(block))
    return cells


def band_00():
    return [
        md("""
# Step 0 · The table is not the truth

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

    python3 tools/check_my_table.py path/to/your.csv the_column_to_guess --i-may-use-this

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
# Step 1 · A rule you wrote yourself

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

# Python does the | before the ==, so it never reaches the comparison.
# The left side needs its own brackets.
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


def band_02():
    return [
        md("""
# Step 2 · Rules the computer works out

Run every cell from the top. Do not skip any.

Write your predictions in this notebook **before** you run the cell below them.
A prediction you did not write down is not a prediction.
"""),
        md("""
## Part 2 · Turn your rule into a column

The cell below is the health check again. Two version numbers should appear.
"""),
        code(PREAMBLE),
        code(LOAD),
        code("""
df["said_yes_before"] = (df["poutcome"] == "success").astype(int)

print(df["said_yes_before"].value_counts())
"""),
        code("""
cols = ["age", "balance", "day", "campaign",
        "pdays", "previous", "said_yes_before"]

X = df[cols]
y = (df["y"] == "yes").astype(int)

print(X.shape, y.sum())
"""),

        md("""
## Part 3 · Let it choose

**Predict first.** Which column will it pick, where will it cut, and what will it score?

Your hand rule got 0.8929. The lazy rule got 0.8848.

> My prediction:
"""),
        code("""
from sklearn.tree import DecisionTreeClassifier

tree = DecisionTreeClassifier(max_depth=1, random_state=0)
tree.fit(X, y)

print(round(tree.score(X, y), 4))
"""),
        code("""
from sklearn.tree import export_text

print(export_text(tree, feature_names=cols))
"""),
        code("""
guess = tree.predict(X)

print(guess.sum())
print(((guess == 1) & (y == 1)).sum())
print(((guess == 1) & (y == 0)).sum())
"""),
        md("""
The cell below is wrong on purpose. It prints 0.0 and does not crash. A score of
zero cannot be true of a model that just scored 0.8929. It is comparing two
things that are not the same kind of thing.

The fix is four characters. Mended, it still ends in `.mean()` and prints 0.8929.
"""),
        code("""
print((tree.predict(X) == df["y"]).mean())
"""),
        md("""
> The two things that cell was comparing, and what it prints once fixed:

> How the depth 1 tree compares to the rule I read in Step 1:
"""),

        md("""
## Part 4 · One more question

**Predict first.** Two questions instead of one. What score, and how many of the 521 caught?

> My prediction:
"""),
        code("""
tree2 = DecisionTreeClassifier(max_depth=2, random_state=0)
tree2.fit(X, y)

print(round(tree2.score(X, y), 4))
print(export_text(tree2, feature_names=cols))
"""),
        code("""
guess2 = tree2.predict(X)

print(guess2.sum())
print(((guess2 == 1) & (y == 1)).sum())
print(((guess2 == 1) & (y == 0)).sum())
"""),
        code("""
older = (df["said_yes_before"] == 0) & (df["age"] > 60.5)

print(older.sum())
print(y[older].sum())
"""),
        code("""
yes_before = df["said_yes_before"] > 0.5
old = df["age"] > 60.5
rich = df["balance"] > 10537.5

print((~yes_before & ~old).sum(), (~yes_before & old).sum())
print((yes_before & ~rich).sum(), (yes_before & rich).sum())
"""),
        md("""
> Why the tree said no to a group that is one in three yes:
"""),

        md("""
## Part 5 · Take the lid off

**Predict first.** No limit on the number of questions. What will it score?

> My prediction:
"""),
        code("""
big = DecisionTreeClassifier(random_state=0)
big.fit(X, y)

print(round(big.score(X, y), 4))
print(big.get_n_leaves())
print(big.tree_.max_depth)
"""),
        code("""
guess3 = big.predict(X)

print(((guess3 == 1) & (y == 1)).sum())
print(((guess3 == 1) & (y == 0)).sum())
"""),
        md("""
> Why I do not believe that 0.9998. Do not look anything up. Step 3 opens by
> asking you to read this back.
"""),

        md("""
## Part 6 · Change the money

**Predict first.** Same table, but every balance is in cents instead of euros,
so a hundred times bigger. What happens to the tree, and to its score?

> My prediction:
"""),
        code("""
X_cents = X.copy()
X_cents["balance"] = X_cents["balance"] * 100

cents_tree = DecisionTreeClassifier(max_depth=2, random_state=0)
cents_tree.fit(X_cents, y)

print(round(cents_tree.score(X_cents, y), 4))
print(export_text(cents_tree, feature_names=cols))
"""),
        md("""
### Now hand it a column of words

This is the whole of Step 4, in one error message.
"""),
        code("""
try:
    DecisionTreeClassifier().fit(df[["age", "job"]], y)
except ValueError as error:
    print("ValueError:", error)
"""),

        md("""
## Part 7 · Your own table, your own tree

No code is given here. Use the table you signed up in Step 0.

**Use new names.** `mine`, not `df`. `my_X` and `my_y`, not `X` and `y`.

Every column you hand it must be numbers. For a words column with two answers,
compare to one of them first and then convert, the way you did in Part 2:
`mine["new"] = (mine["old"] == "yes").astype(int)`. Calling `.astype(int)` on the
words themselves gives you the ValueError from Part 6. A column with more than
two answers goes on a list for Step 4.

The cells below start with a `#`. That marks the rest of the line as a note for a
human, so Python skips it and the cell does nothing. Delete the `#` and write
your own code in its place.

> The columns I chose, and why I left the others out:
"""),
        code("# mine = pd.read_csv(...)\n"),
        code("# my_X and my_y go here\n"),
        code("# my depth 2 tree goes here\n"),
        code("# the four leaf counts, which must add up to len(mine)\n"),
    ]


def band_03():
    return [
        md("""
# Step 3 · Cheating, on purpose

Run every cell from the top, in order.

**Before the first cell:** find the note you wrote in Part 5 of Step 2, about
why you did not believe 0.9998. Read it back. Paste it here so it is in front
of you while you work. If you never wrote one: that tree had 709 endings for
4,521 people. Work out how many people sit in each ending, and write two
sentences on what bothers you about that.

> What I wrote in Part 5 of Step 2:
"""),

        md("## Part 2 · Cut the file in two"),
        code("""
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.model_selection import train_test_split

df = pd.read_csv("data/bank.csv", sep=";")
df["said_yes_before"] = (df["poutcome"] == "success").astype(int)

cols = ["age", "balance", "day", "campaign",
        "pdays", "previous", "said_yes_before"]

X = df[cols]
y = (df["y"] == "yes").astype(int)

print(X.shape, y.sum())
"""),
        code("""
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=0)

print(X_train.shape, X_test.shape)
print(y_train.sum(), y_test.sum())
"""),
        code('print(round((y_test == 0).mean(), 4))'),

        md("""
## Part 3 · The tree that knew everything

**Predict first.** Two numbers: what the unlimited tree scores on the people it
learned from, and what it scores on the 1,131 it has never seen.

> My two predictions:
"""),
        code("""
big = DecisionTreeClassifier(random_state=0)
big.fit(X_train, y_train)

print(round(big.score(X_train, y_train), 4))
print(round(big.score(X_test, y_test), 4))
"""),
        code("""
guess = big.predict(X_test)

print(((guess == 1) & (y_test == 1)).sum())
print(((guess == 1) & (y_test == 0)).sum())
"""),

        md("## Part 4 · The small tree keeps its word"),
        code("""
small = DecisionTreeClassifier(max_depth=2, random_state=0)
small.fit(X_train, y_train)

print(round(small.score(X_train, y_train), 4))
print(round(small.score(X_test, y_test), 4))
"""),
        code("""
guess_small = small.predict(X_test)

print(((guess_small == 1) & (y_test == 1)).sum())
print(((guess_small == 1) & (y_test == 0)).sum())
"""),
        md("""
> Which of the two I would hand to the bank, and what the extra three
> customers cost:
"""),

        md("""
## Part 5 · Cheat one, leave the answer in

**Predict first.** Two numbers. What does a tree score on the people it learned
from, and on the strangers, when one of its columns is the answer itself?

> My two predictions:
"""),
        code("""
X_leak = X.copy()
X_leak["answer"] = y

L_train, L_test, y_train, y_test = train_test_split(
    X_leak, y, test_size=0.25, random_state=0)

leaky = DecisionTreeClassifier(max_depth=2, random_state=0)
leaky.fit(L_train, y_train)

print(round(leaky.score(L_train, y_train), 4))
print(round(leaky.score(L_test, y_test), 4))
"""),
        code('print(export_text(leaky, feature_names=cols + ["answer"]))'),

        md("## Part 6 · Cheat two, the one that does not look like cheating"),
        code("""
cols_d = cols + ["duration"]

D_train, D_test, y_train, y_test = train_test_split(
    df[cols_d], y, test_size=0.25, random_state=0)

deep = DecisionTreeClassifier(max_depth=3, random_state=0)
deep.fit(D_train, y_train)

print(round(deep.score(D_test, y_test), 4))

guess_d = deep.predict(D_test)
print(((guess_d == 1) & (y_test == 1)).sum())
print(((guess_d == 1) & (y_test == 0)).sum())
"""),
        md("""
It is Monday morning and you have not rung anybody yet. What is the value of
`duration` for the person you are about to ring?

> What I would say to a manager who saw 0.9072 and asked why we are not
> shipping it:

> The column of my seven that sits under "related with the last contact of the
> current campaign" in data/bank-names.txt, what I decided about it, and what I
> decided about campaign:
"""),

        md("## Part 7 · Cheat three, the same person twice"),
        code('print(df.duplicated().sum())'),
        code("""
twice = pd.concat([df, df], ignore_index=True)

print(twice.shape)
print(twice.duplicated().sum())
"""),
        md("""
**Predict first.** The same unlimited tree that scored 0.7975 on strangers.
Same settings, same quarter kept back. The only change is that every person is
in the file twice. What does it score on the test pile now?

> My prediction:
"""),
        code("""
X2 = twice[cols]
y2 = (twice["y"] == "yes").astype(int)

X2_train, X2_test, y2_train, y2_test = train_test_split(
    X2, y2, test_size=0.25, random_state=0)

big2 = DecisionTreeClassifier(random_state=0)
big2.fit(X2_train, y2_train)

print(round(big2.score(X2_train, y2_train), 4))
print(round(big2.score(X2_test, y2_test), 4))
"""),
        code('print(twice.drop_duplicates().shape)'),
        md("""
**Predict first.** The small tree, on the doubled table. Up, down, or unmoved?

> My prediction:
"""),
        code("""
small2 = DecisionTreeClassifier(max_depth=2, random_state=0)
small2.fit(X2_train, y2_train)

print(round(small2.score(X2_test, y2_test), 4))
"""),

        md("""
## Part 8 · Your own table

New names. `mine`, `my_X`, `my_y`. Do not reuse the names above.

Every column gets the Part 6 question asked of it: would I know this, for a new
person, at the moment I have to answer?
"""),
        code("# mine = pd.read_csv(...)\n"),
        code("# my_X and my_y go here\n"),
        code("# my train_test_split, with random_state=0, goes here\n"),
        code("# the bar on my own test pile\n"),
        code("# my depth 2 tree, scored on both halves\n"),
        code("# my unlimited tree, scored on both halves\n"),
        code("# mine.duplicated().sum()\n"),
    ]


def band_04():
    # The headings carry no part numbers on purpose. The page renumbered its
    # parts once and the notebook silently went one out of step, so a learner
    # sent to "Part 8" found the wrong cell. Titles cannot drift that way.
    notes = {
        'import pandas as pd\nfrom sklearn.tree': """
# Step 4 · Getting the file into a usable shape

Run every cell from the top, in order. They are already written; you run them,
you do not type them. The only typing is at the bottom, on your own table.

**Before the first cell.** Step 3 sent you to `data/bank-names.txt`, to the
heading "related with the last contact of the current campaign". Four columns
sit under it: contact, day, month and duration. Only `day` has been in your
seven. The other column worth arguing about is `campaign`, which is filed
somewhere else and gives itself away in its own description.

> What I decided about day and campaign:

## Nine columns of words
""",
        'ready = df[[': "## Two answers become 0 and 1",
        'boxes = pd.get_dummies': "## Many answers become boxes",
        'X_train, X_test': """
## Forty more columns

**Predict first.** Since Step 3 your best honest score has been 0.893, catching
22 of 138 for 5 wasted calls, from seven columns. The model is about to get 47,
at the same depth 2.

> My prediction:
""",
        'tree = DecisionTreeClassifier(max_depth=3': """
## One more question, and how much to believe it
""",
        'seven = df[[': """
**Predict first.** The same comparison over 30 different splits: the wide table
with three questions against the Step 3 table with two. How many of the 30 does
the wide table win?

> My prediction:
""",
        'october_leaf = ((X_test[': """
The whole difference was six extra customers caught. Go and look at them.
""",
        'newcomers = df.loc': """
## Twenty people arrive on Monday
""",
        'print((df["pdays"] == -1).sum())': """
## The number that is not a number

The `-1` from Step 0, and what to do about it.
""",
        'from sklearn.preprocessing import MinMaxScaler': """
## What the test rows told your scaler

**Predict first.** Three training people's balances, scaled twice: once by a
scaler fitted on the training rows only, once by a scaler fitted on the whole
file. Same numbers or not, and why?

> My prediction:
""",
    }
    tail = [
        md("""
## Your own table

New names. `mine`, not `df`. `my_ready`, not `ready`.

Your encoder is fitted on your training rows only, and `prepare` has been run
twice.
"""),
        code("# mine = pd.read_csv(...)\n"),
        code("# my word columns, and .nunique() for each\n"),
        code("# the two-answer columns, turned into 0 and 1\n"),
        code("# my split, on the raw rows, before any encoder is fitted\n"),
        code("# my encoder, fitted on the training rows only\n"),
        code("# my prepare function\n"),
        code("# my depth 3 tree, scored on the test half\n"),
        code("# every gap and sentinel in my table, sorted into the three kinds\n"),
    ]
    return cells_from_page("bands/band-04/band-04.html", notes) + tail


def band_05():
    notes = {
        'import pandas as pd\nfrom sklearn.tree': """
# Step 5 · Making columns that were not there

Run every cell from the top, in order. They are already written; you run them,
you do not type them. The typing is at the bottom, on your own table.

**Before the first cell.** Part 0 asked you to plot twelve shops on paper and
write one sentence about what the big sales have in common. Paste your sentence
here first, because the next few cells will either confirm it or correct it.

> What I wrote on paper:

## A table with two dates in it

`data/stores.csv` is a made-up table of 600 shops, built by
`tools/make_stores.py` out of real numbers from the bank file so that everybody
gets the same one. It holds exactly one relationship, so you can see it alone.
""",
        'stores["months_open"]': """
## One column you build yourself

**Predict first.** A tree with one question, on all three columns including the
new one. What does it score on shops it has never seen?

> My prediction:
""",
        'print(export_text(loose': """
## What a tree can and cannot say

The top of the twenty-ending tree. `max_depth=2` here limits the printing, not
the tree.
""",
        'bank = pd.read_csv': """
## Four columns for the bank file

Step 4's table, rebuilt in one cell.
""",
        'extras = ready.copy()': """
Four columns a sensible person would build. Before you run the comparison,
write down which two are gaps or ratios, which two the tree could arguably
already say, and which single one you would bet on.

> My bet:
""",
        'base_scores = []': """
**Predict first.** Thirty splits, the 47-column table against the 51-column
one, both with three questions. What does each average, and how many of the
thirty does the wider one win?

> My two predictions:
""",
        'new_names = [': """
## Why none of them paid

First, ask the model directly: did it even use the column?
""",
        'without_pdays = ready.drop': """
`pdays` is the one hand-built gap already in the bank file. Hold it to the same
standard as your four.
""",
        'from sklearn.linear_model import LogisticRegression': """
---

### Gold, optional

Everything below here is the Gold task at the bottom of the page. It runs a
model you have not met, on the shop table, and Step 9 is where it belongs. Run
it if you want the surprise now; skip it if you would rather meet it properly.
""",
    }
    tail = [
        md("""
## Your own table

New names. `mine`, not `bank`. `my_extras`, not `extras`.

Three columns you think your table is missing, each with the sentence that
justifies it written **before** the code. Then the thirty-split loop, one at a
time and then together.
"""),
        code("# mine = pd.read_csv(...)\n"),
        code("# the three columns I think are missing, and why\n"),
        code("# the ones my model could already express, which I am not building\n"),
        code("# my new columns\n"),
        code("# thirty splits, without the new columns\n"),
        code("# thirty splits, with them\n"),
        md("""
> One column my table would need and cannot have, and what somebody would have
> to start recording for me to get it:
"""),
    ]
    return cells_from_page("bands/band-05/band-05.html", notes) + tail


def band_06():
    notes = {
        'import pandas as pd': """
# Step 6 · Which columns are pulling their weight

Run every cell from the top, in order. They are already written; you run them,
you do not type them. The typing is in Part 7, on your own table.

**Before the first cell.** Part 0 asked you to split a hundred pounds between
five clues about a coat shopper, and then to cross out the ones you would not
have on Friday morning. Copy your five numbers here, with the crossed-out one
marked, because Part 6 comes back to them.

> My five clues and what I paid:

## The table, and one new import

Step 4's table and Step 3's split in one cell. The last import is for Part 4.
""",
        'small = DecisionTreeClassifier(max_depth=3': """
## Ask the model what it leaned on

The tree from Step 4, and the ranking it hands you for free.
""",
        'big = DecisionTreeClassifier(random_state=0)': """
Now the same thing with no limit on the depth. Watch the count of columns with
a number above zero, and watch the score.
""",
        'noisy = ready.copy()': """
## A column that cannot mean anything

**Predict first.** 48 columns, one of them nothing but the row number, and a
tree six questions deep. Where does the row number come? Write a position from
1 to 48 here before you run the cell.

> My prediction:
""",
        'shallow = DecisionTreeClassifier(max_depth=3': """
The same 48 columns, given to a tree with three questions instead of six.
""",
        'shuffled = permutation_importance(deep': """
## Ask the test rows instead

**Predict first.** Same model, same 48 columns, but each column shuffled in
turn on the people the model has never seen. Where does `row_number` come now?

> My second prediction:
""",
        'dup = ready.copy()': """
## Zero does not mean useless

The four columns that say the same thing about the same 816 people.
""",
        'gone = dup.drop': """
Now take the winner out and ask the other three again.
""",
        'with_it, without_it = [], []': """
The one thing that answers the question people think a ranking answers: take
the column out and run thirty splits. This is the loop you copy into your own
work at the bottom of this notebook.
""",
        'leaky = ready.copy()': """
## The column both rankings love

**Predict first. Two positions.** Where does `duration` come in the built-in
ranking, and where in the permutation ranking? You know it is leakage; the
question is whether either ranking does.

> My two positions:
""",
    }
    tail = [
        md("""
## Your own table

New names. `mine`, not `df`. `my_weight`, not `weight`.

Both rankings for your own model, the Part 0 question asked of your top five in
writing, and one column deleted with the reason beside it. The reason cannot be
that it scored zero.
"""),
        code("# mine = pd.read_csv(...)\n"),
        code("# my columns with many different values, listed before I look at any ranking\n"),
        code("# my built-in importance, top ten\n"),
        code("# my permutation importance, top ten\n"),
        md("""
> The Part 0 question, asked of my top five columns, one line each:
>
> 1.
> 2.
> 3.
> 4.
> 5.
"""),
        code("# the column I am deleting, and thirty splits with and without it\n"),
        md("""
> What I deleted, why, and what thirty splits said about losing it:
"""),
    ]
    return cells_from_page("bands/band-06/band-06.html", notes) + tail


BANDS = {"band-00": band_00, "band-01": band_01, "band-02": band_02,
         "band-03": band_03, "band-04": band_04,
         "band-05": band_05, "band-06": band_06}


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
