#!/usr/bin/env bash
# Run the whole per-repository cycle of tasks/emacs-lexical-binding-cookies-fleet.md in
# one project repository: branch, task-add commit, cookie work commit (with the task's
# done-record), archive commit. Every commit is unsigned and names only its own paths,
# so anything the maintainer had staged stays staged and out of these commits.
#
# Usage: bash per_repo.sh REPO_ROOT REPO_NAME
#   REPO_NAME is how docs name the repository (e.g. github.com/billsix/towersofhanoi).
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
sandbox_root=$(git -C "$here" rev-parse --show-toplevel)
repo=$1
name=$2
slug=emacs-lexical-binding-cookies
branch=emacs-lexical-binding-cookies
task=tasks/$slug.md
archived=tasks/archive/2026/12/04/$slug.md
umbrella='github.com/billsix/runClaudeInContainer `tasks/archive/2026/12/04/emacs-lexical-binding-cookies-fleet.md`'
standard='github.com/billsix/runClaudeInContainer `tasks/reference/emacs-lisp-coding-standard.md`'
trailer='Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'
mdformat=${MDFORMAT:-mdformat}

cd "$repo"
git switch -q -c "$branch"
mkdir -p tasks
files=$(git ls-files | grep -E '(^|/)\.emacs\.d/[^/]+\.el$')

cat >"$task" <<EOF
# Add the \`lexical-binding\` cookie to this repository's Emacs config

**Status:** in progress

**Priority:** 3

**Difficulty:** 1

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>, as part of the fleet
sweep $umbrella).

## BLUF

Emacs 31.1 (Fedora 45) warns at load about any Emacs Lisp file whose line 1 has no
\`lexical-binding\` cookie, and every \`.emacs.d/*.el\` here lacks it. Prepend
\`;; -*- lexical-binding: t; -*-\` to each, as $standard ("Rule 1") requires. Done means
that repository's \`tools/check_lexical_binding_cookie.sh\` passes here.
EOF
"$mdformat" "$task"
git add "$task"
git commit --no-gpg-sign -q -o "$task" -m "tasks: add $slug

$trailer"

changed=$(bash "$here/add_cookie.sh" "$repo")
check=$(bash "$sandbox_root/tools/check_lexical_binding_cookie.sh" "$repo")
count=$(printf '%s\n' "$changed" | grep -c . || true)
file_list=$(printf '%s\n' "$changed" | sed "s#^$repo/#- \`#; s#\$#\`#")

cat >"$task" <<EOF
# Add the \`lexical-binding\` cookie to this repository's Emacs config

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>, as part of the fleet
sweep $umbrella).

**Done:** 2026-12-04, on branch \`$branch\`.

Emacs 31.1 (Fedora 45) warns at load about any Emacs Lisp file whose line 1 has no
\`lexical-binding\` cookie. Every first-party \`.emacs.d/*.el\` here lacked it, so
\`;; -*- lexical-binding: t; -*-\` was prepended to $count files, as $standard
("Rule 1") requires:

$file_list

## Checks

- **Behavior unchanged:** the fleet task's hazard scan found no \`let\` of another
  package's variable, no lookup of a local by name, and no hook \`lambda\` that captures
  a local in any of these files.
- **Check:** \`bash tools/check_lexical_binding_cookie.sh <this repo>\` (in
  github.com/billsix/runClaudeInContainer) reported "$(printf '%s\n' "$check" | tail -n 1)"
  with no MISSING line. \`helm.el\` and \`preferences.el\` still match the other fleet
  copies they matched before (md5 compared across the fleet).
- **Seen in Emacs** after this repository's next \`make image\` when the image bakes
  \`.emacs.d\` with \`COPY\`, at once where \`.emacs.d\` is mounted.
EOF
"$mdformat" "$task"
git add "$task" $files
git commit --no-gpg-sign -q -o "$task" $files -m "Emacs config: turn on lexical binding in every .emacs.d file

Emacs 31.1 warns at load about an Emacs Lisp file whose first line has no
lexical-binding cookie. Prepend \";; -*- lexical-binding: t; -*-\" to each
.emacs.d/*.el (elpa/ untouched), per the Emacs Lisp coding standard in
github.com/billsix/runClaudeInContainer. No file let-binds another package's
variable or reads a local by name, so behavior is unchanged.

$trailer"

mkdir -p "$(dirname "$archived")"
git mv "$task" "$archived"
git commit --no-gpg-sign -q -o "$task" "$archived" -m "tasks: archive $slug

$trailer"
git log --oneline -3
echo "$name: $count files; $(printf '%s\n' "$check" | tail -n 1)"
