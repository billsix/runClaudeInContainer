# C: an `#ifdef` goes inside each function's body by default

**Created and completed:** 2026-12-11 (William Emerison Six <billsix@gmail.com>).
**Sibling:** github.com/billsix/runCrushInContainer
`tasks/archive/2026/12/11/c-ifdef-inside-each-function.md`. **Consumer:**
github.com/billsix/spimulator
`tasks/archive/2026/12/11/alu-ifdef-inside-each-function.md`.

## What this did

Added the rule the maintainer asked for (2026-12-11: "instead of having one ifdef for a
sequence of functions, I'd prefer the default to be the #ifdef in the function body for
each one. Obviously if context suggested otherwise, fine, but this should be the
default"):

- `tasks/reference/coding-standards/c-coding-standard.md`, "Structs, constants, and the
  preprocessor": the rule, a before/after example, and when the block form is still
  right (whole platform files, a function in one configuration only, differing
  signatures or types, declarations that depend on one header).
- `tasks/reference/coding-standards/cpp-coding-standard.md`: one bullet applying the C
  rule to C++ (decision below).
- `entrypoint/dotfiles/.claude/CLAUDE.md`: the C standard's trigger line names the rule.

The case behind it: spimulator's `include/alu.h`, which defined fifteen `arithmetic_*`
functions twice, under one `#ifdef SPIM_SOFTWARE_ALU` and its `#else`.

## Decision

William Emerison Six <billsix@gmail.com>, 2026-12-11: the C++ standard gets the rule
too.

## Verification

`entrypoint/format.sh` (mdformat over the Markdown) passed.
