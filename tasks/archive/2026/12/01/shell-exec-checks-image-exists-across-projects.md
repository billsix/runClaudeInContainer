# `make shell-exec` checks that the image exists, and never builds it, in every project

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01` in each
repository)

**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "go with b, and make
a task in runClaudeInContainer to do that to all of my projects that exist in
/mnt/sda1/git/ that don't do it that way"); re-surveyed the same day on the maintainer's
other machine, where the checkouts are in `/mnt/sda1/` ("update the task to everything
in /mnt/sda1/ that seems reasonable")

**Source:** `tasks/harvest-epix-mirror-batch-lessons-into-coding-standards.md`, item 21
and decision 5

## What was done

The fleet rule (`tasks/reference/shell-exec-and-container-template.md`, "Prereq rule"):
a target that runs in a project's image tests that the image exists and names
`make image` when it does not; it does not have `image` as a prerequisite, which runs
`podman build` on every use and, where the `Dockerfile` copies the working tree,
re-bakes whatever the tree holds. This task applied it to `shell-exec`, and to
`update-pins` where that had the prerequisite, in every maintained project on the second
machine.

**The edit** (`require_image.py`, idempotent; in git history under
`tasks/adhoc/shell-exec-checks-image-exists-across-projects/`): define, just above
`shell-exec`,

```make
REQUIRE_IMAGE = @$(CONTAINER_CMD) image exists $(CONTAINER_NAME) || \
	{ echo "no '$(CONTAINER_NAME)' image: run 'make image' first"; exit 2; }
```

drop `image` from the target's prerequisites, and make `$(REQUIRE_IMAGE)` the line after
the usage guard (the first line of `update-pins`). Every Makefile defines
`CONTAINER_CMD` and `CONTAINER_NAME`, so one spelling fits all.

**Where** (each committed on `overnight-2026-12-01` in its own repository, by its GitHub
name):

- `shell-exec` had the `image` prerequisite (40 Makefiles, 17 repositories):
  CodeTheClassics, Craft, OpenGLSuperbibleV4Code, apue, billsEmacsConfigs (20
  per-language Makefiles), buildLineageOS (its `check-src` prerequisite stays),
  duckgamevst, essentialsOfProgrammingLanguages2ndEdition, geometricalgebra,
  gltron-mirror, graphicalcontainer, towersofhanoi (`Makefile`, `cpp/`, `python/`,
  `rust/`), methodfinder, this repository (the worked example, committed first), smc,
  spimulator, tex-expression-to-png.
- `shell-exec` had neither (3): Programming3DComputerGraphics, multivariate-math,
  runCrushInContainer `client/`.
- `update-pins` had the prerequisite (4): CodeTheClassics, OpenGLSuperbibleV4Code,
  geometricalgebra, Programming3DComputerGraphics.
- epix-mirror already had the check, ahead of the usage guard; its two lines were
  swapped, so a bare `make shell-exec` prints usage whether or not an image exists.
- towersofhanoi `android/Makefile` already checked through its own `image-exists` target
  (the survey matched it only because that target's name contains `image`); left as it
  is.

**Checks, every Makefile:** `make -n shell-exec CMD=true` (and `make -n update-pins`)
shows no `podman build`; `make shell-exec CMD=true CONTAINER_NAME=no-such-image-xyz`
exits 2 with the message (buildLineageOS needs `AOSP_SRC` set first, its own guard); and
in the 21 repositories whose image exists here, `make shell-exec CMD=true` ran and
exited 0 (billsEmacsConfigs' and graphicalcontainer's images are not built on this
machine). The final survey shows no `shell-exec(` or `update-pins(` with the
prerequisite except the two noted below. The Makefile change touches nothing a format
gate reads. No `README` or `CLAUDE.md` said that `shell-exec` builds the image.

**Left out, with the reason:** github.com/billsix/modelviewprojection (kept unchanged
for history; its successor is Programming3DComputerGraphics), galgebra (an upstream-only
checkout), the `n64/` checkouts (deeper than the survey, and upstream on the first
machine). `musl` and `spimulator-examples`, on the first machine's list, are not checked
out here.

**Noticed, not changed:** every billsEmacsConfigs Makefile names its image
`texexptopng-<language>` (`texexptopng-bash`, …), which looks copied from
tex-expression-to-png's Makefile; a rename changes every image's tag, so it is the
maintainer's call. And this repository's `shell-exec` prints
`please use unshare with rootless` when its nested-store cleanup runs after the command,
unrelated to this change.

## Decisions

1. **Scope: `shell-exec` and `update-pins` only** (William Emerison Six
   <billsix@gmail.com>, 2026-12-01; the recommendation, accepted). The same change for
   every other in-image target (163 targets in 45 Makefiles on the second machine) is an
   open item in `tasks/standardize-project-container-template.md`.
