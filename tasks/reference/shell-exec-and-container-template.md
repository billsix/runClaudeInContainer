# `make shell-exec` + the container-per-project template

**Reference document** — the design of the `shell-exec` target and the per-project
template variations the fleet-wide fan-out (~45 projects, 2026-08-29) surfaced. States
what is true; the *open* standardization migration is
`tasks/standardize-project-container-template.md`. The cross-project *contract* (for all
projects) lives in the personal overlay (the template half, github.com/billsix/dotfiles
`.ai-coding-conventions.personal.template.md`); **a rule is stated there once, and this
doc gives its reason, its worked example and the state of the fleet**. Harvested from
the now-archived `add-shell-exec-target.md` + `fan-out-shell-exec-to-projects.md`.

## The design

`make shell-exec SCRIPT=<repo-relative path> | CMD='...'` is the **batch twin of
`make shell`**: it runs a script/command in the *same* container env as `shell` and
exits — no TTY — for ad-hoc/CI use.

- **`SHELL_RUN_FLAGS`** — the whole `run … --rm` → `$(CONTAINER_NAME)` mount/flag block,
  defined ONCE and shared by `shell` and `shell-exec` so they can't drift. Scoped to
  that pair only (NOT `format`/`docs`/etc). `shell-exec` = `shell` minus `-it`.

- **`REPO_MOUNT`** — the project's real in-container mount path (read from
  `FILES_TO_MOUNT`, **never** `$(notdir $(CURDIR))`: dir name ≠ mount name in several
  projects, e.g. `geometricalgebra`→`/gacalc`).

- **`SHELL_EXEC_ARGS = -c 'cd $(REPO_MOUNT) && $(if $(CMD),$(CMD),exec bash $(SCRIPT))'`**
  — pins the payload's cwd to the repo root, independent of `shell.sh`'s own `cd`, so
  `SCRIPT=` is repo-relative everywhere. Empty-invocation guard, tested by make rather
  than the shell so a `CMD` may hold `|` and `"`:
  `$(if $(strip $(SCRIPT)$(CMD)),,$(error usage: ...))`.

- **`entrypoint/shell.sh`** — `set -e` (fail-fast setup; use `-e` not `-u`), the
  project's setup, then **`exec bash "$@"`** (no args → interactive as before; a
  `-c '…'` payload → run it after setup, in a fresh bash not under `-e`).
  Interactive-only banners guarded on `[ "$#" -eq 0 ]`.

- **Prereq rule: stated in the contract, not here** (github.com/billsix/dotfiles
  `.ai-coding-conventions.personal.template.md`, the `shell-exec` bullet; this doc holds
  the reason and the worked example, so the rule has one home). What the contract says,
  2026-12-01: `shell-exec` has no prerequisites, neither `format` nor `image`, and tests
  that the image exists. **Why not `format`:** a runner must not reformat the source as
  a side effect. **Why not `image`:** the prerequisite runs `podman build` on every use.
  Nested in the sandbox the cache can miss and the whole build re-runs, and where the
  `Dockerfile` copies the working tree (`COPY . /<mount>`) each use re-bakes whatever
  the tree holds, including a tree broken on purpose for a proof (which happened in
  github.com/billsix/epix-mirror, 2026-11-30). **`shell` and every launcher script
  follow the same rule** (William Emerison Six <billsix@gmail.com>, 2027-01-02): only
  `make image` builds, and the rest run `latest`. The worked example:

  ```make
  # First line of a target that runs in the image and must not build it: say what to run
  # when the image is absent.
  REQUIRE_IMAGE = @$(CONTAINER_CMD) image exists $(CONTAINER_NAME) || \
  	{ echo "no '$(CONTAINER_NAME)' image: run 'make image' first"; exit 2; }

  shell-exec: ## Run a script/command in the shell env (no TTY): make shell-exec SCRIPT=path | CMD='...'
  	$(if $(strip $(SCRIPT)$(CMD)),,$(error usage: make shell-exec SCRIPT=<path> | CMD="..."))
  	$(REQUIRE_IMAGE)
  	$(CONTAINER_CMD) run --rm $(PODMAN_RUN_FLAGS) $(SHELL_RUN_FLAGS) $(CONTAINER_NAME) /shell.sh $(SHELL_EXEC_ARGS)
  ```

  The usage guard comes first, so a bare `make shell-exec` prints usage whether or not
  an image exists. Exit status 2 and a message naming the command to run are the same
  shape as the capability probe in `tasks/reference/makefile-feature-flag-guards.md`.
  The contract gives `update-pins` the same line, for the same reason.

