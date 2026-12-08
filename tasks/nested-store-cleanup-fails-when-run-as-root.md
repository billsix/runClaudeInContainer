# Nested-store cleanup fails when the sandbox's own Makefile runs as root

**Status:** proposed — needs go-ahead

**Priority:** 7

**Difficulty:** 2

**Created:** 2026-12-08, from the session-end sweep of the Haskell records batch
(William Emerison Six <billsix@gmail.com>'s session).

**Touches:** this repo (`Makefile`) and github.com/billsix/runCrushInContainer
(`client/Makefile`).

## BLUF

The `dir`-store cleanup traps run `$(CONTAINER_CMD) unshare rm -rf "$STORE"`. That works
for a rootless podman, the usual case on the host. But when either sandbox's own
`make shell-exec` (or `make shell`) runs inside a sandbox, it runs as root, and
`podman unshare` refuses: "please use unshare with rootless". The `rm` never runs, and
the store directory stays behind under `NESTED_PODMAN_STORE_BASE`. The task is done when
the trap deletes the store in both cases, and a nested run as root logs `== clean`.

## Context

- **The trap lines:**
  - this repo's `Makefile`: the `shell` and `shell-exec` recipes, each the
    `unshare rm -rf "$$STORE"` line;
  - runCrushInContainer `client/Makefile`: the same two recipes. Find them with
    `grep -n "unshare rm -rf"`.
- **Why `unshare` is there:** runCrushInContainer
  `tasks/nested-store-cleanup-permission-denied.md` (blocked, host side) and this repo's
  `tasks/archive/2026/11/08/nested-store-cleanup-permission-denied.md`. A rootless user
  can't delete the inner rootful podman's mode-555 layer directories without the user
  namespace. Root can, because it has `CAP_DAC_OVERRIDE`.
- **Seen:**
  - 2026-12-01: noted in passing in
    `tasks/archive/2026/12/01/shell-exec-checks-image-exists-across-projects.md`.
  - 2026-12-08: twice, once in each repo, each logging `== rm exit=125` and
    `== LEFTOVER: /root/.cache/<repo>-nested.*` to the cleanup log. The leftovers were
    empty, about 8 KB each, and were removed by hand.

## Plan

1. In all four traps, run `rm -rf "$STORE"` directly when the user is root, and keep
   `$(CONTAINER_CMD) unshare rm -rf` otherwise. One possible shape:
   `if [ "$$(id -u)" = 0 ]; then rm -rf "$$STORE"; else $(CONTAINER_CMD) unshare rm -rf "$$STORE"; fi`.
2. Verify inside the sandbox: run `make shell-exec CMD=true` in each repo, check that
   the cleanup log's new block says `== clean`, and check that no `*-nested.*` directory
   is left.
3. The rootless host path is unchanged. runCrush's blocked task still covers its host
   check.
