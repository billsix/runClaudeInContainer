# Decide, per project, which Python packages should come from Fedora rather than PyPI

**Status:** proposed — needs go-ahead
**Priority:** 5
**Difficulty:** 4
**Mirror needed:** the outcome changes the advice in github.com/billsix/runCrushInContainer too.

## BLUF

Every project image now installs every Python package into `/venv` from PyPI with
`pip install --ignore-installed`, even where Fedora ships the same package as `python3-*`. Decide
whether some packages should instead come from Fedora (dnf) and be used as they are, without
`--ignore-installed`, and which. Make the call per project, not as one rule. Done means a
recorded decision per project, the advice updated to match, and a task per project where the
decision changes its image.

## Context

- **The current rule** (`tasks/reference/python-coding-standard.md`, "Pin direct dependencies"; the
  shared `CLAUDE.md`, "Python deps in a container image"): everything goes into `/venv` at a version
  pinned in `constraints.txt`. Only a package with no usable wheel stays distro-only (for example
  `python3-wxpython4` in github.com/billsix/Programming3DComputerGraphics).
- **Why the rule ignores system packages today:**
  - A distro package's console script runs as `#!/usr/bin/python3` and cannot import `/venv`
    (modelviewprojection, 2026-11-12: bare `pytest` and the book's autodoc failed).
  - A distro package cannot be version-pinned. Fedora keeps only the current build, so the version
    moves with every `dnf upgrade`. That is how `ty` renamed a rule twice and turned github.com/billsix/impo's
    gate red (impo `tasks/pin-ty-in-openstax-tooling-image.md`).
  - A venv copy of one package next to a distro copy of a package it depends on can break an import
    (a venv `mpmath` broke the distro `sympy`, 2026-11-12).
- **What could favour system packages:**
  - Packages Fedora builds against system libraries: wxPython, PyQt, GTK bindings, PyOpenGL,
    numpy and scipy against Fedora's BLAS.
  - Smaller images and no duplicate copies.
  - Security updates through dnf.
  - Packages whose console scripts the project never runs from the venv.
- **Constraints any answer must keep:**
  - A gate tool (`ruff`, `ty`, `pytest`, `pyright`) must be pinned, or CI breaks when Fedora
    updates it.
  - Every console script the project runs must be able to import the project.

## Plan

1. For each project with a Python image, list its packages in three groups:
   - Fedora ships it at a usable version;
   - Fedora ships it, but it must be pinned (gate tools, anything whose API the project depends on
     closely);
   - not in Fedora.
2. Propose, per project, which packages move to dnf, and how the venv then sees them. A
   `--system-site-packages` venv without `-I` for those packages only would install them as a
   separate pip step with no `-I`, or would filter them out of `requirements.txt`.
3. Write the decisions here, update the advice in both sandboxes, and make a task per project
   where the image changes.

## Open questions

1. Is the goal mainly a smaller image, security updates through dnf, or using Fedora's builds of
   packages that link system libraries? The answer changes which packages move. (Recommended:
   Fedora's builds of library-linking packages first, gate tools always from pinned PyPI.)
