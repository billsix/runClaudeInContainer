# `make image NO_CACHE=1` builds from scratch

**Done 2027-01-02**, for William Emerison Six <billsix@gmail.com>.

The switch builds every step again, on the newest base image
(`--no-cache --pull=newer`). It is off unless it is given, in both sandboxes. A cached
step does not run again, so without it an image built today can hold the Claude Code or
the packages of weeks ago.

## Milestones

1. Both sandboxes have it: `make -n image` prints no `--no-cache`, and with `NO_CACHE=1`
   it does.
2. `shared-tools/ci_local.py` passes `NO_CACHE=1`, and still sets `BUILDAH_LAYERS=false`
   for a Makefile without the switch. `tools/check_ci_local_images.sh` checks that make
   is told.
3. The contract (github.com/billsix/dotfiles) and
   `tasks/reference/git-workflow-conventions.md` describe it.

No image was built from scratch with it here, so its time is not measured.

## Decisions

1. Off everywhere; only the variable turns it on (William Emerison Six
   <billsix@gmail.com>).
2. It also fetches a newer base image: everything built again on an old base would be
   half of "from scratch".
3. It does not empty the download caches of `RUN --mount=type=cache`. Packages are
   resolved again, and only the downloads are saved.
4. Docker spells the second flag `--pull`. The sandboxes need podman.

The other projects: `tasks/image-build-rules-fan-out.md`. Their copies of `ci_local.py`
are older until each is next updated.
