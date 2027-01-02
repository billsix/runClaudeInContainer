# An option to build an image without the cache

**Status:** proposed, needs go-ahead

**Priority:** 4

**Difficulty:** 3

**Created:** 2027-01-02 (William Emerison Six <billsix@gmail.com>)

**Depends on:** `tasks/shell-and-launchers-never-build-the-image.md`. Done first, this
would make every runCrush launch, and every `make format` in both sandboxes, build the
whole image.

## BLUF

Every project's Makefile gets one switch, `NO_CACHE=1`, that builds its image from the
start and not from saved layers. It is on by default in runClaude and runCrush and off
everywhere else. Done means both sandboxes have it, the Makefile contract describes it,
and the other projects have their own task (`tasks/image-build-rules-fan-out.md`).

## Context (read 2027-01-02)

- **The flag is `--no-cache` in both podman and docker.**
- **Why it matters for the sandboxes:** a cached step does not run again, so an image
  built today can hold the Claude Code or the packages of weeks ago. Today the only way
  round that is to edit the `Dockerfile` so that the step counts as changed.
- **`make ci-local` already avoids the cache** its own way: `shared-tools/ci_local.py`
  sets `BUILDAH_LAYERS=false`, which only podman reads, and `--cached` turns that off.
- **What `--no-cache` does not do:**
  - It does not fetch a newer base image. `--pull=newer` does (docker spells it
    `--pull`).
  - It does not empty the download caches that `RUN --mount=type=cache` keeps (dnf's,
    for one). Packages are still resolved again, and only the downloads are saved.
- **The cost:** every `make image` in a sandbox takes as long as a first build.
- The build lines are `image:` in runClaude's `Makefile` and runCrush's
  `client/Makefile`.

## The shape proposed

```make
# 1 = build every step again, 0 = use saved layers.
NO_CACHE ?= 0
NO_CACHE_FLAG = $(if $(filter 1,$(NO_CACHE)),--no-cache)

image:
	$(CONTAINER_CMD) build $(NO_CACHE_FLAG) -t $(CONTAINER_NAME) .
```

Both sandboxes have `NO_CACHE ?= 1`, so `make image NO_CACHE=0` is the quick build
there.

## Milestones

1. Both sandboxes have the switch, on by default. Check: `make -n image` prints
   `--no-cache`, and with `NO_CACHE=0` it does not.
2. `ci_local.py` uses the switch. Check: its own test, and a run that reports no cached
   step.
3. The contract and the reference documents.
4. The voice rewrite.

## Open questions

1. Should `NO_CACHE=1` also fetch a newer base image? Recommended: yes, because "from
   scratch" on an old base is only half of it.
2. Should `ci_local.py` pass `NO_CACHE=1` to each `make` in place of
   `BUILDAH_LAYERS=false`? Recommended: both, until every project has the switch. A
   Makefile without it ignores the variable.
