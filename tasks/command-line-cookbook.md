# A command-line cookbook: the one command for each common lookup

**Status:** open — authorized batch, 2026-12-09

**Priority:** 3

**Difficulty:** 3

**Created:** 2026-12-09 (William Emerison Six <billsix@gmail.com>)

## BLUF

Write `tasks/reference/command-line-cookbook.md`: a task → command table for the
everyday questions an agent answers on the command line. An example is "the most recent
task file", which is `ls -tr tasks/*.md | tail -1`. An agent that reads it reaches for
the known command instead of reasoning out a pipeline, or reading files to answer what
one `ls`, `git` or `rg` call would. Point at it from `CLAUDE.md` with a trigger, and
mirror both into runCrushInContainer. "Done" means the doc exists, the pointer is in
place, and every command in the doc has been run once in the sandbox.

## Context

- The maintainer asked for this on 2026-12-09, with the example "find the most recent
  task file → `ls -ltr` on the tasks directory". The list was to come from two sources:
  the agent's own enumeration, and a web search for the command-line usage that
  programmers are commonly told to know.
- Related docs, which the cookbook links to rather than repeats:
  - `tasks/reference/shell-and-gate-scripts.md`: the zsh `bash -c` wrapper, and bulk
    find → log → fix.
  - `tasks/reference/token-and-context-economy.md`: what not to read.
  - `tasks/reference/sandbox-capability-map.md`: which tools the image ships.
- Mirror targets in github.com/billsix/runCrushInContainer:
  - `client/entrypoint/dotfiles/.config/crush/reference/`, a byte copy.
  - `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, the pointer.

## Decisions (agent's discretion, as authorized)

- **Format: a table per topic, columns "to find / do" and "command".** It is a lookup,
  not prose. A row gets a note only where the obvious command is wrong (for example,
  `ls` sorts by name; `-t` sorts by time).
- **Only commands that run here.** Every row uses a tool the sandbox image has (checked
  2026-12-09: `rg`, `fd`, `jq`, `yq`, `tree`, `tac`, `comm`, `column`, `parallel`,
  `sqlite3`, `hyperfine`, `stat`, `file`, `gh` are present; `delta` is not). Every row
  is run once before it is committed.
- **The harness's own tools still win where they fit.** The doc says so at the top:
  Read with offset/limit, Grep and Glob are the first choice for reading and searching
  file contents. The cookbook covers what those do not answer in one call: time
  ordering, counts, sizes, git history, processes, containers, JSON.
- **The `CLAUDE.md` pointer is a trigger line in the read-on-demand list, plus one
  inline sentence.** It is not an import: the table would cost every session tokens.

## Plan

1. Search online for command-line references for programmers. Note the sources.
2. Enumerate the agent's own list from what sessions in this fleet actually ask.
3. Write the doc, run every command, then add the `CLAUDE.md` pointer.
4. Run the format gate, commit, write the done-record, archive.
5. Mirror the doc and the pointer to runCrushInContainer, and commit there.
