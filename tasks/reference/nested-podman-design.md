# Nested Podman — design rationale, declined alternatives, and operating lore

**What this is:** the standing record of *why* the `NESTED_PODMAN=1` flag set looks the
way it does, what was tried and rejected, and what running containers nested actually
requires in practice. The operational summary lives in the root `CLAUDE.md` ("Nested
Podman") and `README.md`; this doc is the depth behind them. Harvested 2026-07-30 from
the archived design/debugging task (`tasks/archive/2026/06/07/nested-podman.md`, five
sessions of live diagnosis).

## The goal and the hard constraint

Run `podman` *inside* the sandbox (build/run project containers, CI-style nested builds)
while **never running podman as root on the host**. The host podman is rootless —
`/proc/self/uid_map` shows `0 1000 1`, i.e. container-root is host UID 1000 — and every
design choice preserves that. The security ceiling of the whole stack, with all flags on
and even with `--privileged`, is host UID 1000, never host root.

## The chosen shape: rootful-in-container (Approach B)

The inner podman runs as the container's root, which is only the namespace-mapped host
user. Opt-in via `make shell NESTED_PODMAN=1`; a plain `make shell` stays minimal. Flag
by flag, with the failure each one answers:

| Flag | Why it exists (observed failure without it) |
| -- | -- |
| `--device /dev/fuse` | Kept for fuse-based tools and the fuse-overlayfs fallback; the store itself uses native overlay ("Storage driver" below). |
| `--device /dev/kvm` (only with `KVM=1`) | Opt-in, for a hardware-accelerated guest in a nested container (the Android emulator, qemu). Adds `--group-add keep-groups` for the 0660 `kvm`-group node and exports `SANDBOX_KVM=1`. Requires `NESTED_PODMAN=1`; the launch stops if the host has no `/dev/kvm`. Verified 2026-12-02: a nested container given `--device /dev/kvm` runs a KVM guest. |
| `--security-opt label=disable` | SELinux confinement blocks the nested mount/storage dance. |
| `--cap-add=sys_admin,mknod` | Baseline for the inner runtime's mount/device work. |
| `--cap-add=...,net_admin` | The rootful inner podman uses **netavark** (bridge + veth over netlink), which needs `CAP_NET_ADMIN`. Without: `netavark: Netlink error: Operation not permitted`. (pasta/slirp4netns are rootless-only paths — irrelevant here.) |
| `--security-opt unmask=ALL` | netavark also *writes per-interface sysctls* (`net/ipv4/conf/eth0/arp_notify`) bringing the bridge up, and the sandbox's `/proc/sys` is read-only. `CAP_NET_ADMIN` alone does not help — the mount itself is ro. Unmasking makes bridged (default) networking work end-to-end; host-verified 2026-06-07 (`apt update` in a nested `ubuntu` with no `--network` flag). |
| `--device /dev/net/tun` | Retained for the rootless/pasta path only; the rootful netavark path never opens it. Harmless, kept for future flexibility. |
| `--tmpfs /var/lib/containers:rw,size=$(NESTED_PODMAN_TMPFS_SIZE)` | The inner image store **in the opt-in `NESTED_PODMAN_STORE=tmpfs` mode** (the default is now an on-disk dir — see "Store backend" below). tmpfs (not overlay) because overlay-on-overlay under nested userns is rejected by the kernel; RAM-backed, default 8g. |
| `--tmpfs /run/user/0:rw,mode=0700` (every launch, not only nested) | The container's own `$XDG_RUNTIME_DIR`. podman keeps its state there, so it must not be the host's: the host podman's `libpod/tmp/pause.pid` names a host PID, which the inner podman tries to join and dies with `cannot re-exec process to join the existing user namespace`. The host's Wayland and sound sockets are mounted into it one by one, because the host's directory also holds the ssh and gpg agents' sockets. |

Plus `entrypoint/dotfiles/.config/containers/storage.conf` (installed also as a drop-in)
and the `containers.conf` drop-in; see "Storage driver" below.

### Storage driver: native kernel overlay (2026-11-15)

The inner podman uses the kernel's own overlay: `storage.conf` sets no `mount_program`,
overrides the vendor drop-in's `mountopt = "nodev,metacopy=on"` with `"nodev"` (the
kernel rejects `metacopy` in a user namespace), and the `containers.conf` drop-in puts
buildah's temp dir (`image_copy_tmp_dir`) at `/var/lib/containers/tmp`, which
`entrypoint/shell.sh` creates. It works because the store is a real filesystem (the disk
dir or the tmpfs); the kernel refuses an overlay whose upper dir is on another overlay,
which is why the store can never be the sandbox's rootfs and why buildah's default
`/var/tmp` (on the rootfs) fails a build-context mount. With native overlay a layer
commit tars only the new layer; under fuse-overlayfs, which has no native diff, each
commit walked the whole image (measured 13 s against 62 s for the same build; minutes
per step on a large image). Measurements and requirements:
`tasks/reference/nested-run-and-gates.md` ("Storage speed"); work record:
`tasks/archive/2026/11/15/nested-native-overlay.md`.

