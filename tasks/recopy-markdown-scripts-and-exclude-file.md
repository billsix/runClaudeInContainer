# Re-copy the shared Markdown scripts and move each repo's excludes to `.mdformat-exclude`

**Status:** proposed — needs go-ahead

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
