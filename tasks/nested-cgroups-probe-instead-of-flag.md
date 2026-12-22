# Nested runs keep cgroups where the cgroup tree is writable

**Status:** proposed — needs go-ahead

**Priority:** 7

**Difficulty:** 3

**Follows:** `tasks/archive/2026/12/21/nested-cgroups-why-off-and-how-to-restore.md`

## BLUF

Every converted project Makefile adds `--cgroups=disabled` to inner `podman run`s when
`NESTED_PODMAN=1`, which silently drops any `--memory`/`--cpus`/`--pids-limit`, breaks
`podman stats`/`top`, and accounts a runaway inner build against the whole sandbox. On
the current host stack the sandbox's cgroup tree is writable and none of that is needed.
Done means the flag is added only when `/sys/fs/cgroup` is not writable, in the template
spec, the two sandboxes and every converted project.

## Context

- The measurements and the reasoning: `tasks/reference/nested-podman-design.md`, "What
  `--cgroups=disabled` costs, and turning cgroups back on".
- The convention line today:
  `PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),--cgroups=disabled)`.
- The proposed line (tested in the sandbox 2026-12-21: expands to nothing there, and to
  nothing when `NESTED_PODMAN` is unset):
  `PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),$(if $(shell test -w /sys/fs/cgroup/cgroup.subtree_control || echo ro),--cgroups=disabled))`.
  It keeps the `NESTED_PODMAN` condition because on a host a non-root `test -w` on the
  root-owned tree fails, which would add the flag there.
- Mirrors: runCrushInContainer's `client/Makefile`, and the github.com/billsix/dotfiles
  `.ai-coding-conventions.personal.template.md` spec.

## Plan

1. Test the line on a host (`make -n`) and in a sandbox on an older stack if one is
   available.
2. Change the template spec and the two sandboxes; then each converted project's
   Makefile, in one fleet pass.
3. One nested gate per project type (a C build, a Python test) with the new line.

## Open questions

1. Is getting resource limits and `podman stats` back in nested runs worth a change to
   every project's Makefile, given that no project uses them today? (Agent's view: low
   priority; the main gain is that a runaway inner build is contained in its own
   cgroup.)