### The two read-only walls, and the one requirement that remains

Both walls are read-only mounts in the *outer* container; `CAP_SYS_ADMIN` does not
override a ro mount:

1. **`/proc/sys` ro** → broke bridged networking. **Solved** by `unmask=ALL` (above).
2. **`/sys/fs/cgroup` ro** → historically broke *every* inner run: crun could not write
   `cgroup.subtree_control`, so every inner `podman run` had to pass
   **`--cgroups=disabled`** (acceptable on a dev box that enforces no resource limits;
   real cgroup-v2 delegation was considered and declined). **UPDATE 2026-08-29: this
   wall is GONE on the current host stack** — inside a `NESTED_PODMAN=1` sandbox,
   `/proc/mounts` shows cgroup2 mounted **rw** (`nsdelegate`) and a plain inner
   `podman run` with no flag succeeds (empirically verified: fedora-minimal run + a full
   37-step image build, both flagless). Since 2026-12-22 the `PODMAN_RUN_FLAGS`
   convention below adds the flag only when `/sys/fs/cgroup/cgroup.subtree_control` is
   not writable, so older stacks still get it. Host podman version at the time of the
   change was not recorded from inside the sandbox — if inner runs ever fail with the
   `cgroup.subtree_control: Read-only file system` error again, the wall is back and the
   flag is the fix.

### What `--cgroups=disabled` costs, and turning cgroups back on (measured 2026-12-21)

Measured in a `NESTED_PODMAN=1` sandbox (podman 6.2.1, host kernel 7.3.8, Fedora 45):
`/sys/fs/cgroup` is cgroup2 mounted `rw,nsdelegate`, the sandbox sits at `0::/init` with
`cpu io memory pids` delegated, and the inner podman reports
`v2 cgroupfs [cpu io memory pids]`. With those, an inner run **with** cgroups:

- enforces limits: `--memory=32m --memory-swap=32m` OOM-kills a 200 MB allocation (exit
  137); `--pids-limit=50` and `--cpus=0.5` show up as `pids.max` 50 and `cpu.max`
  `50000 100000`;
- supports `podman stats` and `podman top`.

The same run **with** `--cgroups=disabled` (what every converted project Makefile adds
when `NESTED_PODMAN=1`):

- **silently ignores every resource limit**: the 200 MB allocation under `--memory=32m`
  completes with exit 0, and podman prints no warning;
- fails `podman stats` / `podman top` ("did not create a cgroup");
- puts the inner container's processes in the sandbox's own cgroup (`0::/`), so a
  runaway inner build is OOM-accounted against the whole sandbox, the agent included,
  rather than inside its own cgroup;
