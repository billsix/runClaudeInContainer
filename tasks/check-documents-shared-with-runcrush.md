# Check that the documents shared with runCrushInContainer are the same

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 3

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

## BLUF

About 50 reference documents and tools are in both this repository and
github.com/billsix/runCrushInContainer, and each edit is copied by hand. Nothing says
when a copy was missed. Done means one command compares the two `tasks/reference/`
folders, fails on a difference that is not on a list of intended ones, and that list
gives a reason for each entry.

## Context (read first)

- **The decision** (William Emerison Six <billsix@gmail.com>, 2026-12-24): write this
  task, as its own piece of work. It came from runCrushInContainer
  `tasks/archive/2026/12/24/one-copy-of-each-reference-doc.md`, which left one copy per
  repository. It also takes over what was left of that repository's
  `tasks/archive/2026/12/24/audit-baked-reference-doc-drift.md`.
- **Which way copies go:** this repository's file is the canonical one. The banner
  "Shared across both sandboxes" says so in the documents that have it, and the tools
  say `SHARED TOOL`.
- **The differences on 2026-12-24.** Each needs reading: some are intended, because the
  two clients have different paths and features, and some may be missed copies.
  - `claude-config-layering.md`, `codegen-conventions.md`,
    `external-source-outlines.md`, `image-build-and-storage-pipeline.md`,
    `nested-podman-design.md`, `nested-run-and-gates.md`
  - `bluf-bottom-line-up-front.md`, `diversion-stack-and-scope.md` (adapted on purpose),
    `fedora-45.md`, `sandbox-capability-map.md` (adapted on purpose),
    `shell-and-gate-scripts.md` (only some sections, on purpose)
  - `bulk-edit-shell-first.md` is only in runCrushInContainer.
- **`ci_local.py`'s header still says "and its baked client copy"**, which is gone. The
  same bytes are vendored into every project's `tools/`, so change it the next time the
  tool itself changes and is copied out.

## Plan

1. Read each difference. Copy over what was missed; list what is intended, with the
   reason.
2. `tools/check_shared_documents.py OTHER_CHECKOUT`: compare every file name that both
   folders have, print the differing names, and exit with 1 if one is not on the list. A
   list entry whose files are now the same is an error too, so the list stays true.
3. Give it a make target. CI has only one of the two repositories, so it cannot run
   there; run it before a commit that touches `tasks/reference/`, and in the session-end
   sweep. Say so in `CLAUDE.md`.

## Open questions

1. Should the tool be in this repository only, given the path of the other checkout?
   Recommended: yes, because the canonical files are here, and one tool needs no copy.
