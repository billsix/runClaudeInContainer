# A command-line cookbook: the one command for each common lookup

**Created:** 2026-12-09 (William Emerison Six <billsix@gmail.com>) **Done:** 2026-12-09

The maintainer asked for a list of command-line commands for common lookups. The point
was that an agent should run the known command instead of reasoning about something the
command line does in one call. His example was finding the most recent task file, which
is `ls -ltr` on the tasks directory. The list was to come from two sources: the agent's
own enumeration, and a web search for usage programmers are commonly told to know.

## What was done

- `tasks/reference/command-line-cookbook.md` was written: about 120 task → command rows
  in nine topic tables.
  - The topics are files and directories, searching contents, git state, git history,
    processes and the system, podman, JSON/YAML/TOML and tables, text processing, and
    network.
  - A Sources section lists the guides that were searched.
  - A closing line says when to add a row.
- The shared `CLAUDE.md` (`entrypoint/dotfiles/.claude/CLAUDE.md`) gained two things.
  One is an inline paragraph after "Token & context economy", with three example
  commands. The other is a trigger entry in the read-on-demand reference list.
- The doc and the pointer were mirrored into github.com/billsix/runCrushInContainer:
  - `client/entrypoint/dotfiles/.config/crush/reference/command-line-cookbook.md`, a
    byte copy;
  - the same two pointers in `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`.

## Decisions (agent's discretion, as authorized)

- **A table per topic, "to find / do" → "command".** It is a lookup, not prose. A note
  sits beside a command only where the obvious form is wrong or zsh needs `bash -c`.
- **Only tools the sandbox image ships.** These were checked on 2026-12-09: `rg`, `fd`,
  `jq`, `yq`, `tree`, `tac`, `comm`, `column`, `parallel`, `sqlite3`, `hyperfine`,
  `stat`, `file`, `entr`, `tldr` and `gh` are present. `delta` is absent, so it is not
  used.
- **The harness's Read, Grep and Glob come first** for reading and searching file
  contents. The cookbook covers time order, counts, sizes, git history, processes,
  containers and JSON.
- **The doc is read on demand, not imported.** Importing the table would cost every
  session its tokens. The inline paragraph carries three examples so the habit is
  present without the lookup.
- **No email stamp in the reference doc.** A privacy plugin refused a file that held the
  maintainer's address next to URLs, so the doc names him by role. The stamp is here.

## Verification

Every row was run once in the sandbox, with concrete arguments substituted, through a
scratch script that ran each in `bash -c`. All 103 checked commands exited 0. A few rows
were not run because they mutate or need a live target:

- `git bisect`;
- `entr` (interactive);
- `podman logs` (no container was running);
- `make shell-exec`;
- `git ls-remote`;
- the `curl -o` download;
- the in-place `sed -i` edits.

The format gate (`entrypoint/format.sh`) was clean.

## Sources searched

- Red Hat, "20 essential Linux commands for every user".
- thoughtbot, "Enough Unix to get by".
- The GitHub blog, "CLI tricks every developer should know".
- The git-scm.com cheat sheet.

The URLs are in the reference doc.