- rules out `--systemd` containers.

Nothing in the fleet uses a limit, `podman stats`/`top` or `--systemd` today (a
`git grep` of every repository's Makefiles, scripts and workflows, 2026-12-21), so the
flag costs nothing that any project relies on. Its one benefit is the case it was made
for: a host stack whose sandbox gets `/sys/fs/cgroup` read-only, where every inner run
without it fails at `cgroup.subtree_control`.

**Why cgroups work now (inferred, not isolated by a test):** podman's default
`--cgroupns=private` for the outer container plus the cgroup2 `nsdelegate` mount give
the sandbox a writable subtree of its own; the sandbox's `--cap-add=sys_admin` and
`unmask=ALL` let crun write it. This is the host stack's behavior, not a flag this
repository sets for cgroups, so an older host podman can take it away again (the
2026-08-29 update above).

**Cgroups are back on (2026-12-22)** without losing the old-stack case: the flag depends
on whether the cgroup tree is writable as well as on `NESTED_PODMAN` (on a host a
non-root `test -w` on the root-owned tree fails, so the nested condition stays):
`PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),$(if $(shell test -w /sys/fs/cgroup/cgroup.subtree_control || echo ro),--cgroups=disabled))`.
Every converted project's Makefile, the `ai-coding-conventions.personal.template.md`
spec and the two sandboxes' own Makefiles carry it
(`tasks/archive/2026/12/22/nested-cgroups-probe-instead-of-flag.md`).

## Findings that were disproven (don't re-try these)

- **`--cgroupns=private` does NOT make `/sys/fs/cgroup` writable.** It was added on a
  medium-confidence guess and removed after testing showed cgroup2 stayed `ro`.
  `--cgroups=disabled` on the inner run is the supported path.
- **subuid/subgid wiring is NOT the fix** for the userns re-exec error. The inner podman
  is rootful-in-userns (identity mapping, no subordinate ranges needed); populating
  `root:1:65536` changed nothing. The clean `libpod` runtime dir was the fix.
- **netavark/aardvark-dns "missing"** was a false alarm: they live in
  `/usr/libexec/podman/`, not on `$PATH`, so `command -v` misses them. `slirp4netns`
  genuinely is absent (pasta supersedes it) — and isn't needed.

## Alternatives considered and declined

- **Approach A — `--privileged`:** works, and under a rootless host still grants nothing
  beyond the userns — but broader than needed; the explicit narrow flag set is
  preferable.
- **Approach C — rootless-in-container** (a dedicated non-root `podman` user with
  subuid/subgid ranges): most secure, but significant churn against the root-centric
  image, and Approach B already satisfies the only hard constraint. Revisit if the
  sandbox itself should ever become unprivileged.
- **Daemon socket / `podman --remote`** (mount the host socket): declined outright — the
  socket "can totally take over the host machine".
- **vfs storage driver:** slow and disk-hungry (a full copy per layer); kept only as a
  diagnostic fallback.
- **fuse-overlayfs (`mount_program`):** used until 2026-11-15. It runs on any filesystem
  but has no native diff, so every layer commit walked the whole image; replaced by
  native overlay once the store sat on a real filesystem.
- **Default-on (`NESTED_PODMAN ?= 1`):** declined. It would weaken every normal
  session's isolation (SELinux off, broad caps), break `make shell` on hosts lacking
  `/dev/fuse`/`/dev/net/tun`, and create an inner store each session. The personal
  launcher (`exampleRunClaude.sh`) opts in instead.

## Security trade-off (the costs of the flags on)

(Harvested verbatim from the root `CLAUDE.md` "Nested Podman" section during the
2026-09-13 CLAUDE.md trim.)

Security trade-off: the host Podman is **rootless** (container-root maps to host UID
1000, never host root), and this stays true with the flags on — even `--privileged`
under a rootless host only grants privilege within the user namespace. The costs are
SELinux disabled for that container (`label=disable` + `unmask=ALL`), broad
`sys_admin`/`net_admin` capabilities (namespace-confined), and slower/ephemeral nested
storage.

One additional `/dev/net/tun` detail from the same source: rootless networking (pasta)
opens `/dev/net/tun`; without it `podman run` fails at network setup (`--network=none`
would still work).

## The `PODMAN_RUN_FLAGS` convention (2026-08-29) — no more hand-edited runs

The old workflow (hand-append `--cgroups=disabled` via `make -n` + re-run, or transient
Makefile edits reverted per turn) is replaced by a standing two-part convention:

1. **The sandbox exports the signal.** A `NESTED_PODMAN=1` launch adds
   `-e NESTED_PODMAN=1` to the session (in `NESTED_PODMAN_FLAGS`, this repo's
   `Makefile`); a plain `make shell` exports nothing. runCrushInContainer's client
   already exported it; now both sandboxes do. Because it is an env var and every
   Makefile reads it with `?=`, it propagates to every nested `make` the agent runs (a
   project's `make image`/`make test`, or the runCrush client's `make image`) with
   **nothing typed on the command line** — the agent never passes `NESTED_PODMAN=1`
   downstream; the flag lives only on the outermost host launch. It is deliberately
   **not** baked into the image via `ENV NESTED_PODMAN=1`, because the signal must stay
   coupled to the actual capability flags: a plain non-nested `make shell` would
   otherwise falsely advertise nested support (`/dev/fuse`/caps/tmpfs absent), and
   downstream Makefiles would add `--cgroups=disabled` / pick lean images while inner
   runs still fail.

2. **Project Makefiles carry a `PODMAN_RUN_FLAGS` variable that defaults itself from
   that signal** and is threaded into every `$(CONTAINER_CMD) run` invocation (NEVER
   `build` — `podman build` rejects `--cgroups` and does not need it):

   ```make
   # Extra flags for every container `run`. Auto-set when running nested inside a
   # runClaudeInContainer/runCrushInContainer sandbox (which exports NESTED_PODMAN=1);
   # empty — and byte-identical behavior — on a normal host. Overridable:
   #   make test PODMAN_RUN_FLAGS='--cgroups=disabled --network=host'
   # Only where the cgroup tree is read-only (an older host stack); elsewhere a nested run keeps
   # its cgroup, so --memory, --cpus, --pids-limit and podman stats work.
   PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),$(if $(shell test -w /sys/fs/cgroup/cgroup.subtree_control || echo ro),--cgroups=disabled))
   ```

   So `make test` inside a nested sandbox Just Works, and on the maintainer's host
   nothing changes (the env var is absent → the variable is empty). Deliberate side
   effect: launching one sandbox from inside another inherits `NESTED_PODMAN=1` through
   the environment (`?=`), carrying nested capability inward — coherent for the
   three-deep runCrush-client case.

   Rolled out fleet-wide 2026-08-29 (pilot: geometricalgebra, then apue,
   graphicalcontainer, hanoi, multivariate-math, modelviewprojection, regardingBritt —
   which had the manual-`?=`-empty prototype, upgraded; repo deleted by the maintainer
   later that day — spimulator, texExpToPng, the runCrushInContainer client, and the 16
   openstax `osbooks-*` repos, which had a hardcoded
   `PODMAN_RUN_FLAGS = --cgroups=disabled` — flag always on, host included — replaced
   with the conditional auto-default, deliberately changing host runs to flagless —
   except **osbooks-anatomy-physiology**, whose conversion the maintainer discarded the
   same day, keeping the hardcoded always-on flag: nested runs still work there, host
   runs keep the harmless flag). Work record: runClaudeInContainer
   `tasks/archive/2026/08/29/nested-podman-run-flags-passthrough.md`. A deeper
   symlink-following scan the same day found four more groups on older variants; all
   converted with maintainer approval (also 2026-08-29): the 20 billsEmacsConfigs
   per-language Makefiles and smalltalk (manual empty `?=` → auto-default), epix-mirror
   (same; its separate `PODMAN_BUILD_FLAGS` untouched — the run flag was verified absent
   from its `build` line), and spimulator/pgu (full insert + threading). Every mounted
   Makefile+Dockerfile project now carries the convention, with the single deliberate
   exception of osbooks-anatomy-physiology (above).

   **Image content is a SEPARATE signal, `MINIMAL_IMAGE` — not `NESTED_PODMAN` (renamed
   2026-09-27).** Originally the same `NESTED_PODMAN` flag also picked a lean build
   variant when nested, which overloaded one variable with two unrelated jobs (run
   capability vs image content) and silently downgraded the runCrush client
   (`FULL_TOOLCHAIN ?= $(if …NESTED_PODMAN…)` produced a language-server-less client on
   `make shell NESTED_PODMAN=1`; reverted 2026-09-12, runCrushInContainer
   `tasks/reference/nested-podman-vs-image-content.md`). Now a downstream project keys
   image content off a dedicated opt-in `MINIMAL_IMAGE`
   (`FLAG ?= $(if $(filter 1,$(MINIMAL_IMAGE)),0,1)`) which the sandbox does NOT export,
   so a nested `make image` builds FULL by default (the disk store fits it) and lean is
   a deliberate `MINIMAL_IMAGE=1` for a small export/airgap image; `--build-arg` is fine
   on `podman build` (only `--cgroups` is not). `NESTED_PODMAN` keeps ONLY its
   run-capability role, and `MINIMAL_IMAGE` never applies to the sandboxes themselves.
   Standard + rollout: `tasks/reference/minimal-nested-images.md`,
   `tasks/archive/2026/09/27/decouple-minimal-image-from-nested-podman.md`.

## Operating it in practice (lore from real sessions, 2026-06 → 2026-07)

- **Inner `podman run`s and `--cgroups=disabled`:** superseded — see the wall-2 update
  and the `PODMAN_RUN_FLAGS` convention above. For a project not yet converted, the old
  pattern still applies: `make -n <target>` to print the expanded `podman run`, then
  re-run it by hand with the flag added (and `-it` dropped — no TTY in agent sessions).
- **Short names fail without a TTY**
  (`short-name resolution enforced but cannot prompt`). Run images as `localhost/<tag>`
  — and note tags don't always match repo dir names (e.g. texExpToPng builds
  `tex-expression-to-png`).
