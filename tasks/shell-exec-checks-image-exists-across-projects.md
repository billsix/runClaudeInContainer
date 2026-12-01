# `make shell-exec` checks that the image exists, and never builds it, in every project

**Status:** ready — go-ahead given (William Emerison Six <billsix@gmail.com>, 2026-12-01), in the overnight batch on branch `overnight-2026-12-01`; not started
**Priority:** 5 (no deadline; each project works as it is)
**Difficulty:** 4 (a few lines per Makefile, but 47 Makefiles in 20 repositories on the current machine, 20 of them one near-identical Makefile per language in billsEmacsConfigs)
**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "go with b, and make a task in runClaudeInContainer to do that to all of my projects that exist in /mnt/sda1/git/ that don't do it that way")
**Source:** `tasks/harvest-epix-mirror-batch-lessons-into-coding-standards.md`, item 21 and decision 5
**Re-surveyed:** 2026-12-01 on the maintainer's other machine, where the checkouts are in `/mnt/sda1/`, not `/mnt/sda1/git/` (William Emerison Six <billsix@gmail.com>: "we are on a different machine now … update the task to everything in /mnt/sda1/ that seems reasonable"); see "What the survey found".
**Related:** `tasks/standardize-project-container-template.md` (the wider template standard; this task is one item of it, split out because the maintainer asked for it on its own)

## BLUF

The fleet rule is changing: a `make` target that runs something in a project's image tests that the
image exists and tells the user to run `make image`; it does not have `image` as a prerequisite. This
task applies that to the `shell-exec` target, and to `update-pins` where it has the prerequisite, of every
project checked out beside this repository. Done = the survey script reports no `shell-exec` with an
`image` prerequisite and no `shell-exec` without the check, each changed project's gate passes, and
the shared doc `tasks/reference/shell-exec-and-container-template.md` states the new rule.

## Context

**Why.** A prerequisite on `image` runs `podman build` on every use. Where the image holds only tools
that is a cached no-op on the host, but nested in the sandbox the cache can miss and the whole build
re-runs, and where the `Dockerfile` copies the working tree (`COPY . /<project>`) it re-bakes whatever
the tree holds. In github.com/billsix/epix-mirror a proof that had deliberately broken the library ran
`make shell-exec` and so installed the broken library into the image (2026-11-30; that repository's
`tasks/archive/2026/11/30/container-jupyter-on-localhost-and-shell-exec-without-rebuild.md`, on
`master` once the branch `review-follow-ups-2` is merged).

**The rule it replaces.** `tasks/reference/shell-exec-and-container-template.md`, "The design", "Prereq
rule": "`shell-exec` depends on `image`, never `format`". The second half stays: a runner must not
reformat the source. The maintainer chose the new first half on 2026-12-01 over keeping the old rule
with an exception for images that bake the working tree.

**The pattern to copy** is epix-mirror's `Makefile` (variable names differ per project; use each
project's own):

```make
# First line of a target that runs in the image and must not build it: say what to run
# when the image is absent.
REQUIRE_IMAGE = @$(CONTAINER_CMD) image exists $(CONTAINER_NAME) || \
	{ echo "no '$(CONTAINER_NAME)' image: run 'make image' first"; exit 2; }

shell-exec: ## Run a script/command in the shell env (no TTY): make shell-exec SCRIPT=path | CMD='...'
	$(REQUIRE_IMAGE)
	…
```

github.com/billsix/towersofhanoi `android/Makefile` (the `hanoi` checkout) already has an equivalent
one-line check (exit status 1, message on stderr) on another target, and still gives `shell-exec` the
prerequisite. The spelling for the fleet is fixed in
`tasks/reference/shell-exec-and-container-template.md`, "Prereq rule": exit status 2, the usage guard
ahead of the image check. epix-mirror has the two lines in the other order; swap them there as part
of this task.

