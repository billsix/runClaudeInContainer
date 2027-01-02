# Give the shared tools a directory of their own, and a rule that keeps them there

**Status:** in progress — all five questions answered by William Emerison Six
<billsix@gmail.com>, 2027-01-02

**Priority:** 4

**Difficulty:** 4

**Created:** 2026-11-15 (William Emerison Six <billsix@gmail.com>); rewritten 2027-01-02
after he asked again, from a new survey of both sandbox repositories and every project.

**Spans:** this repository and github.com/billsix/runCrushInContainer (its
`tasks/tools-layout-commands-and-shared-sources.md`). The decisions are made here and
applied in both.

## BLUF

Twelve programs that every project shares are stored in `tasks/reference/`, among the
documents. They are there for one reason: it is the directory the sandbox mounts, at
`~/.claude/reference/`. **Recommended: a top-level `shared-tools/` in both repositories,
mounted at `~/.claude/shared-tools/`**, with each tool's banner saying how it is used.
Done means the twelve are there, both sandboxes find them, every document names the new
place, and a check fails when a program is put in `tasks/reference/` again.

## Context: what is there (surveyed 2027-01-02)

**The twelve, in two kinds.** All are byte-identical in the two sandbox repositories.

Seven are **copied** ("vendored") into projects, because a project's own container and
its GitHub checks cannot see the sandbox's files:

| Tool | Copied into |
| -- | -- |
| `ci_local.py` | geometricalgebra, hanoi, impo, OpenGLSuperBibleV4Code, Programming3DComputerGraphics, spimulator, whitakers-words (older) |
| `check_local_annotations.py` | impo, methodfinder, spimulator; and five that differ: McNopperOpenGL, OpenGLSuperBibleV4Code, openglredbook4.5, Programming3DComputerGraphics, sb7code |
| `update_dep_common.sh` | Craft, smc, spimulator |
| `check_sphinx_regions.py` | geometricalgebra, spimulator |
| `c_designated_init_check.py` | gltron, spimulator |
| `c_dispatch_check.py` | spimulator |
| `record_notebook_outputs.py` | none yet (geometricalgebra next) |

Five are **run where they are**, by the agent, from inside any project:
`review_status.py`, `source_coverage.py`, `nest_one_caller.py`,
`add_trailing_commas.py`, `survey_names_and_scope.py`.

A tool can change kind: one run in place can later be copied into a project so that its
gate can use it. So the kind is a property of the tool, and a poor reason for its path.

**What names the present paths** (outside archives, records and ad-hoc data): 56 lines
in 32 files here, 39 in 23 files in runCrushInContainer, and the banner at the top of
each copy, in 13 projects. A few projects also name one in their `CLAUDE.md` or
`ruff.toml`. In the two sandboxes: the shared `CLAUDE.md`, three slash commands
(`audit-repo`, `review-status`, `source-coverage`), the coding standards and the
container layout document.

**The list of copies in `CLAUDE.md` is already out of date**: it is kept by hand, and
leaves out four copies: `update_dep_common.sh` in smc and spimulator,
`check_sphinx_regions.py` in geometricalgebra, and `ci_local.py` in
OpenGLSuperBibleV4Code. Nothing reports an old copy.

**What is not in question:**

- `tools/` in each sandbox repository holds programs for that repository itself (the
  launcher check, the Emacs checks). They stay.
- `tasks/reference/opengl-screenshots/` holds six example programs that one document
  explains. They are read with it, and stay beside it.
- `install-mdformat.sh`, `format-markdown.sh` and the Emacs `helm.el` are also kept
  identical across repositories, but each is part of an image's build. They stay.

**Constraints:**

- A container started before the move has only the old mount. The mounts change at the
  next `make shell`, so the move is done in one sitting and the sandboxes relaunched.
- A symbolic link left in `tasks/reference/` does not help: it points outside the
  mounted directory, so it is broken inside the container.
- Never mount a directory over `/usr/local/bin`: it would hide `shfmt`, and `crush` in
  runCrush.
- `Write` drops a script's `+x`; `git mv` keeps it.

## Options: the directory

|  | Name | For | Against |
| -- | -- | -- | -- |
| **1** | `shared-tools/` | says both things; cannot be confused with `tools/` | one more top-level directory |
| **2** | `shared/` | short; the maintainer's example | does not say what is shared; would attract documents |
| **3** | `tools/shared/` | no new top-level directory | the repository's own tools and everyone's tools mixed again, one level down |
| **4** | `shared-tools/copied/` and `shared-tools/run-in-place/` | the path shows the kind | a tool that changes kind moves, and its path is in every copy |
| **5** | `toolbox/` | short, and different from `tools/` | the name has to be explained |

**Recommended: 1**, flat, with the kind in the banner (below).