- **Parallel nested image builds serialize anyway**: the project Dockerfiles share dnf
  cache mounts, so concurrent builds queue on the cache lock ("Waiting for a lock on the
  system repository"). Expect sum-of-dnf-steps wall time, not parallel speedup.
- **The store is RAM only in the opt-in `NESTED_PODMAN_STORE=tmpfs` mode** (the default
  is now an on-disk dir — see "Store backend" below, where this RAM-budgeting no longer
  applies). In tmpfs mode `/var/lib/containers` is a tmpfs sized by
  `NESTED_PODMAN_TMPFS_SIZE` (default 8g). Budget before pulling/building; evict with
  `podman rmi` / `podman image prune -f` only under pressure — a kept image saves a
  rebuild. Images do not survive the session.
- **Gate runs write through the bind mount.** An inner `ruff --fix`, `clang-format -i`,
  or even an image build that touches a mounted tree (elpa refreshes) lands in the host
  repo. Check `git status` after any nested run and triage what appeared.
- **Timeouts skew nested.** Sanitizer-instrumented test suites in particular can trip
  fixed per-test timeouts nested (seen under the old fuse-overlayfs store: a UBSan
  regression test killed at its 30s limit while 24/25 passed). A nested timeout with
  zero real failures is evidence of slowness, not breakage — prefer the project's
  documented opt-out (e.g. `RUN_SANITIZERS=0`) over raising limits.
- **`:Z` on `EXTRA_PODMAN_FLAGS` poisons repos for host-side use.** The sandbox runs
  `label=disable`, so `:Z` relabels the whole mounted repo to a container type that the
  project's own *confined* `make shell` then can't read (`cd: Permission denied`). Use
  `:z` or no label flag on `EXTRA_PODMAN_FLAGS`; fix damage on the host with
  `restorecon -R`.
- **A large image can overflow the RAM store at *commit*, not just at install.**
  Building a big image completes the `dnf install`, then dies at the layer commit with
  `no space left on device` — the commit needs base+diff+temp resident at once, so peak
  use exceeds the final image size. Seen 2026-08-19 building the runCrushInContainer
  client (a 22.3 GB full-toolchain rootfs): it failed to commit in a 32g store even
  though the install itself finished. Fixes: relaunch with a bigger
  `NESTED_PODMAN_TMPFS_SIZE`, or — mid-session, if RAM allows — grow the live tmpfs:
  `mount -o remount,size=50g /var/lib/containers` let the 22.3 GB image commit. The
  disk-backed store, the default since 2026-09-27, removed this ceiling.

## Store backend: disk directory is now the default (2026-09-27, verified in-session)

`tasks/archive/2026/09/27/dir-backed-nested-podman-storage.md` swapped the RAM tmpfs for
an **ephemeral on-disk directory** as the default inner store
(`NESTED_PODMAN_STORE=dir`), plus a read-only `additionalimagestores` mount of the host
image store for reuse — motivated by large inner images overflowing the RAM store (a ~6
GB TeX Live image overflowing a 16g tmpfs; a 22.3 GB client image failing to *commit* in
a 32g tmpfs, needing `remount,size=50g`). The tmpfs rows/lore above and below now
describe the **opt-in** `NESTED_PODMAN_STORE=tmpfs` mode.

**Verified from inside a relaunched session 2026-09-27** (`runClaudeInContainer`): the
store is `btrfs` on the host disk (not tmpfs), a `FROM scratch` build committed cleanly,
and — after the fix below — host-built images are reused read-only and a
`FROM localhost/smc:latest` build committed a layer without pulling.

**Which storage config the nested podman reads.** The nested podman is rootful
(`podman info` reports `rootless=false`, graphroot `/var/lib/containers/storage`). Its
storage config loads as containers-config(5) describes
(github.com/containers/container-libs `common/docs/containers-config.5.md`, "Load
Order"):

1. **One main file**, the highest-precedence `storage.conf` that exists:
   `~/.config/containers/`, then `/etc/containers/`, then `/usr/share/containers/`.
   "Only one main file … will be loaded."
2. **Then every drop-in** from the `storage.conf.d/` and `storage.rootful.conf.d/`
   directories under `/usr/share/containers/` and `/etc/containers/` (and
   `~/.config/containers/storage.conf.d/`), sorted by **file name**, each file
   overriding settings from earlier ones.

containers-common 0.69 (Fedora 45, with podman 6.1.3) ships
`/usr/share/containers/storage.rootful.conf.d/00-vendor-rootful.conf`, which sets
`additionalimagestores = ["/usr/lib/containers/storage"]` (and `overlay.mountopt`).
Because drop-ins apply after the main file, that vendor drop-in **replaces** the
`additionalimagestores` our main file sets, and the host store at
`/var/lib/shared-images` is silently ignored. `podman images` then shows only images
built inside the sandbox, and every nested build starts from scratch. The
`mount_program` setting survives, since the vendor file doesn't set it.

**Fix (2026-11-12):** each Dockerfile installs the same `storage.conf` a second time, as
a drop-in named to sort after the vendor's:
`/etc/containers/storage.conf.d/50-runclaude-nested.conf` here, `50-crush-nested.conf`
in the runCrushInContainer client. The main file is the
`~/.config/containers/storage.conf` the dotfiles COPY installs (`strace podman info`
shows podman opening it and the drop-ins, never `/etc/containers/storage.conf`, so this
repo no longer installs that copy). `entrypoint/shell.sh` warns at interactive start
when `/var/lib/shared-images` is mounted but missing from
`podman info --format '{{json .Store.GraphOptions.additionalImageStores}}'`, so the next
silent override is visible.

**The check has three results.** `entrypoint/shell.sh` runs that command under
`timeout 10`. Podman answers and lists the store: nothing is printed. Podman answers
without it (`null`, or another list): the "not using it" warning, which means a config
override. Podman gives no answer (exit status 124 when the timeout stopped it, another
status when it failed): a message that the check was skipped, with the status. The first
`podman info` in a new store can pass 10 seconds when `NESTED_PODMAN_STORE_BASE` is on a
rotational disk; it took about 18 s on 2026-12-27, with a host store of 979 images, and
0.1 s afterwards. The limit stays at 10 seconds and there is no warm-up call, so a slow
disk does not hold up every shell start. The native-overlay-diff check after it is split
the same way.

**The host store also serves as build cache (verified 2026-11-12).** A nested
`make image` of a project the host already built reuses the host's layers:
github.com/billsix/spimulator hit the cache on 42 of 43 steps. That holds only when
`FROM` resolves to the same base image the host used. A newer base pulled into the inner
store (for example `fedora:45`, which then appears twice in `podman images`, once with
R/O false) shadows the host's and misses every step; untag the inner copy to restore the
hits.

Diagnosis, 2026-11-12. `strace -e trace=openat podman info` showed the files podman
opened: `/root/.config/containers/storage.conf` as the main file (it shadows `/etc`'s
copy), then the `/usr/share` vendor drop-ins. Installing the drop-in by hand restored
the store: 85 read-only host images were listed, and a
`FROM localhost/claudecontainer:latest` build used `/var/lib/shared-images` layers as
its lower dirs, with no pull. `CONTAINERS_STORAGE_CONF=/etc/containers/storage.conf`
also restores it, by bypassing the search. It was rejected as the fix because it
replaces the whole config search and has to reach every subprocess.

**History.** Before 2026-09-27 the file was delivered only to the rootless path. At the
time that looked like the cause of the empty `podman images`, and copying it to
`/etc/containers/storage.conf` fixed it. Under containers-common 0.69 the vendor drop-in
breaks it again whichever main file is used.

**Confirmed live after the rebuild (2026-09-27, `runClaudeInContainer`, before
containers-common 0.69).** The maintainer rebuilt and relaunched; from inside,
`podman info` reads `/etc/containers/storage.conf`, `overlay.additionalImageStores` and
`overlay.imagestore` both resolve to `/var/lib/shared-images`, the driver is overlay,
and `podman images` lists the host-built images (`smc`, `claudecontainer`,
`crushcontainer`, `gacalc`, osbooks bundles, …) as **read-only** — a
`FROM localhost/smc:latest` resolves with no pull. Mechanics that hold on a disk dir:

- **Writable layer** is an ephemeral `mktemp -d` under `NESTED_PODMAN_STORE_BASE`
  (default `$(HOME)/.cache`; relocatable per launch — e.g. to an HDD to spare an SSD's
  write endurance), bind-mounted `:Z` at the inner `/var/lib/containers` and `rm -rf`'d
  by an `EXIT INT TERM HUP` trap (HUP added 2026-09-27 to match the runCrush
  network-file cleanup, so a terminal/SSH-drop doesn't leak the store).
- **The trap cleans via `podman unshare rm -rf` (fixed 2026-10-02), not a bare
  `rm -rf`.** The inner **rootful** podman extracts image layers with the image's own
  modes and owners. Each layer's `diff/` dir mirrors the image's `/`, which on Fedora is
  `dr-xr-xr-x` (555), and `/root` is `dr-xr-x---` (550); rootless podman maps container
  uid 0 to the **host user** and other uids to the **subuid range**. GNU `rm` never
  `chmod`s, so a plain host `rm -rf`, even as the owner, cannot unlink the direct
  children of a 555/550 dir (and cannot touch subuid-owned files at all) — it died with
  a wall of `rm: cannot remove '…/diff/…': Permission denied` and leaked the store on
  **every** normal exit (not only `SIGKILL`, as first believed). A leftover inspected
  2026-10-04 was 88 KB of empty 555-parented dirs: everything beneath them had been
  deleted, which pins the blocker to the directory write bit. `podman unshare` runs the
  `rm` inside podman's rootless user namespace, where the host user is root
  (`CAP_DAC_OVERRIDE` bypasses the write bits and the whole subuid range is owned), so
  it deletes everything quietly. Clean a straggler the same way:
  `podman unshare rm -rf ~/.cache/*-nested.*`. (From inside a uid-0 sandbox a plain
  `rm -rf` works, which is why the leak is invisible from in-container and only bites
  the host user.) **A Makefile change to the trap applies only to sessions launched
  afterwards** — `make` reads the recipe at launch — so a session already running when
  the fix was committed still exits with the old trap. Each exit appends a
  `== <date> store=…` / `== rm exit=N` / `== clean` (or `== LEFTOVER: …`) block to
  `$(NESTED_PODMAN_STORE_BASE)/runclaude-nested-cleanup.log` (runCrush:
  `crush-nested-cleanup.log`), a file outside the store so it survives the `rm` and can
  be read from inside the next sandbox. Verified 2026-11-08: 11 post-fix runClaude
  exits, 2026-10-04 to 2026-11-08, all `rm exit=0` / `== clean`. If a `LEFTOVER` ever
  appears: an `unshare` error with the whole store left points at host rootless state
  (`podman unshare true`), a 555 parent still blocking calls for `chmod -R u+rwX` inside
  the same `unshare`, and leftover subuid-owned files point at `/etc/subuid` vs
  `podman unshare cat /proc/self/uid_map`. Investigation record:
  `tasks/archive/2026/11/08/nested-store-cleanup-permission-denied.md`.
- **Native overlay runs on the disk dir** — a real fs (btrfs/ext4/xfs), like tmpfs, so
  it sidesteps the overlay-on-overlay rejection; the only thing that does *not* work is
  pointing the inner store at the host's overlay graphroot directly.
- **The read-only host store is readable by the mapped root uid** as-is (~655 images),
  so `additionalimagestores` reuse needed no world-readable chmod on the host store.

**runCrush (`runCrushInContainer/client/`) ships the identical design** (same Makefile
store block, `storage.conf`, and `/etc` COPY) and was **verified in-session 2026-09-27**
in the relaunched client, matching runClaude on every point: store on an `ext4` host
disk (not tmpfs), `/var/lib/shared-images` mounted read-only, host-built images
(`crushcontainer`, `claudecontainer`, `smc`) list read-only, and a
`FROM localhost/crushcontainer:latest` build committed a layer with no pull. A forced
~20 GB fresh layer also committed cleanly to the disk store (a 46 GB image, no
`no space left on device`), retiring the tmpfs OOM-at-commit class the whole task was
motivated by.

## Sources

- Red Hat —
  [How to use Podman inside of a container](https://www.redhat.com/en/blog/podman-inside-container)
- Red Hat —
  [Podman is gaining rootless overlay support](https://www.redhat.com/sysadmin/podman-rootless-overlay)
- OneUptime —
  [How to Run Podman Inside Podman](https://oneuptime.com/blog/post/2026-03-18-run-podman-inside-podman-nested-containers/view)
- containers/podman issue
  [#15419 — nested rootless containers](https://github.com/containers/podman/issues/15419)