**Each project is its own repository** with its own `CLAUDE.md`, gate and staging. Read the project's
`CLAUDE.md` before editing its Makefile. Stage per repository, by path. A directory name under the
projects directory is not always the repository's name (`hanoi` is towersofhanoi, `gltron` is
gltron-mirror): the mapping is in the personal overlay, github.com/billsix/dotfiles
`.ai-coding-conventions.personal.md`.

**The survey.** `tasks/adhoc/shell-exec-checks-image-exists-across-projects/discover.sh` prints one
line per Makefile: whether it defines `shell-exec`, how many `image exists` tests it has, and every
target with an `image` prerequisite. It searches the directory that holds this repository by default
(three levels deep), so it follows the checkouts to whichever machine runs it. Two snapshots, both
2026-12-01: `data/survey-2026-12-01.txt` (the first machine, 28 Makefiles) and
`data/survey-2026-12-01-mnt-sda1.txt` (the current machine, `/mnt/sda1/`, 67 Makefiles after the maintainer pulled hanoi), both under
`tasks/adhoc/shell-exec-checks-image-exists-across-projects/`. Re-run the script before starting.

## What the survey found (2026-12-01, `/mnt/sda1/`)

Paths are relative to `/mnt/sda1/`. A repository is in scope when one of its remotes is the maintainer's
(`github.com/billsix/` or the Pi box) and it is maintained; the first machine's list was replaced, not
merged, since this machine has a different set of checkouts.

**`shell-exec` has the `image` prerequisite (40 Makefiles, 17 repositories):** `CodeTheClassics/Makefile`,
`Craft/Makefile`, `OpenGLSuperBibleV4Code/Makefile`, `apue/Makefile`, `buildLineageOS/Makefile`,
`duckgamevst/Makefile`, `essentialsOfProgrammingLanguages2ndEdition/Makefile`, `geometricalgebra/Makefile`,
`gltron/Makefile`, `graphicalcontainer/Makefile`, `hanoi/Makefile`, `hanoi/android/Makefile` (it already has an `image exists` check on another target, see Context), `hanoi/cpp/Makefile`, `hanoi/python/Makefile`,
`hanoi/rust/Makefile`, `methodfinder/Makefile`, `runClaudeInContainer/Makefile` (this repository),
`smc/Makefile`, `spimulator/Makefile`, `texExpToPng/Makefile`, and the 20 per-language Makefiles of
`billsEmacsConfigs/` (`bash`, `c`, `cpp`, `csharp`, `go`, `haskell`, `java`, `kotlin`, `ksh`, `nushell`, `ocaml`,
`python`, `racket`, `ruby`, `rust`, `scala`, `swift`, `typescript`, `zig`, `zsh`). The billsEmacsConfigs ones
differ by a line or two, so do one, check it, and apply the same edit to the other 19.

**`shell-exec` exists with neither the prerequisite nor the check (3 Makefiles):**
`Programming3DComputerGraphics/Makefile`, `multivariate-math/Makefile`, `runCrushInContainer/client/Makefile`.
Each needs the check added. Confirm by reading the target: the survey matches text, and a check spelled
another way would not be counted.

**`update-pins` has the prerequisite (4 Makefiles):** `CodeTheClassics`, `OpenGLSuperBibleV4Code`,
`Programming3DComputerGraphics`, `geometricalgebra`. epix-mirror changed this target together with
`shell-exec`, for the same reason.

**Already done:** `epix-mirror/Makefile` (`shell-exec` and `update-pins`); its two lines are still in the
other order (Context).

**Every other target with the prerequisite:** 163 targets in 45 Makefiles of the in-scope repositories,
once `all` is left out (`shell`, `format`, `test`, `type-check`, `docs`, `build`, `run` and the like). These
do not change in this task (decision 1).

