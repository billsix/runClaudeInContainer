# `make shell` and the launchers never build the image

**Status:** decided, not started; needs the word to start

**Priority:** 3

**Difficulty:** 3

**Created:** 2027-01-02 (William Emerison Six <billsix@gmail.com>)

## BLUF

`make shell` must not have `image` as a prerequisite, and no launcher script may run
`make image`. Both run the image that is already there. Done means this holds in both
sandboxes, the Makefile contract says so, and the other projects have their own task
(`tasks/image-build-rules-fan-out.md`).

**Only `make image` builds the image.** Whatever used to build it first now looks for
`latest`, and stops with a message when it is not there.

## Context (read 2027-01-02)

- **runClaude:** `shell` already has no prerequisite, and `exampleRunClaude.sh` builds
  nothing (its `make image` lines are comments). `shell-exec` checks that the image
  exists (`REQUIRE_IMAGE`); `shell` does not.
- **runCrush:** `client/Makefile`'s `shell` has no prerequisite either.
  `client/runCrush-common.sh` runs `make -C "$client_dir" image` as step 1 of 3, so both
  launchers build.
- **Both:** `format: image` also builds, and so does runCrush's `vendor: image`. Neither
  repository has CI, so nothing depends on that.
- **The contract** is in `.ai-coding-conventions.personal.template.md`, in
  github.com/billsix/dotfiles, under "Makefile contract". It already forbids `image` as
  a prerequisite of `shell-exec` (2026-12-01). This extends the rule to `shell`.
- **In the other projects,** 74 Makefiles have `shell: image`, 53 of them in impo.

## What changes

1. `shell` gets the check that `shell-exec` has (`$(REQUIRE_IMAGE)`). It looks for
   `<image>:latest` by name, and the message says what to type:

   ```
   No image 'runclaude:latest' on this machine. Build it first:
       make image
   ```

   (with the real image's name, and `make -C client image` in runCrush).

2. runCrush's launchers lose step 1. They test for the image before opening the tunnel.
   **Settings that change the image** (`PATCH_OUT_WEB_TOOLS`, `CRUSH_CONTEXT_DEBUG`,
   `CRUSH_VENDORED`) then work only with `make -C client image`, and no longer on the
   launcher's line. The launchers' comments and the README say otherwise today.

3. `format`, and runCrush's `vendor`, take the same check in place of `image`. `all`
   still builds, because that is what it is for.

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

## Decisions

(William Emerison Six <billsix@gmail.com>, 2027-01-02)

1. **Always run `latest`,** the last image built. Version tags are not looked at.
2. **Where a target or launcher would have run `make image`, it checks for `latest`
   instead,** and stops with a message that says to run `make image`.

Taken from 2 by the agent: in the two sandboxes this covers every target but `image` and
`all`. What `test` and `docs` do in the other projects is a question in
`tasks/image-build-rules-fan-out.md`, because their CI starts with no image.
