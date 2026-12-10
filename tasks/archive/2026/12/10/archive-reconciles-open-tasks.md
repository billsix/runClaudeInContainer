# Archiving a task reconciles the project's other open tasks

**Created:** 2026-12-10 (William Emerison Six <billsix@gmail.com>). **Completed:**
2026-12-10. **Sibling:** github.com/billsix/runCrushInContainer
`tasks/archive/2026/12/10/archive-reconciles-open-tasks.md`, the same rule in the Crush
client.

## What this did

Archiving already harvested a finished task into reference docs and checked the other
reference docs for stale or missing claims. It now does the same for the project's other
open tasks: search `tasks/*.md` for the finished task's slug, files, symbols and
subject, read the hits, and update the facts the work changed. The rule is in
`tasks/reference/task-doc-conventions.md` ("Reconcile the other open tasks"), and is
pointed to from:

- `entrypoint/dotfiles/.claude/CLAUDE.md`, the "Archiving:" paragraph (one sentence);
- `entrypoint/dotfiles/.claude/commands/archive-task.md`, new step 08 (the later steps
  became 09–12, and their cross-references were updated);
- `tasks/reference/git-workflow-conventions.md`, the batch's done-record step;
- `tasks/reference/reference-doc-conventions.md`, the session-end sweep, which searches
  the open tasks too as the net for an archive that skipped the step.

## Why

On 2026-12-10, in github.com/billsix/geometricalgebra, two parked Lean tasks
(`lean-frame-coverage`, `lean-frame-class-invertible-function`) still listed as open
work that tasks archived on 2026-11-07 and 2026-11-23 had already done, and a third
(`bare-2d-bootstrap-pages`) described a notation reverted that night. Nobody noticed
until the maintainer asked for the tasks to be checked against everything archived since
they were written.

## Decisions

All William Emerison Six <billsix@gmail.com>, 2026-12-10, on the agent's recommendation:

- **Scope:** the current repo's open tasks. A dependent task in another mounted repo is
  named in the report, not edited.
- **Finding candidates:** search first (`git grep` for slug, files, symbols, subject
  words), then read each hit's section; reading every open task costs too much in a repo
  with 30+.
- **What may change without asking:** facts (a prerequisite met, a stale claim, planned
  work that exists, nothing left to do). Never another task's status, priority or
  decisions; those go in the report.

## Verification

`entrypoint/format.sh` (shfmt and mdformat) passed, run directly in the sandbox, which
is this repo's image: a nested `make shell-exec` of this repo fails on its `.claude`
mount. The renumbered `/archive-task` steps were checked for stale step references. No
other open task in this repo needed updating (searched `tasks/*.md` for the archiving
files and terms; `review-record-shows-dispositions.md` mentions an `archive-task` step
only as a design option, unaffected by the renumbering).
