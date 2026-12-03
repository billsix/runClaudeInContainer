# clangd and compile_commands.json in the container template

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>) — **done**
2026-12-03.

**Depended on:** github.com/billsix/spimulator
`tasks/archive/2026/12/03/clangd-compile-commands-path-mismatch.md` (the diagnosis and
the fix chosen there).

## What changed and why

The maintainer saw go-to-definition fail in spimulator's Emacs. The cause was a
`compile_commands.json` generated under another mount path (the sandbox's
`/mnt/sda1/<repo>` against the container's `/<repo>`), plus a repo bind-mount that hid
the image's own build dir. spimulator chose a committed `.clangd` naming the build dir,
plus a `shell.sh` that reconfigures the build dir when its recorded source differs from
the mount. That is now the rule for every C/C++ project whose container ships clangd:
`tasks/reference/emacs-container-contract.md` ("clangd finds the compile database
through a committed `.clangd`…", with what the fleet sweep added). It is byte-identical
in github.com/billsix/runCrushInContainer and summarized in github.com/billsix/dotfiles
`.ai-coding-conventions.personal.template.md`.

## What was done

Discovery covered the repos with a Pi-box or github.com/billsix remote and a root or
per-subproject `meson.build`/`CMakeLists.txt`, skipping vendored trees. Each repo below
was checked with `clangd --check=<a source file>` in its own container: the database
line, and no "file not found". Commits are on branch `overnight-2026-12-03` in each
repo.

- **Applied:**

  - github.com/billsix/towersofhanoi `cpp/`: CMake `build`.
  - github.com/billsix/Craft: Meson `builddir`.
  - github.com/billsix/gltron-mirror: CMake `bld`. Its `shell.sh` ended in a bare
    `exec bash`, which dropped `make shell-exec`'s payload; fixed.
  - github.com/billsix/OpenGLSuperbibleV4Code: `build/cmake-ctr`, with the default
    generator the existing tree used.
  - duckgamevst: `port/.build`, reconfigured in place so the fetched JUCE build
    survives; `build.sh` now exports.
  - smalltalk: `build-meson`, which was already configured; clangd just never looked
    there.
  - github.com/billsix/smc: `/opt/smc-build`, named absolutely; `build.sh` exports. Its
    image was rebuilt (it was two months old, with no cmake).

  duckgamevst and smalltalk copy `shell.sh` into the image, so their block takes effect
  at the next `make image`; the `.clangd` works now.

- **Already worked, unchanged:** apue and epix-mirror (both load `build/`), and
  github.com/billsix/tex-expression-to-png (the image's root symlink, with selected-file
  mounts). billsEmacsConfigs `c/` and `cpp/` use the tex-expression-to-png layout.

- **Not applicable:** github.com/billsix/OpenGL (McNopperOpenGL), openglredbook4.5 and
  github.com/billsix/sb7code ship no clangd in their containers. Edits were made and
  their images built before that was noticed; the edits were reverted uncommitted.
  hearnBakerCarithers4thEdition has no container Makefile.

- The per-repo block came from a one-shot generator (`block.py insert`, idempotent),
  removed at archive. A CMake build dir is reconfigured in place when it has no
  database, and wiped only on a source mismatch.

## Verification

All the applied repos load their database with no missing header. clangd's "N errors"
totals are its refactoring self-tests, apart from one macro-generated type in
smalltalk's `libgst`. Cross-file go-to-definition in an interactive Emacs was not
exercised; that needs a display session.
