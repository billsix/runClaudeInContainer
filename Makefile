.DEFAULT_GOAL := help

# ============================================================================
#  make image                 build the OCI image
#  make shell                 interactive shell in an ephemeral container
#  make shell NESTED_PODMAN=1 ^ same, but ALSO able to run `podman` inside the
#                               sandbox (podman-in-podman). Opt-in; see below.
#  make shell EXTRA_PODMAN_FLAGS="-v /host/path:/path:z"   extra podman-run
#                               flags, passed verbatim: bind mounts (above),
#                               environment (-e VAR=value), any other run flag.
#                               For a mount use ":z" or no flag — NEVER ":Z": the sandbox runs
#                               label=disable so ":Z" gains nothing, and it
#                               relabels the host repo with this container's
#                               SELinux category pair, locking out normal
#                               confined containers until `restorecon -R`)
# ============================================================================

CONTAINER_CMD ?= $(shell command -v podman >/dev/null 2>&1 && echo podman || echo docker)
CONTAINER_NAME = claudecontainer

EXTRA_PODMAN_FLAGS ?=
# EXTRA_MOUNTS is the old name, still accepted (it is appended after EXTRA_PODMAN_FLAGS).
EXTRA_MOUNTS ?=

# Push credentials never enter the sandbox: the maintainer pushes from the host, an agent
# never does (tasks/reference/git-workflow-conventions.md, "Pushing is mine"). The first
# recipe line of shell and shell-exec: refuse EXTRA_PODMAN_FLAGS/EXTRA_MOUNTS that name an
# ssh-agent socket (by name, by the usual socket paths, or by the host's own $SSH_AUTH_SOCK
# value, since the shell expands $SSH_AUTH_SOCK before make sees it) or anything under ~/.ssh.
# entrypoint/shell.sh refuses the same inside the container.
# The host's whole $XDG_RUNTIME_DIR is refused too: the agents' sockets are in it.
PUSH_CREDENTIAL_PATTERNS := SSH_AUTH_SOCK ssh-agent /agent. S.gpg-agent.ssh keyring/ssh gcr/ssh .ssh $(SSH_AUTH_SOCK) \
	$(if $(XDG_RUNTIME_DIR),$(XDG_RUNTIME_DIR): $(XDG_RUNTIME_DIR)/:)
NO_PUSH_CREDENTIALS = $(if $(strip $(foreach p,$(PUSH_CREDENTIAL_PATTERNS),$(findstring $(p),$(EXTRA_PODMAN_FLAGS) $(EXTRA_MOUNTS)))),$(error refusing: EXTRA_PODMAN_FLAGS/EXTRA_MOUNTS name an ssh-agent socket, ~/.ssh or all of XDG_RUNTIME_DIR. No push credential enters a container; push from the host (tasks/reference/git-workflow-conventions.md, "Pushing is mine")))

# Signing keys never enter the container either: a signature means the maintainer made the
# commit, and agents commit unsigned. Refuse EXTRA_PODMAN_FLAGS/EXTRA_MOUNTS that name ~/.gnupg
# or a gpg-agent socket. The host ~/.gnupg is not mounted.
SIGNING_KEY_PATTERNS := .gnupg S.gpg-agent
NO_SIGNING_KEYS = $(if $(strip $(foreach p,$(SIGNING_KEY_PATTERNS),$(findstring $(p),$(EXTRA_PODMAN_FLAGS) $(EXTRA_MOUNTS)))),$(error refusing: EXTRA_PODMAN_FLAGS/EXTRA_MOUNTS name ~/.gnupg or a gpg-agent socket. No signing key enters a container; agents commit unsigned))

