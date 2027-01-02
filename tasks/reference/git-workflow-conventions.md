# Git workflow — staging, milestone commits, and the squash when asked for

**Reference document** — the full bullets, mechanics, and rationale behind the terse Git
rules in the cross-project `CLAUDE.md` ("Git: I commit, you don't — but you DO stage",
"Pushing is mine" and "A task is done as milestones"). Read on demand when staging
finished work, before the first milestone commit of a task, and when I ask for a squash.

## Git: I commit, you don't — but you DO stage

Committing is **my** job and I do it **outside** the container, on my own schedule, as I
see fit. This is my normal workflow — don't read an absence of commits as work being
lost or incomplete. **Staging is your half of that handoff, and it is the default, not
an option.**

- **Stage finished work automatically — don't wait to be asked.** When a coherent piece
  of work is done, `git add` the files it touched and say so in your summary. A finished
  change left unstaged is a change I might not notice and might overwrite. By the end of
  any work chunk, `git status` should read as a handoff: staged = "this is the work,"
  unstaged = "this is still in flight or isn't mine to give you."
- **A finished unit's DOC DELTAS ship in that same staging (William Emerison Six
  <billsix@gmail.com>, 2026-08-31).** "Finished" includes the always-read docs the unit
  conceptually touches: update the project's `CLAUDE.md` (module layout, counts,
  API/operator lists), its `README`, the pertinent `tasks/reference/` doc, **and — in a
  repo that has a `CHANGELOG.md` — its `[Unreleased]` entry for anything a pin-bumping
  consumer would notice** (2026-09-06: gacalc 0.0.19 shipped with an empty
  `[Unreleased]` because the entry had been left to mid-task memory) *alongside the
  code*, and stage them together — so staged = complete handoff, docs included. Scope it
  to the docs the unit implies, **not** a full always-read re-read (that stays the
  session-end sweep's job — see "Ending a session", now a verification pass expected to
  find nothing from properly finished units). A unit redesigned later in the session
  gets its docs rewritten — the same cost the code pays; the trigger is deliberately
  "verified + staged", not "every edit". (Origin: a 2026-08-31 gacalc session whose
  end-of-session sweep applied CLAUDE.md/README/reference updates knowable the moment
  the feature passed its gate — see runClaudeInContainer
  `tasks/archive/2026/08/31/doc-deltas-ship-with-staged-work.md`.)
- **Why staging specifically: `git add` writes the content into `.git/objects`, so it
  survives.** An unstaged edit is only bytes on disk — a later overwrite, a bad
  `checkout`, or a botched `sed` loses it with no recovery. Staged content can always be
  recovered (`git fsck --lost-found`) even if the working tree is clobbered. It is the
  cheapest possible backup and it costs nothing, so err toward staging early and often
  rather than once at the end.
- **Stage the files your work touched, by path** (`git add <paths>`), **never
  `git add -A`.** A blanket add sweeps in build artifacts, scratch files, and anything I
  was editing myself — that makes the handoff *less* useful, not more. If something is
  generated or gitignored, leave it out and mention it.
- **Stage, then stop.** Never `git commit` unless I ask in that moment, and never
  `git push` at all ("Pushing is mine" below). Turning staged work into commits is mine.
- **Don't keep asking "want me to commit?"** after finishing work. Stage it, tell me
  what changed, and move on — assume I'll commit it myself.
- **If you're curious about what was done** — earlier in this session, in a prior
  session, or by me between sessions — **read the git history** (`git log`, `git show`,
  `git diff`) rather than asking or assuming. The working tree lives on a host bind
  mount, so my out-of-container commits show up there; the history is the source of
  truth for "what happened."

## Pushing is mine: no push credential ever enters a container

