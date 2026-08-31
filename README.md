# The Ladder

A machine learning engineering course for people who have never written a line of
code. Twenty-seven bands, each adding exactly one new capability, each ending in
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
| **Part one** | *Judgement, and getting data into shape* | |
| 0 | The table is not the truth | built, reviewed twice |
| 1 | A rule you wrote yourself | built, reviewed twice |
| 2 | Rules the computer works out | built, reviewed twice |
| 3 | Cheating, on purpose | built |
| 4 | Getting the file into a usable shape | built |
| 5 | Making columns that were not there | built |
| 6 | Which columns are pulling their weight | built |
| 7 | Marking it properly, and who pays | question written |
| **Part two** | *The models themselves* | |
| 8 | Predicting a number instead of a yes or no | question written |
| 9 | Answering with a chance | question written |
| 10 | Guessing from whoever is most similar | question written |
| 11 | Many poor guesses beat one good one | question written |
| 12 | Learning from your own mistakes | question written |
| 13 | When nobody tells you the answers | question written |
| 14 | Trying forty things without kidding yourself | question written |
| 15 | Wrapping it so it cannot cheat | question written |
| **Part three** | *Real data, in the shape it arrives* | |
| 16 | Fetching the data yourself, with SQL | question written |
| 17 | Yesterday's model is wrong today | question written |
| 18 | Working with writing, not numbers | question written |
| 19 | Explaining it to somebody who will not take your word | question written |
| **Part four** | *Engineering* | |
| 20 | Out of the notebook, into proper files | question written |
| 21 | Checks that catch it when it breaks | question written |
| 22 | Something other software can ask | question written |
| 23 | Running somewhere that is not your laptop | question written |
| 24 | Watching it once it is out there | question written |
| **Part five** | *Employment* | |
| 25 | Your own problem, start to finish | question written |
| 26 | What to show an employer, and the test they set | question written |

Steps 4 and 5 were added after reading the full transcript of a competing
course. They are the two things that course does well and this one had missed
entirely: the mechanical steps between a CSV and `.fit()`, and making columns
that were not in the file. See `docs/toolkit-checklist.md` for the call-by-call
list every band gets held against.

Every step has its deciding question written before any content, per section 2.6
of the brief. A step that could not carry one was cut rather than padded.
The names above are pulled straight from the home page, so the two cannot drift. Two
were cut on that test: support vector machines and dimension reduction, which
become Swap pages and a Gold stretch instead.

## Build it in versions, not in one line

Twenty-seven steps at this standard is roughly a quarter of a million words plus
notebooks, checkers and a review pass each. Seven exist. The most likely way this
project fails is not that it is designed wrong. It is that it never ships.

So each version should be useful on its own:

1. **Version one: steps 0 to 7 and a cut-down capstone.** One step of work from
   here. Already a complete, honest course, and after steps 4 and 5 a learner can
   take a real messy file all the way to a scored model.
2. **Version two: part two.** Now they can build things and choose between them.
3. **Version three: parts three, four and five.** Now they are employable.

What learners struggle with in version one changes how version two gets written.
Building all twenty-seven first throws that information away.

## Layout

    index.html                   the course home page
    setup.html                   the on-ramp: install Python, run a first cell
    band-00.ipynb                the learner's notebook, generated, with outputs
    band-01.ipynb                one per built step, all at the root, all generated
    band-02.ipynb
    band-03.ipynb
    band-04.ipynb
    band-05.ipynb
    band-06.ipynb
    bands/band-00/band-00.html   the band's pages
    data/bank.csv                the spine: UCI Bank Marketing, 4,521 rows
    data/bank-names.txt          what the people who made it wrote about it
    tools/                       the checkers, and the notebook generator
    docs/toolkit-checklist.md    every library call the ladder must teach
    vercel.json                  static hosting config
    .github/workflows/checks.yml every check, on every push

## Running the checks

    python3 tools/build_notebooks.py                      # every notebook runs clean
    python3 tools/check_numbers.py                        # prose against the data
    python3 tools/check_snippets.py                       # home page code against its claims
    python3 tools/check_pages.py                          # every step page, cell by cell
    python3 tools/check_timings.py                        # headers match the parts below them
    python3 tools/check_ladder.py                         # home page ladder vs README ladder
    python3 tools/sync_page_copies.py --check             # deployed copies match the pages
    python3 tools/progress.py --check                     # every long page has the rail
    python3 tools/reading_level.py                        # grade 6 ceiling
    python3 tools/verify_spine.py data/bank.csv           # the spine's claims
    python3 tools/check_my_table.py FILE COLUMN --i-may-use-this

All of them currently pass, and CI runs every one on every push. Each has been
tested by reintroducing the defect it exists for and watching it fail.

### What each one guards

**build_notebooks.py** generates and executes every learner notebook. Notebooks
are never edited by hand, so none of them can carry state from a cell somebody
ran out of order. Any error or anything written to stderr fails the build.

