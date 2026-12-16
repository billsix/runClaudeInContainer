# Write a coding standard for each language that has none, deduced from the others

**Status:** in progress — decisions made by the agent, 2026-12-16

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

## Decisions

Made by the agent at the maintainer's direction (William Emerison Six
<billsix@gmail.com>, 2026-12-16: "ask yourself the open questions, answer them using
your discretion, and commit the decision and why in the task"). The maintainer will
review them in this task and correct any.

1. **Shells: one guide, `shell-coding-standard.md`, for bash, with ksh and zsh as
   deltas.** The three examples are the same script under shfmt; ShellCheck covers bash
   and ksh but not zsh, so the guide says so. `shell-and-gate-scripts.md` stays the doc
   for gate and format scripts and the new guide links it, so neither repeats the other.
   Nushell gets its own guide: it is typed and structured, not a POSIX shell.
2. **TypeScript gets its own guide.** Its annotations are syntax, not JSDoc comments, so
   annotate-every-binding takes a different shape and `tsc --strict` is the checker. It
   reuses the JavaScript guide's Deno gate by reference rather than repeating it.
3. **Go: annotate-every-binding wins over Go's inference default, as it does in Rust.**
   A single-value binding is `var name Type = expr`. `:=` stays only where Go's grammar
   needs a short declaration (`if`, `for`, `switch` and `range` headers) and for a
   multi-value result, whose types the callee's signature states. A linter rule that
   flags a redundant type (revive's `var-declaration`) is turned off with the reason
   beside it.
4. **Inline tests: each guide names the first-party mechanism where the toolchain runs
   one, and says plainly where none exists.** Go `Example` functions with `// Output:`;
   Zig `test` blocks in the file they test; Racket `(module+ test …)` with rackunit;
   OCaml inline expect tests under dune (`ppx_expect`); TypeScript `deno test --doc`.
   Scala, Kotlin, Java, C#, Swift and Ruby have no first-party doctest, so their guides
   name the standard test framework and keep tests beside the code where the build
   allows. Each guide confirms its choice against the current toolchain docs while it is
   written.
5. **The conventions files list the new guides in one bullet**, in
   `entrypoint/dotfiles/.claude/CLAUDE.md` here and in runCrushInContainer's
   `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`: "read
   `<language>-coding-standard.md` before writing or reviewing that language", with the
   language list. Thirteen bullets would cost every session's context for guides most
   sessions never open.
6. **The guides name tier-(a) tools; installing them is not this task's job.** The
   billsEmacsConfigs task puts each tool into its example's image when it applies the
   guide. No sandbox package list changes here.
7. **The personal overlay and template in dotfiles do not change**, unless writing a
   guide turns up a rule that is personal rather than shared (as the trailing-comma rule
   for Python is). The guides are shared conventions, so they belong in the shared
   layer.

## Plan

1. Write the 13 guides in this repository's `tasks/reference/`, each in the existing
   guides' shape: the three-copy banner, tier (a), tier (b) with the house rules, the
   inline-test choice, cross-links and sources. The work is split across a few fresh
   agents, each given three or four languages and the guides to read; every guide is
   then read and corrected before it is committed.
2. Copy each guide to runCrushInContainer's two reference directories and check all
   three copies with `cmp`.
3. Add the one-bullet listing to both conventions files.
4. Run the format gate in this repository and runCrushInContainer.
