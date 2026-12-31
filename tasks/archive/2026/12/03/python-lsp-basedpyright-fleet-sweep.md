# Sweep: every Python project's Emacs uses basedpyright from pip

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>) — **done**
2026-12-03.

**Depended on:** `tasks/archive/2026/12/03/python-lsp-basedpyright-via-pip.md` (the rule
and the install script). **Next:** `tasks/evaluate-ty-1-as-python-language-server.md`
(blocked).

## What changed and why

The rule changed from npm `pyright` to basedpyright installed by pip, everywhere, gates
included (`tasks/reference/emacs-container-contract.md`, "Invariant (Python)"). This
sweep brought every Python project of the maintainer's to it.

## What was done

Discovery: `git grep -l -w -E "pyright|basedpyright"` in each repo with a Pi-box or
github.com/billsix remote, excluding `elpa/`, `tasks/` and `*.md`. Each change is on
branch `overnight-2026-12-03` in its repo.

- **github.com/billsix/towersofhanoi `python/`:** the Emacs install script runs the
  shared `install-basedpyright.sh` (own venv); `init.el` drives basedpyright.
- **github.com/billsix/geometricalgebra:** basedpyright is a pinned `/venv` dependency
  (`entrypoint/image-requirements.in`, `constraints.txt`), because
  `make check-notebooks` and CI gate on it. `nodejs`/`npm` left `01-install-base.sh`.
  Under basedpyright the gate reported 14 `reportRedeclaration` errors. All were a later
  notebook cell re-annotating a name with the same type, which pyright accepted, so the
  rule went off in the `notebooks` execution environment of `pyrightconfig.json`, beside
  `reportUnusedExpression`. That way of handling it is now in
  `tasks/reference/coding-standards/python-coding-standard.md` ("Notebook cells…").
- **github.com/billsix/Programming3DComputerGraphics:** editor-only, own venv. Its
  `init.el` pinned the LSP root to `/mvp/`, copied from modelviewprojection, so lsp-mode
  started no server at all; it now pins the repo's mount.
- **github.com/billsix/multivariate-math:** editor-only, own venv, under `USE_EMACS`
  (default 0 there).
- **billsEmacsConfigs `python/`:** basedpyright and ruff are pip-installed unpinned into
  `/venv`. This example repo pins nothing, and the rule's pinning was left out there
  deliberately. Its example-projects task table now names basedpyright.
- **github.com/billsix/dotfiles:** the personal template carries the rule.
- **No change:** github.com/billsix/impo (only a comment mentions pyright);
  runCrushInContainer `client/Dockerfile` (a comment about RHEL 9).
- **Not mounted, so not swept:** modelviewprojection, whitelistnetwork, buildGZDoom.

## Verification

`tools/check_lsp_inlay_hints.sh` was run in each project's own image, built after its
change:

- towersofhanoi `python/`: 38 hints.
- geometricalgebra: 22 hints. `make check-notebooks` gave 0 errors after the
  `pyrightconfig.json` change.
- Programming3DComputerGraphics: 21 hints, against the repo's `.emacs.d`. The image
  predates the root fix, so a `make image` bakes it in.
- multivariate-math: 93 hints, also with `--network=none`, leaving `~/.cache` empty.
- billsEmacsConfigs `python/`: 8 hints, with `--network=none`.

Also seen, not caused by this work: in Programming3DComputerGraphics the lsp-ruff add-on
exits with status 2 under Emacs. That turns the check's PASS into exit 255 when Emacs is
killed, so the check's exit status there is not a clean signal; read its PASS/FAIL line.