The maintainer pushes, from the host, with the maintainer's own key. A coding agent
never pushes on the maintainer's behalf, and no container is ever given the means to
(William Emerison Six <billsix@gmail.com>, 2026-12-14: "I do the pushing, coding agents
should never do that on my behalf").

**What never enters a container** (this sandbox, runCrushInContainer's client, or any
project container an agent designs or runs):

- a forwarded ssh-agent socket (`SSH_AUTH_SOCK`), including gpg-agent's SSH socket
  (`S.gpg-agent.ssh`);
- an SSH private key, or the whole `~/.ssh`;
- a deploy key or a push-capable token (a fine-grained GitHub token, `GH_TOKEN`);
- the host's whole `$XDG_RUNTIME_DIR`. The agents' sockets are in it (`gcr/ssh`,
  `keyring/ssh`, `gnupg/S.gpg-agent.ssh`), and so is the session D-Bus. A graphical
  program needs only the Wayland, PulseAudio and PipeWire sockets, mounted one by one:
  `tasks/reference/shell-exec-and-container-template.md`, "Display and sound sockets".

**Why the narrow versions are refused too.** Each was proposed for impo's first GitHub
Pages publish (github.com/billsix/impo,
`tasks/impo-make-target-per-book-and-publish.md`, "First Pages publish") and rejected:

- A forwarded agent lets every process in the container sign with the maintainer's key,
  for every repository the key reaches, for as long as the socket is mounted.
- A deploy key or token scoped to one repository, mounted only into a target the
  maintainer runs, still hands push rights to code an agent can edit: the target runs a
  script from the repository.
- Mounting a key into the agent's sandbox gives the agent push rights directly.

**The pattern when work ends in a push.** Split it at the push. The container does
everything up to it and writes the result into the local repository (a commit, a tag, a
`gh-pages` branch); the maintainer runs `git push` on the host. A script or Makefile
target ends by printing the command, never by running it. impo's publish is the example:
the toolchain container runs `ghp-import` without `--push`, and the maintainer runs
`git push --force github gh-pages`. Pushes the maintainer already makes from the host
(PyPI uploads with `~/.pypirc` in github.com/billsix/geometricalgebra, mirror pushes)
are the maintainer's own host commands, not an agent's.

**If asked to push,** say that pushing is the maintainer's and give the exact command.

**Signing keys stay out too.** A GPG signature means the maintainer made the commit, and
an agent's commits are unsigned (`--no-gpg-sign`), so no container needs `~/.gnupg` or a
gpg-agent socket. The keys would let an agent sign as the maintainer, and gpg-agent can
serve an authentication subkey to SSH. Both sandboxes mounted the host `~/.gnupg` until
2026-12-14 and now refuse it (`NO_SIGNING_KEYS` and `shell.sh`). With the maintainer's
`~/.gitconfig` mounted, a `git commit` in a container without `--no-gpg-sign` now fails
instead of signing, as it should.

**Enforced in runClaudeInContainer and runCrushInContainer:**

- `make shell` and `make shell-exec` refuse an `EXTRA_PODMAN_FLAGS` or `EXTRA_MOUNTS`
  that names an ssh-agent socket (`SSH_AUTH_SOCK`, `ssh-agent`, `/agent.`,
  `S.gpg-agent.ssh`, `keyring/ssh`, `gcr/ssh`, or the host's own `$SSH_AUTH_SOCK` value,
  since the shell expands `$SSH_AUTH_SOCK` before make sees it), the whole
  `$XDG_RUNTIME_DIR`, or anything under `.ssh`. The check is the recipe's first line
  (`NO_PUSH_CREDENTIALS`), so it stops make before podman runs.
- `shell.sh` refuses to start (exit 1, before any setup) when `SSH_AUTH_SOCK` is set, an
  ssh or gpg agent's socket is in a runtime directory, or a file under `~/.ssh` holds a
  private key (`PRIVATE KEY` header). The container still ships `openssh-clients`:
  fetching over SSH and `ssh` to another machine need no push credential, and without a
  key or agent the client cannot authenticate a push.
- The guards catch the common mistakes, not a determined user: the maintainer can still
  type any `podman run` by hand. The rule itself is what binds an agent.

## Milestone commits: a task is done as working states, each with its own commit

**The rule** (William Emerison Six <billsix@gmail.com>, 2026-12-31): a task names its
intermediate working states when it is created, and you reach them one at a time and
make a commit at each, before the whole job is done. As I put it: "If I wanted to teach
a younger programmer how to program effectively, one way to do such would be to show
them incremental progress towards a goal, and planning it out. I want your git history
to reflect this … I'm not concerned about having too many commits. My goal is
traceability, explainability, and the ability for the large language model to make
incremental progress." My example: for a 3D grapher, first the investigation of which
libraries to use, then a blank OpenGL window with a dummy ImGui window, then the plot,
the lighting and the movable camera, each a small piece of work with a commit after it.

This replaced the earlier rhythm (quick-saves while working, then a squash to one commit
per task), under which the steps were gone from the history by the time anyone read it.

### What a milestone is

**A state of the tree in which every program that ran before still runs, and one named
thing can be seen that could not be seen before, with a check that was written down
before the work.**

- **The check is a command and a number or an exit status**, never "it looks right":
  `pytest tests/test_x.py` and its count; a headless run and its exit status; for a
  picture, a pixel difference ("12625 pixels differ, in columns 959..1095"), which can
  go in a commit message and which a model that cannot see the screen can read
  (`tasks/reference/opengl-screenshots-with-readpixels.md`).
- **The first milestone of new work on new tools is the smallest thing that runs with
  them.** It proves the libraries, the build and the run command before any feature
  exists. Before it comes the investigation of which tools to use, which ends in a
  written decision in the task document and may be a commit with no code in it. Work in
  tools already in use needs no such milestone.
- **A milestone need not add a feature.** An extension point, or a refactor that makes
  the next milestone possible, is one when the old program provably runs unchanged, and
  that proof is its check (pictures byte-identical before and after, the same test
  count).
- **Size:** one to three runs of the check, an hour or two of your work. A milestone
  that needs its own decisions from me, or days, is a step task
  (`tasks/reference/task-doc-conventions.md`, "Step tasks").
- **Proportion:** milestones are for a task whose plan has three or more steps that each
  change what runs. A task with fewer has a plan and one work commit. A one-line fix is
  not a task.

### Permission, branch and gate

- **My go-ahead for a task carries the permission to commit its milestones**, in that
  session and later ones, without being told again. Each commit is unsigned
  (`git commit --no-gpg-sign`), on a branch named for the task (or for the batch, when
  several tasks run in order on one branch). Pushing and merging stay mine. Work that is
  not a task I have started is staged and left, as before.
- **The task-add commit comes first and holds the milestone list.** It is the plan a
  reader meets first; later commits that change the list show how the plan changed.
- **Before each milestone commit:** the milestone's own check, run in the project's
  container, and the repository's format gate, every time. The full test gate at every
  milestone when it takes under about five minutes; otherwise lint, types and the nearby
  tests at each, and the full gate at the last milestone and at any milestone that
  touched tested code. Say in the message what was not checked.
- **`make ci-local` runs once, before the merge request.** It takes 26 minutes or more
  in a large project, and a review that adds milestones makes a run started earlier
  worthless: stop it.

### The commit message

```
<area>: <the state, as a sentence about the program>

Milestone N of tasks/<slug>.md.

What works now: …
How to see it: <command>, and what it prints.
Not checked: … (only when something was not)
Next: <milestone N+1 in a few words>.
```

The subject says what the program does now, not what you did ("gl: rectangles under the
curve, as a layer on the 2D grapher", not "add layer code"). The second paragraph is
what `git log --grep 'tasks/<slug>.md'` finds, in order; a trailer (`Task:`,
`Milestone:`) was considered and dropped, because the plain line did the same job and
reads as prose. "How to see it" is a command a reader can paste, with the output that
shows the milestone was reached.

Commits that are not milestones are labeled for what they are:

- `tasks:` for a task document alone: the milestone list, decisions, a change of plan,
  the done-record, the archive move.
- `fix:` for a repair to an earlier milestone, which it names ("fix: milestone 3's
  rectangles were drawn before the grid").
- `refactor:` for a change in no behavior, with how that was checked.

A quick-save between two milestones (a restore point taken mid-change) is allowed and is
folded into the milestone that follows it, so the kept history is milestones and the
labeled commits above.

### When a check does not pass

- **Never start milestone N+1 on a tree where N's check fails,** and never declare a
  milestone reached without having run its check.
- **After two repair attempts that do not make it pass, go back.** Discard the attempt
  to the last milestone commit, by path (`git checkout -- <the attempt's files>`; safe
  because the tree is a milestone commit plus only that attempt), split the milestone in
  two in the task document, and commit that change of plan as `tasks:` with what was
  learned. A smaller step from a working tree beats more changes on a broken one.
- **Take the "before" evidence from the last milestone commit, not from the working
  tree.** A baseline picture or output regenerated after the edit shows the edit as its
  own baseline. Build it from the commit in a temporary `git worktree` (2026-12-31: a
  baseline picture overwritten after the change would have hidden a regression; rebuilt
  from the milestone commit, all nine compared identical).

### The list changes, and says why

- The milestone list is a plan. It changes only in a commit that says why: a milestone
  split, dropped or added.
- **Work I add at review becomes further milestones of the same task,** not a new task
  (2026-12-31: a review of seven milestones asked for a shared selection and formulas on
  the grid; milestones 8 to 11 were added in a `tasks:` commit holding my words).
- **A commit cannot hold its own SHA.** Each entry's `Commit:` is filled in by the next
  commit that touches the task document, and at the latest by the documents milestone.
- **The done-record keeps the list,** as the table of contents of the task's commits. If
  I later squash, every SHA in it rots at once: repoint or drop each at archive or at
  the session-end sweep ("Never cite an artifact you have not verified exists").

### Stopping, resuming and handing off

- **A milestone is a safe place to stop.** Nothing is half done, so the hand-off note
  and the diversion stack entry name the next milestone by number ("milestone 4 of 7 of
  `tasks/<slug>.md`"). That and the task's list were enough to resume across a context
  compaction in the middle of a task.
- **Report a milestone in one line:** reached, the commit, the next one. The detail is
  in the commit message and the task document.
- **Handing a task to a subagent:** the brief points at the task document, which is
  written to be executed cold, and adds only what the document cannot hold: the branch,
  the commit rules (unsigned, by path, never push), how to run the project's container,
  and what to report. The subagent commits at each milestone and keeps a "What was done"
  section in the task document with its measurements and the decisions it took, so that
  its result can be read from the repository and not only from its summary. Tasks that
  share a build directory or a branch run one after another.
- **An investigation task has milestones too,** and they are findings: an inventory, a
  spike that built, a measurement. It ends in a recommendation and numbered questions.
  When every question is answered, the answers are written into it as Decisions, it is
  archived, and follow-on tasks (each with its own milestones) carry the work.
- **A recommendation offered in such a question is checked against the source first.**
  (2026-12-31: you recommended keeping a Lean definition's name after counting what a
  rename would cost; I pointed at the Python source, where the name means a different
  operation. The cost of a change says nothing about whether the present state is
  right.)

### The last milestone: one voice

**The last milestone of every task is the voice rewrite, in its own commit** (William
Emerison Six <billsix@gmail.com>, 2026-12-31: "by the time all of the milestones are
done, I expect that work to be done, for the consistent voice"). It comes after the
documents milestone, which settles what the documents say; this one settles how they
read. The archive move is the only commit after it.

- **The task document** becomes its done-record: one past-tense voice, the
  forward-looking sections folded away, the milestone list kept with its commits
  (`tasks/reference/task-doc-conventions.md`, "The done-record rewrite").
- **Every reference document the task changed** is read through whole, not only the
  lines the task added, and the added text is brought into the voice that document
  already has. Most of these documents speak as me to you ("I", "you"); a few sections
  speak of "the maintainer" and "the agent". Match the document, or the section, you are
  in. Present tense for what is true of the code now, past tense for what was done or
  decided, never a mix of plan, progress and result left over from the stages of the
  work.
- **Its check is a search:** in the text the task added, no words of the other voice
  (`git diff <base> -- tasks/reference | grep '^+' | grep -ci 'the maintainer\|the agent'`
  prints 0 for a first-person document), and the format gate.
- **The commit changes no rule and no code,** so a reader can skip it and a reviewer can
  see that only wording moved. Say how many passages changed.
- **An older inconsistency found on the way** (a section that was already in the other
  voice) is fixed when it is a few lines, and reported when it is a whole section: a
  rewrite of text the task did not touch is not this task's to make without my word.

This was added after a task that wrote two reference sections in the third person into
first-person documents, archived, and only then was asked about it; the fix was a commit
after the archive move, and the task had to come back out of the archive.

### Two real histories

github.com/billsix/geometricalgebra, `master`:

- **Kept steps.** Commits `d1b4cf34` to `f77c1205` are
  `tasks/archive/2026/12/31/integral-approximation-grapher.md`, done this way before the
  rule was written down. `git log --oneline` reads as the plan carried out:

  ```
  tasks: integral-approximation grapher gets its milestones
  grapher2d: a caller's layer can draw on top of the plot
  gl: the rectangle approximation's numbers, with no window
  gl: rectangles under the curve, as a layer on the 2D grapher
  gl: the integral layer's window: controls, a row per rectangle, the sum
  gl: clicking a row of the table picks out its rectangle
  docs: the layer hook and the integral approximation
  ```

  Milestone 3's body, shortened: "What works now: `integral_approximation.layer()` is a
  `grapher2d.Layer` that draws the rectangle approximation … How to see it, under Xvfb
  in the container:
  `python $P shot plain.png plain; python $P shot layer.png layer; python $P diff plain.png layer.png`
  prints '12625 pixels differ, in columns 959..1095 and rows 417..540 of a 1920x1080
  picture' … Next: the ImGui window with the controls, the table of terms and the sum."
  The double-integral task that followed
  (`tasks/archive/2026/12/31/double-integral-grapher.md`) ran to eleven milestones, four
  of them added at review.

- **Squashed.** The Hestenes and Sobczyk bibliography work is four commits, three of
  which begin `tasks:`. A reader learns that the work happened and where its record is;
  nothing says in what order the parts were built or what was checked.

What the first 14 milestone commits of those two tasks showed (seven each, before the
review added four): the definition held for every one, including four that added no
feature; each took one to three container runs; lint, types and the nearby tests took
about a minute per milestone, and the non-slow suite (2 min 13 s) ran at the documents
milestones.

### When I ask for a squash

Milestone commits are kept, so no squash is part of the normal flow. I may still ask for
one ("squash the history"); don't rewrite history that is already pushed or shared
without my saying so. **Keep a one-shot script's raw output in its own commit**, apart
from the corrections that follow it: folded together, the commit no longer shows what
the script did (`tasks/reference/codegen-conventions.md`, "After a script writes code").

Mechanics — the container has **no interactive editor, so a literal `git rebase -i`
won't run**; do the equivalent non-interactively:

- **Back up first:** make a `backup` branch at the current tip before rewriting and
  never touch it — it's the undo (`git reset --hard backup` restores everything).
- **Reconstruct deterministically** on a temp branch off the base:
  `git cherry-pick -n <parent>..<end>` collapses a run of commits into one staged change
  → `git commit --no-gpg-sign -F msg`; a plain `git cherry-pick --no-gpg-sign <sha>`
  keeps a single commit as-is. Replaying in the original order mirrors the old history,
  so there are no conflicts. **Caveat: `git cherry-pick` has no `-q` flag** — passing it
  dumps usage and, under `set -e`, aborts the script mid-run; use `--no-edit`/`-n`, not
  `-q`. (Driving `git rebase -i` via `GIT_SEQUENCE_EDITOR`/`GIT_EDITOR` scripts also
  works, but the cherry-pick rebuild is easier to verify.)
- **Verify before moving the real branch:** the rewrite must change *history only, never
  content* — confirm `git diff <rebuilt> <backup>` is **empty** (byte-identical tree)
  before you `reset --hard` the real branch onto the rebuilt one. If it differs, stop;
  something got dropped.

**Before a squash, harvest the commit history into the task doc.** When I say I'm going
to squash, first walk **every commit in the unpushed range** (`<upstream>..HEAD` — find
`<upstream>` from the remote-tracked branch, `git rev-parse --abbrev-ref @{u}`), reading
the **task-doc AND code diffs** at each. Then update the task doc so it records, **in
chronological order, every decision we made and why** — what changed and why, what we
rejected and why, what each step discovered. Only then squash. The reason: the squash
collapses the per-commit trail, so after it the **archived task doc is the only record
of the reasoning** — it has to carry the full play-by-play *before* the granular history
is flattened. Do this as part of the squash, unprompted (like staging). For a repo with
a `CHANGELOG.md`, the harvest also reconciles `[Unreleased]` against everything since
the last tag (see "The changelog"). (Harvesting durable knowledge into a *reference* doc
still happens separately, at archive time.) **Normalize tense and voice into ONE
coherent story — this applies to task docs AND reference docs.** A doc accreted across
many commits carries mixed tenses written at different stages — future ("will extract
X"), present ("extracting X"), past ("extracted X") — and left as-is it reads as an
archaeological pile of appended notes, not a document. Whenever you harvest before a
squash, and whenever you finalize or substantially update a task or reference doc,
**rewrite it so it reads in one consistent tense** — past/perfective for completed work
("extracted X", "rejected Y because…"; present only for what is still true of the code
now) — a single coherent retrospective in one voice, not the accumulation of its own
edit history. The reader wants the story, not the sediment. **For a task doc
specifically, this rewrite is the done-record rewrite done at ARCHIVE time** — a
completion step, not squash-only (`task-doc-conventions.md` §"Archiving a completed
task"); it ships in the work commit, so the archive rename moves an already-clean doc
and a scaffolded doc never reaches the archive. A squash is one occasion that *also*
triggers it.

**Harvest from git, NOT from session memory — and include the STAGED/UNSTAGED work, not
just the commits.** (Learned 2026-09-26, folding a real slip into the rule.) Reconstruct
the play-by-play from `git`, not from what you remember doing this session: conversation
context is **lossy once it has been summarized** and cannot be re-derived, so a
memory-sourced record is both incomplete and unverifiable — read the artifacts even when
you think you remember. Read `git log <upstream>..HEAD` (the commits) **and**
`git diff <upstream>..HEAD` (their combined surface). **Crucial gotcha:
`<upstream>..HEAD` is commits ONLY.** When part of the work is already committed but the
rest is still staged — e.g. I committed some of it mid-session and you staged the
remainder — `git log`/`git diff <upstream>..HEAD` **silently omits the staged/unstaged
half**, so also read `git diff --cached` (staged) and `git diff` (unstaged) and fold all
three sources into the record. **Decide whether the task is actually *done* from those
same artifacts** — the diff, the passing gate output, and the sibling-task boundaries —
not from a recollection that you finished it (a sibling task can look done from memory
while its real scope is untouched).

## Run the format gate before every commit you make

(William Emerison Six <billsix@gmail.com>, 2026-12-01.) Whenever you commit (only when
I've authorized it), run the gate the repository's CI format job runs first:
`make format`, or the steps `make check-format` runs, on the tree you are about to
commit. Commit what it rewrote together with the work it belongs to, and commit only
when it is clean.

- **A new file must be seen by the gate.** A tool that takes its files from
  `git ls-files` skips one that is not added yet, and passes. `format-markdown.sh` lists
  new files too (since 2026-12-24); for any other gate, `git add` the file first, or
  list with `git ls-files -co --exclude-standard`.
- **A rewrite outside your work means the baseline was red.** A whole-tree formatter on
  a red baseline rewrites files you never touched; commit those separately with an
  honest message, or report them, never folded into your work commit. Where a full
  `make format` would sweep a red tree, run the formatter on your changed files only and
  say so.
- **Before asking me to merge, run every CI job, not only the format job:
  `make ci-local`** (next section). CI builds its image on every push, so it runs
  today's version of every tool the image does not pin; an image built days ago runs
  older ones and can pass what CI fails.
- **An unpinned gate tool is a finding.** A formatter, linter or type checker installed
  from a distro package (dnf) or without a version in `constraints.txt` will drift; say
  so and propose pinning it in the venv (see the python-coding-standard doc, "Pin direct
  dependencies").

Incident: geometricalgebra's CI format job failed on three pushes because Fedora's
unpinned `ty` renamed a rule, while the older local image passed; record:
github.com/billsix/geometricalgebra
`tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`. `make format` in the
maintainer's 4-day-old image (ty 0.0.99) was clean; CI's fresh image had ty 0.0.107,
which warns on every `# ty: ignore[invalid-method-override]` (renamed
`incompatible-method-override`).

## Run every CI job locally before asking to merge: `make ci-local`

(William Emerison Six <billsix@gmail.com>, 2026-12-01.) Before asking me to merge, run
`make ci-local` in each repo the branch touches that has CI, and put its summary in the
request. The target is local only; no workflow calls it.

- **What it runs.** The project's CI files are thin wrappers over the Makefile, so the
  local gate is the same `make` lines. `tools/ci_local.py` (a shared tool that projects
  copy; canonical in github.com/billsix/runClaudeInContainer `shared-tools/ci_local.py`)
  reads `.github/workflows/*.yml` and `.gitlab-ci.yml` each time it runs and runs every
  step whose command is all `make` lines, in the step's `working-directory`, with
  `CI=true` and `bash -e`. A job added to a workflow is run the next time, so there is
  no target list to keep in step with the CI files.

- **Fresh images.** It sets `NO_CACHE=1`, the Makefiles' own switch, and
  `BUILDAH_LAYERS=false`, which podman reads, so every image the targets build skips the
  layer cache, the way a runner builds. `make ci-local CACHED=1` reuses the cache for a
  quick rerun; it is not the merge gate.

- **Images it replaced.** After each step it removes the images the run itself built
  that have since lost their name, so that a run does not fill the store. It never
  removes an image that was there before the run, even one whose name the run took, nor
  one a container uses; with `--cached` it removes none. Podman only.

- **What it does not run, and says so.** A step that is not a `make` command (`apt-get`,
  `cmake`), uses a workflow expression (`${{ matrix.book }}`), has an `if:` that is
  false on Linux or that it cannot evaluate, or runs in another shell; a job on Windows
  or macOS only; a job that mentions `secrets.` (it logs in, publishes or deploys); and
  what the Makefile names with `--skip FILE[:JOB]=REASON`. The merge request lists those
  as unverified locally.

- **Every job runs; the summary is the report.** Within a job the first failure ends it,
  as on a runner; the other jobs still run. One line per job (`PASS`, `FAIL`, `NOT RUN`,
  `SKIPPED`), the not-run steps, and the log directory. Exit 1 if any job failed.

- **It is slow by design.** It builds an image per job, as CI does (geometricalgebra's
  suite alone runs ~35 min on a runner). Run it once per batch, before the merge
  request; the per-commit gate stays `make format`.

- **A project may shorten the run in its own Makefile, by what the branch changes.** The
  gate exists so a change meets a freshly built image and every job's own command (the
  incident above was a type checker's version, not a test). Two cuts keep that, and both
  are made in the project's `ci-local` target with the tool's `--skip FILE:JOB=REASON`;
  the tool is not changed:

  - **A fast stand-in for one slow job.** Where a job is long because of tests the
    change usually cannot affect, the target skips it and runs the faster target itself,
    built the same way, with its own PASS or FAIL line. CI keeps running the real job on
    every push.
  - **A job left out when its inputs did not change**, for a job CI itself runs rarely
    (on tags).

  The target decides from `git diff` against the base branch plus the working tree, over
  path lists kept in the Makefile; `FULL=1` runs everything, and so does a base it
  cannot read. The summary and the merge request say what ran and what was left out.
  First use, 2026-12-19: github.com/billsix/geometricalgebra runs `make test` (about 2
  min) for `make test-full` (about 32) unless the code the slow tests exercise changed,
  and leaves its Lean job out (15 to 28 min) unless `proofs/` or an image input changed:
  26 min measured, against 97 for a full run the same day. Record: its
  `tasks/archive/2026/12/19/ci-local-runs-the-fast-suite.md`. The other options weighed:
  `tasks/ci-local-takes-an-hour-options.md`.

- **The target**, after the project's other gates in its `Makefile`:

  ```make
  .PHONY: ci-local
  ci-local: ## (local only) Run every CI job's make commands, images built fresh (CACHED=1 reuses the cache)
  	python3 tools/ci_local.py $(if $(filter 1,$(CACHED)),--cached) --skip release.yml='publishes a release on a tag'
  ```

  `--skip` only where a job must not run here and the tool would not already leave it
  out; give the reason. `python3 tools/ci_local.py --list` prints the plan without
  running anything. It needs PyYAML (`python3-pyyaml`).

- **A red job: read its step log before touching code.** The tool prints the last 30
  lines and the log path. Two kinds of red came up in the first rollout (2026-12-01),
  and only one was the code's fault:

  - **An unpinned gate tool drifted.** impo's `type-check` failed because Fedora's `ty`
    0.0.107 renamed the rule for `from lxml import etree` (`import-not-found` to
    `missing-module-member`). CI would have failed the same way on its next push. Fix
    the code, and propose pinning the tool.
  - **A download in the image build failed.** hanoi's rust image failed at the Deno
    download with HTTP 618 from GitHub's release-asset CDN, which answers that now and
    then (one fetch in twenty, probed). A build-time `curl` of a GitHub release asset
    takes `--retry 5 --retry-all-errors`: plain `--retry` covers only 408, 429 and 5xx.
    Rerun just the red jobs with `python3 tools/ci_local.py --only FILE:JOB`, fresh as
    before.

- **A pass is evidence, not proof.** `ci-local` builds the same Dockerfile on this
  machine; it does not run the bytes CI runs. Anything that depends on the build host
  can differ: directory order on the filesystem, the podman version (5.7.0 on
  `ubuntu-latest`, Ubuntu 26.04, against Fedora's here), the kernel. On 2026-12-04 four
  repos passed `ci-local` and failed CI because two installed mdformat plugins shared
  one name and the filesystem picked a different winner (`soft-line-length.md`, "One
  `tables` plugin"). When CI fails and `ci-local` passes, look for what depends on the
  build host's order or version, reproduce it by forcing the other outcome in a
  throwaway container, and remove the ambiguity.

- **Where it does not fit.** A fork whose CI belongs to its upstream (McNopperOpenGL's
  three-OS CMake matrix, whitakers-words' apt-get + `make`) gets no `ci-local` target,
  so its build files stay mergeable with upstream; there, run what the Linux job runs by
  hand and say what you ran.

Why a tool that reads the CI files instead of a Makefile list checked against them: the
maintainer proposed a target whose prerequisites are the CI targets, with a check on
every workflow change; reading the workflows directly gives the same target with nothing
to fall out of step. Record: github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/01/run-ci-jobs-locally-before-merge.md`.

## The authorized-batch workflow, end to end (unsigned commits → branch → per-task loop → merge)

When I hand you a task — or a **list of tasks** — and tell you to do it (typically
because I'm away and you must decide things yourself), run this whole sequence
unattended, logging the decisions as you go. The go-ahead is the permission to commit
("Milestone commits", above). It wraps the staging, milestone-commit, task-lifecycle,
and session-sweep rules into one choreography (William Emerison Six <billsix@gmail.com>,
2026-10-29):

1. **Every commit you make is unsigned, by a flag on that command:
   `git commit --no-gpg-sign`.** Never change the configuration: no
   `git config commit.gpgsign false`, in any scope, and so nothing to restore
   afterwards. A gpg signature means **I made the commit myself**, so an agent's commit
   must never carry one, and a setting left off by a session that died would make my own
   next commit unsigned. **However I word it ("turn gpg signing off temporarily",
   "commit unsigned", "gpg off"), this is what I mean** (William Emerison Six
   <billsix@gmail.com>, 2026-11-30). `cherry-pick`, `merge`, `revert`, `rebase` and `am`
   take `--no-gpg-sign` too; for anything else that creates a commit,
   `git -c commit.gpgsign=false <command>`. This holds for every commit an agent makes,
   in a batch or not. Check with `git log --format='%h %G? %s' <base>..HEAD`: your
   commits show `N`.
2. **Make one branch for the batch**, off the branch I was on, named for the work — the
   task's slug is a fine name: `git checkout -b <slug>`. Every commit in the batch lands
   here; I merge it when I'm back (step 6). If I was already on a non-default working
   branch, branch off that one.
3. **For each task** (in the order you judge best — easy-wins-first, or the order I
   gave), run the task lifecycle with its question and cleanup beats, committing at
   each:
   - **task-add:** scaffold the task doc (`proposed`), with its milestone list when it
     has three or more steps, and commit it (`tasks: add <slug>`).
   - **open questions:** raise them inline AND as a closing numbered list, then **wait**
     — an open question blocks implementation. When I answer, **write the decisions into
     the task doc** and commit that. **Answers in bulk get one commit:** when one
     message of mine answers the questions of several tasks (I often answer a whole
     batch at once, then leave you to work through it), write every answered task's
     decisions into its doc as the batch's first step, and commit them together, **one
     commit per repository** (`tasks: record decisions for <slug>, <slug>`), before
     implementing any of them. Don't record each task's decisions on its own just before
     its work starts: that scatters one answer across the history, between other tasks'
     work commits. Only this step is merged; each task's implementation, done-record and
     archive commits stay its own. A task added later in the batch (a request I make
     partway through) still gets its own task-add commit, with its decisions in it if I
     have already settled them (William Emerison Six <billsix@gmail.com>, 2026-12-08;
     the batch that prompted this recorded the decisions of two
     Programming3DComputerGraphics tasks in two commits, the second only after the first
     task was archived).
   - **implement:** do the work, reaching the task's milestones in order and committing
     at each ("Milestone commits", above), so a multi-step task is several commits, each
     a working state.
   - **done-record rewrite:** rewrite the task doc into a lean done-record — harvest the
     commit history and normalize it, and any reference docs you touched, into one
     consistent past-tense voice (the completion rewrite; done whether or not a squash
     follows — see the squash section above and `task-doc-conventions.md`), and update
     the project's other open tasks the work changed ("Reconcile the other open tasks"
     there); commit.
   - **archive:** `git mv` the task into `tasks/archive/<YYYY>/<MM>/<DD>/` (and `git rm`
     one-shot scripts); commit — the archive is its own commit, after the work.
4. **Repeat step 3** for every task I asked for.
5. **Session-end sweep, once** (after all the tasks): reconcile the always-read docs
   (CLAUDE.md, reference docs, README, `CHANGELOG` `[Unreleased]`) against everything
   the batch changed, run the project's format/type-check gate and fix what it reports;
   commit whatever the sweep changed.
6. **Ask me to merge** the branch into whatever branch I was working on, and **stop**.
   The request starts with "Ready to merge now", or with what it waits for
   (`tasks/reference/communication-conventions.md`, "The condition comes before the
   action"). I do the merge and the push; you never do (per "Git: I commit, you don't").

**I may merge partway through.** In a long batch I often merge and push a branch as soon
as its work commit is in, then delete the branch. So **check `git branch --show-current`
before every commit**: if the task's branch has been merged and I've switched back to
`master`, put the remaining commits (the done-record, the archive) on a **new** branch
off the updated `master` (`archive-<slug>` is a fine name) and ask me to merge that one;
never commit them onto `master`. If you do commit onto `master` by mistake, move them
without a hard reset: `git switch -c <new-branch>` then
`git branch -f master origin/master`. To verify my merges once the branch names are
gone, test the commits: `git merge-base --is-ancestor <sha> master`. (2026-11-08: the
done-record and archive commits landed on spimulator's `master` after I had merged its
branch; moved as above.)

**When the gate is slow (an image rebuild, a long Lean build), defer it** (William
Emerison Six <billsix@gmail.com>, 2026-11-09): commit each task's work by path with
"gate pending" in the message, keep the tasks' files separate so each commit stays one
unit, run every gate once, fix what fails, and only then write each task's done-record
(stating its gate result) and archive it. The per-task commit boundaries survive; only
the gate runs once instead of per task.

**Build every image yourself during a batch, nested, however large** (William Emerison
Six <billsix@gmail.com>, 2026-11-15). Outside a batch, the agent asks the maintainer to
rebuild the sandbox image on the host only when the shell warns of no native overlay
diff, because nested layer commits are then slow (`nested-run-and-gates.md`, "Storage
speed"). In a batch nobody is there to answer, so the agent builds nested regardless,
notes the build in the task doc, and checks `pgrep -fa "podman build"` before retrying a
build that seems stuck.

Each commit gets a clear, specific message — they are the play-by-play I read. The
done-record *rewrite* of the docs (step 3) happens every batch, at archive time,
regardless of whether a squash follows; milestone commits are kept, and a squash happens
only when I ask for one. The stage-only default still governs work I did not start as a
task.
