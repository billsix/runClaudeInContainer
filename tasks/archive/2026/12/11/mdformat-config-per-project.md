# Why every project carries its own `.mdformat.toml`

**Created and completed:** 2026-12-11. **Asked by** William Emerison Six
<billsix@gmail.com>: "for formatting markdown files per project, do they all need to
have their own config file for mdformat? I was using runCrushInContainer on a different
system, and it seemed to think they did, and I don't know why. make decisions, make a
task, commit it, use your discretion, and if needed, fan out to the projects".
**Sibling:** github.com/billsix/runCrushInContainer
`tasks/archive/2026/12/11/mdformat-config-per-project.md`.

## What this found and did

Yes, each project needs its own root `.mdformat.toml`. mdformat 0.7.22 (the pinned
version) reads, for each file, the first `.mdformat.toml` in the file's directory or a
parent (`mdformat/_conf.py`, `read_toml_opts`), and has no `~/.config` or global file.
Without one it falls back to `wrap = "keep"` and `number = false`: long lines stay as
written and ordered lists are renumbered to `1.`, silently. That is why the Crush
client, whose project sits at `/work`, said each project needs one.

`tasks/reference/soft-line-length.md` ("Why mdformat") now explains this next to the
one-config-file rule.

**Survey (2026-12-11)**, every mounted repository with a `billsix` or Pi remote: each
one that runs mdformat has the file. Four have none (billsNotes,
differentialEquationsTrench, imps, osbooks-algebra-1), and none of them runs mdformat,
so no project needed a change.

## Decision (the agent, 2026-12-11)

Keep one `.mdformat.toml` per project, not `--wrap 88 --number` on every command line:
the flags would have to appear in each invocation (`make format`, a hand run, an editor)
instead of one place, against the conventions' "set the limit in config in ONE place".

## Verification

`entrypoint/format.sh` passed.