# Opt-in nested Podman (run `podman` inside the sandbox). Off by default to keep
# normal sessions minimal. The host podman stays rootless either way: these flags
# only let the container's (already unprivileged, namespace-mapped) root drive an
# inner podman with native kernel overlay. No privilege is granted on the real host.
#   usage: make shell NESTED_PODMAN=1
NESTED_PODMAN ?= 0
# Backend for the inner podman image store (/var/lib/containers), used only when
# NESTED_PODMAN=1:
#   dir   (default) -- an EPHEMERAL directory on the host's DISK, bind-mounted in and
#                      `rm`'d when `make shell` exits (a trap). No RAM ceiling: the old
#                      tmpfs filled RAM and OOM'd on big images and at layer-commit
#                      (a 22.3 GB client image needed size=50g); disk is plentiful.
#   tmpfs           -- a RAM-backed store (bounded by RAM; gone at exit). Select with
#                      `make shell NESTED_PODMAN=1 NESTED_PODMAN_STORE=tmpfs`; size it
#                      with NESTED_PODMAN_TMPFS_SIZE.
# Why a *dir* works where the sandbox's own rootfs does not: the kernel refuses an overlay
# whose upper dir is on another overlay (the rootfs), but a dir on the host's real fs (like
# the tmpfs) is not overlay, so native kernel overlay runs on it. One sandbox per store dir
# at a time.
# Design + host-verification checklist: tasks/archive/2026/09/27/dir-backed-nested-podman-storage.md.
NESTED_PODMAN_STORE ?= dir
NESTED_PODMAN_STORE_BASE ?= $(HOME)/.cache
NESTED_PODMAN_TMPFS_SIZE ?= 8g
# Reuse images built OUTSIDE the project: the host's rootless image store is bind-mounted
# READ-ONLY and offered to the inner podman as an additionalimagestore (see
# entrypoint/dotfiles/.config/containers/storage.conf), so a nested `make image` reuses
# host-built base images without re-pulling. Set empty to disable; auto-skipped if the
# path does not exist.
NESTED_PODMAN_HOST_IMAGESTORE ?= $(HOME)/.local/share/containers/storage
ifeq ($(NESTED_PODMAN),1)
# Inner image store mount. tmpfs mode adds the RAM tmpfs here; dir mode's ephemeral disk
# bind mount is created + cleaned per-recipe (it needs a fresh dir + a cleanup trap), so
# nothing is added here for it.
ifeq ($(NESTED_PODMAN_STORE),tmpfs)
NESTED_PODMAN_STORE_FLAG := --tmpfs /var/lib/containers:rw,size=$(NESTED_PODMAN_TMPFS_SIZE)
else
NESTED_PODMAN_STORE_FLAG :=
endif
# Read-only host image store for reuse (storage.conf reads it at /var/lib/shared-images).
# Mounted only when the host path exists, so a machine without it just skips reuse.
NESTED_PODMAN_IMAGESTORE_MOUNT := $(shell if [ -n "$(NESTED_PODMAN_HOST_IMAGESTORE)" ] && [ -d "$(NESTED_PODMAN_HOST_IMAGESTORE)" ]; then echo "-v $(NESTED_PODMAN_HOST_IMAGESTORE):/var/lib/shared-images:ro"; fi)
# The inner podman runs *rootful* (container-root), so it uses the netavark backend,
# not pasta/slirp4netns (those are rootless-only). netavark configures a bridge + veth
# over netlink, which needs CAP_NET_ADMIN -> without it you get
# "netavark: Netlink error: Operation not permitted". Hence net_admin below.
# netavark also writes per-interface sysctls (e.g. net/ipv4/conf/eth0/arp_notify) when it
# brings up the bridge. The sandbox's /proc/sys is mounted read-only by the outer podman,
# so even with CAP_NET_ADMIN that write fails ("set sysctl ...: Read-only file system") and
# bridged networking breaks. --security-opt unmask=ALL unmasks /proc/sys (and friends) so
# the inner netavark can write them. Verified: without it, only --network=host works.
# cgroup v2: historically the sandbox's /sys/fs/cgroup was mounted read-only, so the inner
# crun couldn't create its cgroup ("/sys/fs/cgroup/cgroup.subtree_control: read-only file
# system") and every inner `podman run` needed `--cgroups=disabled`. As of 2026-08-29 the
# host stack mounts cgroup2 rw (nsdelegate) inside the sandbox and inner runs work with NO
# flag — but --cgroups=disabled remains harmless and is kept as the belt-and-braces default
# on older/other stacks. See tasks/reference/nested-podman-design.md.
# (--device /dev/net/tun is retained for the rootless/pasta path; the rootful netavark
# path above does not use it.)
# -e NESTED_PODMAN=1 tells the SESSION it is nested-podman-capable. Project Makefiles key
# their PODMAN_RUN_FLAGS auto-default off it (adding --cgroups=disabled to inner runs), so
# containerized make targets work nested with no hand-edits — and on a normal host, where
# this env var is absent, they behave byte-identically. (A plain `make shell` exports
# nothing, matching "nested not available".)
# Flags for every `podman run` in this Makefile (never `podman build`, which rejects them): the
# fleet's PODMAN_RUN_FLAGS convention. Keyed on /run/.containerenv, which podman creates inside
# every container, not on NESTED_PODMAN: here NESTED_PODMAN=1 is the HOST launch flag, and a host
# run must not get --cgroups=disabled. So only a `make` run inside a container (this sandbox
# launching itself, nested) adds it. Override per invocation: `make shell PODMAN_RUN_FLAGS='...'`.
# Only where the cgroup tree is read-only (an older host stack); elsewhere a nested run keeps
# its cgroup, so --memory, --cpus, --pids-limit and podman stats work.
PODMAN_RUN_FLAGS ?= $(if $(wildcard /run/.containerenv),$(if $(shell test -w /sys/fs/cgroup/cgroup.subtree_control || echo ro),--cgroups=disabled))
NESTED_PODMAN_FLAGS := --device /dev/fuse \
                       --device /dev/net/tun \
                       --security-opt label=disable \
                       --security-opt unmask=ALL \
                       --cap-add=sys_admin,mknod,net_admin \
                       $(NESTED_PODMAN_STORE_FLAG) \
                       $(NESTED_PODMAN_IMAGESTORE_MOUNT) \
                       -e NESTED_PODMAN=1
