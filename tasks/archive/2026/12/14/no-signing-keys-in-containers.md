# No signing key is mounted into a container: drop the `~/.gnupg` mount

**Done 2026-12-14** (branch `no-push-credentials-in-containers`, after
`tasks/archive/2026/12/14/no-push-credentials-in-containers.md`). Requested by William
Emerison Six <billsix@gmail.com> after that task flagged the mount: "is the gpg key
still mounted in either of those in the makefile or somewhere else? ... if so, remove
it". Companion: github.com/billsix/runCrushInContainer, the task of the same name.

## What was done

- **Removed** `GNUPG_FILE`/`GNUPG_REAL_PATH`/`GNUPG_MOUNT` from the `Makefile`, along
  with the mount's entry in `FILES_TO_MOUNT`. `make shell`, `shell-exec` and `format`
  all used that variable, and none of them mounts the host `~/.gnupg` now.
- **Guards**, next to the push-credential ones:
  - `NO_SIGNING_KEYS`, a second recipe line in `shell` and `shell-exec`, refuses an
    `EXTRA_PODMAN_FLAGS`/`EXTRA_MOUNTS` that contains `.gnupg` or `S.gpg-agent`.
  - `entrypoint/shell.sh` exits 1 when `~/.gnupg/private-keys-v1.d` is not empty or
    `~/.gnupg/secring.gpg` exists.
- **Rule:** the "commit unsigned" paragraph of `entrypoint/dotfiles/.claude/CLAUDE.md`
  now says no signing key enters a container.
  `tasks/reference/git-workflow-conventions.md` ("Pushing is mine", "Signing keys stay
  out too") gives the reasons, and `tasks/reference/claude-config-layering.md` records
  that the mount is gone.
- `CLAUDE.md` and `README.md` no longer list `~/.gnupg` among the mounts.
- **Kept:** the `gnupg2` package (verifying a signature needs no private key) and
  `GPG_TTY` in `entrypoint/dotfiles/.extrabashrc` (harmless without keys).

## Findings

- **What the mount exposed:** the host `~/.gnupg`, read-write, with `:z`. On 2026-12-14
  it held two private keys and a `S.gpg-agent.ssh` socket file. Those keys could sign a
  commit as the maintainer, and gpg-agent can serve an authentication subkey to SSH.
- **Effect:** in a container, a `git commit` without `--no-gpg-sign` now fails when the
  mounted `~/.gitconfig` sets `commit.gpgsign = true`. The maintainer commits on the
  host, and agents already pass `--no-gpg-sign`.
- **Not changed, raised with the maintainer:** six other projects' Makefiles mount
  `~/.gnupg` with `:Z`: github.com/billsix/geometricalgebra,
  github.com/billsix/methodfinder, github.com/billsix/multivariate-math, and the
  OpenGLSuperBibleV4Code, Programming3DComputerGraphics and pyNuklear checkouts.

## Verification

- `make -n shell-exec CMD=true`: `EXTRA_PODMAN_FLAGS` with `~/.gnupg` and with a
  gpg-agent socket were both refused, and a plain project mount ran. The default command
  line contains no `gnupg`.
- `entrypoint/shell.sh` with a fake `HOME`:
  - no `~/.gnupg`, or an empty `private-keys-v1.d`: runs the payload;
  - a key file in `private-keys-v1.d`: exits 1 with the message.
- The format gate (shfmt and mdformat) is clean. `entrypoint/shell.sh` keeps mode 755.
- **Re-applied onto GitHub's `master` (`09f6a08`).** The local `master` had been rebuilt
  by a rebase onto a stale `origin/master`, which duplicated 80 commits. It was saved as
  `backup/master-2026-12-13` and reset to `github/master`, and both tasks were
  cherry-picked onto it on branch `no-credentials-in-containers`. The conflicts were
  upstream's Markdown rewrap; each was resolved by keeping upstream's text and
  re-applying the change. The guard tests and the gate were rerun there.
