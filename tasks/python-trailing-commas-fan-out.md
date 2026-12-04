# Fan out the trailing-comma rule: one task per Python repository, done overnight

**Status:** in progress (go-ahead 2026-12-04; overnight batch)

**Priority:** 3

**Difficulty:** 4

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

## BLUF

The shared Python standard now says a wrapped call, signature or display stacks its
items one per line, by a trailing comma after the last item
(`tasks/reference/python-coding-standard.md`, "A wrapped call stacks its arguments one
per line"). github.com/billsix/geometricalgebra was converted first. This task makes one
task in every other repository under the maintainer's `/mnt/sda1` checkout that holds
his own Python, the package code, tests, notebooks, `tools/` and any `tasks/adhoc/`
scripts still in the tree, and does each of them in the overnight batch of 2026-12-04
(the maintainer: "You can implement those tonight as part of the overnight work"). Done
means every listed repository has the commas and the reformat on its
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
- [ ] The rest, in the table's order.
