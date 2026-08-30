# The Ladder

A machine learning engineering course for people who have never written a line of
code. Seventeen bands, each adding exactly one new capability, each ending in
something a learner can hold up and show a person.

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
| **Part three** | *Out of the notebook* | |
| 14 | Input that is not a table | question written |
| 15 | Somewhere a person can use it | question written |
| 16 | Your own problem, start to finish | question written |

Every band has its deciding question written before any content, per section 2.6
of the brief. A band that could not carry one was cut rather than padded.

Bands 2 to 16 are deliberately not started. One band tells you whether the format
works. Seventeen half-built ones tell you nothing. Band 1 has not yet been put in
front of a real beginner, and that is still the next thing that should happen.

Design decisions, the nine deciding questions and the exit criteria live in the
artifact "The Nine-Band Foundation".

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
