# Check every project in the fleet against the container template

**Status:** in progress (go-ahead William Emerison Six <billsix@gmail.com>, 2026-12-21:
"go ahead with the fleet conformance check")

**Priority:** 4

**Difficulty:** 6

**Created:** 2026-12-21 (William Emerison Six <billsix@gmail.com>: "make a follow up
task in runClaudeInContainer to do the same test for all my repos in /mnt/sda1/")

## BLUF

Run, on every project of the maintainer's that has a container, the conformance check
github.com/billsix/programmingFromTheGroundUp got on 2026-12-21: compare its
`Dockerfile`, `Makefile` and `entrypoint/` against the container template and list each
drift. Done means a dated drift table (one row per repository, one column per check),
and for each repository either a fix on its own branch or a recorded reason the drift is
deliberate.

## Context

- **The spec:** the "Project template" tiers in github.com/billsix/dotfiles
  `.ai-coding-conventions.personal.template.md` (the read-on-demand half of the personal
  overlay), "Quick conformance check for a new project" at its end; `shell-exec` and the
  shared flag block: `tasks/reference/shell-exec-and-container-template.md`; mdformat:
  `tasks/reference/soft-line-length.md`.
- **The worked example:** programmingFromTheGroundUp
  `tasks/archive/2026/12/21/template-conformance.md` (seven findings, one of them wrong
  on a second look; seven commits).
- **Overlaps, not duplicates:** `tasks/standardize-project-container-template.md`
  decides the standard for mounts, `shell.sh` and flag names where the contract is
  silent; this task applies the standard that exists. Where a check meets one of that
  task's "Still open" items, record the drift and leave the decision there.
  `tasks/emacs-contract-conformance.md` already covers `.emacs.d`; skip it here.
- **The fleet (2026-12-21):** 37 git checkouts in the maintainer's work disk. Two are
  upstream-only (no `billsix` or local-IP remote) and are skipped by rule. 25 of the
  remaining 35 have a top-level `Dockerfile`; several keep it in a subfolder
  (runCrushInContainer `client/`, billsEmacsConfigs `python/`, impo's per-book folders),
  so discover with `git ls-files '*Dockerfile*'`, not by a top-level `ls`. The sandboxes
  themselves (this repo and runCrushInContainer) are runners, not projects, and follow
  their own `CLAUDE.md`.

## The checks (from the programmingFromTheGroundUp pass)

01. `FROM registry.fedoraproject.org/fedora:45` and the dnf cache idiom.
02. No `--skip-unavailable` on a `dnf install` (it hides a renamed package; the build
    should fail instead). Dropping it needs an image build to prove every name resolves.
03. `CONTAINER_CMD` detection; `PODMAN_RUN_FLAGS` on every `run`.
04. The whole repo mounted at a `REPO_MOUNT`, not selected folders.
05. `shell-exec` present, sharing `SHELL_RUN_FLAGS` with `shell`; `shell.sh` ends in
    `exec bash "$@"`.
06. `-it` only on targets that need a terminal.
07. Markdown formatted by the shared mdformat files, byte-identical to this repo's.
08. `format.sh` runs every step and fails if any failed; an exit hook `cd`s to the repo
    root.
09. Book projects: built files in `output/<proj>/`, `.nojekyll` in the HTML; release
    files (if the project releases) in `output/release/`.
10. `.dockerignore` trims `.git`, built output and image tars; a pushed image bakes its
    source.

## Traps the example hit

- **Mounting the whole repo widens what `format.sh` reaches.**
  programmingFromTheGroundUp's `find .` would have reached `upstreamSource/`'s upstream
  C; check each format script's paths against vendored or upstream folders, which are
  never formatted.
- **Read a script before quoting its ending.** One finding there ("`html.sh` ends with
  `exec bash`") came from reading two files' output run together.
- **The first mdformat pass reflows many files;** commit it apart from the tooling.
- **A Fedora bump can add warnings that are not the project's:** see
  `tasks/reference/fedora-45.md` ("Editors and TeX", the `array.sty` note).

## Plan

1. Read-only pass: the drift table, written as a frozen review record at
   `tasks/review/<YYYY>/<MM>/<DD>/fleet-template-conformance.md` (decision 1), with each
   repo's deliberate variations from its own `CLAUDE.md`. Never edited afterwards; the
   per-repository tasks cite its rows.
2. Per repository, a task in that repository naming its drifts; the fixes on a branch
   each, unsigned, one image build per repository (never two builds at once).
3. Mirror any template-text fix into runCrushInContainer.

## Decisions

1. The drift table is a frozen review record under `tasks/review/`, not a reference doc:
   it is a snapshot of one day's state (William Emerison Six <billsix@gmail.com>,
   2026-12-21: "yes, frozen review record").

## Open questions

None.
