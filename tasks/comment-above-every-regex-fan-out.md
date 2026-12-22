# Fan out "a comment above every regular expression" to every project

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2026-12-22,
away batch)

**Priority:** 6

**Difficulty:** 5

**Follows:** `tasks/archive/2026/12/21/comment-above-every-regex.md` (this repository)
and its mirror in github.com/billsix/runCrushInContainer (William Emerison Six
<billsix@gmail.com>, 2026-12-21: "Once it's done in both, make a follow-up task in
runClaude to fan this out to all projects of mine in /mnt/sda1").

## BLUF

The rule (`tasks/reference/code-style-conventions.md`, "A regular expression gets a
comment above it") is in both sandboxes and their own code follows it. Done means every
project of the maintainer's has a plain-words comment above each of its own regular
expressions, each on a branch per repository, and the vendored copies of the shared
tools this repository changed are re-copied.

## Context

- **Discovery:** `tasks/adhoc/comment-above-every-regex/discover.sh` (run it from inside
  the target repository with `bash <path-to-it>`; it writes `data/regex-sites.txt` next
  to itself, so copy it into the target's own `tasks/adhoc/comment-above-every-regex/`
  first). It covers Python `re.*`, `grep -E/-P`, `sed -E/-r`, `=~`, Emacs Lisp
  `string-match`/`re-search-*`/`looking-at`, Rust `Regex::new`, C++ `std::regex`; add a
  project's own idiom when you meet one (C POSIX `regcomp`, Haskell `=~`, JavaScript
  `/…/` literals and `new RegExp`).
- **Which repositories:** the maintainer's own projects mounted under `/mnt/sda1` (a
  remote at a private-range address or `github.com/billsix/`), minus:
  - upstream-only checkouts (no such remote);
  - the upstream projects never swept even with a `billsix` remote: McNopperOpenGL,
    openglredbook4.5, sb7code (personal overlay, "Whose code it is, for formatting");
  - in every repository: vendored third-party trees (`deps/`, `third_party/`, `elpa/`,
    `vendor/`, the imps/impo fetched upstreams), frozen `tasks/review/` records,
    archived tasks, Markdown.
- **Shared tools to re-copy, not edit in place** (each banner says "SHARED, VENDORED
  TOOL"; the canonical is in this repository's `tasks/reference/`): `ci_local.py` in
  Programming3DComputerGraphics, geometricalgebra, hanoi
  (github.com/billsix/towersofhanoi), impo, spimulator and whitakers-words `tools/`.
  `cmp` each against the canonical before copying: a copy that differs from the
  2026-12-21 parent version (`git show 538e1d5:tasks/reference/ci_local.py`) has local
  changes to look at first.
- **Hazards met in the two sandboxes** (both now in the rule): a comment between a line
  ending in `\` and its continuation ends the command; a comment inside a single-quoted
  `bash -c '…'` payload must not contain an apostrophe; a long last line must not leave
  one word on its own comment line.
- **Gates:** each repository's format gate (`make format` / its CI format job) on the
  changed files, `bash -n`/shellcheck on changed shell, the project's tests where a
  changed file is code that runs (`make shell-exec`).

## Plan

1. Per repository: branch, discover, comment, gate, done-record, archive (three commits,
   unsigned).
2. Re-copy `ci_local.py` with the per-repository batch (skip whitakers-words while a
   rebase is in progress there).
3. A closing list of repositories done and skipped, in this task's done-record.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-22)

1. Go ahead across the owned repositories, one branch each (yes, with the agent's
   recommendation).
