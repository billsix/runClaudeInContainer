# Decide whether the notebook output recorder becomes a shared tool

**Status:** proposed — needs the maintainer's decision (the questions below)

**Priority:** 5

**Difficulty:** 3

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2027-01-02: "consider if
this adhoc script you are making is a good candidate for promotion [...] a refactoring
tool for notebooks to ensure the cell content remains the same after a refactoring".

## BLUF

A script in geometricalgebra records everything a notebook displays, so that a rewrite
of the notebook's code can be shown to change nothing a reader sees. **Recommendation:
promote it**, now that the work it was written for has used it from start to finish.
Done means the maintainer has decided, and, if yes, the tool is in `tasks/reference/`
here, mirrored in github.com/billsix/runCrushInContainer, and used by the two
repositories that have notebooks.

## Context: what was made, and why

Two notebooks in github.com/billsix/geometricalgebra, `notebooks/everything-in-2d.py`
and `everything-in-3d.py`, display their results well, and the maintainer wants that
output kept exactly. Their code was rewritten on 2027-01-02: 190 checks and proofs
became short calls to named functions. Two scripts were written for that, in that
repository's `tasks/adhoc/everything-notebooks-for-a-novice/`:

- **`record_outputs.py`** runs every code cell of a notebook and writes one line for
  each output, in order: LaTeX, Markdown and text as they are, a figure as a hash.
  Record before the change, record after, and `diff` the two files. No difference means
  that a reader sees the same thing.
- **`name_the_checks.py`** makes the change itself: it moves each check into a function.

**Why a new script.** A test of the library says that the values are right, and says
nothing about what a page displays. `git diff` shows the code, which is supposed to
change. These notebooks are kept as jupytext percent files (`.py`), so no output is
stored that could be compared. The record compares the one thing that must not change.

It is the method of `tasks/reference/porting-with-an-output-oracle.md`, with the old
notebook as the reference program.

The same decision is recorded for the other sandbox in
github.com/billsix/runCrushInContainer,
`tasks/notebook-output-recorder-as-a-shared-tool.md`. This repository would hold the
canonical copy, so the decision is made here.

## What it has taught so far

- **A figure must be compared by its drawing commands, not by its PNG file.** Two runs
  of the same 2D notebook gave different PNG bytes for its figures. The ePiX figure
  object holds its drawing commands (`.eepic`), and the record hashes those.
- **An output's plain text form can hold memory addresses** (`<function f at 0x7f...>`).
  A page shows that form only when the output has no better one, so it is recorded only
  then.
- **Record the unchanged notebook twice first.** If those two records differ, the record
  itself is at fault, and it would report changes that are not there. Both points above
  were found this way, one after the other.
- It is quick: about 24 seconds for the 3D notebook and 50 for the 2D one, run side by
  side.

## For and against

**For `record_outputs.py`:**

- It passes the promotion test in `tasks/reference/task-doc-conventions.md`, "would I
  re-run this?". On 2027-01-02, 70 notebooks in geometricalgebra and 5 in
  github.com/billsix/Programming3DComputerGraphics are percent files. Any renaming, move
  of code or change to a display function can use it.
- The next use is known: if the maintainer likes the two converted notebooks, the book's
  own notebooks are a follow-up task.
- It is about 80 lines and knows almost nothing about geometricalgebra.

**Against:**

- Only two repositories have notebooks today.
- It runs the code in the project's image, so it needs IPython there.
- A notebook that draws random numbers, or prints a time, has to be made repeatable
  first. The tool can only report that.
- It compares what is displayed. It does not say that the code is good, or that the
  output is right.

**`name_the_checks.py` should not be promoted.** It knows these two notebooks by cell
number, and its names were written by hand for them. It was deleted when its task was
archived, and git keeps it.

## What promotion needs

1. Take the script from geometricalgebra's history: the work it was written for is done,
   and the script was deleted when that task was archived.
   `git log --all --oneline -- tasks/adhoc/everything-notebooks-for-a-novice/record_outputs.py`
   there finds it. The record of that work is its
   `tasks/archive/2027/01/02/everything-notebooks-readable-code-for-a-novice.md`.
2. **Turn the trial below into a test.** On 2027-01-02, one letter of one formula and
   one plot value were altered in a copy of the 3D notebook. The `diff` showed exactly
   those two outputs, one formula and one figure, and nothing else of the 117.
3. Generalize the small part that is not general: a rule for a figure that is not ePiX's
   (matplotlib's PNG, for example), and `.ipynb` files as well as percent files.
4. Add a `--check` that records the notebook at a git commit and the one in the working
   tree, and prints the differences, so that one command does the whole job.
5. Put the canonical copy in `tasks/reference/record_notebook_outputs.py` with the
   `SHARED, VENDORED TOOL` banner, list it in `CLAUDE.md`, and mirror it in
   github.com/billsix/runCrushInContainer.
6. Describe it in `tasks/reference/porting-with-an-output-oracle.md`, with the lessons
   above.

It should not join a gate. It is for the length of a rewrite; after an intended change
of output, a stored record would only be wrong.

## Open questions

1. Promote `record_outputs.py`, and leave `name_the_checks.py` behind? Recommended: yes.
2. Should it be run in place from the shared reference directory, as
   `source_coverage.py` is, or be copied into each project's `tools/`, as `ci_local.py`
   is? Recommended: copied, because it has to run inside the project's own container,
   which does not hold the shared directory.
