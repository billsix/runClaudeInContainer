# Write the rule: a published document's version is its date

**Status:** blocked (approved by the maintainer on 2026-12-24, to start "once impo's
next release publishes every book"; no question is open)

**Blocked on:** a release of github.com/billsix/impo with all 216 files (three for each
of 72 books). `v2026.12.23` has 213.

**Recheck:** the command in impo's `tasks/check-the-first-release-on-github.md`: its
latest release lists `elementary-differential-equations.pdf`. Then start.

**Priority:** 3

**Difficulty:** 2

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

## BLUF

A documentation project that is published takes the day as its version; a project whose
software version matters keeps semantic versions, its documents included. Done means the
rule is in this repository, in github.com/billsix/runCrushInContainer and in the
maintainer's dotfiles repository.

## Context (read first)

- **The maintainer's words, 2026-12-23:** "for documentation projects that are
  published, they should have the date as the release info", and "for
  Programming3DGraphics and geometricalgebra, where version number of software matters,
  ... we would want to keep with semantic versions of docs on release, not dates".
- **The first project to do it** is github.com/billsix/impo (`README.md`, "Release every
  book"; `.github/workflows/release.yml`). Its release `v2026.12.23` published 45 of 46
  book folders. The one failure had nothing to do with the version (its
  `tasks/check-the-first-release-on-github.md`).
- **The second** is github.com/billsix/programmingFromTheGroundUp, through its own
  `tasks/release-by-date.md`.

## The rule

- **Version:** `YYYY.MM.DD` with zeros kept; the tag is `vYYYY.MM.DD`. A second release
  on one day adds `.1`. It sorts correctly as text and as a version, and it is higher
  than any `v0.x` or `v1.x` tag, so GitHub's "latest" stays right.
- **Why:** a reader wants to know how recent a book is, and nothing pins a version of
  it.
- **Which projects:** the product is a document (a book, notes, worksheets) and no
  program depends on it. A library's or program's manual has the version of its
  software: github.com/billsix/geometricalgebra and
  github.com/billsix/Programming3DComputerGraphics.
- **The tag command**, `[HOST]`, after pushing the commit:
  `tag=v$(date +%Y.%m.%d); git tag "$tag" && git push github "$tag"`

## Plan

1. **Here:** a section "Documents: the version is the date" in
   `tasks/reference/versioning-and-changelogs.md`, after "Versioning (SemVer), and the
   pre-1.0 reality", and one or two sentences in `entrypoint/dotfiles/.claude/CLAUDE.md`
   under the same heading.
2. **runCrushInContainer:** the same sentences in
   `client/entrypoint/dotfiles/.config/crush/CLAUDE.md`. It has no copy of
   `versioning-and-changelogs.md`, so the short form must say enough by itself.
3. **dotfiles:** in `.ai-coding-conventions.personal.md`, which of the maintainer's
   projects go by date (impo, programmingFromTheGroundUp) and which do not. The
   maintainer copies that file to the host.
4. Each repository's format gate; one unsigned commit in each; the done-record here.

## Open questions

None.
