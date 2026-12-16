# Re-copy the shared Markdown scripts and move each repo's excludes to `.mdformat-exclude`

**Status:** done 2026-12-16

**Created:** 2026-12-16 (William Emerison Six <billsix@gmail.com>)

## Summary

`entrypoint/install-mdformat.sh` and `entrypoint/format-markdown.sh` changed on
2026-12-16 so the Markdown gate runs on an EL9 image (Python 3.11), and the excluded
paths moved from `.mdformat.toml`'s `exclude` key, which mdformat refuses below Python
3.13, to a root `.mdformat-exclude`. Why: github.com/billsix/runCrushInContainer
`tasks/archive/2026/12/16/markdown-format-drift-on-the-mirrored-network.md` and
`tasks/reference/soft-line-length.md`. This task brought 21 other repositories up to
date, each on a branch `mdformat-exclude-file`, committed unsigned for the maintainer to
merge.

## Decisions

Go-ahead from William Emerison Six <billsix@gmail.com>, 2026-12-16; the agent made these
choices at his direction.

1. **One branch per repository, `mdformat-exclude-file`, made in a separate git
   worktree** (removed afterwards; the branches stay). apue and texExpToPng had an
   unresolved conflict in the maintainer's checkout and smalltalk an uncommitted edit;
   the worktrees left all three untouched. OpenGL branched from `python`, the branch it
   was on; the rest from `master`.
2. **The excludes moved unchanged, in order, comments kept.** git's `:(exclude,glob)`
   pathspec and mdformat's `full_match` both anchor a pattern at the repository root,
   and `**` crosses directories in both.
3. **The `.mdformat.toml` comment gained the canonical sentence about
   `.mdformat-exclude`**, and names the script where each repository keeps it.
4. **dotfiles' personal template names `.mdformat-exclude`** as the place for
   upstream-authored Markdown.
5. **No Dockerfile changes**: the other repositories' images are Fedora; `PYTHON`
   matters only on an EL9 base.
6. **The conversion was a script**,
   `tasks/adhoc/recopy-markdown-scripts-and-exclude-file/convert.py` (idempotent: a
   second run changed nothing), removed in the archive commit.

## What was done

| Repository | Script directory | Commit |
| -- | -- | -- |
| Craft | `entrypoint/` | e295785d |
| OpenGL (from `python`) | `entrypoint/` | 1c42da4 |
| OpenGLSuperBibleV4Code | `entrypoint/` | 347a660 |
| Programming3DComputerGraphics | `entrypoint/` | 96bc7419 |
| apue | `entrypoint/` | 111c60e |
| buildLineage | `entrypoint/` | 276e2d4 |
| epix-mirror | `entrypoint/` | 068692f |
| geometricalgebra | `entrypoint/` | accf4245 |
| gltron | `entrypoint/` | d5e28ff7 |
| hanoi | `entrypoint/` | e7e7da7 |
| methodfinder | `entrypoint/` | 828e4fa |
| smalltalk | `entrypoint/` | bc642529 |
| smc | `entrypoint/` | 91119212 |
| spimulator | `entrypoint/` | b50e15d6 |
| texExpToPng | `entrypoint/` | ef74dea |
| whitakers-words | `entrypoint/` | 740b096 |
| mathnotebooks | `tools/` | b31ccb2 |
| impo | `openstax/tooling/entrypoint/` | 50131a5f |
| billsEmacsConfigs (excludes only) | `tools/` | c78b0ab |
| dotfiles (excludes and template) | `tools/` | 984e637 |
| imps (excludes only) | `tools/` | fbd97af5 |

impo's `.mdformat.toml` comment was reflowed by hand to 88 columns.

## Verification

- **Same files excluded:** in every repository, the files mdformat's `full_match` with
  the old `exclude` list skipped were the same set git's pathspec skips with the new
  `.mdformat-exclude` (for example Craft 45 formatted / 949 excluded, OpenGL 14/4,
  billsEmacsConfigs 56/40).
- **Markdown gate:** run in each worktree with the pinned mdformat; it rewrote nothing,
  except OpenGL's and smalltalk's `tasks/remove-tty-flag-from-batch-make-targets.md`,
  committed unformatted before this task. OpenGL got a separate commit formatting it
  (`408fab0`). smalltalk was left alone because the maintainer has an uncommitted edit
  to that file, so its Markdown gate stays red until that file is formatted.
- **CI format jobs, fresh images (`tools/ci_local.py --only`):** PASS in
  Programming3DComputerGraphics (`format`), geometricalgebra (`format`), hanoi
  (`markdown-check-format`), spimulator (`format`), whitakers-words (`format`) and impo
  (`markdown-check-format`). The other repositories have no CI format job.
- **Disk incident:** the first CI run was stopped when about 16 parallel image builds
  (this run plus the billsEmacsConfigs language examples) filled the container store to
  9 MB free. The checks were rerun one at a time afterwards.
