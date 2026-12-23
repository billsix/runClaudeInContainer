# Share hanoi's Dear ImGui and WebAssembly guide with every project

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2026-12-23)

**Priority:** 5

**Difficulty:** 3

**Created:** 2026-12-23 (William Emerison Six <billsix@gmail.com>)

## BLUF

How the maintainer builds a Dear ImGui program for the desktop and for the browser is
written down in one project only. Move the general part into the shared reference
documents, so that agents working in any project find it. Done means a shared document,
corrected where it is out of date, that both sandboxes deliver, with a line in the
shared `CLAUDE.md` saying when to read it.

## Context

- **The request (William Emerison Six <billsix@gmail.com>, 2026-12-23):** "I should have
  another project with emscripten and imgui, take a look to see where it is, and what to
  learn from it, and whether something should be added to
  runClaudeInContainer/runCrushInContainer/dotfiles personal .ai file to document how I
  use it."
- **Where it is:** github.com/billsix/towersofhanoi `cpp/`, with the guide in
  `tasks/reference/imgui-cpp-native-and-wasm.md` there. github.com/billsix/Craft is the
  example of a C program calling Dear ImGui (`src/gui.h`, `src/gui.cpp`), without a
  browser version.
- **What is shared today:** vendoring Dear ImGui's source
  (`tasks/reference/vendoring-third-party-source-deps.md`, and the `update-<dep>` rule
  in the personal template), and one line in `tasks/reference/fedora-45.md` that
  Emscripten is not packaged. Nothing says how to build with it.
- **Who needs it next:** github.com/billsix/spimulator `tasks/explain-gui-c-imgui.md`
  and `tasks/explain-gui-webassembly.md`.

## What the guide has to correct

The hanoi document was written before the port and disagrees with the code that works:

- It says `IMGUI_IMPL_OPENGL_ES3` need not be defined for the browser, and that WebGL's
  version can be left alone. `cpp/CMakeLists.txt` defines it and forces WebGL 2, with a
  comment that nothing is drawn otherwise.
- It does not mention the throwaway build in `cpp/Dockerfile` that fills Emscripten's
  cache, or that `make serve` publishes port 8000 on every network interface.
- Its flags assume a program with no files. One that needs files must leave out
  `-sNO_FILESYSTEM=1`.

## Plan

1. Write `tasks/reference/imgui-native-and-webassembly.md` here from hanoi's document:
   the corrected flags, the pinned SDK, one `CMakeLists.txt` for both, the target names
   (`webassembly`, `serve`, `update-imgui`), the offline check, and calling Dear ImGui
   from C.
2. Add its line to the shared `CLAUDE.md`'s list of reference documents. That is the
   only cost every session pays.
3. Mirror both in runCrushInContainer, including the copy baked into its image.
4. In hanoi, cut the document down to what is particular to hanoi, with a link.
5. In github.com/billsix/dotfiles, add one line to
   `.ai-coding-conventions.personal.template.md`: the maintainer's choices (SDL2 and
   OpenGL 3, the SDK behind `USE_WASM`, the target names) and a link to the shared
   document. The always-loaded personal file needs nothing.

## Answers (William Emerison Six <billsix@gmail.com>, 2026-12-23)

1. The guide goes in the two sandbox repositories; the maintainer's choices go in one
   line of the dotfiles template.
2. The tracked template in github.com/billsix/dotfiles is the one to update. The
   maintainer syncs the host's copy.
