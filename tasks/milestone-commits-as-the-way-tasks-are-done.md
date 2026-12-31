# Tasks are done as a series of working states, each with its own commit

**Status:** complete

**Completed:** 2026-12-31 (archived after milestone 4, reopened the same day for
milestones 5 and 6, which the maintainer added at review, and archived again)

**Created:** 2026-12-31 (William Emerison Six <billsix@gmail.com>)

**Mirror:** runCrushInContainer, its own task of the same name

## What this did

The maintainer asked that a task name its intermediate working states when it is
created, and that the agent reach them one at a time and commit at each. The
investigation tested a definition against 14 milestone commits made that way in
github.com/billsix/geometricalgebra before the rule was written, he answered seven
questions, and the rule was written into the conventions every session loads, the two
reference documents behind them, and the `/new-task` and `/archive-task` commands. At
his review the rule gained its last part: a task's final milestone is the rewrite of its
documents for one voice, in its own commit.

Where the rule is now:

- `entrypoint/dotfiles/.claude/CLAUDE.md`, "A task is done as milestones: working
  states, each with its own commit" (it replaced "Quick-save commits, then squash to a
  per-task history"), with the exception named in the staging section and the batch
  workflow and "Task documents" sections brought into line.
- `tasks/reference/git-workflow-conventions.md`, "Milestone commits": the definition,
  the permission and the gate, the message form, a check that does not pass, a list that
  changes, stopping and handing off, two real histories, and the squash mechanics kept
  for when the maintainer asks.
- `tasks/reference/task-doc-conventions.md`, "Milestones": the section of a task
  document, with an example.
- `tasks/reference/communication-conventions.md`, "Reporting a milestone".

## What the maintainer said (2026-12-31)

In his words, lightly trimmed:

> When making a task, you should be able to define intermediate working states that you
> should aim to create and to make a commit for, and I will expect you to make commits
> along the way as you reach those goals. For instance, if we were making a 3D graphing
> program, the first step would be investigating what type of libraries we need or are
> going to use, and to make an example which just has the effective hello world example
> of it, which could be just a blank screen in OpenGL, with a dummy imgui window. If the
> goal were to make a 3D plotter, with lighting, and a movable camera, each of those are
> small things of work that could have commits after they're done, even though the whole
> job isn't done yet. This should be how tasks are implemented.

and, the same day:

> If I wanted to teach a younger programmer how to program effectively, one way to do
> such would be to show them incremental progress towards a goal, and planning it out. I
> want your git history to reflect this, so that I could teach a younger programmer how
> to go about programming. You know that I will have you rewrite the task history for a
> summary at the end. These are all good things, but I'm not concerned about having too
> many commits. My goal is traceability, explainability, and the ability for the large
> language model to make incremental progress.

Three aims, then: **traceability** (which commit made which thing work),
**explainability** (the history reads as a lesson in how the program was built), and
**incremental progress** (the agent always has a working state behind it and a small
next goal in front of it).

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-31)

Each was the agent's recommendation, which he took.

1. A go-ahead for a task carries the permission to commit its milestones, in that
   session and later ones, unsigned, on a branch named for the task. Pushing and merging
   stay his. Anything else is still staged and left.
2. Every milestone commit is kept. Only quick-saves between two milestones are folded
   into the milestone that follows. The squash to one commit per task went away; the
   done-record is the summary a squash used to stand in for.
3. Before a milestone's commit: the format gate and the milestone's own check, every
   time; the full test gate at every milestone when it takes under about five minutes,
   otherwise at the last milestone and at any that touched tested code.
4. The task-add commit stays a separate first commit, with the milestone list in it.
5. A milestone commit names its task with the plain line
   `Milestone N of tasks/<slug>.md.`; no trailers.
6. `make ci-local` is required before the merge request only.
7. The write-up waited for him to read the proposal; he gave the go-ahead the same day
   and asked that what the two days' work had taught go in with it.

What the two days added to the proposal, all in the git-workflow reference: work added
at review becomes further milestones of the same task; the "before" evidence for a check
comes from the last milestone commit, in a worktree; how a task is handed to a subagent;
an investigation task's milestones are findings, and it is archived when its questions
are answered; a recommendation is checked against the source before it is offered.

## Milestones

Each was an unsigned commit on branch `milestone-commits-as-the-way-tasks-are-done` and
passed `bash entrypoint/format.sh` (exit 0). The checks were searches, since a document
has no program to run. The first four were planned; 5 and 6 were added at review.

1. **The always-loaded conventions stated the rule.** Check: no match for
   `squash to one-commit-per-task` or `say-so doesn.t carry` in
   `entrypoint/dotfiles/.claude/CLAUDE.md`, and one for `Milestone N of tasks/`. Commit:
   `58e9980`.
2. **The git-workflow reference held the detail and the worked histories.** Check: the
   heading "Quick-save commits, then squash" was gone, and the commits and the two
   archived tasks the section cites exist in github.com/billsix/geometricalgebra.
   Commit: `7494cbd`.
3. **A new task was scaffolded with milestones, and the done-record kept them.** Check:
   `git grep -l '## Milestones' -- entrypoint tasks/reference` listed the conventions
   file, both commands and the task-document reference. Commit: `80acd86`.
4. **Documents.** The first done-record. Commit: `231f791`. Check: the format gate;
   `python3 tools/check_reference_paths.py` reported nothing new in the changed files
   (its three rows there are example paths that were reported before).

### Added at review (William Emerison Six <billsix@gmail.com>, 2026-12-31)

The maintainer asked whether the rewrite of the task and reference files for one voice
had been done as the last step. It had been done for the task document and not for the
reference files: the two documents speak as the maintainer in the first person, and the
sections added for this task said "the maintainer" and "the agent". Commit `032dd02`
rewrote 19 passages, after the archive move. He then asked that the rule itself say so:
"add to that task that that is the last step, in its own commit, of the workflow. By the
time all of the milestones are done, I expect that work to be done, for the consistent
voice."

5. **The conventions said that the last milestone of every task is the voice rewrite, in
   its own commit.** The conventions file, the git-workflow reference ("The last
   milestone: one voice"), the task-document reference, and both commands. Check:
   `git grep -c 'last milestone of every task'` printed 1 for each of the three
   documents. Commit: `768384f`.
6. **One voice: this task's own last milestone.** This record was rewritten into the
   past tense, and the three reference documents the task changed were read through.
   Check: in the text the task added to `tasks/reference/`,
   `git diff master -- tasks/reference | grep '^+' | grep -ci 'the maintainer\|the agent'`
   printed 3, each a line that quotes those words to state the rule; the format gate
   exited 0. The commit also wrapped one long line in the task-document reference's
   example.

## Not done, and why

- **`/new-task` was not run in a fresh session** with the new scaffold.
- **The running session did not load the new conventions file.** The sandbox image holds
  its own copy of `CLAUDE.md`; the reference documents are mounted and were live at
  once. The new section loads after `[HOST] make image`.
- **The personal overlay** (github.com/billsix/dotfiles, "Before you commit for me") was
  read and not changed: it says to run the format gate before a commit the maintainer
  allows, which the new rule also says.
- **An older section in the other voice was left.** "Pushing is mine: no push credential
  ever enters a container" in `tasks/reference/git-workflow-conventions.md` speaks of
  "the maintainer" throughout (13 lines use the words), in a document that otherwise
  speaks as him. It predates this task and is a whole section, so by the new rule it was
  reported and not rewritten.
- **"One existing open task rewritten into the new form"** was met by tasks written that
  way during the same days, not by a rewrite done for this task: the two archived
  geometricalgebra tasks the reference documents cite.