else
NESTED_PODMAN_FLAGS :=
endif

TMUX_FILE := $(HOME)/.tmux.conf
TMUX_REAL_PATH := $(shell readlink -f $(TMUX_FILE))
TMUX_MOUNT := $(shell if [ -f $(TMUX_REAL_PATH) ]; then echo "-v $(TMUX_REAL_PATH):/root/.tmux.conf:z" ; fi)

GITCONFIG_FILE := $(HOME)/.gitconfig
GITCONFIG_REAL_PATH := $(shell readlink -f $(GITCONFIG_FILE))
GITCONFIG_MOUNT := $(shell if [ -f $(GITCONFIG_REAL_PATH) ]; then echo "-v $(GITCONFIG_REAL_PATH):/root/.gitconfig:z" ; fi)

# Host ~/.vimrc shadows the baked entrypoint/dotfiles/.vimrc when present (2026-09-10); conditional
# like tmux/gitconfig — a vim user without a dotfile gets the baked defaults, nothing breaks.
VIMRC_FILE := $(HOME)/.vimrc
VIMRC_REAL_PATH := $(shell readlink -f $(VIMRC_FILE))
VIMRC_MOUNT := $(shell if [ -f $(VIMRC_REAL_PATH) ]; then echo "-v $(VIMRC_REAL_PATH):/root/.vimrc:z" ; fi)

