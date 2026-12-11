# Why every project carries its own `.mdformat.toml`

**Status:** in progress — decided by the agent under the maintainer's go-ahead

**Priority:** 4

**Difficulty:** 1

**Created:** 2026-12-11 (William Emerison Six <billsix@gmail.com>: "for formatting
markdown files per project, do they all need to have their own config file for mdformat?
I was using runCrushInContainer on a different system, and it seemed to think they did,
and I don't know why. make decisions, make a task, commit it, use your discretion, and
if needed, fan out to the projects"). **Sibling:**
github.com/billsix/runCrushInContainer `tasks/mdformat-config-per-project.md`.

## BLUF

Answer the question in `tasks/reference/soft-line-length.md`, where the one-config-file
rule lives: yes, each project needs its own root `.mdformat.toml`, because mdformat has
no user-level or global configuration. Done = the reference doc says why, and any
project of the maintainer's that runs mdformat without the file gets one.

## Context

- **mdformat 0.7.22 (the pinned version) finds its configuration per file**: it reads
  the first `.mdformat.toml` in the file's directory or any parent (`mdformat/_conf.py`,
  `read_toml_opts`), and has no `~/.config` or global file. With none it uses its
  defaults, `wrap = "keep"` and `number = false`: long lines stay as written and every
  ordered list is renumbered to `1.`.
- **Survey (2026-12-11), every mounted repository with a `billsix` or Pi remote:** each
  one that runs mdformat has the file. Four have none (billsNotes,
  differentialEquationsTrench, imps, osbooks-algebra-1), and none of the four runs
  mdformat, so there is nothing to fan out.

## Decision (the agent, 2026-12-11)

Keep one `.mdformat.toml` per project. The alternative, `--wrap 88 --number` on every
command line, would put the setting in each invocation (`make format`, a hand run, an
editor) instead of one place, against the conventions' "set the limit in config in ONE
place".