- **`SCRIPT=` needs the script under a mounted path.** Whole-repo mount (the default) →
  any path works; a *selective-mount* project (only some files) is limited to `CMD=` /
  mounted-path scripts, noted in-Makefile.

## Using it (for the agent)

`make shell-exec` is the default way to run a project's code, for trying things out as
well as for gates (the rule is in the conventions, "Verification gates in nested
containers"):

- `make shell-exec CMD='pytest -q'` for one command line; `CMD` takes `|` and `"`.
- `make shell-exec SCRIPT=<path>` for anything with a `'` or a shell `$var`, or several
  steps. Put the script in a gitignored directory of the project (a build or cache
  directory), since the container sees the project at its mount point.
- If the image is missing (`podman images` does not list it), `make image` first;
  `shell-exec` says so and stops rather than building.
- Exceptions, named when used: no `shell-exec` target (use the gate target, or ask), and
  the sandbox's own tools for work that is not running the project's code.

## Per-project variations the fan-out surfaced (the reusable map)

| Aspect | Variants in the fleet |
| -- | -- |
| `shell.sh` invocation path | `/shell.sh` (gacalc, mvm, hanoi[bare], runClaude, regardingBritt, runCrush client) vs `/usr/local/bin/shell.sh` (mvp, texExpToPng, apue, spimulator, billsEmacs, osbooks, graphicalcontainer) |
| `shell.sh` delivery | **bind-mounted** (edit is live) — now including runCrush client (bind-mounted 2026-08-29). regardingBritt was BAKED; its repo was deleted by the maintainer 2026-08-29. |
| repo mount path (`REPO_MOUNT`) | `/gacalc`, `/mvm`, `/mvp`, `/spimulator`, `/apue`, `/root/texExpToPng`, `/work`, `/$(CONTAINER_NAME)` — often ≠ dir name |
| what's mounted | whole repo vs **selective files** (texExpToPng, apue, billsEmacs mount only source) |
| nested passthrough | RESOLVED 2026-08-29: the `NESTED_PODMAN`-keyed `$(PODMAN_RUN_FLAGS)` auto-default is present everywhere except osbooks-anatomy-physiology (kept hardcoded by choice — see `nested-podman-design.md`) |
| `shell:` prereqs | none / `image` / `format` |
| X11 flag var name | `$(X_FLAGS_FOR_CONTAINER)` (now standard) — was `$(USE_X)` in mvp/apue (renamed 2026-08-29) |
| `shell.sh` mode | 755 vs 644 (invoked as `bash shell.sh`, so +x not required) |

**What a `CMD` may hold.** The empty-payload guard is a make test
(`$(if …,,$(error …))`), so double quotes and pipes pass through:
`make shell-exec CMD='cargo test 2>&1 | grep "test result"'` works. Two limits remain,
both from how make and the payload quote `CMD`: make expands `$var` inside it (`$n` →
empty, `$st` → `t`), so write `$$var`; and `SHELL_EXEC_ARGS` wraps it in single quotes,
so a `CMD` cannot hold a `'`. Use `SCRIPT=<repo-relative path>` for those (a saved
script under `tasks/adhoc/<slug>/` doubles as the committed record of the gate). Until
2026-12-02 the guard was a shell test, `[ -n "$(SCRIPT)$(CMD)" ]`, which a `"` or `|` in
`CMD` broke (epix-mirror, 2026-10-06; hanoi `rust/`, 2026-12-02); every project's
Makefile was moved to the make test that day.

**A make gotcha worth keeping:** prerequisites run before the recipe, so on a Makefile
whose `shell-exec` still carries an `image` or `format` prerequisite, a bare
`make shell-exec` builds or reformats first and only then prints usage. Test such a
guard with `make -n`. With the prerequisite gone the guard is the first thing that runs.

## Compiled-language projects (C/C++): bake the build, rebuild on entry

A project whose demos/binaries must be *compiled* (not just imported) follows a
**bake-then-rebuild-on-entry** shape, so one `make image`/`make shell` both builds and
runs it. First proven in `github.com/McNopper/OpenGL` (a CMake C tree with a Python port
beside it; its top-level `Dockerfile`/`Makefile`/`entrypoint/` are the reference),
2026-10-18.

- **Bake the build in the `Dockerfile`** after `COPY . /<mount>`: run the project's real
  build (`cmake -S /<mount> -B <build-tree> && cmake --build <build-tree>`). This
  validates the build at `make image` time and makes a *pulled* image runnable
  standalone.
- **`make shell` bind-mounts the live repo over `/<mount>`, shadowing the baked build**,
  so `entrypoint/shell.sh` (via `loadpackages.sh`) **re-runs the build incrementally
  against the mount** — the same editable-install-on-entry idea the Python projects use,
  applied to a compiled tree. A failed build should still drop you into the shell (no
  `set -e` around it, or guard it) so you can debug inside.
- **The build TREE must live OUTSIDE the mount** (e.g. `/opt/<proj>-build`), NOT under
  `/<mount>/build`. A build tree under the mount collides with the host's own `build/`
  CMakeCache (configured for the host path) and cmake refuses with "source does not
  match" / "CMakeCache directory is different". Outside the mount, the baked tree
  (configured for `/<mount>`, the same path the mount uses) stays valid, so entry is a
  fast incremental relink. Output artifacts still land wherever the project's CMake puts
  them (OpenGL writes binaries into the in-source `Binaries/`, which is gitignored, so
  the mounted tree stays clean).
- **A hybrid project** (compiled + an interpreted package, like OpenGL's C + Python
  port) does both on entry: rebuild the C and editable-install the package. Keep the
  no-display health check (`make check`) a fast import-only gate — do not build the C
  there.
- **This is a per-project *contract* addition**, so the compiled-build half also belongs
  in the cross-project contract in the personal overlay
  (`~/.ai-coding-conventions.personal.md`), alongside the `shell-exec` half — update it
  there too.

## Display and sound sockets

A project whose programs open windows or play sound gets the host's sockets **one by
one**, in a runtime directory of the container's own. **Never mount the host's whole
`$XDG_RUNTIME_DIR`:** it also holds the ssh and gpg agents' sockets, which must not
enter a container (`tasks/reference/git-workflow-conventions.md`, "Pushing is mine").

```make
# The host's Wayland, PulseAudio and PipeWire sockets, one by one, in a runtime directory of
# the container's own.  Never the host's whole XDG_RUNTIME_DIR: it also holds the ssh and gpg
# agents' sockets.  realpath follows WSL's links into /mnt/wslg, and is empty for a socket
# that is not there; without a Wayland socket, programs use X11.
CONTAINER_RUNTIME_DIR := /run/user/0
host_socket = $(if $(and $(XDG_RUNTIME_DIR),$(1)),$(realpath $(XDG_RUNTIME_DIR)/$(1)))
WAYLAND_SOCKET := $(call host_socket,$(WAYLAND_DISPLAY))
PULSE_SOCKET := $(call host_socket,pulse/native)
PIPEWIRE_SOCKET := $(call host_socket,pipewire-0)
WAYLAND_FLAGS_FOR_CONTAINER = -e XDG_RUNTIME_DIR=$(CONTAINER_RUNTIME_DIR) \
	--tmpfs $(CONTAINER_RUNTIME_DIR):rw,mode=0700 \
	$(if $(WAYLAND_SOCKET),-e WAYLAND_DISPLAY=wayland-0 -v $(WAYLAND_SOCKET):$(CONTAINER_RUNTIME_DIR)/wayland-0) \
	$(if $(PULSE_SOCKET),-v $(PULSE_SOCKET):$(CONTAINER_RUNTIME_DIR)/pulse/native) \
	$(if $(PIPEWIRE_SOCKET),-v $(PIPEWIRE_SOCKET):$(CONTAINER_RUNTIME_DIR)/pipewire-0)
```

- **No `:Z` or `:z` on a socket:** it would relabel the host's own socket.
- **`WAYLAND_DISPLAY` is set only when its socket is there.** Some toolkits (winit,
  under egui) do not try X11 after a failed Wayland connection.
- **To look for sockets in the container, use `test -S`.** `find -type s` misses one
  that is mounted by itself: it reports the file underneath.

## Published ports: loopback only

The rule is the contract's (github.com/billsix/dotfiles
`.ai-coding-conventions.personal.template.md`, the bullet after the `-it` rule): a
published port is bound to the loopback address, `-p 127.0.0.1:8888:8888`. The reason:
`-p 8888:8888` listens on every interface of the host, and the JupyterLab these projects
start has no token and runs as root in the container, so anyone who can reach the host
on that port gets a root shell in a container with the repository mounted. First applied
in github.com/billsix/epix-mirror (2026-11-30), whose `make jupyter` had published it on
every interface.

