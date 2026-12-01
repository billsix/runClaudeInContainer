# Run the format gate before every commit an agent makes, and once per batch the way CI does

**Status:** in progress (overnight batch, branch `overnight-2026-12-01`)
**Priority:** 3
**Difficulty:** 2
**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "when I push to github … it complains that the format check failed. … update it so that before you do a commit yourself, you do a \"make format\"? make a task for that")

## BLUF

Add the rule "run the repository's format gate before every commit you make" to `entrypoint/dotfiles/.claude/CLAUDE.md` (beside the unsigned-commit rule) and `tasks/reference/git-workflow-conventions.md` (a section of its own). Done = the rule is written and
committed. The same rule went into github.com/billsix/runClaudeInContainer (canonical), github.com/billsix/runCrushInContainer and github.com/billsix/dotfiles, each with this task.
