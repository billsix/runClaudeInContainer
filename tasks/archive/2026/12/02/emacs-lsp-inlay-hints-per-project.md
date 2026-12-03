# Fan out: one inlay-hints task per project with a vendored Emacs config

**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>). **Done:**
2026-12-02.

**Followed:** `tasks/archive/2026/12/02/emacs-lsp-inlay-hints-default.md` (the contract
rule).

## Outcome

The maintainer asked for a task in every project under `/mnt/sda1` that vendors an Emacs
config ("be aware some of these projects have nested folders with multiple emacs
configurations"), carried out once committed (2026-12-02). Discovery:
`git ls-files '*.emacs.d/init.el'` in each git repo at `/mnt/sda1/*` (plus the nested
`modelviewprojection/modelviewprojection`), keeping repos with a remote at a
private-range address or `github.com/billsix/`; each config was grepped for lsp-mode vs
eglot.

Each repo below got, on its `overnight-2026-12-02` branch, three unsigned commits: the
task (`tasks/emacs-lsp-inlay-hints.md`), the lines plus its done-record, and the archive
move. Two scripts did it, now removed as one-shot (they are in this task's archive
commit's parent):
`tasks/adhoc/emacs-lsp-inlay-hints-per-project/add_inlay_hint_lines.py` (idempotent
insert after the `prog-mode-hook` lsp hook, else `(require 'lsp-mode)`, else a mode hook
to `lsp`; doctested) and `fan_out.sh` (the per-repo commit cycle, with a `check-parens`
parse check of each file).

| Repo | Configs changed |
| -- | -- |
| github.com/billsix/Craft | `entrypoint/dotfiles/.emacs.d/init.el` |
| github.com/billsix/Programming3DComputerGraphics | same |
| github.com/billsix/apue | same |
| billsEmacsConfigs (no `github` remote) | 17 `<language>/entrypoint/dotfiles/.emacs.d/init.el`; csharp, nushell and swift use eglot and were left alone |
| github.com/billsix/dotfiles | `.emacs.d/c++-mode.el` (the host Emacs; lsp-mode is set up there) |
| github.com/billsix/geometricalgebra | `entrypoint/dotfiles/.emacs.d/init.el` |
| github.com/billsix/gltron-mirror (the `gltron` checkout) | same |
| github.com/billsix/towersofhanoi (the `hanoi` checkout) | `python/`, `rust/`, `cpp/` configs; its `tasks/reference/per-language-subproject-layout.md` and `CLAUDE.md` now list inlay hints as the fourth `init.el` must-do |
| github.com/billsix/multivariate-math | `entrypoint/dotfiles/.emacs.d/init.el` |
| smalltalk (no `github` remote) | same |
| github.com/billsix/tex-expression-to-png (the `texExpToPng` checkout) | same |
| github.com/billsix/modelviewprojection | same |

Earlier the same day: this repo's own config, and github.com/billsix/spimulator (its own
task).

**Verified with `tools/check_lsp_inlay_hints.sh`** in the project images: spimulator's C
config on `src/run.c` (clangd, 32 hints) and hanoi's Rust config on
`hanoigame/src/engine.rs` (rust-analyzer, 79 hints, which shows the
`lsp-rust-analyzer-display-parameter-hints` line works). The other configs were checked
to parse only; their servers are clangd, rust-analyzer, or ones the contract lists.

**Not run:** each repo's format gate. The commits touch only `.el` and `.md` files,
which none of the repos' formatters (ruff, clang-format, rustfmt, shfmt) read, and every
`format` target there depends on `make image`, which would rebuild each image for the
baked `init.el`.
