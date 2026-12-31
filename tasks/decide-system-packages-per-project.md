# Decide, per project, which Python packages should come from Fedora rather than PyPI

**Status:** proposed — needs go-ahead

**Priority:** 5

**Difficulty:** 4

**Mirror:** github.com/billsix/runCrushInContainer
`tasks/decide-system-packages-per-project.md` (the client copies of the advice)

## BLUF

Every project image now installs every Python package into `/venv` from PyPI with
`pip install --force-reinstall`, even where Fedora ships the same package as
`python3-*`. The maintainer decided that the default flips: a package comes from Fedora
(dnf) whenever Fedora's build works for the project, even if it is a little older, and
from PyPI only when Fedora's lacks something the project needs (see "Decisions"). Apply
that per project. Done means a recorded package list per project, the advice updated to
match, and a task per project whose image changes.

## Context

- **What Fedora ships and how its Python packages behave** (versions, the PyOpenGL EGL
  patch, wheel gaps, console scripts): `tasks/reference/fedora-45.md`, "Python". First
  project moved to Fedora-first: github.com/billsix/multivariate-math
  `tasks/archive/2026/12/14/fedora-first-python-deps.md` (2026-12-14).
- **The current rule** (`tasks/reference/coding-standards/python-coding-standard.md`,
  "Pin direct dependencies"; the shared `CLAUDE.md`, "Python deps in a container
  image"): everything goes into `/venv` at a version pinned in `constraints.txt`. Only a
  package with no usable wheel stays distro-only (for example `python3-wxpython4` in
  github.com/billsix/Programming3DComputerGraphics).
- **Why the rule ignores system packages today:**
  - A distro package's console script runs as `#!/usr/bin/python3` and cannot import
    `/venv` (modelviewprojection, 2026-11-12: bare `pytest` and the book's autodoc
    failed).
  - A distro package cannot be version-pinned. Fedora keeps only the current build, so
    the version moves with every `dnf upgrade`. That is how `ty` renamed a rule twice
    and turned github.com/billsix/impo's gate red (impo
    `tasks/pin-ty-in-openstax-tooling-image.md`).
  - A venv copy of one package next to a distro copy of a package it depends on can
    break an import (a venv `mpmath` broke the distro `sympy`, 2026-11-12).
- **Projects that already use Fedora packages on purpose** (found during the pip
  rollout, 2026-12-01; each repo's `tasks/archive/2026/12/01/replace-uv-with-pip.md`):
  - github.com/billsix/multivariate-math installs with plain pip (no
    `--force-reinstall`) so Fedora's `python3-pyopengl`, which carries an
    EGL-under-Wayland patch the GL demos need, is not shadowed by a PyPI copy.
  - github.com/billsix/methodfinder takes numpy (test-only) from dnf through
    `--system-site-packages`.
  - github.com/billsix/towersofhanoi (`hanoi`) has no venv: both images `pip install`
    into the system Python (`/usr/local`) next to the dnf packages, with no
    `constraints.txt`.
  - github.com/billsix/Programming3DComputerGraphics and the hanoi images take wxPython
    from dnf (`python3-wxpython4`), the one package with no usable wheel.
  - McNopperOpenGL, openglredbook4.5, openglredbook9examples and sb7code install ty and
    their requirements unpinned (no `constraints.txt`); ty's rule renames turned their
    `type-check` red on 2026-12-01.
- **What could favor system packages:**
  - Packages Fedora builds against system libraries: wxPython, PyQt, GTK bindings,
    PyOpenGL, numpy and scipy against Fedora's BLAS.
  - Smaller images and no duplicate copies.
  - Security updates through dnf.
  - Packages whose console scripts the project never runs from the venv.
- **Constraints any answer must keep:**
  - A gate tool (`ruff`, `ty`, `pytest`, `pyright`) must be pinned, or CI breaks when
    Fedora updates it.
  - Every console script the project runs must be able to import the project.

## Decisions

1. **Default to the system package when it works for the project, even if it is a little
   older; use the PyPI one only when the system package does not provide what the
   project needs** (William Emerison Six <billsix@gmail.com>, 2026-12-02). This replaces
   the question of whether the goal is image size, dnf security updates or Fedora's
   library builds: none of them is the test. The test is whether the Fedora build does
   the job.
   - **How the agent reads "does not provide what we need"** (an interpretation, not
     part of the maintainer's words; correct it if wrong): the "Constraints any answer
     must keep" above are such needs. A gate tool must stay at a pinned version so CI
     cannot move under the project (Fedora's unpinned `ty` broke three repos' gates on
     2026-12-01). A console script the project runs must import the project, which a
     distro script under `#!/usr/bin/python3` cannot do when the project lives in
     `/venv`. Missing features, a version too old for an API the project calls, or a
     package Fedora does not ship are the other cases.

## Plan

1. For each project with a Python image, list its packages in three groups:
   - Fedora ships it at a usable version;
   - Fedora ships it, but it must be pinned (gate tools, anything whose API the project
     depends on closely);
   - not in Fedora.
2. Propose, per project, which packages move to dnf, and how the venv then sees them.
   With a `--system-site-packages` venv, those packages would be filtered out of the
   `--force-reinstall` step and left to dnf.
3. Write the decisions here, update the advice in both sandboxes, and make a task per
   project where the image changes.

## Open questions

None.
