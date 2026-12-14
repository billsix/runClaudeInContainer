# No push credential is ever mounted into a container: no ssh-agent socket, no SSH key

**Status:** in progress (branch `no-push-credentials-in-containers`)
**Priority:** 2
**Difficulty:** 2
**Created:** 2026-12-14 (William Emerison Six <billsix@gmail.com>). From the maintainer:
"update runClaudeInContainer and runCrushInContainer that ssh-agent functionality should
never be mounted into a container because I do the pushing, coding agents should never do
that on my behalf."
**Companion:** github.com/billsix/runCrushInContainer, `tasks/no-push-credentials-in-containers.md`
(the same rule and guard for the Crush client).

## BLUF

The maintainer pushes; a coding agent never can. So no container, neither this sandbox nor a
project container an agent runs, may receive a push credential: no forwarded ssh-agent socket
(`SSH_AUTH_SOCK`), no SSH private key, no `~/.ssh`. Write the rule into the shared conventions and
their reference docs, and enforce it in this repo: `make shell`/`shell-exec` refuse an
`EXTRA_PODMAN_FLAGS`/`EXTRA_MOUNTS` that names one, and `entrypoint/shell.sh` refuses to start
when the container has an agent socket or a private key in `~/.ssh`. Done = rule documented in
`entrypoint/dotfiles/.claude/CLAUDE.md` and `tasks/reference/git-workflow-conventions.md`, both
guards in place and tested, format gate clean.

## Context

- **Audit (2026-12-14), every tracked file searched** for `ssh`, `SSH_AUTH_SOCK`, `agent`
  sockets, `.ssh`, `known_hosts`, `id_*`, deploy keys, `git push` and `credential`: **nothing
  mounts or passes an ssh-agent socket, `~/.ssh` or an SSH key today.** The `Makefile`'s
  `SHELL_RUN_FLAGS` mounts the project, the `~/.claude` layers, `~/.gitconfig`, `~/.gnupg`, X/
  Wayland/controller devices and the nested store; `CLAUDE_AUTH_ENV` passes only
  `CLAUDE_CODE_OAUTH_TOKEN`/`ANTHROPIC_API_KEY`. The way one could arrive is the user's own
  `EXTRA_PODMAN_FLAGS`/`EXTRA_MOUNTS` passthrough, which is what the Makefile guard covers.
- The image ships `openssh-clients` (`entrypoint/01-install-base.sh`). It stays: `git fetch`/
  `clone` over SSH from public hosts and `ssh` to other machines need no push credential, and
  without a key or agent the client cannot authenticate a push.
- The trigger: impo's first GitHub Pages publish (github.com/billsix/impo,
  `tasks/impo-make-target-per-book-and-publish.md`, "First Pages publish"). Forwarding the host
  ssh-agent into the publish container was proposed and rejected; the container now writes the
  `gh-pages` commit and the maintainer pushes it from the host.
- Out of scope, raised separately with the maintainer: the `~/.gnupg` mount (`GNUPG_MOUNT`), which
  puts the maintainer's signing keys in the container.

## Plan

1. `entrypoint/dotfiles/.claude/CLAUDE.md`: a short rule next to "Git: I commit, you don't".
2. `tasks/reference/git-workflow-conventions.md`: the rule with its reasons and the
   commit-in-container, push-from-host pattern.
3. `tasks/reference/claude-config-layering.md`: what is never mounted, and the two guards.
4. `Makefile`: a parse-free recipe guard on `shell` and `shell-exec`.
5. `entrypoint/shell.sh`: the in-container refusal.
6. `README.md` and `CLAUDE.md`: one line each.
7. Verify both guards (refuse and pass cases); `make format`.

## Open questions

None.
