# `make ci-local` removes each image it replaces

**Status:** approved (William Emerison Six <billsix@gmail.com>, 2027-01-02), not
started: it waits for the maintainer's word

**Priority:** 3

**Difficulty:** 3

**Created:** 2027-01-02 (William Emerison Six <billsix@gmail.com>)

## BLUF

`shared-tools/ci_local.py` builds an image for each job without the layer cache, and
each build leaves the image it replaced in the store without a name. Remove that image
once the next one has its name. Done means a run leaves no unnamed image that was not
there before it, and removes nothing it did not build.

## Context (read first)

- `shared-tools/ci_local.py`: `run_job` runs each `make` line of the CI files.
- **Measured 2027-01-02:** the sandbox's store held 82 GB of layers, 11 GB of them in
  named images. geometricalgebra's run builds six images; its lean ones are about 4 GB
  each.
- **Why now:** with the store in RAM at 40 GB
  (`tasks/example-launch-uses-the-ram-store.md`), the leftovers would fill it.
- `tasks/ci-local-takes-an-hour-options.md`, option A (build once, then reuse) would
  leave fewer images to remove. It is parked.
- The tool is vendored: runCrushInContainer holds a mirror, and projects have copies
  (`python3 tools/check_shared_tools.py --copies ..`).

## Plan

1. Before each `make` line, note the unnamed images in the store. After it, remove only
   the ones that are new, or that lost their name during the run.
2. Not `podman image prune`: it would also remove unnamed images the user or another
   session left there. The tool also runs on the host, where the store holds the user's
   own images.
3. An image still used by a container stays, and the summary names it. A failed removal
   never fails the run.
4. Check: a small project with two jobs. After the run the count of unnamed images is
   what it was before, and one put there beforehand is still there.
5. Mirror it in runCrushInContainer. Each project's copy is updated when that project
   next needs it; geometricalgebra's first.
