# Fail-fast setup convention: a failed setup step must abort rather than drop you
# into (or run a shell-exec script against) a half-set-up environment. `exec bash`
# below starts a FRESH bash not under -e, so interactive/script behavior is
# unchanged. `set -e` only, not `set -u` (the auth hint reads possibly-unset vars).
# (This repo's shell.sh has no heavy setup; the convention matters in projects whose
# shell.sh does venv/editable-install/codegen -- see tasks/archive/2026/08/29/add-shell-exec-target.md.)
set -e

# Push credentials never enter this container: the maintainer pushes from the host, an agent
# never does (~/.claude/reference/git-workflow-conventions.md, "Pushing is mine"). Refuse to
# start, before any setup, with a forwarded ssh-agent socket, an ssh or gpg agent's socket in a
# runtime directory (gcr/ssh, keyring/ssh, gnupg/S.gpg-agent...), or a private key under ~/.ssh.
# The Makefile refuses EXTRA_PODMAN_FLAGS that name one; this catches whatever got past it.
# (test -S, not find's -type s: for a socket mounted by itself, -type s reports the file it covers.)
agent_socket=$(find /run/user "${XDG_RUNTIME_DIR:-/run/user}" -maxdepth 4 \
    \( -name '*ssh*' -o -name 'S.gpg-agent*' -o -path '*/keyring/*' \) \
    -exec test -S {} \; -print -quit 2>/dev/null || true)
if [ -n "${SSH_AUTH_SOCK:-}" ] || [ -n "$agent_socket" ] || grep -rqs -- 'PRIVATE KEY' "$HOME/.ssh"; then
    if [ -n "${SSH_AUTH_SOCK:-}" ]; then
        found="an ssh-agent socket (SSH_AUTH_SOCK=$SSH_AUTH_SOCK)"
    elif [ -n "$agent_socket" ]; then
        found="an ssh or gpg agent's socket ($agent_socket)"
    else
        found="a private key under ~/.ssh"
    fi
    printf '\033[31m[push credentials]\033[0m refusing to start: this container has %s.\n' "$found" >&2
    printf '  No push credential enters a container; push from the host. See\n' >&2
    printf '  ~/.claude/reference/git-workflow-conventions.md ("Pushing is mine").\n' >&2
    exit 1
fi

# Signing keys never enter this container either: refuse to start with GPG private keys under
# ~/.gnupg (a signature means the maintainer made the commit; agents commit unsigned).
if [ -n "$(ls -A "$HOME/.gnupg/private-keys-v1.d" 2>/dev/null)" ] || [ -s "$HOME/.gnupg/secring.gpg" ]; then
    printf '\033[31m[signing keys]\033[0m refusing to start: this container has GPG private keys under ~/.gnupg.\n' >&2
    printf '  No signing key enters a container; agents commit unsigned.\n' >&2
    exit 1
fi

cd /

# Auth hint (printed once per shell, only when no long-lived token is set, and only
# in interactive mode -- $# is 0 for `make shell`, nonzero for `make shell-exec`).
# Interactive login now persists automatically via the ~/.claude and ~/.claude.json
# mounts (log in once, it sticks) -- so no token is needed for normal use. A
# long-lived token from `claude setup-token` is only for HEADLESS/CI use (`claude
# -p ...`); it does NOT change the interactive login. Mention it, briefly, when unset.
if [ "$#" -eq 0 ] && [ -z "$CLAUDE_CODE_OAUTH_TOKEN" ] && [ -z "$ANTHROPIC_API_KEY" ]; then
    printf '\n\033[33m[claude auth]\033[0m Interactive login persists via the ~/.claude mounts — log in\n'
    printf '  once and it sticks. Only for HEADLESS/CI use (`claude -p ...`) do you need a token:\n'
    printf '    1. run  \033[36mclaude setup-token\033[0m  once (a ~1yr token; uses your subscription)\n'
    printf '    2. on the HOST, add to ~/.bashrc / ~/.zshrc:  \033[36mexport CLAUDE_CODE_OAUTH_TOKEN=...\033[0m\n'
    printf '  `make shell` passes it through automatically. See README.md ("Auth").\n\n'
