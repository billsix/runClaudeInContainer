#!/usr/bin/env bash
# Prepend ";; -*- lexical-binding: t; -*-" as line 1 of every git-tracked Emacs config
# file (a .el directly inside a .emacs.d/, never under elpa/) in each repository given.
# A file whose line 1 already names lexical-binding is left alone, so a second run
# changes nothing. A file whose line 1 is another -*- line is reported and skipped:
# Emacs reads only the first -*- line, so the cookie belongs inside it (a hand edit).
#
# Usage: bash add_cookie.sh REPO_ROOT...   (prints each file it changed)
set -u
cookie=';; -*- lexical-binding: t; -*-'
status=0
for repo in "$@"; do
    while IFS= read -r file; do
        path="$repo/$file"
        first_line=$(head -n 1 "$path")
        case "$first_line" in
        *lexical-binding*) ;;
        *-\*-*)
            echo "SKIPPED (has another -*- line): $path" >&2
            status=1
            ;;
        *)
            {
                printf '%s\n' "$cookie"
                cat "$path"
            } >"$path.cookie-tmp" &&
                mv "$path.cookie-tmp" "$path" &&
                echo "$path"
            ;;
        esac
    done < <(git -C "$repo" ls-files | grep -E '(^|/)\.emacs\.d/[^/]+\.el$')
done
exit "$status"
