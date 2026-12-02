#!/bin/bash
# Run the inlay-hints task in one project: branch, task-add commit, insert the
# lines, check each file still parses, done-record commit, archive commit.
#
#   bash fan_out.sh <path to repo> <repo name for the docs> <config file> [<config file> ...]
#
# Config files are repo-relative. Every commit is unsigned (--no-gpg-sign) and
# made on the branch overnight-2026-12-02 (created off the current branch if
# it does not exist). Stops at the first failing step.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$1"
name="$2"
shift 2
cd "$repo"
branch=overnight-2026-12-02
if [ "$(git branch --show-current)" != "$branch" ]; then
    git switch -q -c "$branch"
fi
trailer="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
contract="github.com/billsix/runClaudeInContainer \`tasks/reference/emacs-container-contract.md\`"
list=""
for file in "$@"; do
    list+="- \`$file\`"$'\n'
done
task=tasks/emacs-lsp-inlay-hints.md
# How the change reaches the editor; override for a config that is not baked into an image.
deploy_note="${DEPLOY_NOTE:-The change reaches \`make shell\` after the next \`make image\`: the config is baked into the image, and only \`elpa/\` is mounted.}"
mkdir -p tasks/archive/2026/12/02
[ ! -e "$task" ] || {
    echo "$repo: $task already exists" >&2
    exit 1
}

cat >"$task" <<EOF
# Emacs: show parameter names with LSP inlay hints

**Status:** ready — no open questions
**Priority:** 3
**Difficulty:** 1
**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>)

## BLUF

Add the two inlay-hint lines the cross-project Emacs contract now requires ($contract, the language
block) to this repo's lsp-mode config(s), so call sites show parameter names. Done means each file
below sets \`lsp-inlay-hint-enable\` and \`lsp-rust-analyzer-display-parameter-hints\` and still parses.

## Context

- Request (William Emerison Six <billsix@gmail.com>, 2026-12-02): enable lsp-inlay-hints in every
  project that vendors an Emacs config. Fan-out record: github.com/billsix/runClaudeInContainer
  \`tasks/emacs-lsp-inlay-hints-per-project.md\`.
- Config files with lsp-mode in $name:

$list
EOF
git add "$task"
git commit --no-gpg-sign -q -m "tasks: add emacs-lsp-inlay-hints" -m "$trailer"

python3 "$here/add_inlay_hint_lines.py" "$@"
for file in "$@"; do
    emacs --batch -Q --eval "(with-temp-buffer (insert-file-contents \"$file\") (emacs-lisp-mode) (check-parens))" ||
        {
            echo "$repo: $file does not parse" >&2
            exit 1
        }
done

cat >"$task" <<EOF
# Emacs: show parameter names with LSP inlay hints

**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>). **Done:** 2026-12-02.

## Outcome

Following the cross-project Emacs contract ($contract, the language block; fan-out record:
github.com/billsix/runClaudeInContainer \`tasks/emacs-lsp-inlay-hints-per-project.md\`), each lsp-mode
config below now sets \`lsp-inlay-hint-enable\` and \`lsp-rust-analyzer-display-parameter-hints\`, so a
call site shows each argument's parameter name where the language server sends inlay hints (clangd and
rust-analyzer do; npm \`pyright\` does not):

$list
The lines were inserted by runClaudeInContainer's
\`tasks/adhoc/emacs-lsp-inlay-hints-per-project/add_inlay_hint_lines.py\`, and each file was checked to
still parse (\`check-parens\` in batch Emacs). $deploy_note
EOF
git add "$task" "$@"
git commit --no-gpg-sign -q -m "Emacs: show LSP inlay hints (parameter names at call sites)" -m "$trailer"
git mv "$task" tasks/archive/2026/12/02/
git commit --no-gpg-sign -q -m "tasks: archive emacs-lsp-inlay-hints" -m "$trailer"
git log --oneline -3
