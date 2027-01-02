# Say the condition before the action, everywhere in a message

**Status:** proposed, needs go-ahead (Open questions)

**Priority:** 2

**Difficulty:** 2

**Created:** 2027-01-02 (William Emerison Six <billsix@gmail.com>)

**Mirror:** the task of the same name in github.com/billsix/runCrushInContainer, which
points here. The work is done in both.

## BLUF

The agent wrote "Two branches to merge, in this order, once Lean passes:". The
maintainer read "two branches to merge, in this order" as something to do now; the
condition came last. A rule against this exists and did not prevent it. Done means the
rule stands by itself, covers the places where it failed, and has examples taken from
real messages.

## Context

- The rule now, in the shared `CLAUDE.md` (`entrypoint/dotfiles/.claude/CLAUDE.md`,
  "Caveats belong with the step they affect") and in
  `tasks/reference/communication-conventions.md` (same heading): "A go-ahead and its
  condition are one sentence, condition first". Added 2026-12-24 (`68b1ab7`), after an
  incident of the same kind.
- runCrush has the rule in `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, and no
  copy of `communication-conventions.md`.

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

## Proposed text

For both `CLAUDE.md` files, a section of its own, before "Caveats belong with the step
they affect", from which the old sentences go:

> ## The condition comes before the action
>
> **When I cannot do something yet, or only under a condition, say the condition first,
> and only then the action.** I act on the first words that tell me to do something, and
> may not read further. This covers every place a message can start: a sentence, a
> heading, a bold lead-in, the line above a list or a command, a table cell, the first
> words of a list item.
>
> - BAD: "Two branches to merge, in this order, once Lean passes:"
> - GOOD: "**Not yet: Lean has to pass first.** Then there are two branches to merge, in
>   this order:"
>
> The test: cut the message after the action. If what is left tells me to do something
> that I should not do now, the condition is in the wrong place. **Give no command to
> copy for something that is not ready.**

For `communication-conventions.md`, the same with the table above, each line with its
correction, and these forms:

| State | Form |
| -- | -- |
| ready | "**Ready to merge now:** …", and the commands |
| not ready | "**Do not merge yet.** Waiting for: … . I will tell you when." No commands |
| ready under a condition | "**After X,** do Y" |
| some ready, some not | two lists, "Do now" first and "Not yet" second |

## Plan

1. Both `CLAUDE.md` files: the section, and the old sentences removed.
2. `communication-conventions.md`: its own section with the examples and the forms. The
   two incidents, 2026-12-24 and 2027-01-02, go with it.
3. "Say whether each follow-up is required …", in all three files: when an item has a
   condition, it goes in the label, before the action ("**Required, after you
   merge:**").
4. The merge-request steps in `git-workflow-conventions.md` and both `CLAUDE.md` files
   point at the forms; the `archive-task` command, in both, puts its condition first.
5. Check: `make format`'s checks pass; both `CLAUDE.md` files have the same rule text;
   the search of this task finds no instruction to the maintainer with a late condition.

`[HOST]` Crush's `CLAUDE.md` is built into its image, so it takes effect there after
`make -C client image`.

## Open questions

1. Should the rule be a section of its own in both `CLAUDE.md` files, about 15 lines in
   every session? Recommended: yes. Inside another section, it was not applied.
2. Should a message about something not ready leave out its commands altogether?
   Recommended: yes. A command that can be copied reads as permission.