**Left out, with the reason:**
- `modelviewprojection/modelviewprojection/Makefile` (github.com/billsix/modelviewprojection): on the first
  machine's list, but the repository is kept unchanged for history and no longer maintained; its successor is
  github.com/billsix/Programming3DComputerGraphics (that repository's `CLAUDE.md`, first paragraph).
- `galgebra/doc/Makefile`: an upstream-only checkout (github.com/pygae/galgebra), read-only.
- `n64/`: its checkouts sit deeper than the survey's three levels and were upstream checkouts with nothing to
  do on the first machine (`n64/Ghostship`); not re-checked here.
- On the first machine but not checked out here: `musl`, `spimulator-examples`.

**No `shell-exec` and no `update-pins` prerequisite, nothing to do:** `Craft/debugBuild`,
`Craft/sanitizeBuild-address`, `Craft/sanitizeBuild-undefined`, `McNopperOpenGL`, `apue/musl`, `buildGZDoom`,
`hanoi/docs`, `hanoi/workbook`, `impo`, `impo/study`, `multivariate-math/proofs`, `openglredbook4.5`,
`openglredbook9examples`, `runCrushInContainer/server`, `sb7code`, `smalltalk`, `smalltalk/superops`,
`smc/smc`, `spimulator/pgu`, `spimulator/tree-sitter`, `whitakers-words`. (`impo/study`, `smalltalk` and
`spimulator/pgu` give other targets the prerequisite, which decision 1 leaves alone.)

## Plan

- [x] Scope decided (decision 1, 2026-12-01).
- [x] Re-run `discover.sh` and save a dated snapshot beside the first (2026-12-01, `/mnt/sda1/`; re-run again
      before starting).
- [x] (2026-12-01, done ahead of the Makefile edits at the maintainer's request; the doc's "Still
      open" list names this task.) Rewrite the "Prereq rule" in `tasks/reference/shell-exec-and-container-template.md`, and the
      "make gotcha" paragraph in the same doc that describes the prerequisite running before the
      empty-invocation guard (with no prerequisite, the guard runs first: put it before the image
      check, so a bare `make shell-exec` prints usage without needing an image).
- [ ] This repository first (`Makefile`, `shell-exec`), as the worked example; `make help`, then a dry
      run (`make -n shell-exec CMD=true` shows no `podman build`).
- [ ] Then one project at a time. For each: read its `CLAUDE.md`; edit the target or targets; check
      three things and record them here: `make -n shell-exec CMD=true` shows no build; with the image
      absent the target exits non-zero and names `make image`; with the image present
      `make shell-exec CMD=true` runs. Run the project's own gate if the Makefile change can affect it.
      Stage that repository's files by path.
- [ ] A project whose `README` or `CLAUDE.md` tells the reader that `make shell-exec` builds the image
      gets that sentence corrected in the same staging.
- [ ] The second and third copies: github.com/billsix/runCrushInContainer holds no copy of
      `shell-exec-and-container-template.md` (checked 2026-12-01), so only its `client/Makefile`
      changes there.
- [ ] Final check: `discover.sh` shows no `shell-exec(` and no `update-pins(` under `image-prereq`,
      and an `image exists` test in every Makefile that defines `shell-exec`.
- [ ] Done-record; `git rm` the ad-hoc directory in the archive commit, or promote `discover.sh` to
      `tools/` if the template-standard task wants it as a drift check.

## Decisions

1. **Scope: `shell-exec` and `update-pins` only** (William Emerison Six <billsix@gmail.com>, 2026-12-01; the recommendation, accepted).
   `shell-exec` changes in the 14 Makefiles that need it and `update-pins` in the 4 that give it the
   `image` prerequisite, about 18 targets, which is what epix-mirror did. (On the current machine,
   `/mnt/sda1/`, that is 43 `shell-exec` targets and 4 `update-pins`; "What the survey found".) The alternative, every target
   that runs in the image (those 18 plus the other 102: `shell`, `format`, `test`, `docs`, …, leaving
   only `all: image shell` to build), was not chosen for this task: it is six times the edits and
   changes what `make test` does on a fresh checkout in every project. It is recorded as an open item
   in `tasks/standardize-project-container-template.md` for a separate decision.
