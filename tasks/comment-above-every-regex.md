# A comment above every regular expression, saying what it matches

**Status:** in progress (William Emerison Six <billsix@gmail.com>, 2026-12-21: "it's
always helpful to have a comment above a regular expression explaining its usage. While
I remember the gist of how they work, a reminder in the form of an explanation is
invaluable. Mirror this task in runCrush. Once it's done in both, make a follow-up task
in runClaude to fan this out to all projects of mine in /mnt/sda1". Away batch.)

**Priority:** 4

**Difficulty:** 3

## BLUF

Make it a convention: every regular expression in code the maintainer owns has a comment
directly above it, in plain words, saying what it matches and why (with an example of a
matching string when that helps). Done means the rule is in the shared conventions and
the code-style reference doc, and every regular expression in this repository's own code
has such a comment. The sibling repository carries the same task; once both are done, a
follow-up task here fans the rule out to the maintainer's other projects.

## Plan

1. Add the rule to `tasks/reference/code-style-conventions.md` (with a good and a bad
   example) and one line in the shared `CLAUDE.md`.
2. Find every regular expression in this repository's own code (`git grep` for
   `re.compile`, `re.search`/`match`/`sub`/`findall`, `grep -E`, `sed -E`, `=~`,
   `[[ … =~ … ]]`, `regex` in Rust and C++), and comment the ones that lack it.
3. Mirror in the sibling repository; then the fan-out task.

## Decisions (agent, 2026-12-21, away)

1. The comment explains the pattern's intent, not each token; a long pattern also gets a
   token-by-token breakdown. Vendored code is left alone (never edit third-party code).
2. Regular expressions in Markdown examples and in frozen records are out of scope.

## Open questions

None.
