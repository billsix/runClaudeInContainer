# Write American English spelling, with an always-read reference document

**Status:** proposed — needs go-ahead

**Priority:** 3

**Difficulty:** 4

**Created:** 2026-12-26 (William Emerison Six <billsix@gmail.com>)

**Source:** conversation, 2026-12-26

## BLUF

The agent writes British spellings ("colour", "behaviour") in chat, task documents and
code comments, and the maintainer writes American English. Done means: a short reference
document, `tasks/reference/american-english-spelling.md`, lists the spelling differences
with the American form to use, built from what is found online; the shared `CLAUDE.md`
`@`-imports it, so it is in context at the start of every session; the same document and
import are in github.com/billsix/runCrushInContainer; and a session started after the
change writes "color".

## Context (read first)

- **The decision** (William Emerison Six <billsix@gmail.com>, 2026-12-26): "it looks
  like you say 'colour' instead of 'color', and a bunch of other things like that." The
  maintainer asked for a task here, mirrored to runCrushInContainer, to look online
  about how language models spell and what to use instead, to look online about American
  against British spelling, and to make a reference document that is always read at
  startup through an `@`-import. This task is that work; nothing has been done yet.
- **Where it was seen:** the 2026-12-26 session in github.com/billsix/geometricalgebra,
  where the agent wrote "colour" throughout its reports, task documents and comments
  (for example "label colour" in the figure-helper work).
- **How always-read documents work here.** `entrypoint/dotfiles/.claude/CLAUDE.md` ends
  with `@~/.claude/stack.md @~/.claude/ai-coding-conventions.personal.md`, the only two
  imports. Its section "Reference docs — read-on-demand at a trigger, plus the two that
  are auto-imported" records why topic documents are not imported: each costs tokens in
  every session and in every fork. A third import is a deliberate exception, so that
  section's count and reasoning change with it. The `Makefile` mounts `tasks/reference/`
  at `~/.claude/reference/`, so the import path is
  `@~/.claude/reference/american-english-spelling.md`.
- **Keep it small.** The document is paid for on every turn. Aim for under 60 lines: the
  rules by pattern, then a short list of the words that follow no pattern. Background
  (history, sources, the survey of what models do) goes in a second, read-on-demand
  document, or in a "Sources" section that the imported file does not carry.
- **The nearest existing document** is `tasks/reference/llm-overused-phrases.md`, whose
  distilled list sits inline in `CLAUDE.md`. The spelling rule is a different thing
  (which form of a word, not which word), so it gets its own document; link the two.
- **runCrushInContainer** keeps its copy of the shared layer at
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` and `tasks/reference/`. Crush
  reads `@`-imports through a patch (`client/patches/crush-at-import.patch`); check that
  the patch handles a third import the same way before relying on it. This repository's
  file is the canonical one, and that one is a copy.
- **British spellings are in this repository's own documents today** (2026-12-26:
  `git grep -c "colour\|behaviour"` finds them in
  `entrypoint/dotfiles/.claude/CLAUDE.md` and at least four reference documents). A
  session reads those and imitates them, so the sweep in step 5 is part of the fix.

## Plan

1. **Look online for how language models spell.** Find what is published about a model's
   default variety of English, when it drifts to British forms, and what instructions
   hold it to one variety (a rule alone, a word list, examples). Record the sources with
   links.
2. **Look online for the American and British differences.** Collect the patterns, each
   with the American form and two or three examples:
   - `-or` not `-our` (color, behavior, favor, neighbor);
   - `-ize` and `-yze` not `-ise` and `-yse` (organize, analyze), with the words that
     are `-ise` in both (advise, exercise, surprise, supervise);
   - `-er` not `-re` (center, meter, fiber);
   - `-ense` not `-ence` (defense, license as noun and verb, offense);
   - one `l` before a suffix (traveled, modeling, labeled, canceled), and two in
     `fulfill`, `enroll`, `skillful`;
   - `-og` not `-ogue` where both exist (catalog, dialog for a window);
   - `e` not `ae` or `oe` (encyclopedia, maneuver);
   - single words: gray, program, check (a bank's), tire, aluminum, plow, skeptic,
     artifact, judgment, acknowledgment, among, while, toward, learned, spelled, math.
3. **Decide what the rule covers.** Prose the agent writes: chat, task and reference
   documents, comments, docstrings, commit messages. Not covered: a name defined
   elsewhere (an API's `colour` parameter, a file name, a quotation), per "An
   externally-defined name always wins over a naming convention". Say so in the
   document.
4. **Write `tasks/reference/american-english-spelling.md`** and add the import to
   `entrypoint/dotfiles/.claude/CLAUDE.md`, with a short inline section that states the
   rule in two sentences. Update the "two that are auto-imported" section to three, with
   the reason for the exception. Measure the tokens it adds.
5. **Sweep this repository's own prose** to American spelling: `CLAUDE.md`, the
   dotfiles' `CLAUDE.md`, `tasks/reference/`, the slash commands, comments in `tools/`.
   Discover with `git grep -n -w -i` over the word list, saved as
   `tasks/adhoc/american-english-spelling/discover.sh` with its output; fix by content,
   not line number; leave third-party text, quotations and externally defined names.
   Archived tasks and review records are records: leave them.
6. **Mirror to runCrushInContainer:** the reference document byte-identical, the import
   and inline section in its `CLAUDE.md`, and the same sweep of its own prose. Its task
   `tasks/american-english-spelling.md` tracks that half.
7. **Check.** In a new session in each sandbox, ask for a paragraph that needs "color",
   "behavior", "center" and "organize", and read what comes back. Run the format gate.
   Note in the task that every project repository still holds British spellings the
   agent wrote, and propose a fan-out task for them; do not sweep them here.

## Open questions

1. Should the always-read document hold the full word list (larger, paid every turn), or
   only the patterns and the irregular words, with the long list in a second document
   read on demand? Recommendation: patterns and irregular words only.
2. Should the sweep of existing British spellings reach the project repositories
   (geometricalgebra and the rest), as a later fan-out task? Recommendation: yes, as its
   own task, one repository at a time.
3. Is there a spelling the maintainer keeps on purpose that American usage would change
   ("dialog" against "dialogue", "catalog", "judgment", "math")? Recommendation: follow
   the American form for each unless told otherwise.
