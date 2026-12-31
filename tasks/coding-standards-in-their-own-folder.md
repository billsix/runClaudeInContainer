# Move the language coding standards into their own folder

**Status:** in progress (2026-12-31), on branch `coding-standards-in-their-own-folder`;
both questions answered (Decisions, at the end)

**Priority:** 5

**Difficulty:** 4

**Created:** 2026-12-31 (William Emerison Six <billsix@gmail.com>)

**Repos:** runClaudeInContainer (canonical); runCrushInContainer (mirror: its own task
`tasks/coding-standards-in-their-own-folder.md`); github.com/billsix/dotfiles (the
personal overlay cites the standards); every project that cites a standard by path (27
mounted repositories do, listed below).

## BLUF

`tasks/reference/` holds 85 entries, 20 of them `<language>-coding-standard.md`. The
maintainer wants the standards in a folder of their own, the way the per-language check
lists already are (`tasks/reference/coding-standard-checks/`), so the reference folder
is not so crowded (William Emerison Six <billsix@gmail.com>, 2026-12-31). Done means the
20 files are moved with `git mv` in both sandboxes, every reference to one of them
resolves, and a check proves it.

## Context

Read first: `CLAUDE.md` here ("The layered Claude config"),
`tasks/reference/reference-doc-conventions.md`,
`tasks/reference/shell-and-gate-scripts.md` (bulk find-and-fix),
`tasks/reference/task-doc-conventions.md` (ad-hoc scripts), and the shared conventions'
"Never cite an artifact you have not verified exists": when a document moves, what
pointed at it is fixed in the same change.

The 20 files (2026-12-31): `c`, `cpp`, `csharp`, `emacs-lisp`, `go`, `haskell`, `java`,
`javascript`, `kotlin`, `nushell`, `ocaml`, `python`, `racket`, `ruby`, `rust`, `scala`,
`shell`, `swift`, `typescript`, `zig`, each `<name>-coding-standard.md`.

How a session reaches them: the `Makefile` mounts `tasks/reference/` at
`~/.claude/reference/` (`CLAUDE_DOTFILES_MOUNT`), so a subfolder arrives with no change
to the mount. runCrushInContainer mounts its `tasks/reference/` at
`~/.config/crush/reference/` the same way.

Where they are cited, counted with `git grep -E '[a-z-]+-coding-standard\.md'` on
2026-12-31:

- **runClaudeInContainer:** 352 mentions. Files: 65 under `tasks/reference/` (the
  standards cite each other, and the shared tools' docstrings cite them), 23 under
  `tasks/archive/`, 6 open tasks, `CLAUDE.md`, 2 under `entrypoint/dotfiles/` (the
  shared conventions file has 19 lines that do, and the long read-on-demand list),
  `tools/check_lexical_binding_cookie.sh`, and 1 frozen review record.
- **runCrushInContainer:** 305 mentions. Files: 62 under `tasks/reference/`, 13 under
  `tasks/archive/`, 2 open tasks, `CLAUDE.md`, 2 under `client/entrypoint/`, the same
  tool, 1 review record.
- **Other mounted repositories, files that cite a standard:** spimulator 28, hanoi 22,
  geometricalgebra 20, billsEmacsConfigs 20, Programming3DComputerGraphics 18,
  epix-mirror 15, apue 11, smc 10, gltron 7, multivariate-math 6, impo 6, methodfinder
  5, imps 5, smalltalk 4, mathnotebooks 4, dotfiles 4, OpenGLSuperBibleV4Code 4,
  CodeTheClassics 4, whitakers-words 3, sb7code 3, openglredbook4.5 3, McNopperOpenGL 3,
  and one each in texExpToPng, hearnBakerCarithers4thEdition, duckgamevst, baldwin and
  Craft. Repositories that were not mounted (modelviewprojection among them) are not
  counted.

Three kinds of mention, which need different handling:

1. **A path:** `tasks/reference/python-coding-standard.md`,
   `~/.claude/reference/python-coding-standard.md`, `~/.config/crush/reference/…`, or a
   GitHub URL. Breaks when the file moves.
2. **A bare file name** in prose: "`c-coding-standard.md`, "Dispatch"". Still names the
   file correctly if the file keeps its name (decision 1: it does).
3. **A pattern:** `~/.claude/reference/<language>-coding-standard.md` in the shared
   conventions file's list of thirteen more languages.

Related open tasks to reconcile when this is done:
`tasks/path-scoped-rules-for-coding-standards.md` (its rule files point at the
standards), `tasks/check-documents-shared-with-runcrush.md` (its comparison must go into
subfolders), `tasks/coding-standard-checkers-in-python.md`,
`tasks/harvest-epix-mirror-batch-lessons-into-coding-standards.md`,
`tasks/tools-layout-commands-and-shared-sources.md`.

## Plan

01. **Discover, and save the worklist.**
    `tasks/adhoc/coding-standards-in-their-own-folder/discover.sh` runs the `git grep`
    above in a named repository and writes the hits under `data/`. Classify each hit as
    a path, a bare name or a pattern.
02. **Move:** `git mv tasks/reference/<name>-coding-standard.md` to the new folder, all
    20 in one commit with nothing else in it, so `git log --follow` and blame stay
    clean.
03. **Rewrite the references in this repository** with an idempotent script in the same
    ad-hoc folder (run twice; the second run changes nothing): paths get the folder
    inserted, patterns likewise, bare names are left or changed by decision 1: left as
    they are. Matching is on content, not on the saved line numbers.
04. **The shared conventions file** (`entrypoint/dotfiles/.claude/CLAUDE.md`): the
    section "The shared coding standards live in reference docs", the read-on-demand
    list, and the pattern line. Read the result through once by eye; this file is loaded
    every session.
05. **The shared tools** whose docstrings cite a standard (`check_local_annotations.py`,
    `c_dispatch_check.py`, `c_designated_init_check.py`, `add_trailing_commas.py`,
    `nest_one_caller.py`, `survey_names_and_scope.py`): a changed docstring makes every
    vendored copy in the fleet differ from the canonical. Re-copy them (`CLAUDE.md`,
    "Where the vendored copies are") in the per-repository step below.
06. **A link check,** kept as a tool: for every tracked Markdown file, each
    `tasks/reference/…` or `~/.claude/reference/…` path it names exists. Run it before
    and after; the before run shows what was already broken, so the move is not blamed
    for it. Propose it as a `make format` step; do not wire it in without the
    maintainer's word.
07. **Mirror** in runCrushInContainer (its own task; same folder name, same script).
08. **The personal overlay** in github.com/billsix/dotfiles, and its example file here
    (`entrypoint/dotfiles/.claude/ai-coding-conventions.personal.example.md`).
09. **The other repositories,** one branch each named for this task, one commit each:
    their `CLAUDE.md`, reference documents and open tasks that cite a standard by path,
    plus the re-copied shared tools. Skip a repository whose remotes are all
    third-party. McNopperOpenGL, openglredbook4.5 and sb7code are upstream projects the
    maintainer does not sweep: list their hits and leave them unless he says otherwise.
10. **Gates:** `make format` here and in runCrushInContainer; the link check; a new
    session started in each sandbox, asked to open one standard by its new path.

## Decisions

Both were the agent's recommendation, accepted by the maintainer (William Emerison Six
<billsix@gmail.com>, 2026-12-31).

1. **Each file keeps its name inside the new folder:**
   `tasks/reference/coding-standards/python-coding-standard.md`, not `python.md`. Every
   bare mention ("see `python-coding-standard.md`") stays correct and the same string
   still greps everywhere; the short name would turn all 352 + 305 mentions, and every
   other repository's, into edits, and would be ambiguous with
   `coding-standard-checks/python.md`.
2. **References inside `tasks/archive/` are rewritten to the new paths,** by the same
   script (36 files across the two sandboxes, more in the other repositories): an
   archived record's paths are meant to resolve. The frozen review records under
   `tasks/review/` are never edited and keep the old path.
