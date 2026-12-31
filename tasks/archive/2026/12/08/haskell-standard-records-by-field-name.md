# Haskell standard: records built by field name, and the cabal language

**Done:** 2026-12-08. William Emerison Six <billsix@gmail.com> asked for it, as the last
step of the spimulator RecordWildCards work: "update the runClaude/runCrush haskell
advice with what we learned".

**Touches:** this repo and github.com/billsix/runCrushInContainer. It does not touch the
personal overlay.

## Outcome

`tasks/reference/coding-standards/haskell-coding-standard.md` gained a section, "Records
— build by field name; never `{..}` in a pattern". It has three forms:

- **Pure fields:** record syntax.
- **IO-produced fields:** do-binds named and typed like the fields, then
  `RecordWildCards`' `Foo {..}`.
- **Mixed:** explicit fields beside `..`.

The section also gives:

- Why construction with `{..}` is safe: a field with no bind is a `-Wmissing-fields`
  error, and a top-level binding never fills a field.
- Why a pattern `{..}` is not safe: `-Wname-shadowing` on any local named like a field,
  and `-Wunused-record-wildcards`.
- How it interacts with rule 1 of "Locals and helpers".
- Two exemptions: generated one-constructor tables stay positional, and fields are read
  with accessor calls.

Tier (a) also gained two notes:

- A `.cabal` `default-language` overrides plain `ghc`'s GHC2021 default for cabal, the
  language server and `ormolu`. Haskell2010 rejects every do-bind signature.
- `ormolu` applies the cabal language only under `hs-source-dirs`. Under GHC2021 it
  writes postpositive `import X qualified as Y`, so changing the language means a
  reformat commit.

The Haskell summaries in the shared `entrypoint/dotfiles/.claude/CLAUDE.md` name the
records rule. runCrushInContainer received a byte-identical copy of the standard, in
both its places, and the same line in its client `CLAUDE.md`.

## Where the lessons came from

github.com/billsix/spimulator
`tasks/archive/2026/12/08/haskell-port-record-construction-syntax.md`. That work
converted the Haskell port's `Spim` (76 fields), `Repl`, `Label` and pure records. Each
rule above was established there with a GHC 9.10.3 probe under `-Wall -Werror`, then
confirmed in the port (build, annotation checker, the port-haskell meson suite at
99/99).