**check_numbers.py** computes every number the pages promise, then looks for it
in the prose. It fails in both directions: when the data stops producing a
number, and when somebody edits the number out of a page. It covers all seven
step pages and the home page: 199 numbers across the steps, and ten more on the
home page, two of which are counts of the checking itself, so the trust panel
cannot go stale again.

**check_snippets.py** executes the code the pages show and compares the output
to what the page claims appears on screen. It exists because of a real mistake:
the home page showed `print(df["pdays"] == -1)` and claimed it printed 3705. It
prints thousands of lines of True and False. The number was right and the code
beside it was wrong, and check_numbers could not see it, because that checker
strips code blocks on purpose.

**reading_level.py** measures Flesch-Kincaid grade per page and exits 1 over
grade 6. It also fails when it matches no files, because a checker that can
succeed by checking nothing is worse than no checker.

**check_ladder.py** compares the ladder on the home page with the ladder in this
file, step by step. They drifted once: twenty-one of twenty-seven steps had
different names in the two places and two described a different subject. The
README table is now generated from the home page, and this catches any hand edit
that pulls them apart again.

**sync_page_copies.py** keeps `bands/band-NN/index.html` a byte-for-byte copy of
the page beside it. See the cleanUrls trap below.

**progress.py** writes the progress rail into every long page and, with
`--check`, fails when a page is missing it or carrying an old copy.

**check_my_table.py** is the gate between Step 0 and Step 1. Five mechanical
checks on a learner's own dataset, and one about permission that no script can
test, so it asks the learner to confirm it explicitly.

**Step 4 onwards, a notebook's code cells are read out of its page** by
`cells_from_page` in build_notebooks.py, rather than typed a second time in the
generator. Steps 0 to 3 still hold two copies of every cell with nothing
checking that they match; a review found them identical by luck.

**check_pages.py** runs every code block on every step page, in order, in one
namespace, the way the learner's notebook runs them, and checks that each "You
should see" box tells the truth. Three steps shipped with roughly fifty of those
boxes and nothing was watching any of them: check_snippets only reads the home
page, and check_numbers strips code blocks on purpose. A block marked
`<pre class="wrong">` is code the page shows as a mistake, and it is required to
raise where it stands, so a mistake that quietly stops being a mistake fails too.

**check_timings.py** compares the header of a page with the page underneath it.
Every step said "About 2 hours" while its own part timings added up to three and
a half, and the setup page said one hour against one hour twenty. A learner who
budgets the time the page asked for gets ambushed around Part 7 and blames
themselves.

### What check_numbers.py does not do

It proves each promised number appears in the prose at least once. It does not
prove every occurrence is in the right place. Lines that print several numbers
at once are checked as whole lines for that reason. If you add a claim to a
page, add it to the checker in the same commit or it is unguarded.

### Known faults, in the open

Every finished page has been through at least three rounds of outside review,
each hunting one defect class only, and together they have found several hundred
faults. There is no exact tally, so this file does not pretend to one. These are
the faults still open:

0. **No step has been in front of a real beginner yet.** Seven are built, about
   twenty-seven hours of material. This is the largest open risk in the project
   and no checker can close it.

1. The GitHub URL in `setup.html` is a placeholder, so a learner cannot actually
   download the course folder.
2. **Words drift between steps and nothing checks it.** A cross-page review
   found sixteen terms carrying two meanings or two names: `box` (a table cell,
   a tree leaf, a confusion-matrix cell, a one-hot column, a page callout),
   `pile` (Step 0's paper sort, Step 3's split halves), the tree's ending
   (heap, leaf, box, ending, all on one page), and the training and test halves
   (five spellings). The worst of these are fixed; the rest are open, and a
   checker that catches new drift does not exist yet.
3. **The exit checklist changes shape halfway.** Steps 0 to 2 use a numbered
   list, Steps 3 to 6 a definition list, and the ninety-second recording that
   the home page promises "every time" is dropped after Step 4.
4. Step 1 asks the learner to write code alone in Part 7 without ever having
   asked them to type a line before it.
5. `.loc` and boolean masking carry Step 0's central lesson and are covered only
   by a blanket "you are reading, not writing" note.
6. The double `.sum()` in `df.isna().sum().sum()` is never explained.
7. Step 0's `df.head(3)` prints without `print`, which contradicts how output
   was defined on the setup page.
8. No page explains what a README is until Step 0's Part 8, after the word has
   already been used.
9. The AST checker that would mechanically enforce the per-step Python
   vocabulary does not exist. Every one of the worst faults found so far would
   have been caught by it automatically, including Step 2 shipping `try`/`except`
   and `export_text` unexplained until a reviewer caught them.
10. Steps 0 and 1 were written when the course had nine bands and called them
   bands. The prose now says Step everywhere, but the file names are still
   `band-00`, `band-01`, `band-02`. Step 2 carries a note explaining that;
   renaming the files would break every link.

11. The shared stylesheet is copied into all seven pages by hand. A change to a
    shared rule has to be made seven times, and nothing checks that they match.

