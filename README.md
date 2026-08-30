# The Ladder

A machine learning engineering course for people who have never written a line of
code. Twenty-five bands, each adding exactly one new capability, each ending in
something a learner can hold up and show a person.

It goes from "what is a program" to a monitored service somebody else uses, and
it never asks the learner to believe anything. Where another course would say
data leaks are bad, this one has them build the leak and watch the score fall.

Built to the standard in the build brief: every notebook runs clean, every
number in the prose is produced by code that actually ran, every page reads
below grade 6, and every checker has been tested by breaking something on
purpose and watching it fail.

## State

| | Band | State |
|---|---|---|
| | Setup: get your laptop ready | built |
| **Part one** | *Judgement, before any model* | |
| 0 | The table is not the truth | built, reviewed twice |
| 1 | A rule you wrote yourself | built, reviewed twice |
| 2 | A model that writes its own rules | question written |
| 3 | The split, and the lie | question written |
| 4 | Which columns matter, and which one cheats | question written |
| 5 | The right score, and who pays for it | question written |
| **Part two** | *The models themselves* | |
| 6 | Predicting a number, not a group | question written |
| 7 | How sure are you? | question written |
| 8 | Who does this look like? | question written |
| 9 | Many weak models beat one clever one | question written |
| 10 | Learning from your own mistakes | question written |
| 11 | When nobody gives you the answers | question written |
| 12 | Choosing without fooling yourself | question written |
| 13 | One pipe, no leaks | question written |
| **Part three** | *Real data, in the shape it arrives* | |
| 14 | Getting the data yourself, with SQL | question written |
| 15 | Time, and why yesterday's model is wrong today | question written |
| 16 | Input that is not a table | question written |
| 17 | Explaining it to somebody who will not take your word | question written |
| **Part four** | *Engineering* | |
| 18 | Out of the notebook, into code | question written |
| 19 | Tests, and the pipeline that still works next month | question written |
| 20 | Something a program can call | question written |
| 21 | Running where your laptop is not | question written |
| 22 | Watching it in the wild | question written |
| **Part five** | *Employment* | |
| 23 | Your own problem, start to finish | question written |
| 24 | The portfolio, the take-home and the interview | question written |

Every band has its deciding question written before any content, per section 2.6
of the brief. A band that could not carry one was cut rather than padded. Two
were cut on that test: support vector machines and dimension reduction, which
become Swap pages and a Gold stretch instead.

## Build it in versions, not in one line

Twenty-five bands at this standard is roughly a quarter of a million words plus
notebooks, checkers and a review pass each. Two exist. The most likely way this
project fails is not that it is designed wrong. It is that it never ships.

So each version should be useful on its own:

1. **Version one: bands 0 to 5 and a cut-down capstone.** Four bands of work from
   here. Already a complete, honest course, with a real promise: you can look at
   data and not be fooled by it.
2. **Version two: part two.** Now they can build things and choose between them.
3. **Version three: parts three, four and five.** Now they are employable.

What learners struggle with in version one changes how version two gets written.
Building all twenty-five first throws that information away.

## Layout

    index.html                   the course home page
    setup.html                   the on-ramp: install Python, run a first cell
    band-00.ipynb                the learner's notebook, generated, with outputs
    band-01.ipynb
    bands/band-00/band-00.html   the band's pages
    data/bank.csv                the spine: UCI Bank Marketing, 4,521 rows
    data/bank-names.txt          what the people who made it wrote about it
    tools/                       the checkers, and the notebook generator
    vercel.json                  static hosting config
    .github/workflows/checks.yml every check, on every push

## Running the checks

    python3 tools/build_notebooks.py                      # must run clean
    python3 tools/check_numbers.py                        # prose against data
    python3 tools/reading_level.py                        # grade 6 ceiling
    python3 tools/verify_spine.py data/bank.csv           # the spine's claims
    python3 tools/check_my_table.py FILE COLUMN --i-may-use-this

All of them currently pass. CI runs the lot on every push.

### What each one guards

**build_notebooks.py** generates and executes every learner notebook. Notebooks
are never edited by hand, so none of them can carry state from a cell somebody
ran out of order. Any error or anything written to stderr fails the build.

**check_numbers.py** computes every number the pages promise, then looks for it
in the prose. It fails in both directions: when the data stops producing a
number, and when somebody edits the number out of a page.

**reading_level.py** measures Flesch-Kincaid grade per page and exits 1 over
grade 6. It also fails when it matches no files, because a checker that can
succeed by checking nothing is worse than no checker.

**check_my_table.py** is the gate between Band 0 and Band 1. Five mechanical
checks on a learner's own dataset, and one about permission that no script can
test, so it asks the learner to confirm it explicitly.

### What check_numbers.py does not do

It proves each promised number appears in the prose at least once. It does not
prove every occurrence is in the right place. Lines that print several numbers
at once are checked as whole lines for that reason. If you add a claim to a
page, add it to the checker in the same commit or it is unguarded.

### Two rules learned by getting them wrong

Never promise a rate that lands on a rounding tie. October is 37 of 80, which is
0.4625 exactly, so `.round(3)` gives 0.462 while every hand check gives 0.463.
Promise counts.

Never set a criterion as a single number. `age > 83` scores 0.8850 against a
baseline of 0.8848 while catching two people out of 521. It clears a bare "beat
the baseline" bar and teaches the opposite of the lesson.

## Deploying

Static. No build step.

1. Push this repo to GitHub.
2. In Vercel, import it. Framework preset **Other**, build command empty,
   output directory `.`.
3. `vercel.json` handles clean URLs, so `/bands/band-00` serves the band.

## Why the notebooks sit at the repo root

A learner opens JupyterLab in the course folder and sees `band-00.ipynb` straight
away, and the path inside it is `data/bank.csv`, which is exactly what they see
in the file list beside it. Nesting them under `bands/` cost two dots, a
paragraph of explanation, and a generator expression in the first cell of a
course for people who have never written code.

## Environment

    python 3.11
    pandas >= 2.0
    scikit-learn (for tools/verify_spine.py only, not for any learner path)

Verified identical on python 3.11.15 with pandas 3.0.2, and python 3.10.12 with
pandas 2.3.3.

## Citation

Moro, S., Laureano, R. and Cortez, P. (2011). Using Data Mining for Bank Direct
Marketing: An Application of the CRISP-DM Methodology. Proceedings of the
European Simulation and Modelling Conference, pp. 117-121. EUROSIS.
