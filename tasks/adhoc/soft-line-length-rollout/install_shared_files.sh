#!/usr/bin/env bash
# Copy the shared mdformat files into a project and write its .mdformat.toml.
#
# Usage: install_shared_files.sh REPO ENTRYPOINT_DIR [EXTRA_EXCLUDE ...]
#   REPO            the project checkout (its root gets .mdformat.toml)
#   ENTRYPOINT_DIR  where its install scripts live, relative to REPO (usually entrypoint)
#   EXTRA_EXCLUDE   glob patterns, relative to REPO, for vendored, generated or
#                   upstream-owned Markdown, added after the two every project excludes
#
# The three shared files come byte-identical from this repo's entrypoint/ (the canonical
# copies); the toml matches this repo's apart from the extra excludes. Running it again
# writes the same files.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
canonical="$(git -C "$here" rev-parse --show-toplevel)"
repo="$1"
entrypoint_dir="$2"
shift 2
mkdir -p "$repo/$entrypoint_dir"
for name in install-mdformat.sh mdformat-requirements.txt format-markdown.sh; do
    cp -p "$canonical/entrypoint/$name" "$repo/$entrypoint_dir/$name"
done
{
    printf '%s\n' \
        '# mdformat settings, read by entrypoint/format-markdown.sh (`make format`) and by a hand' \
        '# run of `mdformat FILE`. github.com/billsix/runClaudeInContainer' \
        '# tasks/reference/soft-line-length.md has the reasons.' \
        'wrap = 88' \
        'number = true' \
        'end_of_line = "lf"' \
        'exclude = [' \
        '    "tasks/review/**",' \
        '    "**/elpa/**",'
    for pattern in "$@"; do
        printf '    "%s",\n' "$pattern"
    done
    printf '%s\n' ']' '' '[plugin.tables]' 'compact_tables = true'
} >"$repo/.mdformat.toml"
echo "installed into $repo/$entrypoint_dir; .mdformat.toml excludes: tasks/review, elpa $*"
