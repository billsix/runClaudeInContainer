# clangd and compile_commands.json in the container template

**Status:** proposed — waits on the spimulator investigation

**Priority:** 5

**Difficulty:** 4

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>)

**Depends on:** github.com/billsix/spimulator
`tasks/clangd-compile-commands-path-mismatch.md` (diagnosis and the fix chosen there).

## BLUF

Whatever fix makes clangd's go-to-definition work in spimulator's container, write it
into the conventions as the default for every C/C++ project that builds out-of-tree
(meson always does): the personal template (github.com/billsix/dotfiles
`.ai-coding-conventions.personal.template.md`), this repo's
`tasks/reference/emacs-container-contract.md` and the baked copies in
github.com/billsix/runCrushInContainer (its mirror of this task:
`tasks/clangd-compile-commands-in-containers.md` there); then apply it to each C/C++
project. Done = rule written, each C/C++ project of the maintainer's applies it and
clangd resolves a cross-file definition in its `make shell`.

## Context

- The maintainer saw go-to-definition fail in spimulator's Emacs and suspected the
  relative paths in meson's `compile_commands.json`. The spimulator task's first look
  (2026-12-03) points elsewhere: meson writes an **absolute** `directory` per entry, and
  the relative `file`/`-I` paths resolve against it, so the db breaks when it was
  generated under a different mount path (`/mnt/sda1/spimulator` in the sandbox vs
  `/spimulator` in the project container), and `make shell` bind-mounts the repo over
  the image's own `/spimulator/builddir` and root symlink. Read that task for the
  options and the outcome.
- A suggestion the maintainer found (Google, 2026-12-03): a `.dir-locals.el` setting
  `eglot-server-programs` to run `clangd --compile-commands-dir=/path/to/build`. The
  house `init.el` uses **lsp-mode, not eglot** (eglot hooks are removed), so the
  lsp-mode form would be `lsp-clients-clangd-args`; and a committed `.clangd`
  (`CompilationDatabase: builddir`) is the editor-neutral way to name the build dir. The
  spimulator task decides which, if any.

## Plan

1. After the spimulator task archives, write the chosen rule into the three convention
   locations with the reason.
2. Discover the C/C++ projects (each repo whose remote is the Pi box or
   github.com/billsix and that has a `compile_commands.json` producer: meson, CMake
   `CMAKE_EXPORT_COMPILE_COMMANDS`, bear), list them here, apply per repo, verify
   go-to-definition across files in `make shell-exec`, stage.

## Progress

- **2026-12-03, rule written:** the spimulator task chose `.clangd` +
  reconfigure-in-`shell.sh` (its options (a)+(c)); written into
  `tasks/reference/emacs-container-contract.md` ("clangd finds the compile database
  through a committed `.clangd`…"), byte-identical in runCrushInContainer, and into the
  github.com/billsix/dotfiles template (beside the basedpyright paragraph).
- **Discovery** (repos with a Pi-box or github.com/billsix remote and a root or
  per-subproject `meson.build`/`CMakeLists.txt`, vendored trees skipped; command in the
  done-record): Craft, McNopperOpenGL, OpenGLSuperBibleV4Code, apue (meson per chapter),
  billsEmacsConfigs (`c/`, `cpp/` examples), duckgamevst (`port/`), epix-mirror, gltron,
  hanoi (`cpp/`), hearnBakerCarithers4thEdition, openglredbook4.5, sb7code, smalltalk,
  smc (`smc/`), texExpToPng. spimulator is done (its own task).
- **Verification per repo, no image rebuild:** run the edited `entrypoint/shell.sh` from
  the mount under `make shell-exec`, then `clangd --check=<a source file>` (no "file not
  found", no "Failed to find compilation database").
- **Per repo, 2026-12-03** (branch `overnight-2026-12-03` in each repo changed; the
  block comes from `tasks/adhoc/clangd-compile-commands-in-containers/block.py insert`,
  idempotent; clangd's "N errors" total counts its refactoring self-tests, so the check
  is the database line and the absence of "file not found"):
  - Already worked, no change: apue, epix-mirror (both load `build/`), texExpToPng (the
    image's root `compile_commands.json` symlink and the selected-file mounts keep it
    valid).
  - Committed and checked: hanoi `cpp/` (CMake `build`), Craft (Meson `builddir`),
    gltron (CMake `bld`; `shell.sh` dropped `shell-exec`'s arguments, fixed),
    OpenGLSuperBibleV4Code (CMake `build/cmake-ctr`, default generator), duckgamevst
    (`port/.build`; reconfigure in place when the database is missing, so the cached
    JUCE build survives; image copies `shell.sh`, needs `make image`), smalltalk
    (`build-meson`; image copies `shell.sh`).
  - smc: `.clangd` names `/opt/smc-build` (the image's build dir), `build.sh` exports;
    the image was two months old with no cmake, rebuilding.
  - McNopperOpenGL, openglredbook4.5, sb7code: `loadpackages.sh` already configures
    `/opt/*-build` at every shell start; added the export flag there and in the
    Dockerfile, and a `.clangd` naming the absolute dir. No image existed; building.
  - Skipped: billsEmacsConfigs `c/` and `cpp/` (the texExpToPng layout, which works),
    hearnBakerCarithers4thEdition (no container Makefile).
