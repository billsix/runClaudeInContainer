# C: an `#ifdef` goes inside each function's body by default

**Status:** proposed — needs go-ahead (open question below)

**Priority:** 3

**Difficulty:** 2

**Created:** 2026-12-11 (William Emerison Six <billsix@gmail.com>). **Sibling:**
github.com/billsix/runCrushInContainer `tasks/c-ifdef-inside-each-function.md`.
**Consumer:** github.com/billsix/spimulator `tasks/alu-ifdef-inside-each-function.md`
applies it to `include/alu.h` once this lands.

## BLUF

Add a rule to `tasks/reference/c-coding-standard.md`: when a macro selects between
implementations, the default is one definition per function with the `#ifdef` inside its
body, not one `#ifdef … #else … #endif` around a run of whole functions. Context can
override it (below). Done = the rule is in the standard, with an example, and in the
shared `CLAUDE.md`'s one-line C summary if it fits.

## Context

- **The maintainer's words (2026-12-11):** "instead of having one ifdef for a sequence
  of functions, I'd prefer the default to be the #ifdef in the function body for each
  one. Obviously if context suggested otherwise, fine, but this should be the default."
- **The case that prompted it:** spimulator's `include/alu.h` has one
  `#ifdef SPIM_SOFTWARE_ALU` holding fifteen `arithmetic_*` functions, then `#else` and
  fifteen more. A reader comparing the two versions of one operation scrolls between two
  places 60 lines apart; with the `#ifdef` in each body they sit together and the
  signature is written once.
- **Where it goes:** `c-coding-standard.md`, "Structs, constants, and the preprocessor —
  prefer the language to the macro" (the section that already covers macros).
- **When the default yields (say so in the rule):** whole platform files or modules (one
  `.c` per platform, chosen by the build), a function that exists in only one
  configuration, signatures or types that differ between configurations, and a block of
  declarations that depend on one header being present.

## Plan

1. Write the rule with a before/after example (two operations is enough), and the
   exceptions above.
2. Run this repo's format script; stage; tell the runCrush sibling the wording.

## Open questions

1. Should the C++ standard (`tasks/reference/cpp-coding-standard.md`) get the same rule?
   Recommend yes: the preprocessor works the same way there, and one line pointing at
   the C rule is enough.
