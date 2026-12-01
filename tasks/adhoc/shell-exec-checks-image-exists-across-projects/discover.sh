#!/usr/bin/env bash
# List, for every Makefile under a directory of project checkouts, the targets that have
# the image-build target `image` as a prerequisite, and whether the Makefile already tests
# `podman image exists`. One line per Makefile; the `image` target itself, its `image-*`
# siblings and `.PHONY` are left out.
#
# Usage: discover.sh [PROJECTS_DIR]   (default: the directory that holds this repository)
#
# Output columns, separated by " | ":
#   Makefile path, relative to PROJECTS_DIR
#   shell-exec=<0|1>            the Makefile defines a shell-exec target
#   image-exists-checks=<n>     lines that test `image exists`
#   image-prereq: target(line)  each target that lists `image` as a prerequisite

repository_root="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)" || exit 1
cd "${1:-$repository_root/..}" || exit 1

find . -maxdepth 3 -name Makefile -not -path '*/node_modules/*' -not -path '*/build/*' -print0 |
    sort -z |
    while IFS= read -r -d '' makefile; do
        printf '%s | shell-exec=%s | image-exists-checks=%s | image-prereq: %s\n' \
            "$makefile" \
            "$(grep -cE '^shell-exec:' "$makefile")" \
            "$(grep -c 'image exists' "$makefile")" \
            "$(grep -nE '^[a-zA-Z0-9_.-]+:[^=#]*\bimage\b' "$makefile" |
                grep -vE '^[0-9]+:(image|image-[a-z]+|\.PHONY):' |
                awk -F: '{printf "%s(%s) ", $2, $1}')"
    done
