# Haskell standard: runnable examples, run by doctest

**Done:** 2026-12-19, on the branch `haskell-doctest-standard`, by the agent in an
overnight batch that William Emerison Six <billsix@gmail.com> authorized to commit
unsigned and to decide its own open questions.

**Source:** the last step of github.com/billsix/spimulator
`tasks/archive/2026/12/19/port-haskell-docstrings-and-doctests.md`. **Touches three
repositories:** this one, github.com/billsix/runCrushInContainer (the mirrors, on its
branch `glimmer-1-5-and-haskell-doctests`), and spimulator (the work the rules rest on).

## What was done

- `tasks/reference/coding-standards/haskell-coding-standard.md` has a new subsection of
  part (b), "Runnable examples": the tool (`doctest`, github.com/sol/doctest, from
  Fedora's `ghc-doctest-devel`), what an example is, typed bindings, `$setup`, the
  `:{ :}` block and the blank comment line it needs, extensions with `:seti`, what not
  to write as an example, the commands for a plain-`ghc` project and a Cabal one, and
  the gate. Part (a) names `doctest` as a tool tier, the Haddock bullet says a type's
  only constructor is described by the type's comment, and the cross-links point at the
  doctests doc and at spimulator's tool comparison.
- `tasks/reference/doctests-by-default.md` has a `## Haskell` section between Rust and
  C++, "Haskell" in its title, and a spimulator entry under "Contributing projects".
- The copies in runCrushInContainer (`tasks/reference/` and
  `client/entrypoint/dotfiles/.config/crush/reference/`, two per doc) were re-copied and
  are byte-identical to the canonical ones (`cmp`).
- Index lines: `entrypoint/dotfiles/.claude/CLAUDE.md` gained a clause on the Haskell
  standard's trigger line and "Haskell" on the doctests line; runCrushInContainer's
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` gained the same clause. The
  longer Haskell summary in `entrypoint/dotfiles/.claude/CLAUDE.md` ("The shared coding
  standards live in reference docs") was left as it is.
- `ghc-doctest-devel` is in both sandboxes' base lists, after `ghc`:
  `entrypoint/01-install-base.sh` here and `client/entrypoint/01-install-base.sh` in
  runCrushInContainer. Both files keep mode 100755.

## Decisions

1. **The tool is doctest from the distribution's package.** It is the one tool that runs
   on plain source files, reaches private functions and checks printed output; the
   comparison with doctest-parallel, cabal-docspec and doctest-extract, with source
   URLs, is github.com/billsix/spimulator `tasks/reference/haskell-doctests.md`. The
   standard states the choice and points there.
2. **The rules are a subsection of part (b), after "Data, names and modules"**, which
   holds the Haddock rule they extend.
3. **Every rule in the section was measured** with doctest 0.24.3 and ghc 9.10.3 on
   Fedora 45, in the spimulator work or on a small module shaped like the section's two
   code blocks, except the Cabal command, which is from doctest's README.
4. **The package goes in both base lists**: a session that writes Haskell examples needs
   the tool to check them.
5. **Index lines gained a clause each**, since those files are loaded every session.

## Gates

Run in the agent's sandbox on 2026-12-19, by hand, on the files touched.

| gate | result |
| -- | -- |
| `mdformat --check` with each repository's `.mdformat.toml`, on the two docs, the task, both index files and the four copies | pass |
| `shfmt -d -i 4` on both `01-install-base.sh` | pass, no change |
| `bash -n` on both `01-install-base.sh` | pass |
| `cmp` of each copy against its canonical | identical, four of four |
| `git ls-files -s` on both `01-install-base.sh` | 100755 |

## Unverified

- Neither sandbox image was rebuilt, so the new package line has not run in an image
  build. `dnf install -y ghc-doctest-devel` did succeed in the running sandbox (Fedora
  45), which is where the name comes from.
- `make format`, `make ci-local` and each repository's CI were not run; they need an
  image build, which the batch was told not to start.
- `cabal repl --with-compiler=doctest` was not run: no project at hand has a Cabal
  build.

## Found, not fixed

- `entrypoint/01-install-base.sh` lists `git-filter-repo` between `gh` and `ghc`, out of
  alphabetical order.
