# Tasks are done as a series of working states, each with its own commit

**Status:** open — investigation and write-up; all four questions answered 2026-12-31
(Decisions, at the end); ready, not started

**Priority:** 2

**Difficulty:** 4

**Created:** 2026-12-31 (William Emerison Six <billsix@gmail.com>)

**Repos:** runClaudeInContainer (the shared conventions file and reference documents);
runCrushInContainer (mirror: its own task
`tasks/milestone-commits-as-the-way-tasks-are-done.md`); github.com/billsix/dotfiles if
the personal overlay's "Before you commit for me" needs to agree.

## BLUF

The maintainer wants development, and the way a task is written and carried out, to
proceed through **intermediate working states**: a task names them when it is created,
the agent aims at each in turn, and makes a commit when it reaches one, before the whole
job is done. Investigate how that fits the conventions as they stand, then write it into
the documents an agent reads: the normal workflow, task creation, and task execution.
Done means the shared conventions, the git-workflow and task-document references, the
`/new-task` template and both sandboxes say the same thing, with one worked example
taken from real history.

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

## Context

Read first, all in this repository:

- `entrypoint/dotfiles/.claude/CLAUDE.md`: "Git: I commit, you don't — but you DO
  stage", "Quick-save commits, then squash to a per-task history", "The authorized-batch
  workflow", "Task documents", "Step tasks", "Keep the original goal in sight".
- `tasks/reference/git-workflow-conventions.md`, whole.
- `tasks/reference/task-doc-conventions.md`: "Task documents", "Step tasks", "Archiving
  a completed task".
- `tasks/reference/bluf-bottom-line-up-front.md`,
  `tasks/reference/diversion-stack-and-scope.md`, `tasks/reference/print-debugging.md`
  (a regression check and a progress metric per step).
- `entrypoint/dotfiles/.claude/commands/new-task.md` and `archive-task.md`.

### Where the conventions stand today, and where they disagree with the request

1. **Committing is off by default.** "Committing (and pushing) is mine … never
   `git commit` unless I ask in that moment." The agent stages and stops. The request
   says "I will expect you to make commits along the way". Whether that changes the
   default, or describes what happens once he has said "commit" for a task, is decision
   1\.
