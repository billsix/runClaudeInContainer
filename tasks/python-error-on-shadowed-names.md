# Python projects error when a name shadows another

**Status:** proposed — needs go-ahead (open questions below)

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

1. Write the rule in `python-coding-standard.md` (tier (a), the ruff config: rules,
   `select` vs `extend-select`, where a public parameter keeps a builtin name), and
   reconcile it with "shadow deliberately" per question 2.
2. If question 1 picks a house checker, write it next to `check_local_annotations.py`
   and vendor it like that one (copies listed in this repo's `CLAUDE.md`).
3. Mirror into runCrush (sibling task); note the overlay change (sibling task).
4. Sweep: per project, a branch, the config change, fixes for what it reports (rename a
   local; a public parameter or an externally-defined name gets a narrow `noqa` with the
   reason), its format gate and `make ci-local` where it has one. One task doc per
   project, created when its sweep starts.

## Open questions

1. What enforces it? (a) ruff alone: `A001`, `A002`, `PLR1704`, `PLW2901`, `F402`,
   builtins and rebinding only; (b) (a) plus a house checker, like
   `check_local_annotations.py`, for names hiding an enclosing function's local or a
   module global; (c) (a) plus pylint for `W0621` only, a new tool in every image.
   Recommend (a) now; (b) only if question 2 drops deliberate shadowing.
2. The nested-helper rule says to shadow the caller's names on purpose. Keep it, so only
   builtin shadowing is an error (recommended: the nesting rule and `nest_one_caller.py`
   depend on it), or reverse it, so a nested helper renames its parameters?
3. Is `A005` (a module named like a stdlib module, e.g. `types.py`) in? Renaming a
   module breaks importers. Recommend: on, with a per-file ignore for an existing public
   module.
4. Is the sweep list above right (the twelve projects, the three upstream ones left
   out)? Recommend yes.
