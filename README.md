# runClaudeInContainer

A Podman-based Fedora dev sandbox for running
[Claude Code](https://claude.com/claude-code) (and doing general development) inside a
disposable container, with your host's Claude configuration, git identity, and project
directories bind-mounted in (never your SSH or GPG keys).

The image is a "batteries-included" Fedora 45 box: compilers and runtimes for a couple
dozen languages, build tooling, debuggers/profilers, graphics dev libraries, a
scientific-Python stack, databases, networking/security tools, and editors — plus the
Claude Code native binary.

## Requirements

- [Podman](https://podman.io/)
- `make`
- A host `~/.claude` directory (for Claude auth/sessions) — optional but recommended
- For GUI apps: an X11 or Wayland session on the host

## Auth — staying logged in

**Log in through the browser once, and it sticks.** `make shell` bind-mounts the **two**
files Claude Code keeps its auth in, so a fresh browser login is needed only rarely
(roughly monthly, or after `/logout`) — not every run:

1. **`~/.claude/` — your credentials & sessions.** Holds `.credentials.json` (the OAuth
   tokens, which auto-refresh), your sessions, and agent memory (design:
   `tasks/reference/claude-config-layering.md`).

2. **`~/.claude.json` — your onboarding state.** Holds `hasCompletedOnboarding` and your
   account info. It's a **sibling** of `~/.claude`, so the mount above doesn't cover it,
   and `make shell` mounts it separately (seeding an empty `{}` on the host the first
   time). Without it Claude finds no onboarding record and shows the **"Select login
   method"** menu on every launch, even with valid credentials. Both files are created
   for you on first `make shell`.

Both mounts are automatic — sign in once and you're done.

### Optional: a long-lived token for headless / scripted use

If you run Claude Code **non-interactively** (`claude -p "…"`, CI, cron) and want auth
independent of the mounted login, generate a ~1-year token. **This is not needed for the
interactive login above** — and it does *not* silence the interactive menu (that menu is
gated on onboarding state, item 2 above, not on this token):

```sh
claude setup-token                    # prints a token; uses your existing SUBSCRIPTION
# then add to your ~/.bashrc / ~/.zshrc so it's always set:
export CLAUDE_CODE_OAUTH_TOKEN=...
```

The env var name is **`CLAUDE_CODE_OAUTH_TOKEN`** (same on host and in the container).
It is read from your host environment and **never stored in this repo**. `make shell`
only adds the `-e` passthrough when the variable is actually set, so leaving it unset
changes nothing. *(Forks that bill per-token instead of a subscription can export
`ANTHROPIC_API_KEY` instead — also passed through — but that uses the metered Console
API, not a subscription.)* Until a token is set, `make shell` prints a short reminder at
startup. A token crosses to the container only if it's **exported**
(`declare -p CLAUDE_CODE_OAUTH_TOKEN` shows `declare -x`, not `--`) and only a **fresh**
sandbox picks up a new export.

## Quick start

```sh
make image                  # build the OCI image (tagged "claudecontainer"); nothing else builds it
make image NO_CACHE=1       # ^ from scratch, on the newest base image
make shell                  # interactive shell in an ephemeral (--rm) container
make shell NESTED_PODMAN=1  # ^ same, but also able to run `podman` inside the sandbox
make shell NESTED_PODMAN=1 KVM=1  # ^ and with /dev/kvm passed in, for an emulator in a nested container
make shell-exec SCRIPT=path/to/script.sh   # run a script in that same env (no TTY), then exit
make shell-exec CMD='some command'         # ^ or an inline command
```

Inside the shell you start at `/`, with your current project mounted at
`/<project-dir-name>`. Run `claude` to launch Claude Code.

`make shell-exec` is the batch twin of `make shell`: the same container and mounts
(graphics and `NESTED_PODMAN=1` included), but it runs a script (`SCRIPT=`,
repo-relative, run from the repo root) or an inline `CMD=` and exits, instead of
dropping you into bash — for ad-hoc or CI use. `SCRIPT=` is best for anything
non-trivial; `CMD=` is for simple one-liners (a `$VAR` in `CMD=` expands on the host,
and single quotes in it need care).

To run containers *inside* the sandbox (podman-in-podman), add `NESTED_PODMAN=1` — see
[Building containers inside the sandbox](#building-containers-inside-the-sandbox-nested-podman).

`make help` lists the available targets.

**Forking this for your own use?** See `FORKING.md`. In short: put your personal
conventions in `~/.ai-coding-conventions.personal.md` (copy the template from
`entrypoint/dotfiles/.claude/ai-coding-conventions.personal.example.md`), optionally put
a read-on-demand project-template spec in
`~/.ai-coding-conventions.personal.template.md`, swap the dotfiles, and build with
`make image USE_EMACS_CONFIG=0` if you don't want the vendored Emacs config.

## How it works

The build (`Dockerfile`):

1. `FROM registry.fedoraproject.org/fedora:45`, then `dnf upgrade`.
2. Runs `entrypoint/01-install-base.sh` to `dnf install` the full toolchain (~460
   packages). The package list lives in that script — host-runnable on its own
   (`sudo ./entrypoint/01-install-base.sh` on a bare Fedora box), not just at build time
   — while the dnf cache mounts (which keep rebuilds fast) stay in the `Dockerfile`.
3. Runs `entrypoint/01b-install-binary-tools.sh` (shfmt, which Fedora 45 does not
   package; `make format` runs it).
4. Installs Claude Code via `curl -fsSL https://claude.ai/install.sh | bash`, then Lean
   via `entrypoint/install-lean.sh`.
5. Copies `entrypoint/dotfiles/` into `/root/` (bash prompt, Emacs config, the tracked
   `.claude/` conventions) and the nested podman's storage and containers config. These
   change most often, so they come last and an edit rebuilds only these layers.
6. `ENTRYPOINT` is `/entrypoint.sh` (which just `exec bash`).

The run (`make shell`) mounts, on top of the image:

- The current working directory at `/<project-dir-name>` (`:Z` SELinux relabel).
- Host `~/.tmux.conf`, `~/.gitconfig` and `~/.vimrc` — **only if they exist** on the
  host — and always `~/.claude` and `~/.claude.json` (created on the host if missing).
- The repo-tracked `CLAUDE.md` and `commands/` from `entrypoint/dotfiles/.claude/`,
  layered over the host `~/.claude` mount, plus this repo's `tasks/reference/` at
  `~/.claude/reference/` (reference docs the `CLAUDE.md` cites **read-on-demand** at
  task triggers: the coding standards, the conventions' topic docs, the nested-podman
  docs, and the shared checker scripts). This keeps your conventions, slash commands,
  and those reference docs in version control while auth, sessions, and credentials
  still come from the host mount.
- Your **personal overlay**: the tracked `CLAUDE.md` `@`-imports
  `~/.claude/ai-coding-conventions.personal.md`, over which `make shell` mounts your
  host's `~/.ai-coding-conventions.personal.md` (auto-created empty if absent). This is
  where your own identity, project→URL mapping, and mount layout go, so the portable
  conventions stay maintainer-agnostic. See `FORKING.md` and
  `entrypoint/dotfiles/.claude/ai-coding-conventions.personal.example.md`.
- Your **personal template spec** (optional): `make shell` mounts your host's
  `~/.ai-coding-conventions.personal.template.md` at
  `~/.claude/ai-coding-conventions.personal.template.md` (auto-created empty if absent).
  It is not `@`-imported; the overlay tells the agent when to read it, so a long
  project-layout spec costs tokens only when that topic comes up.
  > Both files go directly in your **host** home directory, not in this repo; relaunch
  > `make shell` after creating one.
- X11 and Wayland sockets, so GUI programs (GTK Emacs, etc.) display on the host.

Containers run with `--rm`, so each session is fresh; persistent state lives in the host
directories that are mounted in.

### Mounting extra directories

Use `EXTRA_PODMAN_FLAGS` for extra `podman run` flags, such as binding additional host
paths (`-v`) or setting an environment variable (`-e`); the old name `EXTRA_MOUNTS`
still works:

```sh
make shell EXTRA_PODMAN_FLAGS="-v /home/me/project:/project:z"
```

> **Use `:z` or no label flag — never `:Z`.** The sandbox runs
> `--security-opt label=disable`, so `:Z` gains it nothing — but it still relabels the
> mounted host directory with this container's private SELinux category pair, which
> locks every normal *confined* container (e.g. a `podman build` of that repo on the
> host) out of those files until you run `sudo restorecon -R <dir>`.

> **No push credentials.** `make shell` refuses `EXTRA_PODMAN_FLAGS` that mount an
> ssh-agent socket, `~/.ssh` or `~/.gnupg`, and the container refuses to start with one:
> you push from the host and sign your own commits, a coding agent never does
> (`tasks/reference/git-workflow-conventions.md`, "Pushing is mine").

`exampleRunClaude.sh` is a saved example of this, with the other typical launches
commented out below it, ready to copy (disk store, KVM, one project only, no nested
podman, and more). Its paths are the maintainer's — edit them for your own use; see
`FORKING.md`.

### Building containers inside the sandbox (nested Podman)

`podman` is installed in the image, but running it *inside* the sandbox needs a few
extra flags, and an inner image store on a real filesystem (the kernel refuses an
overlay on the sandbox's own overlay root). These are opt-in:

```sh
make shell NESTED_PODMAN=1
```

This adds `--device /dev/fuse` (kept for fuse-based tools), `--device /dev/net/tun`
(rootless networking via pasta), `--security-opt label=disable`,
`--security-opt unmask=ALL` (so the inner netavark can write the per-interface sysctls
that bridged networking needs — the sandbox's `/proc/sys` is otherwise read-only),
`--cap-add=sys_admin,mknod,net_admin`, an inner image store (see **Where images are
stored** below), and a tmpfs over the host runtime dir's `libpod` state (so the inner
podman doesn't trip over the *host* podman's leftover state — see note below). The host
Podman stays **rootless** — the container's root is a namespace-mapped unprivileged
user, so nothing here grants privilege on the real host.

**Where images are stored (and how to reclaim disk).** `make image` writes the
`claudecontainer` image to your **host** rootless store,
`~/.local/share/containers/storage` — that is what grows over time. Reclaim it with
`podman rmi claudecontainer`, `podman system prune -a`, or by deleting that directory
(podman recreates it). The **nested** inner store — where `podman` *inside* the sandbox
writes its layers — is a throwaway dir under `~/.cache/` that is removed on exit, so it
needs no cleanup (a hard-killed session may leak one:
`podman unshare rm -rf ~/.cache/runclaude-nested.*` — the `unshare` matters, a bare `rm`
cannot delete the image layers' read-only dirs; each exit also appends what the cleanup
did to `~/.cache/runclaude-nested-cleanup.log`); it is disk-backed by default
(`NESTED_PODMAN_STORE=tmpfs` for a RAM store, see below) and reuses the host images
read-only. The full build-and-storage pipeline — the two podman levels, and where every
layer lands — is in `tasks/reference/image-build-and-storage-pipeline.md`.

**Put that throwaway store on a different disk with `NESTED_PODMAN_STORE_BASE`**
(default `~/.cache`) — e.g. to keep the build write-churn off an SSD by pointing it at
an HDD:

```sh
make shell NESTED_PODMAN=1 NESTED_PODMAN_STORE_BASE=/path/to/hdd/containerStorage
```

The base is created if missing, and the per-session store under it
(`runclaude-nested.XXXXXX`) is still deleted on exit — a hard kill would leak it there
instead (`podman unshare rm -rf /path/to/hdd/containerStorage/runclaude-nested.*`; the
cleanup log moves with it, to `<base>/runclaude-nested-cleanup.log`). The base must be a
**real filesystem that supports overlay xattrs** — ext4/xfs are ideal; btrfs works but
has had overlay quirks — and an HDD trades build speed for fewer SSD writes.
`export NESTED_PODMAN_STORE_BASE=…` in your shell to make it the default. (Only used in
the default `dir` mode; ignored under `NESTED_PODMAN_STORE=tmpfs`, which is RAM.)

**Keep the inner store in RAM instead (`NESTED_PODMAN_STORE=tmpfs`).** The default store
is a disk directory; a RAM tmpfs is the alternative. It is bounded by RAM
(`NESTED_PODMAN_TMPFS_SIZE`, default `8g`; a full-toolchain image needs far more) and
vanishes at exit like the disk store. Builds run at native speed on either, but saving
an image takes as long as the disk needs: on a USB hard drive, 13 minutes for a 4 GB
image. The size is a limit: RAM is taken only as the store fills. `exampleRunClaude.sh`
sets it to two thirds of the machine's memory, 40g with 64 GB and 20g with 32; the disk
store is for an image too large for that.

```sh
make shell NESTED_PODMAN=1 NESTED_PODMAN_STORE=tmpfs NESTED_PODMAN_TMPFS_SIZE=40g   # RAM store
make shell NESTED_PODMAN=1                                                          # disk store (default)
```

`exampleRunClaude.sh` has both as complete commands, the RAM one active.

**Test it — run Podman inside the container:**

```sh
podman info --format '{{.Store.GraphDriverName}} native-diff={{index .Store.GraphStatus "Native Overlay Diff"}}'   # -> overlay native-diff=true

# full path — pull (networking) + unpack (native overlay) + run, with a bind mount:
podman run --rm -it --cgroups=disabled -v "$(pwd)":/workspace:Z ubuntu:latest bash
```

`--cgroups=disabled` was historically **required** on every inner run (the sandbox's
`/sys/fs/cgroup` was mounted read-only, so crun failed with
`/sys/fs/cgroup/cgroup.subtree_control: Read-only file system`); on current host stacks
cgroup2 mounts rw and it's optional, but it stays harmless — keep it for portability.
Project Makefiles converted to the `PODMAN_RUN_FLAGS` convention apply it automatically
inside the sandbox (which exports `NESTED_PODMAN=1`) and stay flag-free on a host — see
`tasks/reference/nested-podman-design.md`.

The run above leaves networking at the **default (bridged/netavark)** path, which is
**verified working** — `apt update` inside a nested `ubuntu` reaches the network
end-to-end. That path needs the inner netavark to write per-interface sysctls under
`/proc/sys`, which the sandbox mounts read-only; `--security-opt unmask=ALL` (in the
`NESTED_PODMAN=1` flag set) is what unmasks it. You don't need any `--network` flag. If
you ever hit `netavark: set sysctl ... Read-only file system` (e.g. on a host where
`unmask=ALL` didn't take), `--network=host` is a working fallback:

```sh
podman run --rm -it --network=host --cgroups=disabled -v "$(pwd)":/workspace:Z ubuntu:latest bash
```

For a deeper smoke test you can even build this repo's own image from within the
sandbox: `podman build -t selftest .`.

#### Reusing images built on the host

A `NESTED_PODMAN=1` launch mounts your host's podman image store read-only, so a nested
`make image` reuses images you already built on the host instead of pulling or
rebuilding them.

```sh
# [HOST] the default store; point it elsewhere, or set it empty to turn reuse off
make shell NESTED_PODMAN=1 NESTED_PODMAN_HOST_IMAGESTORE=$HOME/.local/share/containers/storage
# [CONTAINER] host images are listed with R/O true
podman images --format '{{.Repository}}:{{.Tag}} R/O {{.ReadOnly}}'
```

> A nested build reuses the host's layers as cache only when its `FROM` resolves to the
> same base image the host used. If `podman images` lists a base such as `fedora:45`
> twice, the copy with R/O false was pulled inside and shadows the host's:
> `podman untag` it.
>
> If the shell prints a `[nested podman]` warning at start that podman is not using the
> store, rebuild the image (`make image`); the cause and fix are in
> `tasks/reference/nested-podman-design.md` ("Which storage config the nested podman
> reads"). A message that `podman info` gave no answer means something else: podman was
> slow (the first call in a new store on a slow disk can pass the 10-second limit), the
> check was skipped, and nothing needs rebuilding.

> **Nested builds commit layers at native speed.** The inner podman uses the kernel's
> own overlay, so a layer commit costs what it does on the host (13 s against 62 s under
> the old fuse-overlayfs setup). If the shell prints
> `[nested podman] … no native overlay diff` at start, your sandbox image predates that:
> rebuild it (`[HOST] make image`) and relaunch. Detail:
> `tasks/reference/nested-run-and-gates.md` ("Storage speed").

> **Note:** you must launch with `NESTED_PODMAN=1`. A plain `make shell` won't have
> `/dev/fuse` or the capabilities, and `podman run` will fail.

## Layout

| Path | Purpose |
| -- | -- |
| `Dockerfile` | Image definition (Fedora base + toolchain + Claude Code) |
| `Makefile` | `make image` / `make shell` / `make shell-exec` (shared `SHELL_RUN_FLAGS`); host-mount detection; X11/Wayland passthrough |
| `exampleRunClaude.sh` | The typical launches as complete commands, one active |
| `entrypoint/01-install-base.sh` | The ~460-package `dnf install`, host-runnable; the Dockerfile sources it |
| `entrypoint/01b-install-binary-tools.sh` | The upstream binary Fedora does not package (shfmt) |
| `entrypoint/install-lean.sh` | The Lean toolchain (elan) |
| `entrypoint/format.sh` | The repo's formatter: shfmt over the entrypoint scripts, then `entrypoint/format-markdown.sh` (mdformat, configured by `.mdformat.toml`) |
| `entrypoint/entrypoint.sh` | Image entrypoint (`exec bash`) |
| `entrypoint/shell.sh` | `make shell` / `make shell-exec` launcher (`set -e` setup, then `exec bash "$@"`) |
| `entrypoint/dotfiles/` | Files copied into `/root/`: `.extrabashrc`, `.emacs.d/`, `.vimrc` (baked vim defaults; a host `~/.vimrc` mounts over it), `.claude/` |
| `entrypoint/dotfiles/.claude/` | Tracked Claude conventions (`CLAUDE.md`) and slash commands |
| `entrypoint/dotfiles/.config/containers/` | The nested podman's `storage.conf` and `containers.conf` (also installed as drop-ins) |
| `entrypoint/dotfiles/.claude/ai-coding-conventions.personal.md` | Blank personal-overlay default (`@`-imported; your host file mounts over it) |
| `entrypoint/dotfiles/.claude/ai-coding-conventions.personal.example.md` | Template for your `~/.ai-coding-conventions.personal.md` |
| `tasks/reference/` | Reference docs, mounted at `~/.claude/reference/` for the conventions to cite |
| `tools/` | Repo tools, not in the image (`check_helm_file_at_point.{sh,el}`) |
| `FORKING.md` | What to change when adopting this sandbox for your own use |

## License

Source code under the GNU General Public License v2. Copyright © 2025 William Emerison
Six. See `LICENSE`.
