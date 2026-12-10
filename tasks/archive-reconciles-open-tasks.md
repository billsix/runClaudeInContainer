# Archiving a task reconciles the project's other open tasks

**Status:** in progress — open questions answered (William Emerison Six
<billsix@gmail.com>, 2026-12-10)

**Priority:** 4

**Difficulty:** 3

**Created:** 2026-12-10 (William Emerison Six <billsix@gmail.com>). **Sibling:**
github.com/billsix/runCrushInContainer `tasks/archive-reconciles-open-tasks.md`, the
same rule in the Crush client's conventions.

## BLUF

Add a step to the archiving convention: before archiving a finished task, read the
project's other open tasks (`tasks/*.md`, not the archive) and update any that the
finished work changes. Examples: one now has a prerequisite done, a claim that is no
longer true, a theorem or file it planned to add that now exists, or nothing left to do.
The reference-doc half already exists (harvest into `tasks/reference/`, then check the
other reference docs for stale or missing claims); this adds the same check for open
tasks. Done = the rule is in each place that describes archiving, below, worded the
same, and the shared and Crush copies agree.

## Context

- **What exists.** `entrypoint/dotfiles/.claude/commands/archive-task.md` step 07
  harvests into a reference doc and "double-check[s] the other `tasks/reference/*` docs
  (and, if relevant, `CLAUDE.md` / `README.md`)".
  `entrypoint/dotfiles/.claude/CLAUDE.md` ("Task documents" → "Archiving", and
  "Reference documents") says the same, plus two narrower task rules: a survey whose
  deliverable recommends an action scaffolds the follow-on task, and when a doc moves,
  fix what pointed at it ("Never cite an artifact you have not verified exists").
  Nothing says to read the other open tasks.
- **Why it matters (the incident).** On 2026-12-10 in
  github.com/billsix/geometricalgebra, two parked Lean tasks (`lean-frame-coverage`,
  `lean-frame-class-invertible-function`) still listed as open work that
  `tasks/archive/2026/11/07/` and `tasks/archive/2026/11/23/` had already done: theorem
  2 of the second, and the Gram–Schmidt equivalence of the first. Nobody noticed until
  the maintainer asked for the tasks to be checked against everything archived since
  they were written. The same review found a third task describing a notation reverted
  that night.
- **Where archiving is described** (each needs the new step, worded for its place):
  1. `entrypoint/dotfiles/.claude/CLAUDE.md`, "Task documents" → the "Archiving:"
     paragraph (one sentence; this file is always loaded, keep it short).
  2. `tasks/reference/task-doc-conventions.md`, "Archiving a completed task" (the full
     rule and the incident).
  3. `entrypoint/dotfiles/.claude/commands/archive-task.md`, a new step after step 07,
     with the mechanics.
  4. `tasks/reference/git-workflow-conventions.md`, "The authorized-batch workflow, end
     to end", if it lists the archive steps one by one.
  5. The session-end sweep's checklist (`tasks/reference/reference-doc-conventions.md`,
     "Ending a session — sweep the always-read docs"), as the verification net for tasks
     archived without the step.
- **The Crush copies** are the sibling task's: runCrushInContainer
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` and
  `client/entrypoint/dotfiles/.config/crush/commands/archive-task.md`.

## Plan

1. Write the rule once in `tasks/reference/task-doc-conventions.md`: what to check, how
   to find candidates, what an update looks like (an `**Update (date):**` note in the
   open task naming the archived record, or editing a stale claim in place), and that
   the updates ship in the archive's work commit (commit 2), reported in one line each.
2. Add the step to `archive-task.md` and the one sentence to `CLAUDE.md`; check items 4
   and 5 above and add a line where they enumerate archive steps.
3. Run the repo's format gate; stage; tell the sibling task what wording landed.

## Open questions

1. Should the check be the current repo's open tasks only? (Recommend yes, plus naming
   any other mounted repo whose open task obviously depends on the work, without editing
   it. Editing another repo's tasks belongs to a session working there.)
2. How are candidates found: read every open task, or search first? (Recommend search
   first: `git grep` the open tasks for the finished task's slug, the files and symbols
   it changed, and its subject words, then read each hit's relevant section. Reading
   every task costs too much in a repo with 30+ open tasks.)
3. May the agent update another open task without asking? (Recommend yes for facts:
   prerequisites met, stale claims, work already done. But it should never change
   another task's status, priority or decisions; it says in the report what it would
   change there.)

**Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-10):** all three on the
recommendation: the current repo's open tasks only (naming another repo's dependent task
without editing it); search first, then read the hits; facts may be updated without
asking, status, priority and decisions may not.
