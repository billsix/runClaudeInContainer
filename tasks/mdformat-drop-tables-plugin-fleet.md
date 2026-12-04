# Drop mdformat-tables from every project's mdformat pins

**Status:** ready — starts when spimulator CI passes

**Priority:** 2

**Difficulty:** 2

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

## BLUF

Every project that formats its Markdown pins both mdformat-gfm 1.0.0 and mdformat-tables
1.0.0. Both register a `tables` plugin, and which one mdformat loads depends on the
build host's filesystem, so `check-format` CI fails on padded tables while the same
build passes locally. Done means each project's `mdformat-requirements.txt` is
byte-identical to the canonical copy (which no longer pins mdformat-tables), its image
is rebuilt, `make check-format` (or `make format`) is clean, and `make ci-local` passes
where the project has it.

## Context

- The cause, the proof and the fix: `tasks/reference/soft-line-length.md`, "One `tables`
  plugin: mdformat-gfm's, never mdformat-tables". `check-format` failed on GitHub for
  spimulator, hanoi (github.com/billsix/towersofhanoi), geometricalgebra and
  Programming3DComputerGraphics. A scratch venv with the old pins and mdformat-tables
  forced to load reports 73, 15, 64 and 57 files to change in those repos; with gfm's
  plugin loaded, 0.
- Why `ci-local` passed anyway: `tasks/reference/git-workflow-conventions.md`, "A pass
  is evidence, not proof".
- The canonical file is `entrypoint/mdformat-requirements.txt` in this repo. The
  maintainer chose removing the ambiguity over shipping a built image (William Emerison
  Six <billsix@gmail.com>, 2026-12-04).
- Already done (2026-12-04, staged or committed by the maintainer): this repo's
  canonical copy and docs; github.com/billsix/runCrushInContainer
  `client/entrypoint/mdformat-requirements.txt` and both `soft-line-length.md` copies;
  github.com/billsix/dotfiles `tools/mdformat-requirements.txt`; spimulator (branch
  `fix-mdformat-tables-plugin-clash`).

## The projects (local checkout, path of the copy)

With CI (fix first, they are red on GitHub):

- hanoi `entrypoint/mdformat-requirements.txt`
- geometricalgebra `entrypoint/mdformat-requirements.txt`
- Programming3DComputerGraphics `entrypoint/mdformat-requirements.txt`
- impo `openstax/tooling/entrypoint/mdformat-requirements.txt`
- whitakers-words `tools/mdformat-requirements.txt`
- McNopperOpenGL `entrypoint/mdformat-requirements.txt` (its CI is upstream's CMake
  matrix; see Decisions)

Without CI: CodeTheClassics, Craft, OpenGLSuperBibleV4Code, apue, buildLineageOS,
duckgamevst, epix-mirror, essentialsOfProgrammingLanguages2ndEdition, gltron,
graphicalcontainer, methodfinder, multivariate-math, smalltalk, smc, texExpToPng,
openglredbook4.5, sb7code (`entrypoint/`); billsEmacsConfigs,
hearnBakerCarithers4thEdition, mathnotebooks (`tools/`).

Found with: for each repo, `git ls-files | grep 'mdformat-requirements.txt$'` and a grep
for `mdformat-tables`; no repo installs it any other way.

## Method, per project

1. Branch off the current branch; copy the canonical file over the project's copy (`cp`,
   then `cmp`).
2. `make image` (nested, one build at a time: parallel builds corrupt the shared dnf
   cache), then check the image has one plugin:
   `make shell-exec CMD='grep -h ^tables /opt/mdformat/lib/python3*/site-packages/*.dist-info/entry_points.txt'`.
3. The format gate on the committed tree: it must rewrite nothing (gfm's plugin is what
   formatted every file so far).
4. `make ci-local` where the project has it; commit unsigned; list the branch in the
   merge request.

## Decisions

- openglredbook4.5, sb7code and McNopperOpenGL get the fix too: they are upstream
  projects (not formatted with the fleet clang-format, 2026-12-03), but each already
  carries the mdformat files from the 2026-12-02 rollout, and the fix only removes a
  package (William Emerison Six <billsix@gmail.com>, 2026-12-04).
- Start once spimulator's `check-format` passes on GitHub with the fix (the only proof
  the runner agrees); branches and unsigned commits in every repo, then a merge-and-push
  list (William Emerison Six <billsix@gmail.com>, 2026-12-04).
