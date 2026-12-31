# Add `lexical-binding` cookies to every vendored `.emacs.d`

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>: "also make a task to
fix the preferences reference", after github.com/billsix/dotfiles
`tasks/emacs-lexical-binding-cookies.md` traced his warning about `preferences.el` to
the vendored container configs).

**Done:** 2026-12-04, on branch `emacs-lexical-binding-cookies` in each repository,
unsigned commits (William Emerison Six <billsix@gmail.com>, 2026-12-04: "you commit
unsigned always in a branch, make a branch per repo").

Emacs 31.1 (Fedora 45) warns at load about any Emacs Lisp file whose line 1 has no
`lexical-binding` cookie (NEWS, "Lexical binding"). Every vendored `.emacs.d` loads
`init.el`, `helm.el` and `preferences.el` at start, and none had the cookie. The sweep
prepended `;; -*- lexical-binding: t; -*-` ("Rule 1" of
`tasks/reference/coding-standards/emacs-lisp-coding-standard.md`, written by
`tasks/archive/2026/12/04/emacs-lisp-reference-doc.md`) to 138 first-party files.

## What was converted

Three commits per repository (task-add, work, archive), each with its own
`tasks/archive/2026/12/04/emacs-lexical-binding-cookies.md` done-record:

| Repository | Files |
| -- | -- |
| this repository | 4 |
| billsEmacsConfigs | 80 (20 language folders × 4) |
| github.com/billsix/towersofhanoi (`hanoi`) | 12 (3 folders × 4) |
| github.com/billsix/dotfiles (host config) | 6 |
| github.com/billsix/spimulator | 4 (its mode already had it) |
| github.com/billsix/multivariate-math | 4 |
| github.com/billsix/geometricalgebra | 4 |
| github.com/billsix/Programming3DComputerGraphics | 4 |
| github.com/billsix/tex-expression-to-png | 4 |
| github.com/billsix/gltron-mirror | 4 |
| github.com/billsix/apue | 4 |
| github.com/billsix/Craft | 4 |
| smalltalk | 4 |

The hanoi branch starts from `wx-resize-and-compare-table`, the branch that checkout was
on. Every other repository branched from `master`.

## Checks

- **Hazard scan, before any edit, across all 139 files:** binding forms were found with
  `grep -nE '\((let\*?|lambda|letrec|dlet|cl-letf|setq-local|defvar)[ (]'`. Lookup by
  name was checked with `grep -nE 'symbol-value|boundp|\(eval |\(set '`, which found
  nothing. Every `let` binds a local (`desc` in the `init.el` compile block, `bounds` in
  dotfiles' `python-mode.el`, the locals of spimulator's mode). Every hook `lambda`
  captures nothing. No file had another `-*-` line on line 1. Adding the cookie changes
  no behavior.
- **`tools/check_lexical_binding_cookie.sh` over all 13 repositories:** "checked 139
  files", no MISSING line, exit 0.
- **Byte-identical copies stay identical:** before the sweep, the 67 `helm.el` and
  `preferences.el` files fell into 5 hash groups, and they still fall into 5 groups, one
  to one.
- **Idempotent:** a second `add_cookie.sh` run over every repository changed nothing.
- **Not run:** Emacs inside a rebuilt project image. Projects that bake `.emacs.d` with
  `COPY` (this sandbox included) show the fix after their next `make image`. gltron,
  apue, texExpToPng and billsEmacsConfigs mount `.emacs.d` directly.

## Corrections and leftovers

- **The first scope count, 462 files, was wrong.** It used
  `git ls-files '.emacs.d/*.el'`, and git's `*` matches across `/`, so the count
  included third-party `elpa/` files. The sweep matched `(^|/)\.emacs\.d/[^/]+\.el$`
  instead. That is 139 files, one of which (spimulator's `mips-spim-ts-mode.el`) already
  had the cookie.
- **modelviewprojection** was not mounted in this sandbox, so it is listed as drift in
  the contract's "Conformance snapshot".
- **GNU Smalltalk's own Emacs modes** in the `smalltalk` checkout (`smalltalk-mode.el`,
  `gst-mode.el.in`, `smalltalk-mode-init.el.in`) also lack the cookie. They are not
  config files, and the container does not load them (it uses `elpa/smalltalk-mode-4.0`,
  which has the cookie). Converting that 1988-era Emacs Lisp needs a test of the mode,
  so it is a proposed task in that checkout, `tasks/smalltalk-elisp-lexical-binding.md`,
  committed on the same branch.
- The codemod (`add_cookie.sh`) and the per-repository driver (`per_repo.sh`) were
  one-shot, so the archive commit `git rm`s them from
  `tasks/adhoc/emacs-lexical-binding-cookies-fleet/`. Both stay in this branch's
  history. The reusable part is `tools/check_lexical_binding_cookie.sh`.
