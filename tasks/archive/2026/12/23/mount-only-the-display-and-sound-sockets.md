# Mount only the display and sound sockets, not all of `$XDG_RUNTIME_DIR`

**Completed:** 2026-12-23, on branch `mount-only-the-display-and-sound-sockets` in each
repository

**Created:** 2026-12-23 (approach approved by William Emerison Six <billsix@gmail.com>)

`make shell` mounted the host's whole `$XDG_RUNTIME_DIR` for Wayland and sound. That
directory also holds the ssh and gpg agents' sockets, which must never enter a container
(`tasks/archive/2026/12/14/no-push-credentials-in-containers.md`,
`tasks/archive/2026/12/14/no-signing-keys-in-containers.md`; the reasons are in
`tasks/reference/git-workflow-conventions.md`, "Pushing is mine"). The December 14 audit
searched for agent sockets by name, so it missed a mount of the directory that contains
them.

## What was done

- **Here:** the sandbox has a runtime directory of its own (`/run/user/0`, a tmpfs), and
  gets the Wayland, PulseAudio and PipeWire sockets one by one, each only if it exists.
  The nested podman uses that directory, so `NESTED_PODMAN_RUNTIME_TMPFS` is gone. The
  `Makefile` refuses extra mounts of the host's directory or of `gcr/ssh`, and
  `entrypoint/shell.sh` refuses to start if an agent's socket is in the container's
  directory.
- **runCrushInContainer:** the same refusals and the same rule; its client never mounted
  the directory. **dotfiles:** the display item of the project template.
- **The rule and the block to copy:**
  `tasks/reference/shell-exec-and-container-template.md`, "Display and sound sockets".
- **The 18 projects that had the mount** (20 Makefiles), each with its own archived
  task: apue, CodeTheClassics, Craft, duckgamevst, geometricalgebra, gltron,
  graphicalcontainer, hanoi, McNopperOpenGL, multivariate-math, OpenGLSuperBibleV4Code,
  openglredbook4.5, Programming3DComputerGraphics, programmingFromTheGroundUp, sb7code,
  smalltalk, smc, spimulator (`pgu/Makefile`). hanoi's record is
  `tasks/egui-does-not-open-on-wsl.md` there, open until it is tried on WSL. Only the
  programs that play sound get the sound sockets: CodeTheClassics, duckgamevst, gltron
  and smc. imps' gzdoom and mineclonia already mounted the socket by name.
- A script, `tasks/adhoc/mount-only-the-display-and-sound-sockets/convert_makefile.py`
  (in the history), converted all but duckgamevst's.

## Decisions

- **Settings that force Wayland go with the socket.** `XDG_SESSION_TYPE=wayland` and
  `PYOPENGL_PLATFORM=egl` were always set; without a Wayland socket they break X11, so
  they are now passed only when the socket exists.
- **`realpath` on the socket** follows WSL's link into `/mnt/wslg`, and is empty when
  nothing is there.
- **`test -S`, not `find -type s`, in the guard:** `find` does not see a socket that is
  mounted by itself.
- The session D-Bus no longer comes in. Through it a process could probably have started
  programs on the host.

## Checks

- `make -n shell` with a socket, without one, with an empty `XDG_RUNTIME_DIR` and with a
  WSL-style link; the refusals, each tried.
- A sandbox launched inside this one: the three sockets connect, no agent's socket is
  there, and the nested podman runs and builds an image on native overlay.
- In 12 projects, a container connected to each mounted socket and had no agent's
  socket; in apue the socket was there. GLFW chose Wayland with the socket and X11
  without it. hanoi's egui opened on X11 with a link that led nowhere.
- Only `make -n` in graphicalcontainer, McNopperOpenGL, multivariate-math,
  openglredbook4.5 and sb7code: no image of theirs was at hand.

**Not checked:** a Wayland program, an X11 program and a sound from a relaunched sandbox
on a real desktop. An agent cannot relaunch its own sandbox, so a sandbox started before
this change still has the whole directory.