12. The home page says the course is about ninety-five hours. That is seven
    measured steps scaled up by twenty-seven. It was seventy until Step 4, on no
    evidence at all. If the later steps are meant to be smaller than these, the
    number moves again and this line is the place to argue about it.

### The failure mode this project keeps producing

**Overstatement in service of a clean lesson.** Every factual review so far has
found the same shape: a true, narrow claim widened into a false, memorable one.
Steps 3, 4 and 5 each had their headline overturned by measurement. Steps 0, 1
and 2 were reviewed the same way afterwards and gave up another forty, including
the claim that a tree "picks the same rule you did with no instructions at all",
when one of the seven columns it was given *was* that rule, built by the learner
in the part before.

Step 6's review found nine more in one page, and a resample audit of Steps 1 to
5 then found eleven that had survived every earlier review, because those
reviews checked whether a number was reproducible and not whether it was
typical. Step 3 held four of them, on the page that exists to teach that a test
pile can lie to you: its duplicates comparison was a fifteen-of-thirty coin
flip, its "three more customers" was the smallest gap of thirty splits, and
`duration`'s 64 catches were the best split of the thirty. All of them
reproduced perfectly at `random_state=0`, which is exactly why they lasted.

The rule that catches this class is one line, and it is now the standard every
page is held to: **a number read off one split is a fact about that split, and
must be written as one.**

Two rules follow from it, and they are the standard now:

1. Before writing that a number went up, resample it over thirty splits.
2. Never write what a model cannot do without running it. "Trees cannot express
   a relationship between two columns" was false; a depth 2 tree expresses
   "these two agree" exactly. The true claim is about one split, and about cost.

### Rules learned by getting them wrong

Never promise a rate that lands on a rounding tie. October is 37 of 80, which is
0.4625 exactly, so `.round(3)` gives 0.462 while every hand check gives 0.463.
Promise counts.

Never set a criterion as a single number. `age > 83` scores 0.8850 against a
baseline of 0.8848 while catching two people out of 521. It clears a bare "beat
the baseline" bar and teaches the opposite of the lesson.

Anything a checker strips, skips or does not look at is a defect class with
nobody watching it. check_numbers strips code blocks, so check_snippets exists.
check_snippets reads only the home page, so check_pages exists. check_numbers
reads `band-NN.html`, so sync_page_copies exists. Every one of those gaps
shipped a real fault before it was closed.

## Deploying

Static. No build step.

1. Push this repo to GitHub.
2. In Vercel, import it. Framework preset **Other**, build command empty,
   output directory `.`.
3. `vercel.json` handles clean URLs, so `/bands/band-00` serves the band.

`.vercelignore` keeps the notebooks, tools and docs off the public site, so the
deployed pages are the reading material only. Learners get the notebooks from
the GitHub download, which is what `setup.html` Part 6 tells them to do.

**The deployed site is the only published copy.** Every page also lived for a
while as a Claude artifact, which was useful for reading a draft before there
was anywhere to put one. That is retired. Those copies had to be republished by
hand, so they were a third version of every page that could quietly fall behind,
and the `<!doctype>` wrapper the pages now carry for phones is exactly what an
artifact must not have.

Nothing a learner does touches any of that. The notebooks and the data come from
the GitHub download, and the pages open from disk with every internal link
resolving, the progress rail rendering and the tick boxes deliberately disabled
(`progress.py` refuses `file:` origins, because a tick that silently forgets is
worse than no tick). The only thing that needs the network is the web font,
which falls back. So the whole course runs offline after the download, and the
site is a convenience rather than a dependency.

### The trap in cleanUrls, and the checker for it

With `cleanUrls` on, a folder containing an `index.html` is served from that
file in preference to any rewrite rule. So `bands/band-NN/index.html` must stay
a byte-for-byte copy of the page beside it, or the live site quietly serves a
stale page while every check in this repo passes, because the checks all read
`band-NN.html`.

That happened once: the copies still said "Band 0 of 9" a whole rename after the
pages had become "Step 0 of 27". `tools/sync_page_copies.py` now writes the
copies, and `--check` fails the build when they drift.

## Why the notebooks sit at the repo root

A learner opens JupyterLab in the course folder and sees `band-00.ipynb` straight
away, and the path inside it is `data/bank.csv`, which is exactly what they see
in the file list beside it. Nesting them under `bands/` cost two dots, a
paragraph of explanation, and a generator expression in the first cell of a
course for people who have never written code.

## Environment

    python 3.11
    pandas >= 2.0
    scikit-learn (learners install it in setup; every step from 2 on needs it)

Verified identical on python 3.11.15 with pandas 3.0.2, and python 3.10.12 with
pandas 2.3.3.

## Citation

Moro, S., Laureano, R. and Cortez, P. (2011). Using Data Mining for Bank Direct
Marketing: An Application of the CRISP-DM Methodology. Proceedings of the
European Simulation and Modelling Conference, pp. 117-121. EUROSIS.
