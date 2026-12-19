# Haskell standard: runnable examples, run by doctest

**Status:** in progress (overnight batch, authorized to commit unsigned on the branch
`haskell-doctest-standard`; William Emerison Six <billsix@gmail.com>, 2026-12-19)

**Priority:** 6

**Difficulty:** 3

**Created:** 2026-12-19 (William Emerison Six <billsix@gmail.com>)

**Source:** the last step of github.com/billsix/spimulator
`tasks/archive/2026/12/19/port-haskell-docstrings-and-doctests.md`.

## BLUF

Write into the shared Haskell coding standard how a Haskell project's examples are
written and run: the tool (doctest, from Fedora's `ghc-doctest-devel`), the style of an
example, how to run it on a plain-ghc project and on a Cabal one, and the gate. Add a
`## Haskell` section to the doctests-by-default doc. Done = both docs say it, their
copies in github.com/billsix/runCrushInContainer are byte-identical, and both sandboxes'
base package lists carry the tool.

## Context

- The Haskell standard, `tasks/reference/haskell-coding-standard.md`, asks for a Haddock
  comment on every top-level binding and type and says nothing about examples in those
  comments. `tasks/reference/doctests-by-default.md` has Python, Rust and C++ sections.
- Each of the two docs has three byte-identical copies: the canonical one here, and in
  github.com/billsix/runCrushInContainer `tasks/reference/` and
  `client/entrypoint/dotfiles/.config/crush/reference/`.
- What the rules rest on: the spimulator task above gave every item of a 23-module
  plain-ghc program a Haddock comment and ran 1,166 examples as a gate. Its tool
  comparison, with sources and measurements, is github.com/billsix/spimulator
  `tasks/reference/haskell-doctests.md`.
- Index lines that summarize the two docs: `entrypoint/dotfiles/.claude/CLAUDE.md` here,
  and `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` in runCrushInContainer.
- The sandbox package lists: `entrypoint/01-install-base.sh` here and
  `client/entrypoint/01-install-base.sh` in runCrushInContainer.

## Decisions

Made by the agent on 2026-12-19, under the maintainer's instruction for this batch to
use discretion and log the decisions here.

1. **The tool is doctest (github.com/sol/doctest) from the distribution's package.** The
   reasons and the rejected alternatives are in the spimulator reference doc above; the
   standard states the choice and the one-line reason.
2. **The rules go in a new subsection of the standard's part (b)**, "Runnable examples",
   after "Data, names and modules", which holds the Haddock rule it extends. Part (a)
   gets one bullet: the examples gate is a tool tier where a project adopts it.
3. **`ghc-doctest-devel` goes in both sandboxes' base lists**, since a session that
   writes Haskell examples needs the tool to check them.
4. **Each index line gains a clause**, no more: the always-loaded files are paid for
   every session.