2. **Quick-saves exist, and are then squashed away.** When committing is authorized the
   rule is "one commit per meaningful step", restore points "honestly labeled", and at
   the end "squash to one-commit-per-task". A squashed history cannot teach incremental
   progress: the steps are gone. The request ("not concerned about having too many
   commits", "I want your git history to reflect this") points at keeping them. What is
   kept and what is folded is decision 2.
3. **A quick-save has no stated quality bar; a working state does.** "Never lose a
   working state" is the present aim, but a quick-save may be mid-change. A milestone
   commit is one where the program builds, runs and shows the named thing.
4. **A task document has a Plan, not a list of states.** A plan lists actions ("add the
   camera"). The request is for states that can be checked ("the window opens; a drag
   orbits the camera") and that come with a commit. Nothing in the task template asks
   for the check or names the commit.
5. **Step tasks are the nearest thing.** An umbrella with one task document per step is
   for "3+ sizable sequential chunks"; milestones are smaller, several inside one task.
   The write-up must say when a milestone is big enough to be a step task instead.
6. **"The format gate before every commit you make"** already applies, and so does the
   done-record rewrite at the end ("rewrite the task history for a summary" in the
   request is that rewrite of the task document, not a rewrite of commits).

## What to investigate

### 1. What a milestone is

Propose a definition tight enough to check, and test it against real work. A candidate:

- a **state of the tree** in which the program builds and runs and shows one named thing
  it did not show before;
- with a **check** written down before the work starts: a command and what to expect
  from it (a test, a headless run and its exit status, a screenshot and what is in it;
  see `tasks/opengl-screenshots-with-readpixels.md`);
- small: an hour or two of an agent's work, not a day's;
- ending in **one commit** whose tree passes the repository's format gate and whose
  message says what works now and how to see it.

The first milestone of new work is the smallest thing that runs with the chosen tools:
the maintainer's blank OpenGL window with a dummy ImGui window. It proves the libraries,
the build and the run command before any feature exists. Before it comes the
investigation of which libraries to use, which ends in a written decision in the task
document (and may be its own commit: a commit need not contain code).

Decide what happens to work that is not a milestone: a refactor that changes no
behavior, a fix to an earlier milestone, a document. Each can be its own commit between
milestones, labeled for what it is.

### 2. How it reads in history

Walk two real histories and say what a reader learns from each:

- one that was squashed: pick a recent archived task in a project and read `git log` for
  it;
- one that kept its steps: github.com/billsix/geometricalgebra, branch
  `double-integral-grapher`, the commits for `tasks/integral-approximation-grapher.md`,
  which was implemented on 2026-12-31 under this request before the convention was
  written (if those commits exist when this task starts; otherwise do a small piece of
  work this way first and use it).

From that, propose the commit-message form for a milestone. A candidate: the subject
names the state ("grapher2d: a caller's layer draws on top of the plot"), the body has
three short parts (what works now; how to see it, as a command; what comes next), and a
trailer names the task and the milestone number so `git log --grep` lists a task's
milestones in order.

### 3. How a task document carries milestones

Draft the section for the template, try it by rewriting one existing open task's Plan
into it, and settle:

- its name and place (`## Milestones`, after `## Context`, replacing `## Plan` or beside
  it);
- each entry's fields: the state in one sentence, the check, and after the work the
  commit's short SHA and the date;
- how the list changes when the work teaches something: a milestone split in two, one
  dropped, one added. The list is a plan, and a changed plan is recorded with its reason
  in the same commit that departs from it;
- how the done-record rewrite treats the list: probably kept, as the table of contents
  of the task's commits, since SHAs in an archived task must resolve;
- what a squash by the maintainer does to those SHAs (the conventions already say a
  cited SHA rots when history is squashed, and how to repoint it).

### 4. The agent's side

- **A milestone is a stopping point that is safe.** If the session ends there, nothing
  is half done. Say how this changes the hand-off note and the diversion stack entry
  (the next action is "milestone N").
- **Failing to reach one.** If the check does not pass after a bounded effort, the agent
  goes back to the last milestone commit and tries a smaller step, rather than piling
  changes on a broken tree. State the rule and how the abandoned attempt is recorded.
- **No milestone is skipped to save commits,** and none is declared reached without its
  check having been run in the project's container.
- **Proportion:** a one-line fix is not a task and has no milestones. Say where the line
  is, so the convention does not turn every small request into ceremony.

### 5. The other agent

runCrushInContainer serves local models with smaller context windows. A list of small
checkable states helps such a model more than it helps a large one; its conventions file
holds these rules inline rather than in reference documents. The mirror task says what
differs there.

## Deliverable

- A proposal in this task document that follows the Decisions at the end.
- Then the write-up, in one change per repository:
  - `entrypoint/dotfiles/.claude/CLAUDE.md`: the rule in a few lines in "Task documents"
    and in the git sections, pointing at the reference documents; the sections that now
    contradict it corrected, not left beside it;
  - `tasks/reference/git-workflow-conventions.md`: milestone commits, their message
    form, what a squash may and may not fold, the worked example from real history;
  - `tasks/reference/task-doc-conventions.md`: the `## Milestones` section, its fields,
    its life from creation to the done-record, and milestones against step tasks;
  - `entrypoint/dotfiles/.claude/commands/new-task.md` (the scaffold asks for
    milestones, each with its check) and `archive-task.md` if the done-record rule
    changes;
  - `tasks/reference/communication-conventions.md` if the report at a milestone gets a
    form (one line: reached, the commit, the next one).
- The mirror in runCrushInContainer.
- One existing open task in a project rewritten into the new form, as the example the
  documents point to.

## A worked example to study (2026-12-31)

github.com/billsix/geometricalgebra, branch `double-integral-grapher`, commits
`d1b4cf34` to `f77c1205`: the integral-approximation grapher, done this way before the
rule was written down. Its task (`tasks/integral-approximation-grapher.md`) lists seven
milestones, each a state that runs, each with its check; the first commit adds that
list, and each later commit's message says what works now, how to see it, and what comes
next. Use it to test the wording of the rule: what a milestone list looks like, what a
commit message carries, and what each one cost (a container run of lint, types and the
nearby tests per milestone, the full suite twice). Two things it shows that the rule
should say: a milestone that only adds an extension point is still a milestone if the
old program provably runs unchanged, and the check for a picture is a number (which
pixels changed), so that it can go in the commit message.

## Decisions

All four were the agent's recommendation, accepted by the maintainer (William Emerison
Six <billsix@gmail.com>, 2026-12-31). The write-up states them as rules; it does not
reopen them.

1. **A go-ahead for a task carries the permission to commit its milestones.** The agent
   commits each one without being told again in that session or a later one, unsigned
   (`git commit --no-gpg-sign`), on a branch named for the task. Pushing stays the
   maintainer's, and so does merging. This changes the standing rule "commit only when I
   say so this session" for milestone commits of a task he has started; anything else is
   still staged and left.
2. **Every milestone commit is kept.** Only quick-saves made between two milestones are
   folded into the milestone that follows them. The squash to one commit per task goes
   away; the task document's done-record is the one-page summary a squash used to stand
   in for.
3. **What a milestone must pass before its commit:** the format gate and the milestone's
   own check, every time. The full test gate at every milestone when it takes under
   about five minutes; otherwise at the last milestone and at any milestone that touched
   tested code.
4. **The task-add commit stays a separate first commit,** with the milestone list in it.
   It is the plan a reader meets first, and later commits that change the list show how
   the plan changed.
