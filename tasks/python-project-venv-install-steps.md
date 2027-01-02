# The Python standard says how to install a project into a venv by hand

**Status:** proposed — needs go-ahead; geometricalgebra's own fix is done

**Priority:** 5

**Difficulty:** 2

**Depends on:** github.com/billsix/geometricalgebra
`tasks/archive/2027/01/02/venv-install-outside-the-container.md`

**Source:** William Emerison Six <billsix@gmail.com>, 2027-01-02.

## BLUF

A Python project of the maintainer's is usually run in its container, whose image
installs everything, so nobody notices that `pip install -e .` in a plain venv leaves
out its optional groups. Add a short rule to the Python standard, and to the project
contract, on what a README says for that case. Done means both have it.

## Context (read first)

- **What happened:** in geometricalgebra the maintainer made a venv, ran
  `python -m pip install -e .`, and an OpenGL program could not find PyOpenGL. It is in
  the optional group `gl`. `pip install -e ".[gl]"` installs it. The cause, the trial
  and the options are in that project's task.
- **Where the rule goes:** `tasks/reference/coding-standards/python-coding-standard.md`,
  "Pin direct dependencies", and github.com/billsix/dotfiles
  `.ai-coding-conventions.personal.template.md`, the Python tier.
- **Projects with optional groups today:** geometricalgebra (`notebooks`, `jupyter`,
  `dev`, `gl`), methodfinder (`test`, `dev`), multivariate-math (`notebooks`, `jupyter`,
  `dev`).

## Draft of the rule

- The README of a Python project with optional groups gives the venv steps for a
  checkout, with the groups its programs need: `python -m pip install -e ".[gl]"`.
- A module that needs an optional group says which command installs it when the import
  fails.
- `constraints.txt` is the image's list. Use it with `-c`, for versions, and not with
  `-r`, which installs all of it.
- A gate that runs in the image cannot find this. Try the README's steps in an empty
  venv when the dependencies change.

## Plan

1. Read geometricalgebra's fix. The maintainer wanted every optional group in the
   README's command, with a table of what each is for; put that in the draft.
2. Add the rule to both documents.
3. List the projects whose README needs the steps, and ask before changing them.

## Open questions

1. Should it cover every Python project, or only those with optional groups?
   Recommended: only those with groups.
