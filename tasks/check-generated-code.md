# Convention: check script-generated code against the coding standard, then fix it

**Status:** proposed — needs go-ahead

**Priority:** 3

**Difficulty:** 2

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

**Spans:** this repo and github.com/billsix/runCrushInContainer (its
`tasks/check-generated-code.md` mirrors this one).

## BLUF

Add a rule to the shared conventions: whenever a script writes code (an ad-hoc codemod,
a port, a generator), the agent then reads the result against that language's coding
standard and applies the corrections. The generation and the corrections may be separate
commits. Done means the rule is in the shared `CLAUDE.md` and the reference docs below,
in both sandboxes.

## Context

- **Why:** github.com/billsix/gltron's Lua data was ported to C, and the C tables use
  positional struct initializers, against the C standard. The port worked, so nothing
  prompted a second look (gltron `tasks/use-designated-initializers.md`).
- The conventions already say that an ad-hoc **script** follows its language's standard
  ("Ad-hoc scripts"). They do not say it of the code the script **writes**.
- The rule must fit two existing ones:
  - "Never hand-edit a generated file". For a generator that will run again, the fix
    goes into the generator or its template, and the file is regenerated.
  - "The saved script must reproduce its own diff". For a one-shot script, commit its
    output first; the corrections are a later commit, by hand or by another script. The
    first commit then still shows exactly what the script did.

## Plan

- [ ] `entrypoint/dotfiles/.claude/CLAUDE.md`: two or three sentences under "Ad-hoc
  scripts", and a clause in "Generating source code".
- [ ] `tasks/reference/task-doc-conventions.md` ("Ad-hoc scripts") and
  `tasks/reference/codegen-conventions.md`: the full rule, the two cases above and the
  gltron example.
- [ ] Say how to check: run the language's checkers first (the tools
  `tasks/coding-standard-checkers-in-python.md` lists), then read a sample of each kind
  of generated construct against the standard's judgment rules.
- [ ] `tasks/reference/git-workflow-conventions.md`: the commit order, so that a squash
  to one commit per task does not lose what the script did.
- [ ] Mirror to runCrushInContainer.

## Open questions

None. The request reads "whenever generating code using an ad-hoc script or whatever.
After you do that, analyze the coding standard and apply the updates. It's fine to do
that across multiple commits"; this task takes it as a standing rule, not a one-time
sweep.
