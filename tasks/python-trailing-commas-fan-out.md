# Fan out the trailing-comma rule: one task per Python repository, done overnight

**Status:** in progress (go-ahead 2026-12-04; overnight batch). Every repository is done
but the two that open question 1 holds back.

**Priority:** 3

**Difficulty:** 4

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

## BLUF

The shared Python standard now says a wrapped call, signature or display stacks its
items one per line, by a trailing comma after the last item
(`tasks/reference/coding-standards/python-coding-standard.md`, "A wrapped call stacks
its arguments one per line"). github.com/billsix/geometricalgebra was converted first.
This task makes one task in every other repository under the maintainer's `/mnt/sda1`
checkout that holds his own Python, the package code, tests, notebooks, `tools/` and any
`tasks/adhoc/` scripts still in the tree, and does each of them in the overnight batch
of 2026-12-04 (the maintainer: "You can implement those tonight as part of the overnight
work"). Done means every listed repository has the commas and the reformat on its
`overnight-2026-12-04` branch, with its gates passing, or a recorded reason it waits.

## Context

- The tool: `tasks/reference/add_trailing_commas.py` (shared, mirrored in
  runCrushInContainer). Run it on formatted code over the repository's own paths, then
  `ruff format`; a second run adds nothing. It reproduced geometricalgebra's 433 commas
  exactly.
- Per repository, the same three commits as geometricalgebra: the commas (with the task
  doc's progress), the reformat (listed in `.git-blame-ignore-revs`, created if
  missing), then the done-record and the archive move.
- **Whose code:** never third-party code (the personal overlay's "Whose code it is, for
  formatting"). Out: galgebra (upstream checkout), sb7code, McNopperOpenGL and
  openglredbook4.5 (upstream projects by decision), every vendored dependency inside a
  repository (Craft's `deps/curl`, smc's `third_party/cegui-0.7.9`), and whitakers-words
  (left alone tonight; it has no Python).
- **Which files:** the files the repository's own formatter covers. Where the repository
  runs `ruff format` in its gate, its configuration decides (the tool is given the same
  paths). Where it has no Python formatter gate, the files are formatted once with
  ruff's defaults and no gate is added (open question 2).

## The repositories (tracked `.py` count, and how Python is formatted there)

| Repository | `.py` | Python formatter gate |
| -- | -- | -- |
| geometricalgebra | 252 | `entrypoint/format.sh`; **done 2026-12-04** |
| Programming3DComputerGraphics | 147 | `entrypoint/format.sh` |
| OpenGLSuperBibleV4Code | 109 | `entrypoint/format.sh` (`ruff.toml`) |
| epix-mirror | 87 | `entrypoint/format.sh` (`python/pyproject.toml`) |
| spimulator | 48 | `entrypoint/format.sh`, `port/python/lint.sh` |
| hanoi | 45 | `python/entrypoint/format.sh` |
| multivariate-math | 36 | `entrypoint/format.sh` |
| impo | 34 | per-book Makefiles; three `pyproject.toml` |
| billsEmacsConfigs | 14 | `python/entrypoint/format.sh` |
| methodfinder | 6 | `entrypoint/format.sh` |
| imps | 42 | none (`tools/`, `tasks/adhoc/`) |
| runCrushInContainer | 20 | none (`tools/`, `tasks/reference/`, the baked copies) |
| runClaudeInContainer | 16 | none (`tools/`, `tasks/reference/`, `tasks/adhoc/`) |
| Craft | 1 own (`world.py`) | none |
| smc | 4 own (`tasks/adhoc/modernize`) | none |
| apue | 1 (`tasks/adhoc/`) | none |
| baldwin | 3 (`tools/`) | none |
| mathnotebooks | 6 | none (`pyproject.toml`, no format step) |
| CodeTheClassics | 21 | `entrypoint/format.sh`; whose code: question 1 |
| osbooks-algebra-1 | 1 | none; whose code: question 1 |

## Open questions

1. CodeTheClassics and osbooks-algebra-1 are not in the overlay's "Whose code" list. Are
   their Python files yours to format (yes/no for each)? Until answered, both are left
   alone.
2. Repositories with no Python formatter gate (imps, the two sandboxes, Craft, smc,
   apue, baldwin, mathnotebooks): their own Python is formatted once with ruff tonight.
   Should each also get a `ruff format` step in its gate (yes/no)? Until answered, no
   gate is added.

## Progress

- [x] geometricalgebra (its archived task: github.com/billsix/geometricalgebra
  `tasks/archive/2026/12/04/python-format-arguments-stacked-under-open-bracket.md`).
- [x] Done 2026-12-04 on each repository's overnight branch (hanoi: its batch branch
  `wx-resize-and-compare-table`), with its own record at
  `tasks/archive/2026/12/04/python-trailing-commas.md` (impo and imps:
  `tasks/archive/<project>/…`): Programming3DComputerGraphics, OpenGLSuperBibleV4Code,
  epix-mirror, spimulator, hanoi, multivariate-math, impo, billsEmacsConfigs,
  methodfinder, smc, apue (no commas needed; one baseline format), mathnotebooks, and
  this repository and runCrushInContainer (their own `tools/` and `tasks/adhoc/` only).
- [x] **Staged, not committed**, by those repositories' own rule (the maintainer
  commits): imps and baldwin. Each record says the archive move is owed.
- [x] **Skipped: Craft.** The table above called `world.py` the maintainer's own; its
  history says otherwise: Michael Fogleman wrote it (2014), and the maintainer's two
  commits (2020) changed only the copyright and the server build. All three `.py` files
  there are upstream code, which the rules leave alone.
- [x] **Left out everywhere: the shared tools** (`ci_local.py`,
  `check_local_annotations.py` and the rest of `tasks/reference/`'s Python), since every
  copy must stay byte-identical; `tasks/shared-python-tools-trailing-commas.md` does
  them all at once.
- [ ] CodeTheClassics and osbooks-algebra-1: open question 1.
- How the repositories were checked: each one's own gates where it has them (format,
  type check, tests, a book or port harness); where it has none, every file's AST
  compared before and after. Where a repository's `format.sh` does not cover every file,
  the uncovered files had often drifted from its ruff; a baseline format commit came
  first, listed in `.git-blame-ignore-revs` with the reformat.