CLAUDE_CONFIG_DIR := $(HOME)/.claude
# mkdir -p, not an existence check: if the host dir is missing, a conditional
# silently skips the mount and auth/sessions/memory die with the container
# (re-sign-in every launch). Created here at parse time — a recipe-line mkdir
# would run after this := is already expanded. make runs on the host, so this
# creates the host-side dir itself.
#
# Also seed ~/.claude/stack.md (the global diversion stack) if absent. The shared
# CLAUDE.md @-imports it, so its contents load into context EVERY session — the
# deterministic fix for the stack silently drifting untracked. It lives inside this
# same mounted dir, so it needs no separate -v; it only needs to EXIST so the
# @-import never dangles on a fresh host. (\043 is printf's octal for '#', used so
# no literal '#' appears in this Makefile line, which would start a make comment.)
CLAUDE_CONFIG_MOUNT := $(shell mkdir -p $(CLAUDE_CONFIG_DIR); [ -f $(CLAUDE_CONFIG_DIR)/stack.md ] || printf '\043 Work stack\n\nRead BOTTOM-up: the bottom of each descent names its root purpose. Empty for now.\n' > $(CLAUDE_CONFIG_DIR)/stack.md; echo "-v $(CLAUDE_CONFIG_DIR):/root/.claude:z")

# ~/.claude.json holds Claude Code's ONBOARDING / login-menu state
# (hasCompletedOnboarding, oauthAccount, userID) — tracked SEPARATELY from the
# credentials in ~/.claude/.credentials.json. It is a sibling of ~/.claude, so it
# is NOT caught by CLAUDE_CONFIG_MOUNT above; on the ephemeral --rm container it
# starts absent every launch, so Claude Code treats onboarding as never completed
# and shows the "Select login method" menu EVERY session — even though valid
# credentials are mounted. (This, not token expiry, is the usual "why do I log in
# every session" cause; CLAUDE_CODE_OAUTH_TOKEN does not fix it because the menu is
# gated on onboarding state, not API auth.) Seed it to {} if absent, then bind-mount
# it so onboarding persists across runs: log in once, and the menu never returns.
# touch/seed at parse time, like CLAUDE_CONFIG_MOUNT's mkdir -p; make runs on the host.
CLAUDE_JSON_FILE := $(HOME)/.claude.json
CLAUDE_JSON_MOUNT := $(shell [ -f $(CLAUDE_JSON_FILE) ] || echo '{}' > $(CLAUDE_JSON_FILE); echo "-v $(CLAUDE_JSON_FILE):/root/.claude.json:z")

# Repo-tracked Claude config (CLAUDE.md + slash commands + reference docs)
# layered on top of the host's ~/.claude mount so edits flow back to git.
# Auth/sessions/credentials still come from the host mount above. tasks/reference
# holds docs the mounted CLAUDE.md tells the agent to read (e.g. the overused-
# words catalog, read at session start); mounting it keeps those pointers valid
# in every session while the docs stay in their conventional tasks/reference home.
# shared-tools holds the programs every project shares (shared-tools/README.md).
CLAUDE_DOTFILES_MOUNT := -v ./entrypoint/dotfiles/.claude/CLAUDE.md:/root/.claude/CLAUDE.md:z \
                         -v ./entrypoint/dotfiles/.claude/commands:/root/.claude/commands:z \
                         -v ./tasks/reference:/root/.claude/reference:z \
                         -v ./shared-tools:/root/.claude/shared-tools:z \
                         -v ./entrypoint/dotfiles/etc/claude-code/managed-settings.d/50-attribution.json:/etc/claude-code/managed-settings.d/50-attribution.json:ro,z
# The last mount is a managed-settings drop-in: Claude Code merges it over the host's
# ~/.claude/settings.json without shadowing that file, so the host keeps its permissions and
# theme. It sets attribution.sessionUrl=false (no Claude-Session trailer; Co-Authored-By
# stays). tasks/reference/claude-config-layering.md, "Tracked settings".

