# Nested-store cleanup fails when the sandbox's own Makefile runs as root

**Done:** 2026-12-08. William Emerison Six <billsix@gmail.com> approved the work after
the session-end sweep proposed it.

**Touches:** this repo (`Makefile`) and github.com/billsix/runCrushInContainer
(`client/Makefile`).

## Problem

The `dir`-store cleanup traps ran `$(CONTAINER_CMD) unshare rm -rf "$STORE"`. That works
for a rootless podman, the usual case on the host. Running either sandbox's own
`make shell-exec` or `make shell` inside a sandbox runs it as root. There
`podman unshare` refuses ("please use unshare with rootless"), so the `rm` never ran and
the store directory leaked under `NESTED_PODMAN_STORE_BASE`. The cleanup log showed
`== rm exit=125` and `== LEFTOVER: …`. It was seen on 2026-12-01
(`tasks/archive/2026/12/01/shell-exec-checks-image-exists-across-projects.md`) and twice
on 2026-12-08.

## Fix

The four traps changed: `shell` and `shell-exec` in this repo's `Makefile`, and the same
two in runCrushInContainer's `client/Makefile`. Each now runs:

```sh
if [ "$(id -u)" = 0 ]; then rm -rf "$STORE"; else podman unshare rm -rf "$STORE"; fi
```

Root already overrides the layer directories' modes (`CAP_DAC_OVERRIDE`), so it needs no
user namespace. The comment above each pair of traps says so. The rootless host path is
unchanged. Why it needs `unshare`:
`tasks/archive/2026/11/08/nested-store-cleanup-permission-denied.md`.

## Verification (2026-12-08, as root inside the sandbox, `NESTED_PODMAN=1`)

- Each repo ran `make shell-exec CMD=true`. Both cleanup logs got a new block with
  `== rm exit=0` and `== clean`, and no `*-nested.*` directory was left under
  `/root/.cache`. The `master` Makefile, run the same way, still logged `rm exit=125`
  and `LEFTOVER`.
- In this repo, the `shell-exec` container itself failed with status 127 on both the
  branch and `master`: "crun: mount `…/entrypoint/dotfiles/.claude/CLAUDE.md` to
  `root/.claude/CLAUDE.md`: No such file or directory".
  - **Cause:** the sandbox's bind mount of that file was left pointing at a deleted
    inode (`/proc/self/mountinfo` showed `…/CLAUDE.md//deleted`). A merge replaced the
    file mid-session.
  - This failure is unrelated to the trap, and it clears when the sandbox is relaunched.
    The trap's cleanup was verified anyway, because it runs after the failed container.
- runCrushInContainer's host-side check is a separate task, still blocked on a nested
  client exit on the host: its `tasks/nested-store-cleanup-permission-denied.md`.
