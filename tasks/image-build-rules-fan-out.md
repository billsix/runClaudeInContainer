# Fan out the two image rules to the other projects

**Status:** proposed, not to be started until the maintainer says so

**Priority:** 6

**Difficulty:** 4

**Created:** 2027-01-02 (William Emerison Six <billsix@gmail.com>)

**Depends on:** `tasks/archive/2027/01/02/shell-and-launchers-never-build-the-image.md`
and `tasks/archive/2027/01/02/no-cache-option-for-image-builds.md`, which settled the
rules and their wording (both done).

## BLUF

Each other project's Makefile gets both rules in one edit: `shell` never builds the
image, and `NO_CACHE=1` builds without the cache, **off by default**. One task covers
both because they change the same files, and each project is then edited, checked and
merged once.

## Context (counted 2027-01-02, in /mnt/sda1)

- **113 Makefiles outside the sandboxes build an image.** 74 have `shell: image`.

| Project | Makefiles with `shell: image` |
| -- | -- |
| impo | 53, nearly all written from `tools/book-template/Makefile` |
| imps | 11 |
| CodeTheClassics, OpenGLSuperBibleV4Code, apue, buildLineageOS, essentialsOfProgrammingLanguages2ndEdition, graphicalcontainer, hanoi, smalltalk, smc, whitakers-words | 1 each |

- **Four more build through `format`:** `shell: format` and `format: image`, in
  programmingFromTheGroundUp, spimulator, spimulator/pgu and texExpToPng. Their shell
  also reformats the source first. Look at each.
- **Left alone:** McNopperOpenGL, openglredbook4.5 and sb7code, which are upstream
  projects.
- **Ask first:** billsEmacsConfigs, 20 Makefiles with `shell: format`. The maintainer
  was undoing work there on 2027-01-02.

## Plan

1. One small project first, and the maintainer looks at it.
2. impo: change the template, then the books from it by script.
3. The rest, one branch for each project. Update its copy of `ci_local.py` in the same
   branch.

**Check, for each Makefile:** `make -n shell` prints no `build`;
`make -n image NO_CACHE=1` prints `--no-cache`, and `make -n image` does not.

## Decisions

- **`make test`, `make docs` and the others keep building the image first** (William
  Emerison Six <billsix@gmail.com>, 2027-01-02). GitHub starts every job with no image.
  Only `shell` and launcher scripts change.

## Open questions

1. Should billsEmacsConfigs be included? Recommended: no, until the maintainer's changes
   there are finished.