# Personal overlay. The tracked CLAUDE.md @-imports ~/.claude/ai-coding-conventions.personal.md; the repo
# ships a BLANK ai-coding-conventions.personal.md as the baked default (so a bare `podman run` without this
# mount still resolves the import). Here we shadow it with the host's
# ~/.ai-coding-conventions.personal.md, so your personal conventions layer in without editing
# the tracked file. The host and container basenames differ ON PURPOSE: the host file is a
# hidden dotfile (tidy among your other dotfiles), while the repo/container copy is un-dotted
# so the baked default and the .example template stay visible in `ls`; this mount bridges the
# two names. touch (not an existence check) at parse time creates the host file if
# absent — exactly like CLAUDE_CONFIG_MOUNT's mkdir -p above; make runs on the host, so
# this creates it there. The mount is unconditional: the @-import target must always exist.
CLAUDE_PERSONAL_FILE := $(HOME)/.ai-coding-conventions.personal.md
CLAUDE_PERSONAL_MOUNT := $(shell touch $(CLAUDE_PERSONAL_FILE); echo "-v $(CLAUDE_PERSONAL_FILE):/root/.claude/ai-coding-conventions.personal.md:z")
# The overlay's read-on-demand half (the container-template spec): not @-imported, so it costs no
# context until a session reads it; the overlay names it. Same touch-then-mount shape as above.
CLAUDE_PERSONAL_TEMPLATE_FILE := $(HOME)/.ai-coding-conventions.personal.template.md
CLAUDE_PERSONAL_MOUNT += $(shell touch $(CLAUDE_PERSONAL_TEMPLATE_FILE); echo "-v $(CLAUDE_PERSONAL_TEMPLATE_FILE):/root/.claude/ai-coding-conventions.personal.template.md:z")

# Optional non-interactive auth, passed THROUGH from the host env (never stored
# in the repo). The ~/.claude mount above already persists your login across
# runs, but a subscription's OAuth *session* token still expires periodically —
# so you re-login now and then. To stop that entirely, generate a long-lived
# (~1yr) token once with `claude setup-token` and export it on the host:
#     export CLAUDE_CODE_OAUTH_TOKEN=...   # in ~/.bashrc / ~/.zshrc
# It uses your existing SUBSCRIPTION (no per-token billing). ANTHROPIC_API_KEY is
# also honored (Console API key, separate per-token billing) for forks that want
# it. Each `-e VAR` is added ONLY when the host var is set, so an unset var never
# shadows the mounted credentials with an empty value. See README.md ("Auth").
CLAUDE_AUTH_ENV := $(shell \
	[ -n "$$CLAUDE_CODE_OAUTH_TOKEN" ] && printf -- '-e CLAUDE_CODE_OAUTH_TOKEN '; \
	[ -n "$$ANTHROPIC_API_KEY" ]       && printf -- '-e ANTHROPIC_API_KEY ')


PROJECT_DIR ?= $(notdir $(CURDIR))

FILES_TO_MOUNT = -v $(shell pwd):/$(PROJECT_DIR)/:z \
		-v ./entrypoint/entrypoint.sh:/entrypoint.sh:z \
                $(TMUX_MOUNT) \
                $(GITCONFIG_MOUNT) \
                $(VIMRC_MOUNT)

X_FLAGS_FOR_CONTAINER = -e DISPLAY=$(DISPLAY) \
	-v /tmp/.X11-unix:/tmp/.X11-unix \
	--security-opt label=type:container_runtime_t

# The container has a runtime directory of its own, and gets the host's Wayland, PulseAudio and
# PipeWire sockets in it, one by one. NEVER mount the host's whole $XDG_RUNTIME_DIR: it also holds
# the ssh-agent and gpg-agent sockets (tasks/reference/git-workflow-conventions.md, "Pushing is
# mine") and the session D-Bus. realpath follows the links WSL makes into /mnt/wslg, and is empty
# for a socket that is not there; without a Wayland socket WAYLAND_DISPLAY stays unset and
# programs use X11. The nested podman keeps its state in this directory too.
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

