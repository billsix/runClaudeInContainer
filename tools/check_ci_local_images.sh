#!/usr/bin/env bash
# Check that shared-tools/ci_local.py removes the images its own run replaced, and no others.
#
# A small project whose CI has three jobs, each building the same image name from nothing. The
# builds go to an image store made for this check and removed after it, so it neither sees nor
# changes the real one, and needs no network.
#
# Run from anywhere:  bash tools/check_ci_local_images.sh
set -u
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
work=$(mktemp -d)
export CONTAINERS_STORAGE_CONF="$work/storage.conf"
printf '[storage]\ndriver = "vfs"\ngraphroot = "%s/graph"\nrunroot = "%s/run"\n' "$work" "$work" >"$CONTAINERS_STORAGE_CONF"
# shellcheck disable=SC2329 # the trap calls it
cleanup() {
    podman system reset --force >/dev/null 2>&1
    rm -rf "$work"
}
# Never reset a store other than the one made here.
store=$(podman info --format '{{.Store.GraphRoot}}')
if [ "$store" != "$work/graph" ]; then
    rm -rf "$work"
    echo "FAIL: podman uses $store, not the store made for this check" >&2
    exit 1
fi
trap cleanup EXIT

status=0
expect() { # expect <description> <got> <wanted>
    if [ "$2" = "$3" ]; then echo "ok    $1"; else
        echo "FAIL  $1: got '$2', wanted '$3'"
        status=1
    fi
}
unnamed() { podman images --filter dangling=true --quiet --no-trunc | sort; }
has() { podman image exists "$1" && echo yes || echo no; }

mkdir -p "$work/project/.github/workflows"
cd "$work/project" || exit 1
cat >.github/workflows/checks.yml <<'YML'
on: push
jobs:
  one:
    runs-on: ubuntu-latest
    steps: [{run: make image}]
  two:
    runs-on: ubuntu-latest
    steps: [{run: make image}]
  three:
    runs-on: ubuntu-latest
    steps: [{run: make image}]
YML
printf 'FROM scratch\nCOPY stamp /stamp\n' >Dockerfile
printf 'image:\n\techo "$(NO_CACHE)" >> no-cache-seen\n\tdate +%%s%%N > stamp\n\tpodman build -t project .\n' >Makefile

# Two images from before the run: one already without a name, one the run takes the name from.
make image >/dev/null 2>&1
old_unnamed=$(podman images --quiet --no-trunc project)
make image >/dev/null 2>&1
old_named=$(podman images --quiet --no-trunc project)

python3 "$root/shared-tools/ci_local.py" >"$work/out" 2>&1
expect 'the run passes' "$?" 0
expect "make is told NO_CACHE=1" "$(tail -n 1 no-cache-seen)" 1
expect 'two of its three images are removed' "$(grep -c 'removed the replaced image' "$work/out")" 2
expect 'an unnamed image from before the run stays' "$(has "$old_unnamed")" yes
expect 'the image whose name the run took stays' "$(has "$old_named")" yes
expect 'nothing else without a name is left' "$(unnamed)" "$(printf '%s\n' "$old_unnamed" "$old_named" | sort)"
expect 'the last image keeps the name' "$(podman images --quiet project | wc -l)" 1

python3 "$root/shared-tools/ci_local.py" --cached >"$work/out" 2>&1
expect '--cached removes nothing' "$(grep -c 'removed the replaced image' "$work/out")" 0
[ "$status" = 0 ] || cat "$work/out"
exit "$status"
