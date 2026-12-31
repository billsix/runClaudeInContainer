# Python: wrapped calls stack one argument per line (trailing commas)

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>). **Done:**
2026-12-04, overnight batch, branch `overnight-2026-12-04`.

## What was done

The shared Python coding standard says a wrapped call, signature or display stacks its
items one per line, by a trailing comma after the last item
(github.com/billsix/runClaudeInContainer
`tasks/reference/coding-standards/python-coding-standard.md`, "A wrapped call stacks its
arguments one per line"). The shared tool `add_trailing_commas.py` (same repository,
`tasks/reference/`) added the commas, and `ruff format` stacked them.

- **Scope:** the repository's own Python: `tools/` and the `tasks/adhoc/` scripts, at
  ruff's defaults (the repository has no ruff configuration and no Python format gate;
  adding one is open question 2 of `tasks/python-trailing-commas-fan-out.md`). Left out:
  the shared tools in `tasks/reference/`, whose copies in other repositories must stay
  byte-identical; reformatting them is `tasks/shared-python-tools-trailing-commas.md`.
- **Baseline:** 2 file(s) had drifted from the pinned ruff; commit `0815d11` formatted
  them first.
- **Commits:** 4 commas in 4 files, then `ruff format` (`df71b2e`). A second run of the
  tool added nothing. The format commits are in `.git-blame-ignore-revs`.
- **Gates:** no Python gate exists here; every file compiles (`python3 -m py_compile`)
  and `ruff format --check` is clean. `ruff check` reports one finding that predates
  this work, `EXE002` (`tools/verify_history_copy.py` is executable with no shebang),
  left as it was.
