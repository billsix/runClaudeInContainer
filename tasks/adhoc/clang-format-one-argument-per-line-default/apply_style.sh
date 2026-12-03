#!/usr/bin/env bash
# Give a project the fleet one-argument-per-line clang-format keys, and stop
# clang-format from touching its vendored third-party directories.
#
# Usage:
#   apply_style.sh style <path/to/.clang-format>
#       Removes any existing line for a fleet key and appends the fleet block,
#       keeping the file's other keys. Idempotent.
#   apply_style.sh vendored <dir> <upstream description>
#       Writes <dir>/.clang-format holding DisableFormat: true. Idempotent.
#
# The fleet keys are the C and C++ coding standards' (.clang-format section);
# first used in github.com/billsix/spimulator.
set -uo pipefail

fleet_keys=(
    BinPackArguments
    BinPackParameters
    AllowAllArgumentsOnNextLine
    AllowAllParametersOfDeclarationOnNextLine
    AlignAfterOpenBracket
    BinPackLongBracedList
)

case "${1:-}" in
style)
    file=$2
    tmp=$(mktemp)
    pattern=$(
        IFS='|'
        echo "${fleet_keys[*]}"
    )
    grep -v -E "^(${pattern}):" "$file" |
        grep -v -E '^# (A call or declaration that does not fit|parameter\) per line, aligned|initializer list\.)' |
        sed -e :a -e '/^\n*$/{$d;N;ba' -e '}' >"$tmp"
    cat >>"$tmp" <<'EOF'
# A call or declaration that does not fit on one line gets one argument (or
# parameter) per line, aligned under the first, Lisp style; so does a long brace
# initializer list.
BinPackArguments: false
BinPackParameters: false
AllowAllArgumentsOnNextLine: false
AllowAllParametersOfDeclarationOnNextLine: false
AlignAfterOpenBracket: Align
BinPackLongBracedList: false
EOF
    mv "$tmp" "$file"
    ;;
vendored)
    dir=$2
    upstream=$3
    cat >"$dir/.clang-format" <<EOF
# Third-party code (${upstream}): never reformat it, so it stays diffable
# against upstream. clang-format reads the nearest .clang-format, so this
# also covers an editor or a by-hand run.
DisableFormat: true
SortIncludes: Never
EOF
    ;;
*)
    echo "usage: $0 style <file> | vendored <dir> <upstream>" >&2
    exit 2
    ;;
esac
