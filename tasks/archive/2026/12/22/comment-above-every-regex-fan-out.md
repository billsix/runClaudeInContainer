# Fan out "a comment above every regular expression" to every project

**Completed:** 2026-12-22 (go-ahead: William Emerison Six <billsix@gmail.com>,
2026-12-22, away batch)

**Follows:** `tasks/archive/2026/12/21/comment-above-every-regex.md` (this repository)
and its mirror in github.com/billsix/runCrushInContainer.

## Outcome

Each of the maintainer's own repositories mounted under `/mnt/sda1` that had a regular
expression of its own got a plain-words comment above each uncommented one, under the
rule in `tasks/reference/code-style-conventions.md` ("A regular expression gets a
comment above it"). Each such repository has a branch `regex-comments-2026-12-22` off
its main branch with three unsigned commits: the task-add, the work (comments, the
discovery script and its site list, the done-record) and the archive move, which also
removed the one-shot `tasks/adhoc/comment-above-every-regex/`. Each repository's own
done-record, `tasks/archive/2026/12/22/comment-above-every-regex.md`, lists what was
commented, what was already commented, and the gates run. The branches are unmerged and
unpushed.

The work ran in a `git worktree` per repository, so no checkout under `/mnt/sda1` was
switched; the worktrees were removed and only the branches remain.

## Per repository

"Sites" is what `discover.sh` found in the repository's own code (it includes
already-commented patterns and false positives); "comments" is the number of comment
blocks added.

| Repository | Sites | Comments | Notes |
| -- | -- | -- | -- |
| CodeTheClassics | 1 | 1 |  |
| duckgamevst | 1 | 1 |  |
| graphicalcontainer | 1 | 1 |  |
| methodfinder | 1 | 1 |  |
| multivariate-math | 1 | 1 |  |
| programmingFromTheGroundUp | 1 | 1 | `upstreamSource/` excluded |
| texExpToPng | 1 | 1 |  |
| dotfiles | 1 | 2 |  |
| gltron | 5 | 4 | shellcheck SC2164 already on `master` |
| essentialsOfProgrammingLanguages2ndEdition | 4 | 1 | branch off `main`; three Scheme `~s` false positives |
| apue | 8 | 5 |  |
| billsEmacsConfigs | 20 | 20 | mostly `Makefile` help targets |
| Craft | 18 | 12 | `server.py` is Python 2 (fails `py_compile` on `master` too); `ruff format` diff in `gfx_seam.py` already on `master` |
| OpenGLSuperBibleV4Code | 10 | 6 | 80-column limit |
| Programming3DComputerGraphics | 9 | 7 | `ci_local.py` re-copied; `ruff format` diffs at 80 columns in `inlinetex.py` and `ci_local.py` already on `master` |
| epix-mirror | 11 | 11 |  |
| hanoi | 8 | 7 | five `Makefile`s, the Android one included; `ci_local.py` re-copied |
| geometricalgebra | 27 | 18 | `ci_local.py` merged by hand (see below) |
| spimulator | 34 | 18 | `ci_local.py` re-copied; `ruff format` diffs in two `tools/` files already on `master` |
| smc | 32 | 21 | committed although smc's `CLAUDE.md` says commits are the maintainer's (signed); noted in its done-record |
| imps | 139 | 84 | own tooling, sub-project `Makefile`s, `tasks/adhoc/` scripts |
| impo | 174 | 54 | the help comment went into `tools/book-template/Makefile` and `tools/fill-book-folders.py` carried it to the 45 book `Makefile`s; `ci_local.py` re-copied |
| smalltalk | 162 | 1 | over the size limit: only the `Makefile` help target; the rest is the proposed `tasks/comment-above-every-regex-remaining.md` in smalltalk |

**No own regular expressions, so no branch:** billsNotes (notes; an `.org` snippet and a
`=~` false positive), differentialEquationsTrench (TeX `~=~` false positives),
hearnBakerCarithers4thEdition, mathnotebooks.

**Not swept, by decision:** this repository and runCrushInContainer (done 2026-12-21),
the upstream projects McNopperOpenGL, openglredbook4.5 and sb7code, the upstream-only
checkouts (osbooks-algebra-1, galgebra, baldwin), whitakers-words (a rebase was in
progress there) and buildLineageOS.

## Gates

Comments cannot change behaviour, so syntax and format checks stood in for builds: on
each changed file, `python3 -m py_compile`, `ruff format --check` and `ruff check`
(findings compared with `master`), `bash -n` and shellcheck (counts compared with
`master`), `make help` for each changed `Makefile`, and an Emacs batch load for changed
Emacs Lisp. No image was built and no game or book was rebuilt. A check over every
branch found no comment placed after a line ending in `\`.

## Shared `ci_local.py`

The canonical `tasks/reference/ci_local.py` had one comment line at column 89, which
fails E501 in geometricalgebra (88 columns). That line was rewrapped here, and that
version was copied into Programming3DComputerGraphics, hanoi, impo and spimulator.
geometricalgebra's copy carried three local trailing-comma rewraps, so its copy is the
canonical plus those three. runCrushInContainer's two copies
(`tasks/reference/ci_local.py` and
`client/entrypoint/dotfiles/.config/crush/reference/ci_local.py`) were re-copied on its
branch `regex-comments-2026-12-22`.

## What discovery covers

`discover.sh` looks for extended and Perl-style patterns: Python `re.*`, `grep -E/-P`
and `--extended-regexp`, `sed -E/-r`, `=~`, the Emacs Lisp matchers, Rust, C++, C
`regcomp` and JavaScript constructors and literals, plus Smalltalk regex selectors in
smalltalk. A plain basic-regex `grep` or `sed` is not found, as in the 2026-12-21 pass.
The `Makefile` help targets of this repository and runCrushInContainer, which that pass
missed, got the same comment as the fleet's (this branch, and runCrushInContainer's
`regex-comments-2026-12-22`).
