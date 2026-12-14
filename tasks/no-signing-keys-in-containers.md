# No signing key is mounted into a container: drop the `~/.gnupg` mount

**Status:** in progress (branch `no-push-credentials-in-containers`, after
`tasks/archive/2026/12/14/no-push-credentials-in-containers.md`)
**Priority:** 2
**Difficulty:** 2
**Created:** 2026-12-14 (William Emerison Six <billsix@gmail.com>). From the maintainer, after
the push-credential task flagged the mount: "is the gpg key still mounted in either of those in the
makefile or somewhere else? ... if so, remove it".
**Companion:** github.com/billsix/runCrushInContainer, `tasks/no-signing-keys-in-containers.md`.

## BLUF

`GNUPG_MOUNT` bind-mounts the host `~/.gnupg` read-write into the sandbox (through
`FILES_TO_MOUNT`, so `make shell`, `shell-exec` and `format` all get it). That puts the
maintainer's GPG private keys within an agent's reach. They could sign a commit as the maintainer,
and gpg-agent can serve an authentication subkey to SSH. A signature means the maintainer made the
commit, and agents commit unsigned, so the container has no use for the keys. Remove the
mount, add `.gnupg`/`S.gpg-agent` to the guards, and write the rule next to "commit unsigned".
Done = no `~/.gnupg` mount, guards refuse one, docs updated, format gate clean.

## Context

- References found (2026-12-14, `git grep -i gnupg`): `Makefile` (`GNUPG_*`, `FILES_TO_MOUNT`),
  `CLAUDE.md` ("What the pieces do"), `README.md` (the mount list),
  `tasks/reference/claude-config-layering.md` ("Why the host mount is `mkdir -p`"). Kept: the
  `gnupg2` package (verifying signatures needs no private key) and `GPG_TTY` in
  `entrypoint/dotfiles/.extrabashrc` (harmless without keys).
- Effect: inside the sandbox a `git commit` without `--no-gpg-sign` fails when the mounted
  `~/.gitconfig` sets `commit.gpgsign = true`. The maintainer commits on the host, and agents
  already pass `--no-gpg-sign`.
- Out of scope, raised with the maintainer: six other projects' Makefiles mount `~/.gnupg` with
  `:Z` (github.com/billsix/geometricalgebra, methodfinder, multivariate-math,
  OpenGLSuperBibleV4Code, Programming3DComputerGraphics, pyNuklear).

## Open questions

None.
