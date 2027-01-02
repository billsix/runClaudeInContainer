# The condition comes before the action

**Status:** done 2027-01-02

**Mirror:** the task of the same name in github.com/billsix/runCrushInContainer.

The agent wrote "Two branches to merge, in this order, once Lean passes:", and the
maintainer read it as something to do now. A rule against this existed and did not
prevent it. It is now a section of its own in both `CLAUDE.md` files, with examples, a
test and the forms to use. The full table of examples is in
`tasks/reference/communication-conventions.md` ("The condition comes before the
action").

## Why the rule did not work (survey, 2027-01-02)

Every current document of both repositories was searched for the rule, for what touches
it, and for instructions of the same shape; so were the agent's messages of that
session.

1. **It is the last sentence of a section about something else.** The heading is about
   caveats and steps. An agent writing a status report is not writing steps.
2. **It names a sentence, an opening "yes" and a table's "ready" cell.** The failure was
   in a bold line that introduces a list, which it does not name. Nor does it name
   headings or the bold first words of a list item, which are read first, and sometimes
   alone.
3. **"One sentence" can be obeyed with the condition last.** The failing line was one
   sentence. The order is the rule, and it is stated as an afterthought ("condition
   first").
4. **Another rule teaches the wrong order.** "Say whether each follow-up is required,
   recommended, or optional" says to tag the item "and say when it would matter" after
   it, so a list item becomes "**Required:** relaunch, but not until …".
5. **The merge request has no form.** "Ask me to merge" is a step in
   `tasks/reference/git-workflow-conventions.md` and in both `CLAUDE.md` files, and none
   says what a branch that is not ready looks like.

The same fault, in five messages of one day:

| Written | Read as |
| -- | -- |
| "**Two branches to merge, in this order, once Lean passes:**" | merge two branches |
| "**Required for the RAM store to take effect here:** relaunch with `exampleRunClaude.sh`, but **not until I say** …" | relaunch |
| "**Restart this sandbox (`make shell`) when you're ready to interrupt me.** … Restarting now would also kill the … check" | restart |
| "please merge that one first, once its check passes" | merge that one |
| "**Recommended, after you merge impo:** tag a new release" | correct: the condition is in the label, before the action |

The documents themselves are nearly clean: of 26 instructions that a search found with a
late "once", "after", "until" or "only if", one matters, "Move the file — only once the
work commit exists" (the `archive-task` command, in both repositories).

## Decisions (William Emerison Six <billsix@gmail.com>, 2027-01-02)

- **The rule is a section of its own** in both `CLAUDE.md` files, although it costs
  about 20 lines in every session: inside another section it was not applied.
- **A message about something that is not ready has no commands for it.** A command that
  can be copied reads as permission.

## What changed

- Both `CLAUDE.md` files: the section, with the same text. The old sentences are gone
  from "Caveats belong with the step they affect". A follow-up's condition goes in its
  label.
- `communication-conventions.md` and `git-workflow-conventions.md`: the examples, the
  forms, and how a merge request starts.
- The `archive-task` command, in both: its step 10 states its condition first.
- Commits: `f900a602` here, `db2b13d0` in runCrush.
