# Write an Emacs Lisp reference doc that requires the `lexical-binding` cookie

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>: "if there's a
reference doc for emacs lisp in runClaudeInContainer and runCrushInContainer or dotfiles
personal .ai file, update it, if it doesn't exist, create it, and make sure to specify
that each emacs file should have whatever it is that we are doing here").

**Done:** 2026-12-04, on branch `emacs-lexical-binding-cookies`.

None of the three places had an Emacs Lisp reference doc. The only Emacs doc was the
config contract (`tasks/reference/emacs-container-contract.md`), which said nothing
about lexical binding.

## What was done

- Wrote `tasks/reference/coding-standards/emacs-lisp-coding-standard.md`. Its Rule 1:
  line 1 of every first-party `.el` file turns on lexical binding. The doc also covers
  scope (`elpa/` and other third-party Emacs Lisp are never edited), the three hazards
  to look for when converting a file, and a short section on new files.
- Wrote `tools/check_lexical_binding_cookie.sh`. For each git-tracked `.emacs.d/*.el`
  outside `elpa/`, it loads only line 1 with `emacs -Q --batch` and reads `*Warnings*`,
  so Emacs's own loader decides and none of the config's code runs. It went straight to
  `tools/` because the fleet sweep and any future config use it. Tested on spimulator
  (passes its cookie-carrying `mips-spim-ts-mode.el`, flags the other 4) and dotfiles
  (flags all 6).
- Wired it in. In the shared `entrypoint/dotfiles/.claude/CLAUDE.md`: the
  coding-standards heading and paragraph, a read-on-demand list entry, and a pointer
  from the contract's entry. Also a Rule 1 paragraph in the contract ("Where it lives"),
  and the `tools/` paragraph of this repository's `CLAUDE.md`.
- The mirrors are separate tasks on the same branch name: runCrushInContainer
  `tasks/archive/2026/12/04/emacs-lisp-reference-doc.md`, and dotfiles
  `tasks/archive/2026/12/04/emacs-lisp-rule-in-personal-overlay-template.md`.

## Decisions

- **Spelling** (William Emerison Six <billsix@gmail.com> left the details to the agent):
  a config file's line 1 is exactly `;; -*- lexical-binding: t; -*-`, always on a line
  of its own. `M-x elisp-enable-lexical-binding` writes the same line when line 1 is not
  a comment. When line 1 is a comment, it appends the cookie to that comment instead
  (tested in Emacs 31.1). One rule keeps the header the same in every file, and keeps
  the byte-identical `helm.el` and `preferences.el` copies identical. Library-style
  files keep the cookie in their `;;; name.el --- summary` header, as the existing ones
  already do.
- The doc covers only what this work established (the cookie, conversion hazards, naming
  prefixes as spimulator's mode already uses them), not a full style guide.
