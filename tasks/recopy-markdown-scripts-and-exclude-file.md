# Re-copy the shared Markdown scripts and move each repo's excludes to `.mdformat-exclude`

**Status:** in progress (go-ahead 2026-12-16)

**Priority:** 5

**Difficulty:** 3

**Created:** 2026-12-16 (William Emerison Six <billsix@gmail.com>)

## BLUF

`entrypoint/install-mdformat.sh` and `entrypoint/format-markdown.sh` changed on
2026-12-16 so the Markdown gate runs on an EL9 image (Python 3.11): the venv is made
from `$PYTHON`, a broken mdformat stops the gate with a clear message, and the excluded
paths move from `.mdformat.toml`'s `exclude` key (which mdformat refuses below Python
3.13) to a root `.mdformat-exclude`. Five repositories have the new copies; this task
brings the other eighteen up to date. Done means every copy is byte-identical to the
canonical and every repository's excludes are in `.mdformat-exclude`.

## Context

- **Why:** github.com/billsix/runCrushInContainer
  `tasks/archive/2026/12/16/markdown-format-drift-on-the-mirrored-network.md`, and
  `tasks/reference/soft-line-length.md` ("Why the mirrored network's sweep formatted
  differently").
- **Already current:** this repository, runCrushInContainer, and (scripts only, their
  `exclude` key left in place) billsEmacsConfigs, dotfiles and imps. On Fedora's Python
  3.15 an `exclude` key still works, and the new `format-markdown.sh` without a
  `.mdformat-exclude` behaves as before, so nothing is broken in the meantime; only an
  EL9 image cannot format those repositories.
- **To update (2026-12-16):** Craft, OpenGL, OpenGLSuperBibleV4Code,
  Programming3DComputerGraphics, apue, buildLineage, epix-mirror, geometricalgebra,
  gltron, hanoi, methodfinder, smalltalk, smc, spimulator, texExpToPng and
  whitakers-words (`entrypoint/`), mathnotebooks (`tools/`) and impo
  (`openstax/tooling/entrypoint/`). Re-list with
  `cmp <repo>/<dir>/format-markdown.sh runClaudeInContainer/entrypoint/format-markdown.sh`
  over each mounted repository.
- **Per repository, the excludes differ** (OpenGL, epix-mirror, smc, spimulator and
  whitakers-words add upstream-owned Markdown; whitakers-words carries a comment naming
  the upstream). Each moves as written, comment included.

## Plan

1. Per repository, one branch: copy both scripts (check mode 100755), write
   `.mdformat-exclude` from its `exclude` list, delete the key, and update the comment
   at the top of `.mdformat.toml` as this repository's says.
2. Run the repository's format gate; it must change no Markdown file (the same files
   excluded as before).
3. billsEmacsConfigs, dotfiles and imps: move their excludes the same way.

## Decisions

Go-ahead from William Emerison Six <billsix@gmail.com>, 2026-12-16; the choices below
were made by the agent at his direction, for him to review here.

1. **One branch per repository, `mdformat-exclude-file`, made in a separate git
   worktree.** apue and texExpToPng have an unresolved conflict in the maintainer's
   checkout and smalltalk an uncommitted edit; a worktree leaves all three checkouts
   untouched, and every repository gets the same handling. OpenGL branches from
   `python`, the branch it is on; the rest from `master`.
2. **The excludes move unchanged, in order, comments kept.** git's `:(exclude,glob)`
   pathspec and mdformat's `full_match` both anchor a pattern at the repository root,
   and `**` crosses directories in both, so the same strings exclude the same files.
   Checked per repository by comparing the two file lists, not assumed.
3. **The `.mdformat.toml` comment gains the canonical sentence about
   `.mdformat-exclude`**, and its first line names the script where the repository keeps
   it (`tools/` in billsEmacsConfigs, dotfiles, imps and mathnotebooks;
   `openstax/tooling/entrypoint/` in impo).
4. **dotfiles' personal template is updated in the same branch:** its file tree and its
   Markdown rule name `.mdformat-exclude` as the place for upstream-authored Markdown.
5. **No Dockerfile changes in the other repositories.** Their images are Fedora;
   `PYTHON` matters only on an EL9 base, which only runCrushInContainer has.
6. **The conversion is a script** under
   `tasks/adhoc/recopy-markdown-scripts-and-exclude-file/`, idempotent, removed at
   archive.
