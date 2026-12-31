# Replace uv with pip in the Python container-image advice, and drop uv from the sandbox

**Archived:** 2026-12-01

**Mirror:** github.com/billsix/runCrushInContainer
`tasks/archive/2026/12/01/replace-uv-with-pip-in-python-image-advice.md`

**Follow-up:** `tasks/decide-system-packages-per-project.md` (which packages should come
from Fedora, per project)

The maintainer, William Emerison Six <billsix@gmail.com>, decided on 2026-12-01 that
Python images use pip, not uv: pip is the standard, and image build time is not a
priority. The rule, its rationale and the measurements are in
`tasks/reference/coding-standards/python-coding-standard.md` ("Pin direct
dependencies"): every package goes into the `--system-site-packages` `/venv` with
`pip install --force-reinstall -c constraints.txt`, editable self-installs are plain
`pip install --no-deps --no-index --no-build-isolation -e .`, and `make update-pins`
writes `constraints.txt` as a `pip freeze --all` (minus pip) of a clean venv. The shared
`CLAUDE.md` paragraph says the same. `--ignore-installed` was the first choice and was
replaced the same day: it overwrites without uninstalling, and installing pluggy 1.6.0
then 1.5.0 left two `dist-info` directories.

`uv` left `entrypoint/01-install-base.sh` and
`tasks/reference/sandbox-capability-map.md`; it leaves the sandbox images at their next
host rebuild. The runCrush client and the template in github.com/billsix/dotfiles
(`.ai-coding-conventions.personal.template.md`) were updated on their own `pip-not-uv`
branches.

## Rollout, 2026-12-01

Each project got its own task on a `pip-not-uv` branch (task-add, work, done-record,
archive), with its gates run nested and `make update-pins` checked against the committed
lock and then restored, so no version moved. modelviewprojection was skipped (superseded
by Programming3DComputerGraphics).

- Programming3DComputerGraphics, geometricalgebra, epix-mirror, impo, CodeTheClassics,
  OpenGLSuperBibleV4Code, methodfinder, multivariate-math: branched off `master`.
- McNopperOpenGL, openglredbook4.5, openglredbook9examples, sb7code: the Python port
  lives on the `python` branch, so the branch was made from it. These four have no
  `constraints.txt`.
- hanoi: no venv; both images `pip install` into the system Python, so
  `--force-reinstall` is not needed, and `python3-pip` replaced `uv` in the base lists
  (Fedora's python3 ships without pip).

**Exceptions found on the way:**

- geometricalgebra installs its pyproject dependencies before `src/` exists, which pip
  cannot do directly; `entrypoint/pyproject_requirements.py` prints them as a
  requirements file.
- McNopperOpenGL, openglredbook4.5, openglredbook9examples and sb7code:
  `make type-check` was red because the newest ty split `unresolved-attribute` into
  `missing-union-attribute` and `missing-attribute`. Each got a separate commit renaming
  the suppressions.
- multivariate-math: `make format` rewrote four `src` files that this change did not
  touch (a red baseline). Those rewrites were reverted, and
  `tasks/fix-red-format-baseline.md` there tracks them.
- impo: `make problem-notebooks SECTIONS=1.1` exits 1 because its summary lists sections
  left from an earlier full run; the notebook itself passed. This was already so before
  the change.
- geometricalgebra `make ci-local` and hanoi `make ci-local` each had jobs fail when
  pypi.org or raw.githubusercontent.com refused connections; every such job passed on a
  rerun.