# Game controllers / joysticks. SDL2 (and most engines) read gamepads from the
# host's evdev nodes (/dev/input/event*, and the legacy /dev/input/js*), which
# are not visible in the container by default. Bind-mount the input tree in, and
# carry the host user's supplementary groups so the 0660 device nodes are
# readable (on Fedora the logged-in user already gets read access via
# systemd-logind's `uaccess` ACLs, which apply because rootless podman maps
# container-root to the host user). Caveats:
#   * Plug the controller in BEFORE launching the app — there is no udev hotplug
#     in the container, so SDL only enumerates devices present at startup.
#   * Set USE_CONTROLLER=0 to skip the passthrough.
#   * If SELinux denies access (check `ausearch -m avc -ts recent`), add
#     `--security-opt label=disable` for the run.
USE_CONTROLLER ?= 1
ifeq ($(USE_CONTROLLER),1)
  CONTROLLER_FLAGS_FOR_CONTAINER := $(shell if [ -d /dev/input ]; then echo "-v /dev/input:/dev/input --group-add keep-groups"; fi)
else
  CONTROLLER_FLAGS_FOR_CONTAINER :=
endif

# Opt-in /dev/kvm for the sandbox, so a project's container nested inside it can run a
# hardware-accelerated guest (the Android emulator, qemu). Off by default. It only makes
# sense with nesting, so it requires NESTED_PODMAN=1, and it stops with a message when
# the host has no /dev/kvm. The node is mode 0660, group kvm: the host user must be in
# that group, and --group-add keep-groups carries the membership in. The session sees
# SANDBOX_KVM=1; a project Makefile adds `--device /dev/kvm` to its own run line when the
# node exists (`$(shell [ -e /dev/kvm ] && echo "--device /dev/kvm")`).
#   usage: make shell NESTED_PODMAN=1 KVM=1
KVM ?= 0
ifeq ($(KVM),1)
  ifneq ($(NESTED_PODMAN),1)
    $(error KVM=1 needs NESTED_PODMAN=1: the guest runs in a container nested in the sandbox)
  endif
  ifeq ($(wildcard /dev/kvm),)
    $(error KVM=1 but this host has no /dev/kvm: enable virtualization in the firmware and load the kvm module)
  endif
  KVM_FLAGS := --device /dev/kvm $(if $(findstring keep-groups,$(CONTROLLER_FLAGS_FOR_CONTAINER)),,--group-add keep-groups) -e SANDBOX_KVM=1
else
  KVM_FLAGS :=
endif

# The vendored ~/.emacs.d/ Emacs config (under entrypoint/dotfiles/) is the maintainer's
# personal editor setup. It is opt-OUT: on by default for `make image`, but
# USE_EMACS_CONFIG=0 builds a clean box without it (useful for forks). Fleet convention:
# the Makefile defaults the flag ON while the Dockerfile ARG defaults it OFF, so a bare
# `podman build` is lean and `make` opts the personal config in.
USE_EMACS_CONFIG ?= 1

# First line of a target that runs in the image. Only `image` builds it: the others run the
# last one built, which is tagged `latest`, and say what to do when there is none.
REQUIRE_IMAGE = @$(CONTAINER_CMD) image exists $(CONTAINER_NAME) || \
	{ echo "No image '$(CONTAINER_NAME)' on this machine. Build it first:"; echo "    make image"; exit 2; } >&2

# `make image NO_CACHE=1` builds every step again, on the newest base image. Without it the
# build starts from the saved layers of the last one.
NO_CACHE ?= 0
NO_CACHE_FLAGS = $(if $(filter 1,$(NO_CACHE)),--no-cache --pull=newer)

.PHONY: all
all: image  ## Build the image

.PHONY: image
image: ## Build the OCI image (NO_CACHE=1 from scratch; USE_EMACS_CONFIG=0 for a clean box without the vendored Emacs config)
	$(CONTAINER_CMD) build $(NO_CACHE_FLAGS) -t $(CONTAINER_NAME) \
                         --build-arg USE_EMACS_CONFIG=$(USE_EMACS_CONFIG) \
                         .
