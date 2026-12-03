# Roll the soft line-length limit (mdformat) out to imps

**Status:** blocked

**Blocked on:** imps `master` has a staged, uncommitted change (the
`fix-shell-exec-cmd-guard` archive move) for the maintainer to commit; imps is
stage-only, so staging the rollout now would put two units into one commit.

**Recheck:** `git -C <imps checkout> diff --cached --quiet && echo cleared`; cleared
when it prints `cleared`.

**Priority:** 7

**Difficulty:** 2

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>)

**Source:** `tasks/archive/2026/12/03/soft-line-length-rollout.md` (the rollout to every
other repo)

## BLUF

Give github.com/billsix/imps the same Markdown step every other repo got on 2026-12-02
and 2026-12-03: the shared mdformat files, a root `.mdformat.toml`, the header split and
the 88-column rewrap. Done means the changes are **staged** in imps (never committed by
the agent; imps's own `CLAUDE.md` rule) as one unit, with the maintainer told the order
of the three commits to make.

## Context

- Method and files: `tasks/reference/soft-line-length.md` ("How it is set up").
- Scripts, kept for this task: `tasks/adhoc/soft-line-length-rollout/`
  (`install_shared_files.sh`, `md_files.py`, `scan_line_structure.py`,
  `separate_header_fields.py`, `wire_make_target.py`). `rewrap_repo.sh` commits, so in
  imps run its steps by hand and stage instead.
- imps has no repo-level image or `format` target; its per-project folders carry their
  own. Put the shared files in `tools/`, as in the other repos without a gate. Exclude
  any upstream-authored Markdown a project folder carries.
- When this task is archived, `git rm` the adhoc folder (all of it is one-shot).