## Options: showing that a tool is copied into projects

- **K1. A line in the banner, and a table printed from it.** Each tool has
  `Use: copied into projects' tools/` or `Use: run in place`. A command reads those
  lines, looks for the copies in the repositories that are mounted, and prints which are
  identical, old or missing. The hand-kept list in `CLAUDE.md` goes away.
- **K2. Subdirectories** (name option 4).
- **K3. A `README.md` table kept by hand**, as now. It is what went out of date.

**Recommended: K1**, plus a short `shared-tools/README.md` that says what the directory
is for, and nothing about where copies are.

## Options: moving the existing ones

- **M1. Everything at once.** Move, fix all references, and copy the seven again into
  every project for the new banner. About 20 files in 13 projects, one commit in each.
- **M2. The sandboxes now, each project when its tool next changes.** The two sandbox
  repositories are finished in one sitting. A copy's banner names the old path until
  that tool is next edited and copied out. Harmless: the banner names the repository,
  and the file is found by name.
- **M3. Only new tools go to the new directory.** No moving, and two homes for good.

**Recommended: M2**, and the new banner gives the repository and the file name without a
directory ("Canonical: `ci_local.py` in github.com/billsix/runClaudeInContainer"), so
that no later move touches a project.

## Options: keeping new ones in the right place

- **R1. The written rule.** `tasks/reference/` holds documents. One sentence in the
  shared `CLAUDE.md` ("Choosing a script's language" and "Reference documents"), one in
  `reference-doc-conventions.md`, one in `task-doc-conventions.md` where it says how a
  script is promoted: a project's own tool goes to its `tools/`, a shared one to
  `shared-tools/`.
- **R2. A check.** `tools/check_shared_tools.py` fails when a program is in
  `tasks/reference/` outside the example directories, when a file in `shared-tools/` has
  no banner or no `Use:` line, and when the two sandboxes' copies differ. It also prints
  K1's table. `make format` runs the parts that need only this repository.
- **R3. A slash command**, `/new-shared-tool`, that makes the file with its banner in
  both repositories.

**Recommended: R1 and R2.** A rule alone was not enough before: this task said in
November that the tools were in the wrong place, and seven more were put there since,
the last one today, by following what was already there. R3 is more than a few tools a
year need.

## How this fits with other open tasks

- `tasks/sandbox-commands-in-tools-bin.md` (this repository) would make
  `review_status.py` a command, `review-status`, on the `PATH`. It was decided when one
  tool was run in place; now five are. With `shared-tools/` mounted, they run as
  `python3 ~/.claude/shared-tools/NAME.py`. See question 5.
- `tasks/check-documents-shared-with-runcrush.md` compares the two `tasks/reference/`
  directories. Its comparison and R2's are the same code: write it once.
- `tasks/coding-standard-checkers-in-python.md` will add more tools. Do this one first.

## Plan (after the answers)

1. Both repositories: `git mv` the twelve to `shared-tools/`, with the new banners and
   the `README.md`; mount it (here beside `./tasks/reference` in
   `CLAUDE_DOTFILES_MOUNT`; in runCrush, beside `REFERENCE_MOUNT` in `client/Makefile`).
2. Every reference, in the order of the list in Context; then
   `tools/check_reference_paths.py`, which should report nothing new.
3. The rule (R1) and the check (R2), and the hand-kept list out of `CLAUDE.md`.
4. **Check:** in a container of each sandbox started after the move, `/review-status`
   and `/source-coverage` run from another repository's root;
   `git grep -nE 'reference/[a-z_]+\.(py|sh)'` finds only archives, records and the
   example directory; the check passes, and fails on a program put in `tasks/reference/`
   on purpose.
5. Relaunching the sandboxes is the maintainer's.

## Decisions

William Emerison Six <billsix@gmail.com>, 2027-01-02, took the recommendation in each of
the five questions:

1. The directory is `shared-tools/`, flat, at the top of both repositories.
2. K1: a `Use:` line in each banner, and a command that prints where the copies are.
3. M2: both sandboxes now, each project's copy when that tool next changes.
4. R1 and R2: the written rule and a check.
5. `tasks/sandbox-commands-in-tools-bin.md` is closed in favor of this task. No command
   goes on the `PATH`.

## Milestones

1. **The twelve tools are in `shared-tools/` in both repositories, and everything that
   names them says so.** Check: `git grep -nE 'reference/[a-z_]+\.(py|sh)'` outside
   archives, records and ad-hoc data finds nothing, and `make -n shell` shows the mount.
2. **A program put in `tasks/reference/` makes a check fail, and one command lists the
   copies in every project.** Check: `tools/check_shared_tools.py` exits 0, and 1 when a
   program is put there on purpose.
3. The done-record and the reference documents read through.
