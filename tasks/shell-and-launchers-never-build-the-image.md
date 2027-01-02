# `make shell` and the launchers never build the image

**Status:** proposed, needs go-ahead

**Priority:** 3

**Difficulty:** 3

**Created:** 2027-01-02 (William Emerison Six <billsix@gmail.com>)

## BLUF

`make shell` must not have `image` as a prerequisite, and no launcher script may run
`make image`. Both run the image that is already there. Done means this holds in both
sandboxes, the Makefile contract says so, and the other projects have their own task
(`tasks/image-build-rules-fan-out.md`).

**Do this before `tasks/no-cache-option-for-image-builds.md`.** That task makes the two
sandboxes build without the cache. runCrush's launchers run `make image` on every
launch, so each launch would then build the whole image, about 22 GB, from nothing.

## Context (read 2027-01-02)

- **runClaude:** `shell` already has no prerequisite, and `exampleRunClaude.sh` builds
  nothing (its `make image` lines are comments). `shell-exec` checks that the image
  exists (`REQUIRE_IMAGE`); `shell` does not.
- **runCrush:** `client/Makefile`'s `shell` has no prerequisite either.
  `client/runCrush-common.sh` runs `make -C "$client_dir" image` as step 1 of 3, so both
  launchers build.
- **Both:** `format: image` also builds. It is not `shell`, and it has the same problem
  once the cache is off.
- **The contract** is in `.ai-coding-conventions.personal.template.md`, in
  github.com/billsix/dotfiles, under "Makefile contract". It already forbids `image` as
  a prerequisite of `shell-exec` (2026-12-01). This extends the rule to `shell`.
- **In the other projects,** 74 Makefiles have `shell: image`, 53 of them in impo.

## What changes

1. `shell` gets the line `$(REQUIRE_IMAGE)`, so that a missing image says "run 'make
   image' first".
2. runCrush's launchers lose step 1. They test for the image before opening the tunnel.
   **Settings that change the image** (`PATCH_OUT_WEB_TOOLS`, `CRUSH_CONTEXT_DEBUG`,
   `CRUSH_VENDORED`) then work only with `make -C client image`, and no longer on the
   launcher's line. The launchers' comments and the README say otherwise today.
3. `format` takes `$(REQUIRE_IMAGE)` in place of `image`.
4. The contract, and `tasks/reference/shell-exec-and-container-template.md`, give the
   rule.

## Milestones

1. runClaude: `shell` and `format` build nothing. Check: `make -n shell` and
   `make -n format` print no `build`; with `CONTAINER_NAME=no-such-image`, each stops
   with the message.
2. runCrush: the same, and the launchers. Check: the same, and
   `tools/check_launchers.sh` gains a case in which a launch never calls `make image`.
3. The contract and the reference documents.
4. The voice rewrite.

## Open questions

1. When there is more than one image, which one should run? An image built here is
   always tagged `latest`, and building again moves that tag to the new one. (a) Always
   `latest`, or (b) the newest version tag, such as `v1.2.0`, when there is one, and
   `latest` otherwise? Recommended: (a), because no project gives its image version tags
   yet. `tasks/prebuilt-project-images-from-a-registry.md` would bring them, and can
   decide then.
2. Should the other targets that build first (`test`, `docs` and so on) keep doing so?
   Recommended: yes. They were not part of the request, and CI relies on them.
