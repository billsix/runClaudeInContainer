# Fan out: test the `shell-exec` usage guard in make, not the shell

**Status:** in progress
**Priority:** 3
**Difficulty:** 2
**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>)
**Source:** `tasks/default-to-make-shell-exec-for-checks.md`, open question 3 and "Found while switching to it"

## BLUF

Every project's `shell-exec` guard `@[ -n "$(SCRIPT)$(CMD)" ] || { echo ...; exit 2; }` breaks on a `CMD`
holding `|` or `"`. Done means each guard in every maintained repo under the sandbox mounts is the make test
`$(if $(strip $(SCRIPT)$(CMD)),,$(error ...))`, the template doc and the overlay template say so, and each
repo carries its own archived task.

## Context

Decision (William Emerison Six <billsix@gmail.com>, 2026-12-02): "Fix the `shell-exec` CMD guard in this
task, as a fan-out to every project's Makefile, and if the problem is in runClaude/runCrush dotfiles personal
.ai file, or any other repo of mine in /mnt/sda1, make a task for it, commit it, fix it, commit it, archive it."
