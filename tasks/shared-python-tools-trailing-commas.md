# Trailing commas in the shared Python tools, and every copy of them

**Status:** proposed — needs go-ahead

**Priority:** 6

**Difficulty:** 3

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

## BLUF

The trailing-comma pass of 2026-12-04 (`tasks/python-trailing-commas-fan-out.md`) left
out the nine shared tools in `tasks/reference/`, because each is copied byte for byte
into other repositories and reformatting one copy breaks that. Done means the canonical
copies carry the trailing commas and are `ruff format`ted, and every copy is re-copied
from them in the same night, so all copies stay byte-identical.

## Context

- The tools (canonical here, `tasks/reference/`): `add_trailing_commas.py`,
  `c_designated_init_check.py`, `c_dispatch_check.py`, `check_local_annotations.py`,
  `ci_local.py`, `nest_one_caller.py`, `review_status.py`, `source_coverage.py`,
  `survey_names_and_scope.py`. Each has a `SHARED` banner naming its mirrors.
- Copies tracked under `/mnt/sda1` on 2026-12-04, counting the canonical one:
  `check_local_annotations.py` 10, `ci_local.py` 8, each of the other seven 3 (the
  canonical, runCrushInContainer `tasks/reference/` and its baked client copy).
- Each repository's trailing-comma record names the copies it left out (its
  `tasks/archive/2026/12/04/python-trailing-commas.md`).

## Plan

1. Run `add_trailing_commas.py` on the nine canonical files, then `ruff format` them
   (ruff's defaults; the repository has no ruff configuration), until a second run adds
   nothing.
2. Re-copy each into every mirror its banner lists and every downstream `tools/` copy;
   check with `cmp` that each copy equals the canonical.
3. Run each tool once (its doctests, and one real run in a repository that uses it).

## Open questions

None.
