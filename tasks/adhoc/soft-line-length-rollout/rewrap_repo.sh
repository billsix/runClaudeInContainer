#!/usr/bin/env bash
# Commit one repo's Markdown rollout as three reviewable commits, from its root.
#
# Usage: rewrap_repo.sh [MDFORMAT_BIN_DIR]
#
# Run after the tooling commit (shared files, .mdformat.toml, format.sh, Dockerfile).
#   1. separate_header_fields.py over the formatted files, run twice (the second run must
#      add nothing), committed as "tasks: give each header field its own paragraph";
#   2. the repo's format-markdown.sh, run twice (the second run must change
#      nothing), committed as "Markdown: rewrap to 88 columns with mdformat";
#   3. .git-blame-ignore-revs gets both SHAs appended, committed.
# The line-structure scan runs first; any hit stops the script for a person to look at.
# MDFORMAT_BIN_DIR (default: none) is put first on PATH, for a pinned mdformat venv.
# Every commit is unsigned (--no-gpg-sign). A step with nothing to change is skipped.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
if [ $# -ge 1 ]; then export PATH="$1:$PATH"; fi
trailer='Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'
format_script="$(git ls-files '*format-markdown.sh' | head -1)"

mapfile -t files < <(python3 "$here/md_files.py")
if [ "${#files[@]}" -eq 0 ]; then
    echo "no Markdown to format"
    exit 0
fi

hits="$(python3 "$here/scan_line_structure.py" "${files[@]}")"
if [ -n "$hits" ] && [ "${SCAN_REVIEWED:-0}" != 1 ]; then
    printf '%s\n' "$hits"
    echo "line-structure hits above: fence or exclude them, then rerun with SCAN_REVIEWED=1" >&2
    exit 3
fi

commit() {
    git commit -q --no-gpg-sign -m "$1" -m "$2" -m "$trailer"
    git log --oneline -1
}

python3 "$here/separate_header_fields.py" "${files[@]}" >/dev/null
[ -z "$(python3 "$here/separate_header_fields.py" "${files[@]}")" ] || {
    echo "header codemod not idempotent" >&2
    exit 1
}
header_sha=""
if ! git diff --quiet; then
    git add -- "${files[@]}"
    commit "tasks: give each header field its own paragraph" \
        "Blank lines only (separate_header_fields.py from github.com/billsix/runClaudeInContainer), so mdformat keeps every **Status:**/**Priority:**/... field at the start of its own line."
    header_sha="$(git rev-parse HEAD)"
fi

bash "$format_script"
first="$(git diff --stat | tail -1)"
bash "$format_script"
second="$(git diff --stat | tail -1)"
[ "$first" = "$second" ] || {
    echo "mdformat not idempotent: '$first' then '$second'" >&2
    exit 1
}
wrap_sha=""
if ! git diff --quiet; then
    git add -u -- '*.md'
    commit "Markdown: rewrap to 88 columns with mdformat" \
        "Output of $format_script only (mdformat 0.7.22, the root .mdformat.toml); a second run changes nothing."
    wrap_sha="$(git rev-parse HEAD)"
fi

if [ -n "$header_sha$wrap_sha" ]; then
    [ -f .git-blame-ignore-revs ] || printf '%s\n' \
        '# Commits that only reformat; git blame skips them with' \
        '#   git config blame.ignoreRevsFile .git-blame-ignore-revs' >.git-blame-ignore-revs
    {
        [ -z "$header_sha" ] || printf '\n# tasks: give each header field its own paragraph (blank lines only)\n%s\n' "$header_sha"
        [ -z "$wrap_sha" ] || printf '\n# Markdown: rewrap to 88 columns with mdformat\n%s\n' "$wrap_sha"
    } >>.git-blame-ignore-revs
    git add .git-blame-ignore-revs
    commit "git blame: skip the Markdown reformat commits" "Lists the header-split and mdformat rewrap commits."
fi
