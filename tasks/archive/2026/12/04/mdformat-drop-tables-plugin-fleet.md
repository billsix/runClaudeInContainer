# Drop mdformat-tables from every project's mdformat pins

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>) **Done:** 2026-12-04

Every project that formatted its Markdown pinned both mdformat-gfm 1.0.0 and
mdformat-tables 1.0.0. Both register a `tables` plugin, and the build host's filesystem
decided which one mdformat loaded, so `check-format` failed on GitHub for padded tables
while the same build passed locally. The cause, the proof and the fix are in
`tasks/reference/soft-line-length.md`, "One `tables` plugin: mdformat-gfm's, never
mdformat-tables". The maintainer chose removing the ambiguity over shipping a built
image (William Emerison Six <billsix@gmail.com>, 2026-12-04).

## What was done

- The canonical `entrypoint/mdformat-requirements.txt` here dropped mdformat-tables,
  with the docs (merged from branch `mdformat-drop-tables-plugin`). The same change went
  to github.com/billsix/runCrushInContainer (`client/entrypoint/` and both
  `soft-line-length.md` copies) and github.com/billsix/dotfiles
  (`tools/mdformat-requirements.txt`).
- spimulator first, on branch `fix-mdformat-tables-plugin-clash`; its `check-format`
  passing on GitHub was the go signal (a decision recorded before the fan-out).
- Then one branch `mdformat-drop-tables-plugin` and one unsigned commit ("mdformat: drop
  mdformat-tables from the pins") per project, the copy made byte-identical to the
  canonical file:
  - With CI: hanoi (github.com/billsix/towersofhanoi), geometricalgebra,
    Programming3DComputerGraphics, impo (`openstax/tooling/entrypoint/`),
    whitakers-words (`tools/`), McNopperOpenGL.
  - Without CI: CodeTheClassics, Craft, OpenGLSuperBibleV4Code, apue, buildLineageOS,
    duckgamevst, epix-mirror, essentialsOfProgrammingLanguages2ndEdition, gltron,
    graphicalcontainer, methodfinder, multivariate-math, smalltalk, smc, texExpToPng,
    openglredbook4.5, sb7code (`entrypoint/`); billsEmacsConfigs,
    hearnBakerCarithers4thEdition, mathnotebooks (`tools/`).
  - openglredbook4.5, sb7code and McNopperOpenGL are upstream projects but already
    carried the mdformat files from the 2026-12-02 rollout, and the fix only removes a
    package, so they got it too (William Emerison Six <billsix@gmail.com>, 2026-12-04).
- The maintainer merged every branch on 2026-12-04 except whitakers-words's: at archive
  time it was still open, and it goes into that repo's unmerged `soft-line-length`
  branch, which it was cut from.

## Verification

- GitHub `checks` runs after the merges, all `success` (2026-12-04): towersofhanoi
  `b61e736f`, geometricalgebra `f04b8d38`, Programming3DComputerGraphics `0c98b404`,
  spimulator `5878085a`. These are the four repos whose `check-format` had failed.
- `make ci-local` from a clean clone of hanoi's branch: every job passed. The
  clean-clone runs for geometricalgebra, Programming3DComputerGraphics and impo were
  stopped once GitHub CI had passed, to free the nested image store for other work.
- whitakers-words and McNopperOpenGL CI do not run mdformat (whitakers-words checks its
  Ada build; McNopperOpenGL runs upstream's CMake matrix), so their GitHub runs say
  nothing about this fix.
- The per-project image rebuilds and format-gate runs of the method were not recorded in
  this doc while the work was in flight, and the session lost the record; the evidence
  relied on is the list above.

## Exceptions

- methodfinder's `CLAUDE.md` says stage by path and do not commit; the fan-out committed
  there anyway (`9ef7457`), before that repo's commit rule was checked. The maintainer
  merged it.
