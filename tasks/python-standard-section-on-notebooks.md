# Add a section on developing notebooks to the Python coding standard

**Status:** proposed — needs the maintainer's go-ahead

**Priority:** 4

**Difficulty:** 4

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2027-01-02: "add a section
to the python programming section on notebooks, and how we should develop them, given
everything we have learned in making these notebooks for this project". The project is
github.com/billsix/geometricalgebra.

## BLUF

The shared Python standard says one thing about notebooks: how to silence a linter rule.
Two months of work on geometricalgebra's 70 notebooks taught how to write, check and
change them, and that knowledge is in that repository only. Add a section, "Developing
notebooks", to `tasks/reference/coding-standards/python-coding-standard.md`, holding the
rules that fit any project. Done means that the section is in both sandboxes' copies,
byte-identical, and a reader who has never seen geometricalgebra can start, test and
change a notebook from it.

## Context (read first)

The standard is shared by two repositories and **edited here first**: this copy is the
canonical one, and github.com/billsix/runCrushInContainer holds a byte-identical mirror.
That repository has the same task, under the same name; the two are done together.

**What the standard has today:** the section "Notebook cells: turn the unused-expression
rule off once, never per line". It stays, as a subsection of the new one. Other sections
mention notebooks in passing (`grep -n -i notebook` on the file).

**Where the lessons are**, in github.com/billsix/geometricalgebra. Read these first, and
take the rules from them, not from this task's summary:

- `tasks/reference/book-notebook-teaching-style.md`: how a teaching notebook reads, what
  to avoid, and a checklist.
- `tasks/reference/demo-and-book-notebooks.md`: the header, the kernel, the gates,
  imports, and figure modules.
- `tasks/reference/lean-python-notebook-workflow.md`: a proof in Lean, its symbolic twin
  in Python, and the notebook that shows it.
- `CLAUDE.md`, the entries on `notebooks/`, `nbdisplay.py`, `make check-notebooks` and
  `make notebooks-ipynb`.
- `tasks/archive/2027/01/02/everything-notebooks-readable-code-for-a-novice.md`: why the
  code in a cell became short named calls, the five options compared, and how the output
  was proved unchanged.
- `tasks/reference/demo-and-book-notebooks.md`, "Checks and proofs as named calls": the
  rule that came out of it, and the advice on recording output before a rewrite.
- `notebooks/everything-in-2d.py` and `everything-in-3d.py`, with
  `src/gacalc/everything/`: the result. The maintainer said of their look and LaTeX
  output that he loves it.

## Draft of what the section says

The first group is for any notebook. The second is for a notebook that teaches. Each
rule needs one line of reason in the section, and the source is named here so that it
can be checked.

**Any notebook**

01. **Keep it in git as a jupytext percent file (`.py`), with no output.** It can be
    reviewed, searched, formatted and type-checked like any Python. An `.ipynb` is built
    from it when one is wanted.
02. **Start from the header JupyterLab itself saves**, or the first person to run and
    save the notebook gets a diff. ("What every notebook shares")
03. **It imports installed packages only**, never by a path or `sys.path`: the kernel's
    working directory depends on the tool that started it. ("Imports: installed packages
    only")
04. **It is held to the whole standard**, with every binding annotated. It gets the
    formatter, both type checkers and a prose-width check; only line length and the
    unused-expression rule are relaxed, for the directory and never per line.
05. **Code that is not the lesson goes into a module, and the cell makes one named
    call.** Figures first ("Figure modules: a figure cell is one call"), then checks,
    proofs and the helper functions. The call takes the notebook's own values, so that a
    reader can pass others. A call with no parameters hides what it is about.
06. **The module is tested in the project's test gate**, on symbols and on numbers,
    because a notebook is run rarely and tests are run always.
07. **Every cell runs headless, top to bottom, as a check**
    (`tools/run_notebook_cells.py` there, or the book build).
08. **Before rewriting a notebook's code, record what it displays, and compare
    afterward.** Values can be right while the page has changed. The recorder and its
    lessons are in this repository's
    `tasks/notebook-output-recorder-as-a-shared-tool.md`.
09. **Rename by token, not by a regular expression over the file**: Python, LaTeX and
    prose share the letters. ("Renaming variables in the notebooks by script")
10. **Collapsing a cell (`jupyter={"source_hidden": true}`) hides it in JupyterLab
    only.** An HTML or PDF export still prints the code. Use it for the imports cell,
    not as a way to hide code that is hard to read.

**A notebook that teaches**

11. **The output is the lesson, so the code must not get in front of it.** A reader
    should not meet LaTeX strings or long parameter lists in a cell.
12. **Each code cell has prose above it that says what it will show, and displays one
    value.**
13. **The math in the prose is LaTeX, typeset as the output typesets it.**
14. **A check shows both sides and fails loudly when they differ.** It never prints
    `True`.
15. **Symbols throughout; numbers in one cell of plot values**, which the reader changes
    and reruns. Say why, where symbols are too slow.
16. **A proof gives a reason on every line, and the computer checks every line.**
17. **No note to developers in the reader's view:** no type-checker comments, no
    workarounds.
18. **A property comes out of the derivation; it is not built into the definition.**

**Left out, because they belong to geometricalgebra:** its notation, `show_mult`, ePiX's
drawing order, the four kinds of notebook, the graded types. The section links to that
repository's documents for a worked example.

## Milestones

One step changes text and nothing that runs, so this is one work commit for each
repository:

1. Read the sources above and check each rule of the draft against them. Drop a rule
   that no source supports, and add one the draft missed.
2. Write the section, at most about 120 lines. The standard is read before any Python is
   written, so its length is paid for often. If it does not fit, put the teaching half
   in `tasks/reference/teaching-notebooks.md` with a link.
3. Add the rules a script could check to
   `tasks/reference/coding-standard-checks/python.md`.
4. Copy the finished file over runCrushInContainer's, and finish that repository's task
   in the same session.
5. Check: `cmp` of the two standards prints nothing; the Markdown formatter reports no
   change; every path and section name the section cites exists.

## Related

- `tasks/notebook-output-recorder-as-a-shared-tool.md`: whether the recorder of rule 8
  becomes a shared tool. Either order works. If this section is written first, it
  describes the method and names geometricalgebra's copy.
- geometricalgebra's follow-up task on its book's notebooks asks the maintainer whether
  rule 5 suits those too.

## Open questions

1. Rule 5 comes from two notebooks the maintainer has not yet read in their new form.
   Should this wait until he has? Recommended: yes, so that the shared standard states
   something he has seen and likes.
