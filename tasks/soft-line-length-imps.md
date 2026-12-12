# Roll the soft line-length limit (mdformat) out to imps

**Status:** in progress (2026-12-12): unblocked. imps's staged change is committed
(`b3f16ec5`), and imps's rules now let the agent commit on a branch, unsigned.

**Priority:** 7

**Difficulty:** 2

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>)

**Source:** `tasks/archive/2026/12/03/soft-line-length-rollout.md` (the rollout to every
other repo)

## BLUF

Give github.com/billsix/imps the same Markdown step every other repo got on 2026-12-02
and 2026-12-03: the shared mdformat files, a root `.mdformat.toml`, the header split and
the 88-column rewrap. Done means the rollout is committed, unsigned, on an imps branch
for the maintainer to merge.

## Context

- Method and files: `tasks/reference/soft-line-length.md` ("How it is set up").
- Scripts, kept for this task: `tasks/adhoc/soft-line-length-rollout/`
  (`install_shared_files.sh`, `md_files.py`, `scan_line_structure.py`,
  `separate_header_fields.py`, `wire_make_target.py`). `rewrap_repo.sh` commits, which
  imps now allows on a branch.
- imps has no repo-level image or `format` target; its per-project folders carry their
  own. Put the shared files in `tools/`, as in the other repos without a gate. Exclude
  any upstream-authored Markdown a project folder carries.
- When this task is archived, `git rm` the adhoc folder (all of it is one-shot).

## Decisions

- **2026-12-12, William Emerison Six <billsix@gmail.com>:** "make a branch, do that,
  commit it, archive it". imps's `CLAUDE.md` rule changed on 2026-12-11 (commits in
  imps follow the master conventions), so the rollout is committed on an imps branch
  with `rewrap_repo.sh` as written, not staged.
