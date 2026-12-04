# Add `lexical-binding` cookies to every vendored `.emacs.d`

**Status:** in progress

**Priority:** 3 (every project container's Emacs pops up a warning buffer at start)

**Difficulty:** 3 (138 files in 13 repositories, one first line each; the judgment is a
binding-hazard scan and keeping the byte-identical files identical)

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>: "also make a task to
fix the preferences reference", after github.com/billsix/dotfiles
`tasks/emacs-lexical-binding-cookies.md` traced his warning about `preferences.el` to
the vendored container configs).

**Touches:** this repository and the 11 project repositories with a vendored `.emacs.d`.
Each project gets its own small task and three commits on branch
`emacs-lexical-binding-cookies`. dotfiles' host config has its own task on the same
branch name. The rule itself is `tasks/reference/emacs-lisp-coding-standard.md` (written
by `tasks/archive/2026/12/04/emacs-lisp-reference-doc.md`).

## BLUF

Emacs 31.1 (Fedora 45) warns at load time about any Emacs Lisp file whose first line has
no `lexical-binding` cookie. Every vendored `.emacs.d` loads `init.el`, `helm.el` and
`preferences.el` at start, and none of them has the cookie. This task prepends
`;; -*- lexical-binding: t; -*-` to every first-party `.emacs.d/*.el` in the fleet. Done
means `tools/check_lexical_binding_cookie.sh` passes in every repository listed below,
and `helm.el` and `preferences.el` stay byte-identical wherever they were before.

## Context

- **The warning:** Emacs 31.1 NEWS, "Lexical binding": "Loading a file displays a
  warning if there is no 'lexical-binding' cookie." Reproduced in this sandbox (Emacs
  31.1, `emacs -Q --batch`).
- **Scope, corrected 2026-12-04:** the first scan (`git ls-files '.emacs.d/*.el'`)
  reported 462 files. That was wrong: git's `*` matches across `/`, so the scan counted
  third-party `elpa/` files. Counting only files directly inside a `.emacs.d/` gives 139
  first-party files, 138 without the cookie: billsEmacsConfigs 80 (20 folders × 4),
  towersofhanoi (the `hanoi` checkout) 12 (3 folders), spimulator 5 (its
  `mips-spim-ts-mode.el` already has the cookie), dotfiles 6, and 4 each in this
  repository, multivariate-math, geometricalgebra, Programming3DComputerGraphics,
  tex-expression-to-png (`texExpToPng`), gltron-mirror (`gltron`), apue, Craft and
  smalltalk. modelviewprojection also has a vendored `.emacs.d` (contract survey), but
  it is not mounted in this sandbox, so it is left for a session that has it.
- **Hazard scan (all 139 files):** binding forms were found with
  `grep -nE '\((let\*?|lambda|letrec|dlet|cl-letf|setq-local|defvar)[ (]'`. Lookup by
  name was checked with `grep -nE 'symbol-value|boundp|\(eval |\(set '`, and nothing
  matched. Every `let` binds a local (`desc` in the `init.el` compile block, `bounds`
  etc. in dotfiles' `python-mode.el`, the locals of spimulator's mode). Every hook
  `lambda` captures nothing. No file has another `-*-` line on line 1. So adding the
  cookie changes no behavior.
- **Images:** projects that bake `.emacs.d` with `COPY` show the fix after their next
  `make image`. gltron, apue, texExpToPng and billsEmacsConfigs mount `.emacs.d`
  directly.

## Plan

1. `tasks/adhoc/emacs-lexical-binding-cookies-fleet/add_cookie.sh REPO...` prepends the
   line to each tracked `.emacs.d/*.el` outside `elpa/` whose line 1 lacks it. It is
   idempotent, and skips (and reports) a file whose line 1 is another `-*-` line.
2. Per repository: task-add commit; run the script; check with
   `bash tools/check_lexical_binding_cookie.sh <repo>`; compare `md5sum` of `helm.el`
   and `preferences.el` with before; done-record; work commit; archive commit.
3. Update the contract's "Conformance snapshot" if anything stays unconverted.

## Decisions

- Commits go on branch `emacs-lexical-binding-cookies` in each repository, unsigned
  (William Emerison Six <billsix@gmail.com>, 2026-12-04: "you commit unsigned always in
  a branch, make a branch per repo").
- The line's spelling: `tasks/reference/emacs-lisp-coding-standard.md`, "Rule 1".
- GNU Smalltalk's own Emacs modes in the `smalltalk` checkout (`smalltalk-mode.el`,
  `gst-mode.el.in`, `smalltalk-mode-init.el.in`) also have no cookie. They are not
  config files, are not loaded by the container (it uses `elpa/smalltalk-mode-4.0`,
  which has the cookie), and converting 1988-era Emacs Lisp needs a test of the mode. So
  they get a proposed task in smalltalk instead of this sweep.
