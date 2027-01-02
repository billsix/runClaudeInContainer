# An option to build an image without the cache

**Status:** in progress; approved (William Emerison Six <billsix@gmail.com>, 2027-01-02)

**Priority:** 4

**Difficulty:** 3

**Created:** 2027-01-02 (William Emerison Six <billsix@gmail.com>)

**Related:** `tasks/shell-and-launchers-never-build-the-image.md`. Either can be done
first.

## BLUF

Every project's Makefile gets one switch, `NO_CACHE=1`, that builds its image from the
start and not from saved layers. **It is off unless it is given, in every project, the
two sandboxes included.** Done means both sandboxes have it, `make ci-local` uses it,
the Makefile contract describes it, and the other projects have their own task
(`tasks/image-build-rules-fan-out.md`).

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
- **The cost:** a build with the switch takes as long as a first build.
- The build lines are `image:` in runClaude's `Makefile` and runCrush's
  `client/Makefile`.

## The shape proposed

```make
# make image NO_CACHE=1 builds every step again, on the newest base image.
NO_CACHE ?= 0
NO_CACHE_FLAGS = $(if $(filter 1,$(NO_CACHE)),--no-cache --pull=newer)

image:
	$(CONTAINER_CMD) build $(NO_CACHE_FLAGS) -t $(CONTAINER_NAME) .
```

Docker has no `--pull=newer`, and spells it `--pull`. The sandboxes need podman; a
project that also builds with docker picks the spelling by `CONTAINER_CMD`.

## Milestones

1. Both sandboxes have the switch. Check: `make -n image` prints no `--no-cache`, and
   `make -n image NO_CACHE=1` prints it.
2. `ci_local.py` uses the switch. Check: its own test, and a run that reports no cached
   step.
3. The contract and the reference documents.
4. The voice rewrite.

## Decisions

1. **Off by default everywhere; only a variable on the command line turns it on**
   (William Emerison Six <billsix@gmail.com>, 2027-01-02). This replaces the first
   version of this task, which had it on by default in the two sandboxes.

Settled by the agent, at the maintainer's request to work the details out:

2. `NO_CACHE=1` also fetches a newer base image when there is one. Everything built
   again on an old base would be only half of "from scratch".
3. `ci_local.py` passes `NO_CACHE=1`, and keeps `BUILDAH_LAYERS=false` until every
   project has the switch. A Makefile without it ignores the variable.
