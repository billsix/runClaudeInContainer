# Write an Emacs Lisp reference doc that requires the `lexical-binding` cookie

**Status:** in progress

**Priority:** 3 (the fleet cookie sweep cites it)

**Difficulty:** 2 (one new doc, one check script, pointers in two sandboxes and the
personal overlay template)

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>: "if there's a
reference doc for emacs lisp in runClaudeInContainer and runCrushInContainer or dotfiles
personal .ai file, update it, if it doesn't exist, create it, and make sure to specify
that each emacs file should have whatever it is that we are doing here").

**Touches:** this repository, github.com/billsix/runCrushInContainer (mirror copies) and
github.com/billsix/dotfiles (the personal overlay template). Each gets its own task and
commits on branch `emacs-lexical-binding-cookies`.

## BLUF

None of the three places has an Emacs Lisp reference doc. Only the config contract
(`tasks/reference/emacs-container-contract.md`) exists, and it says nothing about
lexical binding. This task writes `tasks/reference/emacs-lisp-coding-standard.md` (Rule
1: line 1 of every first-party `.el` file turns on lexical binding) with a check script,
and wires it in wherever the other coding standards are listed. Done means the doc and
`tools/check_lexical_binding_cookie.sh` exist, the shared `CLAUDE.md` and the contract
point to them, and runCrush and dotfiles carry their halves.

## Context

- **Why the rule:** Emacs 31.1 (Fedora 45) warns at load about any file with no cookie.
  The evidence and the 139-file scope are in
  `tasks/emacs-lexical-binding-cookies-fleet.md`.
- **Spelling decided here** (William Emerison Six <billsix@gmail.com> left the details
  to the agent): a config file's line 1 is exactly `;; -*- lexical-binding: t; -*-`,
  always as its own line. `M-x elisp-enable-lexical-binding` writes the same line when
  line 1 is not a comment, but it appends the cookie to an existing first-line comment,
  so a single rule keeps the byte-identical `helm.el`/`preferences.el` copies identical.
  Library-style files keep the cookie in their `;;; name.el --- summary` header.
- **The check:** loading just line 1 with `emacs -Q --batch` and reading `*Warnings*`
  uses Emacs's own loader as the oracle and runs none of the config's code. Promoted
  straight to `tools/`, because the fleet task and any future config use it.

## Plan

1. Write `tasks/reference/emacs-lisp-coding-standard.md` and
   `tools/check_lexical_binding_cookie.sh`.
2. Add it to the shared `entrypoint/dotfiles/.claude/CLAUDE.md`: the coding-standards
   section heading and paragraph, and the read-on-demand list. Add a pointer from the
   contract and from the repository `CLAUDE.md`'s `tools/` paragraph.
3. runCrush (`tasks/emacs-lisp-reference-doc.md` there): the two mirror copies, the
   crush `CLAUDE.md` list entry, the `container-file-layout.md` row, the mirrored tool,
   and the mirrored contract.
4. dotfiles (`tasks/emacs-lisp-rule-in-personal-overlay-template.md` there): one line in
   `.ai-coding-conventions.personal.template.md`'s Emacs bullet.
