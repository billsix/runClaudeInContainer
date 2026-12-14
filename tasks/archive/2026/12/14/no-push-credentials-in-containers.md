# No push credential is ever mounted into a container: no ssh-agent socket, no SSH key

**Done 2026-12-14** (branch `no-push-credentials-in-containers`). Requested by William
Emerison Six <billsix@gmail.com>: "update runClaudeInContainer and runCrushInContainer
that ssh-agent functionality should never be mounted into a container because I do the
pushing, coding agents should never do that on my behalf." Companion:
github.com/billsix/runCrushInContainer, the task of the same name (the same rule and
guards in the Crush client).

## What was done

- **The rule** went into the shared conventions,
  `entrypoint/dotfiles/.claude/CLAUDE.md`, as "Pushing is mine: no push credential ever
  enters a container". No ssh-agent socket (gpg-agent's SSH socket included), SSH
  private key, `~/.ssh`, deploy key or push token goes into the sandbox or into any
  project container. When work ends in a push, the container builds the commit and the
  maintainer runs `git push` on the host. The "Stage, then stop" line in both that file
  and `tasks/reference/git-workflow-conventions.md` changed from "never `git push`
  unless I ask" to "never `git push` at all".
- **The reasons and the pattern** are in `tasks/reference/git-workflow-conventions.md`
  ("Pushing is mine"). That includes why the narrow variants (a deploy key or token for
  one repo, used only by a target the maintainer runs) were rejected for impo's first
  Pages publish too. `tasks/reference/claude-config-layering.md` gained "What is never
  mounted: push credentials".
- **Makefile guard:** `NO_PUSH_CREDENTIALS`, the first recipe line of `shell` and
  `shell-exec`. It refuses an `EXTRA_PODMAN_FLAGS`/`EXTRA_MOUNTS` containing
  `SSH_AUTH_SOCK`, `ssh-agent`, `/agent.`, `S.gpg-agent.ssh`, `keyring/ssh`, `.ssh` or
  the host's own `$SSH_AUTH_SOCK` value. The value has to be in the list because the
  host shell expands `$SSH_AUTH_SOCK` before make sees the flags.
- **Container guard:** `entrypoint/shell.sh` exits 1 before any setup when
  `SSH_AUTH_SOCK` is set or a file under `~/.ssh` contains `PRIVATE KEY`.
- `README.md` ("Mounting extra directories") and `CLAUDE.md` ("Conventions for changing
  this repo") each gained one line.

## Findings

- **Audit, every tracked file searched** for `ssh`, `SSH_AUTH_SOCK`, agent sockets,
  `.ssh`, `known_hosts`, `id_*`, deploy keys, `git push` and `credential`. Nothing
  mounted or passed an ssh-agent socket, `~/.ssh` or an SSH key before this change. The
  only way one could arrive was the user's `EXTRA_PODMAN_FLAGS`/`EXTRA_MOUNTS`
  passthrough, which the Makefile guard now covers.
- `openssh-clients` stays in the image. Fetching over SSH and `ssh` to another machine
  need no push credential, and without a key or agent the client cannot authenticate a
  push.
- The guards stop the common mistakes, not a determined user: anyone can still type a
  `podman run` by hand. The rule is what binds an agent.
- **Not changed, raised with the maintainer:** `GNUPG_MOUNT` mounts the host `~/.gnupg`
  read-write. It holds the signing keys (two in `private-keys-v1.d` on 2026-12-14) and a
  `S.gpg-agent.ssh` socket file. GnuPG can serve an authentication subkey to SSH, so
  this mount sits next to the rule even though it is not an ssh-agent mount.
- **Not changed (pre-existing):** when `make shell-exec` runs as root inside a sandbox,
  the nested-store trap's `podman unshare rm -rf` fails ("please use unshare with
  rootless") and leaves `~/.cache/runclaude-nested.*` behind. runCrushInContainer's
  client Makefile already falls back to a plain `rm -rf` when `id -u` is 0; this repo's
  does not.

## Verification

- `make -n shell-exec CMD=true EXTRA_PODMAN_FLAGS=…` refused every credential form
  tried: a `/tmp/ssh-…/agent.N` mount, `-e SSH_AUTH_SOCK=…`, the gpg-agent SSH socket,
  the GNOME keyring socket, `~/.ssh`, the systemd `ssh-agent.socket`, and a custom path
  equal to the host's `$SSH_AUTH_SOCK`. The same check on `EXTRA_MOUNTS` refused
  `~/.ssh`. A plain project mount `-e FOO=1` and empty flags both reached the
  `podman run`. `make help` still parses.
- `entrypoint/shell.sh` with a fake `HOME`: no `~/.ssh` and a `~/.ssh` holding only
  `known_hosts` both run the payload. `SSH_AUTH_SOCK` set and a `PRIVATE KEY` file under
  `~/.ssh` both exit 1 with the message. In the real `claudecontainer` image
  (`podman run … /shell.sh`), `-e SSH_AUTH_SOCK=…` exited 1 and a plain run printed the
  payload.
- The format gate (shfmt over `entrypoint/*.sh`) is clean. It was run with the
  `podman run` command `make format` uses, without the target's `image` prerequisite.
  After the edits, `make shell-exec` could not start in the agent's sandbox: editing
  `entrypoint/dotfiles/.claude/CLAUDE.md` replaced its inode, which left the session's
  `~/.claude/CLAUDE.md` bind mount pointing at a deleted file (the gotcha in
  `tasks/reference/claude-config-layering.md`, "Editing workflow"). A new `make shell`
  fixes it. `entrypoint/shell.sh` keeps mode 755.