## Applied (2026-08-29) + still open

- **Applied everywhere:** the `shell`/`shell-exec` pair + `SHELL_RUN_FLAGS` +
  `exec bash "$@"` + `set -e` (core 9 incl. graphicalcontainer standardized-in;
  billsEmacs 20; osbooks 16; runCrush client). `shell-exec` without a `format`
  prerequisite. `USE_X`→`X_FLAGS_FOR_CONTAINER` (mvp, apue).
- **Also done 2026-08-29:** runCrush client launcher bind-mounted (was baked) — the
  metaproject you actively develop shouldn't need a 22 GB rebuild to tweak `shell.sh`.
- **Done 2026-12-01**
  (`tasks/archive/2026/12/01/shell-exec-checks-image-exists-across-projects.md`): every
  maintained project's `shell-exec` (43 Makefiles in 20 repositories on the second
  machine, the 20 per-language Makefiles of billsEmacsConfigs among them) and the 4
  `update-pins` that had the prerequisite test that the image exists, with the usage
  guard first; epix-mirror's two lines were swapped into that order. hanoi's
  `android/Makefile` already checked through its own `image-exists` target. Still open:
  the loopback rule above has not been surveyed across the projects.
- **Still open** (`standardize-project-container-template.md`): the cosmetic path
  unification (one `shell.sh` path, `/usr/local/bin/shell.sh`) across the remaining
  `/shell.sh` projects; encode the full conformance checklist in the contract doc.
  (regardingBritt's baked launcher is left as-is — a dead project.)

## Cross-links

- `tasks/standardize-project-container-template.md` — the open migration + the agreed
  standard.
- `tasks/archive/2026/12/01/shell-exec-checks-image-exists-across-projects.md` — the
  migration to the image-exists check (done 2026-12-01); its survey script is in git
  history.
- `tasks/reference/makefile-feature-flag-guards.md` — the guard shapes for a target
  whose tool exists only under a build flag; `$(REQUIRE_IMAGE)` is the same idea for the
  image itself.
- Personal overlay (`ai-coding-conventions.personal.md`) — the cross-project
  Makefile/entrypoint *contract* (has the `shell-exec` half).
- `tasks/archive/2026/08/29/add-shell-exec-target.md` /
  `.../fan-out-shell-exec-to-projects.md` — work records.
- The bulk codemod (`tasks/adhoc/fan-out-shell-exec/apply_bulk.py`) — one-shot; removed
  at archive (in git history).
