# A comment above every regular expression

**Completed:** 2026-12-21, on branch `cgroups-and-regex-comments` (William Emerison Six
<billsix@gmail.com>: "it's always helpful to have a comment above a regular expression
explaining its usage … Mirror this task in runCrush. Once it's done in both, make a
follow-up task in runClaude to fan this out").

## What was done

- **The rule:** `tasks/reference/code-style-conventions.md`, "A regular expression gets
  a comment above it" (what to say, where it goes, what is out of scope, a bad and a
  good example), and a short section in the shared
  `entrypoint/dotfiles/.claude/CLAUDE.md` plus the doc's read-on-demand trigger.
- **This repository's code:** `tasks/adhoc/comment-above-every-regex/discover.sh` lists
  42 regular-expression sites (`data/regex-sites.txt`); 38 comments were added across 12
  files (several sites share one comment, e.g. a count and a show of the same pattern).
  The shared tools `ci_local.py`, `nest_one_caller.py`, `review_status.py`,
  `source_coverage.py`, `survey_names_and_scope.py` are among them.
- **Not commented:** `Dockerfile:29` (a false positive: `=~` inside `~/.local`) and
  `tasks/reference/update_dep_common.sh`'s `show_version` (its pattern is a parameter,
  already described in the comment above the function).

## Decisions

1. The comment says what the pattern matches (an example string, what each group holds);
   a long pattern also gets a breakdown.
2. A comment goes above the whole statement when the pattern sits on a continuation
   line: the first insertion put a `#` line between a trailing `\` and `| xargs` in
   `tasks/adhoc/emacs-no-build-time-compile/discover.sh`, which `bash -n` and shellcheck
   caught; it was moved above the `find`. The rule now says so.
3. `discover.sh` is kept: the fan-out task runs it in each project.

## Verification

Re-running `discover.sh` and checking the lines above each site: every site but the
false positive has a comment. `python3 -m py_compile` on every changed Python file;
`bash -n` and shellcheck on every changed shell script (clean); ruff reports the same
two findings and two unformatted files as on the unchanged tree (they predate this).
