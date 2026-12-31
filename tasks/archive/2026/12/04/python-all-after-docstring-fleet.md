# Move `__all__` to the PEP 8 place in every Python module that declares it

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>). **Done:**
2026-12-04, overnight batch.

## What it was

The Python coding standard now puts `__all__` after the module docstring and any
`from __future__ import`, before the other imports
(`tasks/reference/coding-standards/python-coding-standard.md`, "`__all__` goes after the
module docstring, before the imports"). 15 modules in three repos put it after their
imports.

## Context

- The rule follows PEP 8, "Module Level Dunder Names"; the maintainer chose it over
  putting `__all__` at the bottom of the file because a PEP recommends it (William
  Emerison Six <billsix@gmail.com>, 2026-12-04). `ruff` 0.17.6 accepts it (E402 exempts
  a dunder assignment) and never moves it, so no formatter does this work.
- Found with `git grep -l -E "^__all__" -- "*.py"` in every mounted repo of the
  maintainer's, then a check of each module's AST (2026-12-04):
  - github.com/billsix/geometricalgebra (11): `src/gacalc/transforms.py` (last statement
    of the file),
    `src/gacalc/epixscene/{bootstrap_live,frame_scene,line_scene,paper_scene,scene2d,scene3d,venn_scene}.py`,
    `book/figures/epix/{_bootstrap_scene,_graphpaper_scene,_rotation_scene}.py`.
  - github.com/billsix/Programming3DComputerGraphics (3):
    `src/programming3dcomputergraphics/mathutils.py`,
    `book/figures/epix/{_scene2d,_transform_sequence}.py`.
  - methodfinder (1): `src/methodfinder/__init__.py` (no module docstring; `__all__`
    goes first).
  - Already in place: McNopperOpenGL `python/src/mcnopper/__init__.py`. Not touched:
    galgebra, an upstream-only checkout.
- Every one of them is a literal list of strings, so it moves without depending on an
  import. A list built from imported names (`[*functions.__all__, ...]`) could not move;
  there is none today.
- Per repo: branch, move the assignment with its type annotation and any comment above
  it, run the repo's format gate (`make format` or its CI format job) and test gate,
  commit unsigned (`git commit --no-gpg-sign`).

## What was done

- A one-shot codemod (`tasks/adhoc/python-all-after-docstring-fleet/move_all.py`,
  removed in the archive commit) moved each `__all__`, with any comment above it, to
  just after the docstring and future imports, or to the top when the module has
  neither. It parses each file with `ast`, refuses a file with other than one `__all__`,
  and leaves a file already in shape alone: a second run moved nothing. `ruff format`
  then normalized the blank lines.
- **github.com/billsix/geometricalgebra**, branch `overnight-2026-12-04`, commit "Put
  `__all__` after the module docstring, before the imports" (11 modules): `format.sh`
  passed and `pytest -m "not slow"` passed (1449).
- **github.com/billsix/Programming3DComputerGraphics**, branch `overnight-2026-12-04` (3
  modules): ruff, ty and pytest (55) passed. `format.sh` still exits 1, because the
  local image predates `entrypoint/install-mdformat.sh` and has no mdformat; the
  Markdown step is unverified until a `make image`. `format.sh` does not lint
  `book/figures/`, which has 66 older ruff findings; the two moved figure modules are
  ruff-formatted.
- **methodfinder**, branch `overnight-2026-12-04` (1 module, no docstring, so `__all__`
  comes first): `format.sh` and the 16 tests passed.
