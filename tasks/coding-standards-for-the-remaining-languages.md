# Coding standards for the languages without one

**Done:** 2026-12-16. Requested and authorized by William Emerison Six
<billsix@gmail.com>; the open questions were decided by the agent at the maintainer's
direction, and he will review the decisions here.

## What was asked

> Study all the language guides I have for my way of developing code. Then go through
> Bill's Emacs configs, for every language, and deduce what I would want to do for a
> language that doesn't have a guide. For instance, for Go and for Scala, if they allow
> explicit types, I would want them to be there, just like I do for Rust. Another
> example would be any type of inline unit test suite. So, make an item for each
> language to look at the existing code, deduce what I would want done, and extrapolate
> out from the other languages that I do have guides for, and make customized guides for
> the languages, looking online if you need to. Mirror the task and the generated files
> to runCrush. Make a task in Bill's Emacs configs, that's blocked until this first task
> is done, to apply those standards, and backport any new learnings to those guides.

## Outcome

Thirteen guides, each in the Rust guide's shape (banner, tool tier (a), judgment tier
(b), house rules carried into the language, "What the billsEmacsConfigs example does
today", cross-links, sources), in `tasks/reference/`:

`csharp-`, `go-`, `java-`, `kotlin-`, `nushell-`, `ocaml-`, `racket-`, `ruby-`,
`scala-`, `shell-` (bash, with ksh and zsh as deltas), `swift-`, `typescript-` and
`zig-coding-standard.md`.

- Each is byte-identical in runCrushInContainer `tasks/reference/` and
  `client/entrypoint/dotfiles/.config/crush/reference/` (checked with `cmp`), and its
  row is in that repository's `tasks/reference/container-file-layout.md`.
- `entrypoint/dotfiles/.claude/CLAUDE.md` here, and runCrushInContainer's
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`, list them in one bullet.
- Agents wrote the guides from the house guides, each billsEmacsConfigs example and the
  languages' own documentation; the main thread checked each for its banner, stray text,
  bare names, filler words and line length, and ran mdformat over them.
- github.com/billsix/billsEmacsConfigs `tasks/apply-language-coding-standards.md` is
  unblocked, and carries what the guides found wrong in its examples.
- github.com/billsix/dotfiles: no change. The guides found no rule that is personal
  rather than shared (decision 7).

## Decisions

Made by the agent at the maintainer's direction (William Emerison Six
<billsix@gmail.com>, 2026-12-16: "ask yourself the open questions, answer them using
your discretion, and commit the decision and why in the task").

1. **Shells: one guide for bash, with ksh and zsh as deltas;** nushell has its own,
   since it is typed and structured, not a POSIX shell. `shell-and-gate-scripts.md`
   stays the doc for gate and format scripts, and the new guide links it.
2. **TypeScript has its own guide:** its annotations are syntax, so `tsc --strict` is
   the checker; it reuses the JavaScript guide's Deno gate by reference.
3. **Go: annotate-every-binding wins over Go's inference default,** as in Rust:
   `var name Type = expr`, with `:=` only where the grammar requires a short declaration
   and for multi-value results; revive's `var-declaration` is off with the reason beside
   it.
4. **Inline tests where the toolchain runs them:** Go `Example` functions, Zig `test`
   blocks, Racket `(module+ test …)`, OCaml `ppx_expect`, `deno test --doc`. Scala,
   Kotlin, Java, C#, Swift and Ruby name their standard framework.
5. **One bullet in each conventions file,** not thirteen: every session pays for them.
6. **The guides name tools; installing them is the billsEmacsConfigs task's job.**
7. **The dotfiles overlay and template do not change.**

## Where a language bends a house rule

Each guide says so in place; the summary:

- **Nesting a one-caller helper** is impossible in Ruby (a `def` inside a `def` defines
  a method on the class; a `private` method or a lambda instead) and in the shells
  (functions are global). ksh93 has local variables only in a function written
  `function name { … }`, so every ksh function uses that form.
- **A wrapped call one argument per line:** ocamlformat cannot stack a call's arguments
  (it does definitions and collections), shfmt never wraps, and RuboCop's cops enforce
  the layout without producing it.
- **Total dispatch:** Racket does not check `match` coverage, and zsh has no linter
  (ShellCheck refuses zsh), so the default clause is a written rule there.
- **Shadowing a builtin** has no linter in Ruby or the shells; each guide makes it a
  review rule. OCaml's warnings 44/45 are the nearest check.
- **Annotate every binding:** in the shells it becomes "declare every variable with its
  attribute" (no checker); in Ruby a trailing `#: T` that Steep checks; in Racket, Typed
  Racket (the only option that checks a local's type at compile time).

## Not verified online

The guides mark each in place. `raco review`'s exit status; ocamlformat 0.30.0 as the
version to pin; whether `dune fmt` is exactly `dune build @fmt --auto-promote`; that
Fedora 45's dune is 3.21 or later; Typed Racket's `typed/rackunit`, OCaml's
`[@tail_mod_cons]`, Ruby's `NoMatchingPatternError` for `case/in`; that minitest is
still bundled with Fedora 45's Ruby; and the reason syntax on a RuboCop or ShellCheck
suppression. The billsEmacsConfigs task checks each one when it installs the tools.
