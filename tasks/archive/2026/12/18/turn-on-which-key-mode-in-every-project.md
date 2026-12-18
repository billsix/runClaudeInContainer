# Turn on which-key in every project's vendored Emacs config

**Completed:** 2026-12-18, by the agent, at the request of William Emerison Six
<billsix@gmail.com>. Branch `turn-on-which-key-mode` in each repository below, commits
unsigned, for the maintainer to merge.

## What was done

Every project config installed `which-key` (it is in all 34 `install-melpa-packages.el`
lists, and Emacs 31 ships it) but none turned it on. The task `turn-on-which-key-mode`
in github.com/billsix/billsEmacsConfigs (archived there 2026-12-18) added, after the
company block of its shared `preferences.el`:

```elisp
;; After a prefix key (C-x, C-c @, ...), pause to see the keys that can follow.
(which-key-mode)
```

The same two lines went into every project config mounted at `/mnt/sda1`, found by
`git ls-files` for `.emacs.d/preferences.el` in each repository (13 configs in 11
repositories, all the maintainer's):

- **Copied the new shared file** (it was the old shared copy,
  `a75ff820992b35dabb2f06c76b315e52`, now `7072c93408c8345e60fe9dd62ed48693`): Craft,
  apue, gltron, smalltalk, texExpToPng, and hanoi's `cpp/`, `python/` and `rust/`.
- **Inserted the two lines** after `(setq company-minimum-prefix-length 1)` (a
  documented variant): Programming3DComputerGraphics, geometricalgebra,
  multivariate-math (the three now share one hash), spimulator, and this repository's
  `entrypoint/dotfiles/.emacs.d/preferences.el`.
- `tasks/reference/emacs-container-contract.md` lists `which-key-mode` under what
  `preferences.el` sets; runCrushInContainer's copy got the same line and is still
  byte-identical.
- No config vendors MELPA's which-key under `elpa/`, so the built-in package loads.
- Not reached: modelviewprojection and the other configs the contract counts that were
  not mounted. The maintainer's host config (github.com/billsix/dotfiles) already turned
  it on.

## Verification

`tasks/adhoc/turn-on-which-key-mode-in-every-project/verify.sh` (removed at archive) ran
`make image` for each project, one build at a time, then
`make shell-exec CMD='emacs --batch -l /root/.emacs.d/init.el --eval "(print which-key-mode)"'`.

- **`t` after a rebuild:** spimulator, geometricalgebra, Programming3DComputerGraphics,
  hanoi `python/`, `rust/`, `cpp/`, Craft. multivariate-math's Makefile defaults
  `USE_EMACS ?= 0`, so its image has no Emacs: rebuilt with `USE_EMACS=1`, then `t`.
  smalltalk has no `shell-exec` target on `master`; checked with a direct `podman run`
  of the rebuilt image, `t`.
- **`t` without a rebuild:** apue, gltron and texExpToPng mount the whole `.emacs.d`
  instead of baking it.
- **This repository: not runnable.** The rebuilt sandbox image holds the new file (same
  md5), but its `elpa/` is empty, so `init.el` stops at `void-function (helm-mode)`
  before `preferences.el` loads, and `preferences.el` also needs company. That failure
  predates this task: `tasks/emacs-config-elpa.md`.
- Each repository's format gate (`make format`; hanoi also `cpp/` and `rust/`;
  runCrushInContainer `make -C client format`) left nothing but the change to commit.

## Problems met

- A `make -o image format` run meant to reuse the built images did not: gltron's and
  texExpToPng's `format` end with `$(MAKE) format-markdown`, whose `image` prerequisite
  the recursive make rebuilt, so two image builds ran beside the queue's gacalc build
  for about five minutes. Both were stopped; the later builds' `dnf` steps passed, and
  both repos' `make format` was then re-run alone.
- texExpToPng's `image` target passes `$(TMUX_MOUNT)` to `podman build`, which mounts
  the host tmux config into build `RUN` steps that use nothing from it. smalltalk did
  the same until its `makefile-dockerfile-contract` task; texExpToPng is not changed
  here.
