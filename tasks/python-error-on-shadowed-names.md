# Python projects error when a name shadows another

**Status:** proposed — questions answered; ready to start

**Priority:** 4

**Difficulty:** 4

**Created:** 2026-12-11 (William Emerison Six <billsix@gmail.com>). **Siblings:**
github.com/billsix/runCrushInContainer `tasks/python-error-on-shadowed-names.md` (the
Crush client's baked copy of the standard) and github.com/billsix/dotfiles
`tasks/python-error-on-shadowed-names.md` (the personal overlay).

## BLUF

Make shadowing an error in the Python coding standard, enforced by each project's lint
gate, then sweep the maintainer's Python projects to turn it on and fix what it finds.
Done = `tasks/reference/python-coding-standard.md` states the rule and the config that
enforces it, and every Python project in the sweep list below has it on with its gate
green.

## Context

- **What the maintainer asked (2026-12-11):** "python projects to error if a local
  variable shadows a variable from an outer scope", citing ruff's `A001`/`A002`
  (`ruff check --select A`).
- **What ruff can and cannot do (checked with ruff 0.17.6, 2026-12-11):** the `A` rules
  (flake8-builtins) flag a name that shadows a **Python builtin** only: `A001`
  (variable), `A002` (argument), `A005` (a module named like a stdlib module). Related
  rules that do exist: `PLR1704` (a local rebinds an argument), `PLW2901` (a loop
  variable is rebound in its body), `F402` (a loop variable shadows an import). **No
  ruff rule flags a name that hides an enclosing function's local or a module global**:
  pylint's `W0621` (redefined-outer-name) is not implemented (`ruff rule PLW0621` is
  "invalid value"). A test file with a nested helper whose parameter and local reuse the
  caller's names drew no ruff finding with `A`, `PLR1704`, `PLW2901` and `F402` on.
- **The conflict with an existing rule.** `tasks/reference/python-coding-standard.md`,
  "Locals and helpers", says **"When nesting, shadow deliberately, and verify the
  shadowing"**: a nested one-caller helper gives its parameter the caller's name on
  purpose (William Emerison Six <billsix@gmail.com>, 2026-11-06), and the shared
  `CLAUDE.md` "Names" paragraph and `nest_one_caller.py` rely on it. An outer-scope
  shadowing error would flag every such helper.
- **Python projects with a ruff config** (mounted repos with a `billsix` or Pi remote,
  2026-12-11): CodeTheClassics, OpenGLSuperBibleV4Code (`ruff.toml`),
  Programming3DComputerGraphics, billsEmacsConfigs (`python/`), epix-mirror (`python/`),
  geometricalgebra, hanoi (`python/`), impo (three `pyproject.toml`), mathnotebooks,
  methodfinder, multivariate-math, spimulator (`port/python/`). McNopperOpenGL,
  openglredbook4.5 and sb7code also have one but are upstream code the personal overlay
  says never to sweep. modelviewprojection is not mounted.

## Plan

1. Write the rule in `python-coding-standard.md` (tier (a), the ruff config: `A001`,
   `A002`, `A005`, `PLR1704`, `PLW2901`, `F402`, `select` vs `extend-select`, where a
   public parameter keeps a builtin name), and say beside it that "shadow deliberately"
   still holds for a nested helper (question 2).
2. Mirror into runCrush (sibling task); note the overlay change (sibling task).
3. Sweep: per project, a branch, the config change, fixes for what it reports (rename a
   local; a public parameter or an externally-defined name gets a narrow `noqa` with the
   reason), its format gate and `make ci-local` where it has one. One task doc per
   project, created when its sweep starts.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-11)

- **Question 1: ruff alone enforces it** (option (a)): `A001`, `A002`, `PLR1704`,
  `PLW2901`, `F402`. No house checker, no pylint.
- **Question 3: `A005` is on**, with a per-file ignore (and its reason) for an existing
  public module whose name it flags.
- **Question 4: the sweep list above is right**: the twelve projects, without
  McNopperOpenGL, openglredbook4.5 and sb7code.
- **Question 2: the nested-helper rule stays** ("When nesting, shadow deliberately, and
  verify the shadowing", `python-coding-standard.md`, "Locals and helpers"): a helper
  nested in its one caller may reuse the caller's name for the same kind of value. Only
  shadowing a builtin is an error, which is all ruff checks (question 1), so plan step 1
  states the two rules side by side and needs no reconciling.

## Open questions

None.
