# Named Sphinx regions: which projects need converting

**Status:** in progress **Priority:** 2 **Difficulty:** 2

## BLUF

Find every project whose Sphinx pages include code by position, and give each one a task
to convert it to named regions (`tasks/reference/sphinx-book-conventions.md`, "Include
code by a named region, never by line number"). Asked for by William Emerison Six
<billsix@gmail.com>, 2026-12-23.

## Plan

1. In each repository, list the `literalinclude` directives and how each selects.
2. Write a task in each that selects by position, and do it.
