# Shared tools

Programs that every project uses. The canonical copy of each is in
github.com/billsix/runClaudeInContainer, in this directory;
github.com/billsix/runCrushInContainer holds the same files. The sandboxes mount the
directory at `~/.claude/shared-tools/` and `~/.config/crush/shared-tools/`, so an edit
is live.

**Two kinds**, named by the `# Use:` line of each tool's banner:

- **copied into projects' tools/**: a project's own container and its GitHub checks
  cannot see the sandbox's files, so the project commits a copy. After editing the tool
  here, copy it over the copies.
- **run in place**: the agent runs it from inside any project, as
  `python3 ~/.claude/shared-tools/NAME.py`. Nothing is copied. When a project's gate
  starts to need it, change its `# Use:` line and copy it.

**Where the copies are:** `python3 tools/check_shared_tools.py --copies DIRECTORY`, with
the directory that holds the checkouts, prints each one and whether its code is the
same. No list is kept by hand.

**To add a tool:** put it here in both repositories, with a banner like the others' (a
`# Canonical:` line with its own name and a `# Use:` line), and name it in the reference
document whose rule it serves. `tools/check_shared_tools.py` fails on a tool without the
banner and on a program put in `tasks/reference/`; `make format` runs it. With
`--mirror CHECKOUT` it also compares the two repositories.

**What does not belong here:** a program for one repository (its own `tools/`), an
example that one document explains (a folder beside that document), and a script that is
part of an image's build.
