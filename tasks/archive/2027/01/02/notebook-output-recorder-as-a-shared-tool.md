# The notebook output recorder is a shared tool

**Status:** done 2027-01-02

Asked for by William Emerison Six <billsix@gmail.com>, 2027-01-02: "consider if this
adhoc script you are making is a good candidate for promotion [...] a refactoring tool
for notebooks to ensure the cell content remains the same after a refactoring".

`tasks/reference/record_notebook_outputs.py` shows that rewriting a notebook's code
changed nothing a reader sees. `check NOTEBOOK --against COMMIT` runs the old and the
new version and lists the outputs that differ. How and when to use it:
`tasks/reference/porting-with-an-output-oracle.md`, "A notebook's displayed output".

## Decisions

William Emerison Six <billsix@gmail.com>, 2027-01-02:

1. The recorder became a shared tool. The script that did that one rewrite
   (`name_the_checks.py`) did not: it knew two notebooks by cell number.
2. It is copied into each project's `tools/`, like `ci_local.py`, because it has to run
   inside the project's own container.

## What was done

- The tool came from `record_outputs.py`, written for the rewrite of two notebooks in
  github.com/billsix/geometricalgebra (its
  `tasks/archive/2027/01/02/everything-notebooks-readable-code-for-a-novice.md`).
- Added to it: the `check` command, which also runs the new notebook twice to find one
  that does not repeat itself; `.ipynb` files; matplotlib figures; text printed in a
  cell that also shows a value, which the first version lost.
- `tools/check_record_notebook_outputs.sh` is its test: eight small notebooks. It caught
  three faults while the tool was written: memory addresses inside a list, a value
  hidden by `;` that was recorded anyway, and matplotlib figures that were closed before
  they were drawn, so that a changed plot went unseen.
- On the real case, geometricalgebra's two notebooks against their versions from before
  the rewrite: 503 and 117 outputs, none different, in about a minute.

## Owed

The copy in geometricalgebra's `tools/`, on that repository's next branch. The book's
notebooks there are the next use (its `tasks/book-notebooks-readable-code-review.md`).