# --- shell / shell-exec share ONE container invocation, defined here so the two
# targets can never drift. Scoped to this pair ONLY -- do NOT fold in
# format/image-*/etc, which carry different mount sets. See
# tasks/archive/2026/08/29/add-shell-exec-target.md.
SHELL_RUN_FLAGS = \
		--entrypoint /bin/bash \
		$(FILES_TO_MOUNT) \
		-v ./entrypoint/shell.sh:/shell.sh:z \
		$(EXTRA_PODMAN_FLAGS) \
		$(EXTRA_MOUNTS) \
		$(NESTED_PODMAN_FLAGS) \
		$(KVM_FLAGS) \
		$(CLAUDE_CONFIG_MOUNT) \
		$(CLAUDE_JSON_MOUNT) \
		$(CLAUDE_DOTFILES_MOUNT) \
		$(CLAUDE_PERSONAL_MOUNT) \
		$(CLAUDE_AUTH_ENV) \
		$(X_FLAGS_FOR_CONTAINER) \
		$(WAYLAND_FLAGS_FOR_CONTAINER) \
		$(CONTROLLER_FLAGS_FOR_CONTAINER)

# In-container repo mount path (shared with FILES_TO_MOUNT via PROJECT_DIR).
REPO_MOUNT = /$(PROJECT_DIR)

# shell-exec payload: cd to the repo root (independent of shell.sh's own cd), then
# run the inline CMD, else the repo-relative SCRIPT. Prefers CMD when both are set.
SHELL_EXEC_ARGS = -c 'cd $(REPO_MOUNT) && $(if $(CMD),$(CMD),exec bash $(SCRIPT))'

# Nested `dir` store: make a fresh EPHEMERAL host dir, bind it at the inner
# /var/lib/containers, and `rm` it when the run exits (trap). The cleanup runs via
# `$(CONTAINER_CMD) unshare` so it executes inside the rootless user namespace: the inner
# rootful podman writes image layers owned by MAPPED SUBUIDS and with the image's read-only
# dir perms (dr-xr-x---), so a plain host `rm -rf` is neither the owner nor root over them and
# dies with "Permission denied", leaking the dir on EVERY exit; `podman unshare` makes the host
# user root over its whole subuid range (CAP_DAC_OVERRIDE) so rm can delete it all. As root (a
# sandbox's own Makefile run inside a sandbox) `podman unshare` refuses ("please use unshare
# with rootless") and is not needed, root already overriding the modes, so the trap runs a
# plain `rm -rf` when `id -u` is 0. Every exit
# also appends a block (timestamp, store, rm output + exit code, clean/LEFTOVER) to
# $(NESTED_PODMAN_STORE_BASE)/runclaude-nested-cleanup.log -- outside the store dir so it survives
# the rm and a later session can read what the trap did. tmpfs mode /
# non-nested runs leave STORE empty, so the ${STORE:+…} adds nothing (the tmpfs flag, if any, is
# already in SHELL_RUN_FLAGS). Duplicated verbatim in shell + shell-exec on purpose (a
# define/call recipe is fragile); keep the two blocks identical. See
# tasks/archive/2026/11/08/nested-store-cleanup-permission-denied.md.
.PHONY: shell
shell: ## Get shell. Opts: NESTED_PODMAN=1 (podman-in-podman), NESTED_PODMAN_STORE=tmpfs (RAM store vs the default ephemeral disk dir), EXTRA_PODMAN_FLAGS="-v /host:/path:z -e VAR=value" (extra podman-run flags; mounts ":z"/no flag, never ":Z"), USE_CONTROLLER=0 (skip gamepad passthrough)
	$(REQUIRE_IMAGE)
	$(NO_PUSH_CREDENTIALS)
	$(NO_SIGNING_KEYS)
	@STORE=""; \
	if [ "$(NESTED_PODMAN)" = "1" ] && [ "$(NESTED_PODMAN_STORE)" = "dir" ]; then \
	  mkdir -p "$(NESTED_PODMAN_STORE_BASE)"; \
	  STORE="$$(mktemp -d "$(NESTED_PODMAN_STORE_BASE)/runclaude-nested.XXXXXX")"; \
	  trap 'LOG="$(NESTED_PODMAN_STORE_BASE)/runclaude-nested-cleanup.log"; \
	    { echo "== $$(date -Is) store=$$STORE"; \
	      if [ "$$(id -u)" = 0 ]; then rm -rf "$$STORE"; else $(CONTAINER_CMD) unshare rm -rf "$$STORE"; fi 2>&1; echo "== rm exit=$$?"; \
	      [ -e "$$STORE" ] && echo "== LEFTOVER: $$STORE" || echo "== clean"; \
	    } 2>&1 | tee -a "$$LOG"' EXIT INT TERM HUP; \
	fi; \
	$(CONTAINER_CMD) run -it --rm $(PODMAN_RUN_FLAGS) $${STORE:+-v "$$STORE":/var/lib/containers:z} $(SHELL_RUN_FLAGS) $(CONTAINER_NAME) /shell.sh

