# Python language server: basedpyright from pip, no npm

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>) — **done**
2026-12-03.

**Next:** `tasks/archive/2026/12/03/python-lsp-basedpyright-fleet-sweep.md` (applied it
to every Python project); `tasks/evaluate-ty-1-as-python-language-server.md` (blocked).

## What changed and why

The house rule for the Python language server under Emacs was npm `pyright`
(`dnf install nodejs npm` + `npm install -g pyright`), written after a 2026-11 incident
in which the pip `pyright` launcher downloaded Node on first use and failed offline.
basedpyright's PyPI wheel depends on `nodejs-wheel-binaries`, so pip installs Node at
build time and nothing is fetched at run time; it also shows inlay hints, which npm
`pyright` does not. Decision (William Emerison Six <billsix@gmail.com>, 2026-12-03):
basedpyright only, everywhere, gates included. The rule, its reason and where the server
goes are in `tasks/reference/emacs-container-contract.md` ("Invariant (Python)").

## What was done

- The rule in `tasks/reference/emacs-container-contract.md` (and the inlay-hints item),
  byte-identical in github.com/billsix/runCrushInContainer, and in
  github.com/billsix/dotfiles `.ai-coding-conventions.personal.template.md`.
- A refinement found while sweeping: a server only Emacs uses gets its own venv at
  `/opt/basedpyright` (`entrypoint/install-basedpyright.sh` with
  `entrypoint/basedpyright-requirements.txt`, canonical here and copied byte-identical
  into each project), so a `USE_EMACS=0` image carries no Node; a project that also
  gates on it pins it in its `/venv` instead.
- This sandbox: the `Dockerfile` runs the install script (bind-mounted); `init.el` sets
  `lsp-pyright-langserver-command` to `basedpyright`.

Commits on branch `overnight-2026-12-03`: `ce02c78` (rule, sandbox install), `b7a72ab`
(own venv for Emacs-only installs).

## Verification

- Offline, on the github.com/billsix/multivariate-math image built with `USE_EMACS=1`
  (the same install script and pins): `podman run --network=none`, then
  `tools/check_lsp_inlay_hints.sh` on `src/crossproduct/_labels.py` gave
  `PASS: 93 inlay hints`, and `~/.cache` held no files afterwards.
- Not built here: this sandbox's own image. Its Emacs gets basedpyright at the next
  `[HOST] make image`.
