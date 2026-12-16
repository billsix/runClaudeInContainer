# Write a coding standard for each language that has none, deduced from the others

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 6 (13 new guides; the judgment is in carrying the house rules into each
language's idiom without fighting its toolchain)

**Created:** 2026-12-16 (William Emerison Six <billsix@gmail.com>)

**Touches:** this repository (the canonical guides),
github.com/billsix/runCrushInContainer (the two mirrored copies of each guide, and the
Crush conventions file), and github.com/billsix/dotfiles (the personal overlay and
template, if they name the guides). Follow-on: github.com/billsix/billsEmacsConfigs
`tasks/apply-language-coding-standards.md`, blocked on this task.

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

## BLUF

Seven languages have a house coding standard in `tasks/reference/` (Python, Rust, C,
C++, Haskell, JavaScript, Emacs Lisp). github.com/billsix/billsEmacsConfigs has an
example project in 13 more languages, or language families, that have none. This task
writes a guide for each, in the existing guides' two-tier shape, carrying the house
rules into each language. Done means every guide below exists here with its two
runCrushInContainer copies, the conventions files list them, and the billsEmacsConfigs
task can start.

## Context

**Read first:** `tasks/reference/rust-coding-standard.md` (the closest model: house
style over the language's inference default), `python-coding-standard.md`,
`haskell-coding-standard.md`, `javascript-coding-standard.md`, `doctests-by-default.md`,
`code-style-conventions.md` and `recursive-design.md`.

**The house rules every guide carries, as far as the language allows:**

- The two tiers: (a) what the formatter, linter and compiler enforce, treated as
  authority; (b) the judgment calls no tool checks.
- Annotate every binding: Rust's `let x: T`, Python's `x: T`, Haskell's do-bind and
  `where` types, JSDoc on every JavaScript binding.
- Locals and helpers: inline a binding used once, declare at the point of use, nest a
  one-caller helper in its caller where the language can.
- Total dispatch: an exhaustive `match`/`switch` with a written default.
- Named recursion schemes over hand-written loops: map, filter, fold.
- Doctests, or another inline test form, by default where the toolchain runs them.
- One error strategy per project, stated in its `CLAUDE.md`.
- A wrapped call stacks one argument per line, where the formatter allows it.
- Shadowing a builtin is an error, where a linter can say so.

**The languages, one item each.** The example in billsEmacsConfigs is a port of the same
small program (`texExpToPng`), and the formatter listed is the one its
`entrypoint/format.sh` runs today:

| Item | billsEmacsConfigs dir | Formatter today | Guide |
| -- | -- | -- | -- |
| 1 | `go/` | gofmt | `go-coding-standard.md` |
| 2 | `scala/` | scala-cli fmt (scalafmt) | `scala-coding-standard.md` |
| 3 | `kotlin/` | ktlint | `kotlin-coding-standard.md` |
| 4 | `java/` | google-java-format | `java-coding-standard.md` |
| 5 | `csharp/` | dotnet format | `csharp-coding-standard.md` |
| 6 | `swift/` | swift-format | `swift-coding-standard.md` |
| 7 | `typescript/` | prettier | `typescript-coding-standard.md` |
| 8 | `ocaml/` | ocamlformat | `ocaml-coding-standard.md` |
| 9 | `racket/` | raco fmt | `racket-coding-standard.md` |
| 10 | `ruby/` | rubocop | `ruby-coding-standard.md` |
| 11 | `zig/` | zig fmt | `zig-coding-standard.md` |
| 12 | `bash/`, `ksh/`, `zsh/` | shfmt | `shell-coding-standard.md` |
| 13 | `nushell/` | nu-check only | `nushell-coding-standard.md` |

For each item: read the example's source, `CLAUDE.md`, `Makefile` and `format.sh`; work
out what the house rules mean in that language (online where needed: the language's
official style guide and Google's guide where one exists); write the guide.

**Mirrors:** each guide is byte-identical in three places, with the banner the Rust
guide carries: here, runCrushInContainer `tasks/reference/`, and runCrushInContainer
`client/entrypoint/dotfiles/.config/crush/reference/`.

## Open questions

1. Shells: one guide for bash, ksh and zsh, or one per shell?
2. TypeScript: its own guide, or a section of the JavaScript guide?
3. Go: its linters flag a redundant type (`var x int = 1`). Does the
   annotate-every-binding rule still win?
4. Inline tests: which mechanism does each guide name as its doctest equivalent?
5. How do the conventions files list 13 new guides without growing every session's
   context?
6. Do the guides require tools the examples' images don't install yet?
7. Do the personal overlay and template in dotfiles change?
