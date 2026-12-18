# Turn on which-key in every project's vendored Emacs config

**Status:** proposed — needs go-ahead

**Priority:** 5

**Difficulty:** 3

**Created:** 2026-12-18, by the agent, at the request of William Emerison Six
<billsix@gmail.com>.

**Depends on:** the task `turn-on-which-key-mode` in
github.com/billsix/billsEmacsConfigs (done 2026-12-18 in the working tree; the source of
the new shared `preferences.el`).

## BLUF

Every project config installs `which-key` (it is in all 34 `install-melpa-packages.el`
lists, and Emacs 31 ships it) but none turns it on. billsEmacsConfigs added
`(which-key-mode)` to its shared `preferences.el`; carry the same two lines into every
other project's vendored `.emacs.d`, and record it in the contract. Done = every
project's config turns on `which-key-mode`, each shared `preferences.el` is
byte-identical to billsEmacsConfigs' `c/entrypoint/dotfiles/.emacs.d/preferences.el`,
`tasks/reference/emacs-container-contract.md` lists which-key under what
`preferences.el` sets, and each changed image still builds.

## Context

- Read first: `tasks/reference/emacs-container-contract.md` ("`preferences.el` — common,
  byte-identical", "Checking a config"). An edit to `preferences.el` reaches a container
  only through the Dockerfile's dotfiles `COPY`, so each project needs `make image` to
  check it.

- **The two lines**, after the company block of `preferences.el`:

  ```elisp
  ;; After a prefix key (C-x, C-c @, ...), pause to see the keys that can follow.
  (which-key-mode)
  ```

- **Survey, 2026-12-18, of the repositories mounted at `/mnt/sda1`** (md5 of
  `preferences.el` against billsEmacsConfigs' old shared copy
  `a75ff820992b35dabb2f06c76b315e52` and its new one
  `7072c93408c8345e60fe9dd62ed48693`):

  - The old shared copy, so copy the new file over: Craft, apue, gltron, hanoi (`cpp/`,
    `python/`, `rust/`), smalltalk, texExpToPng.
  - A variant, so insert the two lines by hand: Programming3DComputerGraphics,
    geometricalgebra, multivariate-math, spimulator, and this repo's own
    `entrypoint/dotfiles/.emacs.d/preferences.el`.
  - The contract counts 34 configs; the rest were not mounted (modelviewprojection and
    others named in the contract). Re-run the survey over whatever is mounted when the
    task runs, and list the configs it could not reach.
  - The maintainer's host config (github.com/billsix/dotfiles, `.emacs.d/c++-mode.el`)
    already turns it on; it is not a container config.

- **Which repos to touch:** only the maintainer's (a `billsix` or private-network
  remote), and not the upstream projects listed in the personal overlay's "Whose code it
  is, for formatting" (McNopperOpenGL, openglredbook4.5, sb7code) without asking.

- Related: `tasks/emacs-contract-conformance.md` (other drift in the same files).

## Plan

1. Re-run the survey (the loop that produced the list above: each repo's `git ls-files`
   for `.emacs.d/preferences.el`, md5 against the two hashes, and a grep for
   `which-key-mode`).
2. Per project, on a branch: copy the new shared file or insert the two lines, run
   `make image`, and check in the container that `which-key-mode` is on
   (`make shell-exec CMD='emacs --batch -l ~/.emacs.d/init.el --eval "(princ which-key-mode)"'`
   or the project's equivalent); stage.
3. Update the contract doc: which-key in the list of what `preferences.el` sets, and
   move this change out of any drift notes.

## Open questions

None.