fi

# Nested podman: warn when the host image store is mounted (NESTED_PODMAN=1 and
# NESTED_PODMAN_HOST_IMAGESTORE) but podman does not list it as an additional image store.
# Then nested builds silently rebuild from scratch instead of reusing host images; the
# usual cause is a vendor storage drop-in overriding ours (~/.claude/reference/nested-podman-design.md,
# "Which storage config the nested podman reads"). Interactive only, and bounded by a timeout
# so a held store lock cannot stall the shell; when podman gives no answer in that time, the
# message says the check was skipped, with the exit status of podman info.
if [ "$#" -eq 0 ] && [ -d /var/lib/shared-images/overlay-images ] && command -v podman >/dev/null; then
    info_status=0
    stores=$(timeout 10 podman info --format '{{json .Store.GraphOptions.additionalImageStores}}' 2>/dev/null) || info_status=$?
    case "$info_status:$stores" in
    0:*'"/var/lib/shared-images"'*) ;;
    0:*)
        printf '\n\033[33m[nested podman]\033[0m The host image store is mounted at /var/lib/shared-images,\n'
        printf '  but podman is not using it (additional stores: %s).\n' "${stores:-none}"
        printf '  Nested builds will not reuse host images. See ~/.claude/reference/nested-podman-design.md.\n\n'
        ;;
    *)
        printf '\n\033[33m[nested podman]\033[0m `podman info` gave no answer (exit status %s; 124 means it was\n' "$info_status"
        printf '  stopped after 10 s), so whether podman uses the host image store at\n'
        printf '  /var/lib/shared-images was not checked. The first podman call in a new store can\n'
        printf '  take that long on a slow disk. To check by hand:\n'
        printf '    podman info --format "{{json .Store.GraphOptions.additionalImageStores}}"\n\n'
        ;;
    esac
fi

# Nested podman: buildah keeps its temp files (each build's context mount) in
# /var/lib/containers/tmp, on the store volume, because the kernel refuses a native overlay
# on this container's own overlay root (containers.conf.d/50-runclaude-nested.conf). Create
# it for interactive and batch runs alike. Then, interactively, warn when podman does not
# report a native overlay diff: an image built before the switch from fuse-overlayfs walks
# the whole image on every layer commit. Rebuild it (`make image` on the host).
if [ "${NESTED_PODMAN:-0}" = 1 ]; then
    mkdir -p /var/lib/containers/tmp
    if [ "$#" -eq 0 ] && command -v podman >/dev/null; then
        info_status=0
        native=$(timeout 10 podman info --format '{{index .Store.GraphStatus "Native Overlay Diff"}}' 2>/dev/null) || info_status=$?
        case "$info_status:$native" in
        0:true) ;;
        0:*)
            printf '\n\033[33m[nested podman]\033[0m podman reports no native overlay diff (%s), so every\n' "${native:-no value}"
            printf '  nested layer commit walks the whole image. Rebuild the image on the host\n'
            printf '  (`make image`). See ~/.claude/reference/nested-podman-design.md ("Storage driver").\n\n'
            ;;
        *)
            printf '\n\033[33m[nested podman]\033[0m `podman info` gave no answer (exit status %s; 124 means it was\n' "$info_status"
            printf '  stopped after 10 s), so whether podman has a native overlay diff was not checked.\n'
            printf '  To check by hand:\n'
            printf "    podman info --format '{{index .Store.GraphStatus \"Native Overlay Diff\"}}'\n\n"
            ;;
        esac
    fi
fi

# No args -> interactive shell (identical to before). Args (a `-c '...'` payload
# from `make shell-exec`) -> run them after setup, in a fresh bash not under -e.
exec bash "$@"
