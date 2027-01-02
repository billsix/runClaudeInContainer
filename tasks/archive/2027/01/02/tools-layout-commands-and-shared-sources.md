# The shared tools have a directory of their own

**Status:** done 2027-01-02

The twelve programs that every project shares were among the documents in
`tasks/reference/`, because that was the directory the sandbox mounted. They are now in
`shared-tools/` in both sandbox repositories, mounted at `~/.claude/shared-tools/` and
`~/.config/crush/shared-tools/`. `shared-tools/README.md` says how they are used and how
to add one.

## Decisions

William Emerison Six <billsix@gmail.com>, 2027-01-02:

1. **The directory is `shared-tools/`**, flat, at the top of the repository. Not
   considered further: `shared/` (does not say what is shared), `tools/shared/` (mixes
   the repository's own tools with everyone's), one subdirectory for each kind (a tool
   that changes kind would move), `toolbox/`.
2. **The kind is a line in the tool's banner**, `# Use:`: copied into projects, or run
   in place. Where the copies are is printed by a program. The list that `CLAUDE.md`
   kept by hand had left out four of them.
3. **The two sandboxes moved at once; a project's copy is replaced when its tool next
   changes.** The banner names the canonical repository and file, without a directory,
   so a later move touches no project.
4. **A written rule and a check** keep new programs out of `tasks/reference/`. Seven had
   been put there after this task first said, in November 2026, that it was the wrong
   place.
5. `tasks/sandbox-commands-in-tools-bin.md` was closed in favor of this task. It would
   have put `review_status.py` alone on the `PATH`.

## Milestones

1. **The tools are in `shared-tools/` and everything that names them says so.** Commit:
   8a08727a. Each tool's code is unchanged; only its banner differs, and one usage line
   in `nest_one_caller.py`.
2. **The format gate fails on a program in `tasks/reference/`, and one command lists
   every copy.** Commit: aa7fd5f4. Both faults were made on purpose and reported.
3. This record.

## What the first listing showed

23 copies in 13 projects. 17 have the same code under the older banner. Six have
different code: `check_local_annotations.py` in McNopperOpenGL, OpenGLSuperBibleV4Code,
openglredbook4.5, Programming3DComputerGraphics and sb7code, and `ci_local.py` in
whitakers-words. Nobody has looked at why.

## Not checked

A sandbox started with the new mount. Until the next `make shell`, a running sandbox has
no `~/.claude/shared-tools/`, and `/review-status` and `/source-coverage` do not work in
it. `make -n shell` shows the mount, and both programs ran from another repository's
root by their path in the checkout.