.PHONY: shell-exec
shell-exec: ## Run a script/command in the container env (no TTY): make shell-exec SCRIPT=path | CMD='...'
	$(if $(strip $(SCRIPT)$(CMD)),,$(error usage: make shell-exec SCRIPT=<repo-relative path> | CMD="..."))
	$(NO_PUSH_CREDENTIALS)
	$(NO_SIGNING_KEYS)
	$(REQUIRE_IMAGE)
	@STORE=""; \
	if [ "$(NESTED_PODMAN)" = "1" ] && [ "$(NESTED_PODMAN_STORE)" = "dir" ]; then \
	  mkdir -p "$(NESTED_PODMAN_STORE_BASE)"; \
	  STORE="$$(mktemp -d "$(NESTED_PODMAN_STORE_BASE)/runclaude-nested.XXXXXX")"; \
	  trap 'LOG="$(NESTED_PODMAN_STORE_BASE)/runclaude-nested-cleanup.log"; \
	    { echo "== $$(date -Is) store=$$STORE"; \
	      if [ "$$(id -u)" = 0 ]; then rm -rf "$$STORE"; else $(CONTAINER_CMD) unshare rm -rf "$$STORE"; fi 2>&1; echo "== rm exit=$$?"; \
	      [ -e "$$STORE" ] && echo "== LEFTOVER: $$STORE" || echo "== clean"; \
	    } 2>&1 | tee -a "$$LOG"' EXIT INT TERM HUP; \
	fi; \
	$(CONTAINER_CMD) run --rm $(PODMAN_RUN_FLAGS) $${STORE:+-v "$$STORE":/var/lib/containers:z} $(SHELL_RUN_FLAGS) $(CONTAINER_NAME) /shell.sh $(SHELL_EXEC_ARGS)

.PHONY: format
format: ## Format the repo's shell scripts (shfmt) and Markdown (mdformat) in place; fixes land on the host
	$(REQUIRE_IMAGE)
	$(CONTAINER_CMD) run --rm $(PODMAN_RUN_FLAGS) \
		--entrypoint /bin/bash \
		$(FILES_TO_MOUNT) \
		$(CONTAINER_NAME) \
		-c 'cd /$(PROJECT_DIR) && bash entrypoint/format.sh'

.PHONY: image-export
image-export: ## export the OCI image to a timestamped tar in the repo root
	$(CONTAINER_CMD) save $(CONTAINER_NAME) -o $(CONTAINER_NAME)-$(shell date +%m-%d-%Y_%H-%M-%S).tar

.PHONY: image-import
image-import: ## import an OCI image tar: make image-import FILE=foo.tar
	$(CONTAINER_CMD) load -i $(FILE)

# Lists each target whose line carries a "## description" comment, such as
# "image: ## Build the image". The pattern matches a target name (letters, digits,
# "_", "-") and a colon, then "## " and the text; awk splits each match at
# ":...## " into the name and the description.
.PHONY: help
help:
	@grep --extended-regexp '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'
