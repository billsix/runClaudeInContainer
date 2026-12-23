# Mount only the display and sound sockets, not all of `$XDG_RUNTIME_DIR`

**Status:** proposed; approach approved by William Emerison Six <billsix@gmail.com>
(2026-12-23), work not started

**Priority:** 1

**Difficulty:** 4

**Created:** 2026-12-23

**Spans:** this repo first; then the projects under "Fan-out". The rule's text is
mirrored in github.com/billsix/runCrushInContainer.

## BLUF

`make shell` mounts the host's whole `$XDG_RUNTIME_DIR` into the sandbox, for Wayland
and sound. That directory also holds the ssh and gpg agents' sockets, which must never
enter a container. Done means the sandbox gets only the Wayland, PulseAudio and PipeWire
sockets, a guard refuses to start if an agent socket is visible, graphical programs and
nested podman still work, and the same change has a task in each project that has the
mount.

## Why

The rule, and where it was decided:

- `tasks/archive/2026/12/14/no-push-credentials-in-containers.md`: no ssh-agent socket
  enters a container, gpg-agent's SSH socket included, because the maintainer does the
  pushing. That audit searched the tracked files for agent sockets by name, so it missed
  a mount of the directory that contains them.
- `tasks/archive/2026/12/14/no-signing-keys-in-containers.md`: no gpg-agent socket
  either, because a signature means that the maintainer made the commit.
- `tasks/reference/git-workflow-conventions.md`, "Pushing is mine: no push credential
  ever enters a container": the reasons. A forwarded agent lets every process in the
  container sign with the maintainer's key.

## Context (read first)

- `Makefile`, `WAYLAND_FLAGS_FOR_CONTAINER`:
  `-v "${XDG_RUNTIME_DIR}:${XDG_RUNTIME_DIR}"`.
- **Seen in a running sandbox, 2026-12-23** (listed only; nothing connected to them):
  `gcr/ssh`, `gnupg/S.gpg-agent.ssh` and `gnupg/S.gpg-agent` under `/run/user/1000`.
  Whether the agents hold unlocked keys was not tested.
- **The guards miss it.** `NO_PUSH_CREDENTIALS` and `NO_SIGNING_KEYS` in the `Makefile`
  look only at `EXTRA_PODMAN_FLAGS` and `EXTRA_MOUNTS`; `entrypoint/shell.sh` looks at
  `SSH_AUTH_SOCK`, `~/.ssh` and `~/.gnupg`.
- **Other sockets come in too,** the session D-Bus (`bus`) and systemd's user directory
  among them. Through those a process can probably start programs on the host. Not
  tested, but it is a second reason to mount sockets one by one.
- **runCrushInContainer** does not mount the directory: its client passes no display.
- **A working example:** github.com/billsix/spimulator `Makefile`, `WAYLAND_SOCKET` and
  `GUI_DISPLAY_FLAGS`, mounts the Wayland socket alone. `realpath` also follows WSL's
  link into `/mnt/wslg`, and gives nothing when there is no socket, so programs use X11.

## Plan

1. `Makefile`: give the container a runtime directory of its own (a tmpfs, mode 0700),
   and mount into it only the sockets that exist: `$WAYLAND_DISPLAY`, `pulse/native` and
   `pipewire-0`. Set `WAYLAND_DISPLAY` only when its socket is there.
2. **Nested podman uses that directory.** Remove `NESTED_PODMAN_RUNTIME_TMPFS`, which
   hides the host's `libpod/` and is not needed once the host's directory is gone, and
   update its row in `tasks/reference/nested-podman-design.md`.
3. Guard: `entrypoint/shell.sh` refuses to start when an ssh-agent or gpg-agent socket
   is visible in the runtime directory, as it does for `SSH_AUTH_SOCK`. Do this after
   step 1, or the sandbox will not start.
4. Add "nor the whole of `$XDG_RUNTIME_DIR`" to the rule, in
   `entrypoint/dotfiles/.claude/CLAUDE.md`,
   `tasks/reference/git-workflow-conventions.md` and their runCrushInContainer mirrors.
   Correct `tasks/reference/claude-config-layering.md`, "What is never mounted", which
   says that no mount carries a push credential.
5. Update the display-flags item in the personal template (github.com/billsix/dotfiles
   `.ai-coding-conventions.personal.template.md`).
6. Add the per-project tasks below.

## Verify

- In a new sandbox, `find "$XDG_RUNTIME_DIR" -type s` lists only the mounted sockets.
- `make -n shell` with and without `WAYLAND_DISPLAY`, and with a link for the socket.
- `make shell NESTED_PODMAN=1`, then `podman build` and `podman run` inside it.
- [HOST], by the maintainer: a Wayland program, an X11 program and a sound from the
  sandbox. An agent cannot relaunch its own sandbox, so this needs a new session.

## Fan-out

These 18 mount the whole directory in the same way (searched 2026-12-23). An agent that
runs a project's container from inside the sandbox is covered by step 1; the maintainer
running one on the host is not.

apue, CodeTheClassics, Craft, duckgamevst, geometricalgebra, gltron, graphicalcontainer,
hanoi (three Makefiles), McNopperOpenGL, multivariate-math, OpenGLSuperBibleV4Code,
openglredbook4.5, Programming3DComputerGraphics, programmingFromTheGroundUp, sb7code,
smalltalk, smc, spimulator (`pgu/Makefile`).

- hanoi has its task already, `tasks/egui-does-not-open-on-wsl.md`: the same change also
  fixes Wayland on WSL.
- imps' gzdoom and mineclonia mount only the socket, by name. They need no change for
  this rule.
- Create the others once steps 1 to 3 work here, so that each task can point to a tested
  pattern.
