# Fan out: one inlay-hints task per project with a vendored Emacs config

**Status:** in progress
**Priority:** 3
**Difficulty:** 4
**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>)
**Follows:** `tasks/archive/2026/12/02/emacs-lsp-inlay-hints-default.md` (the contract rule).

## BLUF

Create a task in each of the maintainer's projects under `/mnt/sda1` that vendors an Emacs config, to
add the inlay-hints lines the contract now requires (`tasks/reference/emacs-container-contract.md`,
the language block), then carry each one out on that repo's `overnight-2026-12-02` branch. Some
projects hold several configs in nested folders; each config gets the lines. Done means every
lsp-mode config listed below sets `lsp-inlay-hint-enable` and
`lsp-rust-analyzer-display-parameter-hints`, each repo's task is archived, and the list below records
the outcome.

## Context

- Request (William Emerison Six <billsix@gmail.com>, 2026-12-02): "make a follow up task to make a task
  in all my projects in /mnt/sda1 that use emacs configs to add that, be aware some of these projects
  have nested folders with multiple emacs configurations"; "after you commit the task, carry them out".
- Discovery (2026-12-02): for each git repo at `/mnt/sda1/*` (and the nested
  `modelviewprojection/modelviewprojection`), `git ls-files '*.emacs.d/init.el'`, keeping repos with a
  remote at a private-range address or `github.com/billsix/` (upstream-only clones are read-only).
  Each config was then grepped for `lsp-mode` vs `eglot`.
- Already done before this fan-out: runClaudeInContainer's own config (with the contract change) and
  github.com/billsix/spimulator (its own task, archived 2026-12-02).
- eglot configs need no change (eglot turns its inlay hints on by default; the contract says so).

## The list

| Repo | Configs (lsp-mode unless noted) |
|---|---|
| github.com/billsix/Craft | `entrypoint/dotfiles/.emacs.d/` |
| github.com/billsix/Programming3DComputerGraphics | `entrypoint/dotfiles/.emacs.d/` |
| github.com/billsix/apue | `entrypoint/dotfiles/.emacs.d/` |
| billsEmacsConfigs (no `github` remote) | 20 under `<language>/entrypoint/dotfiles/.emacs.d/`; 17 lsp-mode, 3 eglot (csharp, nushell, swift: no change) |
| github.com/billsix/dotfiles | `.emacs.d/` (the host Emacs; lsp-mode is set up in `c++-mode.el`) |
| github.com/billsix/geometricalgebra | `entrypoint/dotfiles/.emacs.d/` |
| github.com/billsix/gltron-mirror (the `gltron` checkout) | `entrypoint/dotfiles/.emacs.d/` |
| github.com/billsix/towersofhanoi (the `hanoi` checkout) | `python/`, `rust/`, `cpp/` `entrypoint/dotfiles/.emacs.d/` |
| github.com/billsix/multivariate-math | `entrypoint/dotfiles/.emacs.d/` |
| smalltalk (no `github` remote) | `entrypoint/dotfiles/.emacs.d/` |
| github.com/billsix/tex-expression-to-png (the `texExpToPng` checkout) | `entrypoint/dotfiles/.emacs.d/` |
| github.com/billsix/modelviewprojection | `entrypoint/dotfiles/.emacs.d/` |

## Plan (per repo)

1. Branch `overnight-2026-12-02` off the current branch (hanoi already has it).
2. Commit `tasks/emacs-lsp-inlay-hints.md` (task-add).
3. Add the two lines after the config's `prog-mode-hook` lsp hook, or after `(require 'lsp-mode)`.
4. Check the file still parses (`check-parens` in batch Emacs); run `tools/check_lsp_inlay_hints.sh`
   where a project image with a hint-capable server exists (hanoi `rust/` for rust-analyzer).
5. Done-record, commit; archive (`git mv`), commit.
