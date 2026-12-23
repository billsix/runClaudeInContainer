#!/bin/bash
# [HOST] Can a build step read a script that a `RUN --mount=type=bind` brings in,
# on an SELinux-enforcing host?
#
# A `RUN` step reads a mounted file as a confined process; a COPY is read by the
# builder itself, unconfined. So the file's SELinux label decides. This script
# builds a throwaway image with each form of the mount, from two starting labels:
#
#   private    container_file_t with one container's private categories, which is
#              what `podman run -v …:Z` (a project's `make shell`) leaves
#   unlabeled  unlabeled_t, which files on a data disk have when nothing has
#              relabelled them
#
# Run it on an SELinux-enforcing host (inside the sandbox SELinux is off, and only
# the syntax is tested). It touches nothing outside its own two temporary
# directories and removes the image it builds. Paste the whole output back.
#
# Usage: bash check_build_bind_mount.sh [container-command]    (default: podman)
# UNLABELED_BASE  a directory whose new files are unlabeled_t; the default is the
#                 directory that holds this repository's checkout.
# RUN_FLAGS       flags for the `run` lines (the sandbox needs --cgroups=disabled).

engine="${1:-podman}"
base=registry.fedoraproject.org/fedora:45
repository="$(cd "$(dirname "$0")/.." && pwd)"
private_dir="$(mktemp -d "${TMPDIR:-/tmp}/bind-mount-check.XXXXXX")"
unlabeled_dir="$(mktemp -d "${UNLABELED_BASE:-$(dirname "$repository")}/bind-mount-check.XXXXXX")"
trap 'rm -rf "$private_dir" "$unlabeled_dir"' EXIT

echo "engine: $("$engine" --version)"
echo "selinux: $(getenforce 2>/dev/null || echo unknown)"

if ! "$engine" info > /dev/null 2>&1; then
    echo "cannot talk to $engine (daemon not running, or this user may not use it; try sudo)" >&2
    exit 1
fi

# The value the Makefiles give the BIND_OPTS build argument for this engine.
case "$(basename "$engine")" in
    *podman*) bind_opts=",z" ;;
    *) bind_opts="" ;;
esac

# Put a directory's script back to its starting label: a new file, which takes the
# directory's own label, and for "private" a :Z run over it.
start_label() {
    local start="$1" work="$2"
    rm -rf "$work/entrypoint"
    mkdir -p "$work/entrypoint"
    printf '#!/bin/bash\necho script-ran\n' > "$work/entrypoint/a.sh"
    chmod +x "$work/entrypoint/a.sh"
    if [ "$start" = private ]; then
        # RUN_FLAGS is a flag list, so it is split on purpose.
        # shellcheck disable=SC2086
        "$engine" run --rm $RUN_FLAGS -v "$work:/x:Z" "$base" true
    fi
}

label_of() { stat -c %C "$1/entrypoint/a.sh" 2>/dev/null || echo unknown; }

# try <case name> <starting label> <directory> <mount suffix> [build flags...]
try() {
    local name="$1" start="$2" work="$3" suffix="$4" before
    shift 4
    start_label "$start" "$work"
    before="$(label_of "$work")"
    cat > "$work/Dockerfile" <<EOF
FROM $base
ARG BIND_OPTS=""
RUN --mount=type=bind,source=entrypoint/a.sh,target=/usr/local/bin/a.sh$suffix /usr/local/bin/a.sh
EOF
    if "$engine" build --no-cache "$@" -t bind-mount-check "$work" > "$work/log" 2>&1; then
        echo "PASS  $start: $name"
    else
        echo "FAIL  $start: $name"
        # Show the log lines that say "denied" or "error", in any case.
        grep -i -E "denied|error" "$work/log" | head -3 | sed 's/^/        /'
    fi
    echo "        label before: $before"
    echo "        label after:  $(label_of "$work")"
}

started_date="$(date '+%m/%d/%Y')"
started_time="$(date '+%H:%M:%S')"
for start in private unlabeled; do
    if [ "$start" = private ]; then work="$private_dir"; else work="$unlabeled_dir"; fi
    echo
    start_label "$start" "$work"
    if [ "$start" = unlabeled ] && [[ "$(label_of "$work")" != *unlabeled_t* ]]; then
        echo "NOTE  new files in $(dirname "$work") are not unlabeled_t: set UNLABELED_BASE"
        echo "      to a directory where they are, or these cases prove nothing new"
    fi
    try "plain mount" "$start" "$work" ""
    try "mount with a literal ,z (Docker rejects it)" "$start" "$work" ",z"
    try "mount with \${BIND_OPTS}, given '$bind_opts' (the chosen form)" "$start" "$work" \
        "\${BIND_OPTS}" --build-arg "BIND_OPTS=$bind_opts"
    try "mount with \${BIND_OPTS} left empty" "$start" "$work" "\${BIND_OPTS}"
    try "plain mount, build --security-opt label=disable (the fallback)" "$start" "$work" "" \
        --security-opt label=disable

    start_label "$start" "$work"
    cat > "$work/Dockerfile" <<EOF
FROM $base
COPY entrypoint/a.sh /usr/local/bin/
RUN /usr/local/bin/a.sh
EOF
    if "$engine" build --no-cache -t bind-mount-check "$work" > "$work/log" 2>&1; then
        echo "PASS  $start: COPY then RUN"
    else
        echo "FAIL  $start: COPY then RUN"
    fi
done

echo
# Cache: is the mounted script's content part of the layer's cache key, in the
# chosen form? The RUN records when it ran; a rebuild that reuses the layer keeps
# the old stamp.
start_label private "$private_dir"
cat > "$private_dir/Dockerfile" <<EOF
FROM $base
ARG BIND_OPTS=""
RUN --mount=type=bind,source=entrypoint/a.sh,target=/usr/local/bin/a.sh\${BIND_OPTS} /usr/local/bin/a.sh && date +%s%N > /stamp
EOF
stamp() {
    "$engine" build --build-arg "BIND_OPTS=$bind_opts" -t bind-mount-check "$private_dir" \
        > "$private_dir/log" 2>&1 || { echo build-failed; return; }
    # shellcheck disable=SC2086
    "$engine" run --rm $RUN_FLAGS bind-mount-check cat /stamp
}
first="$(stamp)"
second="$(stamp)"
echo '# edited' >> "$private_dir/entrypoint/a.sh"
third="$(stamp)"
if [ "$first" = build-failed ]; then
    echo "SKIP  cache check (the chosen form does not build)"
else
    [ "$first" = "$second" ] && echo "PASS  cache: unchanged script reuses the layer" ||
        echo "FAIL  cache: unchanged script re-ran the layer"
    [ "$second" != "$third" ] && echo "PASS  cache: edited script re-runs the layer" ||
        echo "FAIL  cache: edited script did NOT re-run the layer (stale image)"
fi

# The kernel's own record of what it refused; reading it needs root.
if [ "$(getenforce 2>/dev/null)" = Enforcing ]; then
    echo
    echo "denials recorded since the start (sudo may ask for your password):"
    sudo ausearch -m avc -ts "$started_date" "$started_time" 2>&1 |
        grep -E "avc: +denied|no matches" | sort -u | head -20
fi

"$engine" rmi -f bind-mount-check > /dev/null 2>&1
exit 0
