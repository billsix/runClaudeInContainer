# Path-scoped rule files that load each coding standard by file glob

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 3

**Created:** 2026-12-02 (William Emerison Six <billsix@gmail.com>)

**Source:** `tasks/reference/claude-folder-setup-comparison.md`, "Path-scoped rules
(adopt)"

**Repos:** runClaudeInContainer (Claude Code has `.claude/rules/`); runCrushInContainer
gets only a note, since Crush has no path-scoped rules.

## BLUF

Ship user-level `~/.claude/rules/<language>.md` files with the sandbox, one per language
standard, each scoped by a `paths:` glob and only a few lines long, pointing at the full
standard in `~/.claude/reference/`. Editing a `.py`, `.c`, `.rs`, `.hs`, `.cpp` or `.js`
file then loads the pointer by glob instead of relying on the agent noticing a prose
trigger. Done means the rule files are in `entrypoint/dotfiles/.claude/rules/`, the
Makefile mounts them like `commands/`, a session that opens a `.py` file shows the
Python rule loaded, and the conventions' trigger list says the rules exist.

## Context

- Why: the comparison doc above; the conventions' 2026-11-11 incident (Python adhoc
  scripts written without opening the standard).
- How the conventions and commands reach `~/.claude`: `CLAUDE_DOTFILES_MOUNT` in the
  `Makefile` and `tasks/reference/claude-config-layering.md`.
- Check the current Claude Code docs for user-level `~/.claude/rules/` support and the
  `paths:` semantics before building on them.
- The soft line-length investigation
  (`tasks/archive/2026/12/02/soft-line-length-limit-automation.md`) may want to add a
  Markdown rule to the same set.

## Open questions

None yet; the go-ahead is the decision.
