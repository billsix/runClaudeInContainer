# Replace uv with pip in the Python container-image advice, and drop uv from the sandbox

**Status:** in progress (go-ahead from William Emerison Six <billsix@gmail.com>, 2026-12-01)
**Priority:** 3
**Difficulty:** 3
**Mirror:** github.com/billsix/runCrushInContainer `tasks/replace-uv-with-pip-in-python-image-advice.md`

## BLUF

The shared advice says to `uv pip install` every Python package into an image's `/venv` and to
lock with `uv pip compile`. Switch it to pip: `pip install --force-reinstall -c constraints.txt`,
with `constraints.txt` written by `make update-pins` as a `pip freeze` of a clean venv. Remove `uv`
from the sandbox's package list. Done means the advice in this repo (the shared `CLAUDE.md`,
`tasks/reference/python-coding-standard.md`, `tasks/reference/sandbox-capability-map.md`) says pip,
`entrypoint/01-install-base.sh` no longer installs uv, and each project that uses uv has its own task.

## Context

- **Why uv was the rule** (python-coding-standard.md, "Pin direct dependencies"): in a
  `--system-site-packages` venv, plain `pip install` counts a Fedora `python3-*` copy as installed
  and writes no `/venv/bin` console script, so `pytest` and `sphinx-build` run the distro's scripts,
  which cannot import the venv's packages (modelviewprojection, 2026-11-12). uv ignores system
  packages, so it gave the venv its own copies. It also supplied the lock (`uv pip compile`).
- **What the maintainer decided (2026-12-01):** pip is the standard, and image build time is not a
  priority. Use pip, and remove uv from both sandboxes. A follow-up decides, per project, which
  packages should come from Fedora instead: `tasks/decide-system-packages-per-project.md`.
- **Measured in the sandbox, 2026-12-01** (Fedora 45, Python 3.15.2, pip 26.1.2, uv 0.13.7), on
  Programming3DComputerGraphics's image requirements (164 packages with dependencies):
  - `pip install --ignore-installed` in a `--system-site-packages` venv writes `/venv/bin/pytest`
    with the venv's Python, and the dependencies land in the venv. Plain `pip install` writes none.
  - A `pip freeze --all` of a clean venv (minus the `pip` line) and a `pip install --dry-run
    --report` both gave the same 164 versions as `uv pip compile` against the same index that day.
  - Full install: pip 62 s without a cache and 26 s with a warm one; uv 12 s and under 1 s. The pip
    venv is 948 MB against 759 MB, because pip compiles `.pyc` files at install time.
  - `--ignore-installed` was the first choice, but it overwrites without uninstalling: installing
    `pluggy` 1.6.0 then 1.5.0 left both `dist-info` directories. `--force-reinstall` uninstalls
    the venv's old copy first, still gives the venv its own copy over a distro package, and left
    the distro files intact (`rpm -V`). The advice uses `--force-reinstall`.
  - No project uses a uv-only feature. impo's `study/Makefile` resolves on the host with
    `--python-version 3.15`; with pip, its `update-pins` runs in the image instead.

## Plan

1. Rewrite the image bullets of `tasks/reference/python-coding-standard.md` ("Pin direct
   dependencies") and the shared `CLAUDE.md` paragraph ("Python deps in a container image").
2. Remove `uv` from `entrypoint/01-install-base.sh` and from the capability map.
3. The runCrush mirror task covers its copies; the template in github.com/billsix/dotfiles
   (`.ai-coding-conventions.personal.template.md`) is updated on its own branch.
4. One task per project that uses uv, each on its own branch.
