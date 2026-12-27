# Sweep the British spellings the agent wrote in the project repositories

**Status:** proposed — needs go-ahead

**Priority:** 6

**Difficulty:** 5

**Created:** 2026-12-26 (William Emerison Six <billsix@gmail.com>)

**Source:** conversation, 2026-12-26

## BLUF

The two sandboxes now write American English and their own documents were swept
(`tasks/archive/2026/12/26/american-english-spelling.md`). Every project repository
still holds British spellings that earlier sessions wrote, in task documents, reference
documents, comments and docstrings. Done means each repository the maintainer owns has
been swept, one repository and one commit at a time, with its gates passing.

## Context (read first)

- **The decision** (William Emerison Six <billsix@gmail.com>, 2026-12-26): sweep the
  project repositories later, as their own task, one repository at a time.
- **The rule and its limits:** `tasks/reference/american-english-spelling.md`. What a
  sweep must leave alone: `tasks/reference/american-english-spelling-background.md`,
  "What a sweep leaves alone".
- **The scripts** that swept this repository were one-shot and are deleted; they are in
  git history under `tasks/adhoc/american-english-spelling/` (`discover.sh`, a
  `git grep` over the British patterns that prints each word with its count, and
  `fix.py`, a rewrite by stem with a list of kept lines). Restore them with `git show`
  from the commit before the archive commit, or promote them to `tools/` as step 1.
- **Which repositories:** only the maintainer's own (the personal overlay's remote
  test), never an upstream-only checkout and never third-party code vendored into a
  project. A project whose prose a session wrote heavily on 2026-12-26 is
  github.com/billsix/geometricalgebra ("colour" throughout its figure-helper task
  documents and `tasks/reference/book-and-docs-pipeline.md`).
- **Identifiers are not prose.** A project's own function, file or task-slug name that
  holds a British spelling is renamed only where every use can be found and its gate
  proves the rename; a published API name is a breaking change and needs the
  maintainer's decision.
- **Records stay as written:** archived tasks and review records are not swept.
- **Each project has its own task** (the maintainer's request, 2026-12-26):
  `tasks/american-english-spelling-sweep.md` in 31 projects. In 30 of them the prose
  sweep is done and the task archived (as of 2026-12-27; in
  github.com/billsix/billsNotes still on its unmerged branch
  `american-english-spelling-sweep`); names, strings and docstrings were left. Not
  started: `baldwin`, where the task doc is written and the maintainer's staged work was
  in the index. Not given a task: the upstream-only checkout of
  github.com/pygae/galgebra, two mirrors of other people's textbooks with no `tasks/`
  folder (`osbooks-algebra-1`, `differentialEquationsTrench`), and `mathnotebooks`,
  where the count found nothing.
- **Where the sweep's script is.** Each swept project's commit "Write American English
  spelling in this project's own prose" holds the rewrite script as
  `tasks/adhoc/american-english-spelling-sweep/fix.py` (removed by the next commit),
  with that project's searched paths filled in. The driver that ran it per project was
  not saved; it did this: branch, commit the task, run `fix.py --files` and then
  `fix.py` again to prove the second run changes nothing, `mdformat` the changed
  Markdown, compile the changed Python, check that every other changed file has as many
  lines added as removed, write the done-record, commit, archive, commit.

## Plan

1. Promote `discover.sh` and `fix.py` to `tools/` (one tool, a report by default and a
   rewrite with a flag), with the kept-line list as a file each repository can extend.
2. For each repository: run the report, read the word list, add the repository's kept
   lines, rewrite, read every changed line that sits in a link, a path or code, run the
   repository's format gate and tests, and commit on a branch.
3. Report the identifiers and API names left for the maintainer's decision.

## Open questions

1. Should a project's own identifiers be renamed where the gate proves it (for example a
   helper named `labelled_triangle`), or only prose? Recommendation: prose only in this
   task, and list the identifiers.
