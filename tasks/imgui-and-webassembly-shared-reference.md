# Share hanoi's Dear ImGui and WebAssembly guide with every project

**Status:** done 2026-12-24 (go-ahead: William Emerison Six <billsix@gmail.com>,
2026-12-23)

**Created:** 2026-12-23 (William Emerison Six <billsix@gmail.com>)

How the maintainer builds a Dear ImGui program for the desktop and the browser was
written down only in github.com/billsix/towersofhanoi. The general part is now
`tasks/reference/imgui-native-and-webassembly.md` here, corrected and extended with what
github.com/billsix/spimulator `gui/` taught (files in the page, calling it from C, the
headless checks).

The request: "I should have another project with emscripten and imgui, take a look to
see where it is, and what to learn from it, and whether something should be added to
runClaudeInContainer/runCrushInContainer/dotfiles personal .ai file to document how I
use it."

## What was done

- **The guide**, in this repository and in runCrushInContainer (its `tasks/reference/`
  and the set baked into its image), with one entry in each `CLAUDE.md`'s list.
- **towersofhanoi** (branch `shared-imgui-reference`): its
  `tasks/reference/imgui-cpp-native-and-wasm.md` keeps only hanoi's own facts. It had
  said that `IMGUI_IMPL_OPENGL_ES3` and the WebGL version need not be set; its own
  `cpp/CMakeLists.txt` sets both, because nothing is drawn otherwise.
- **github.com/billsix/dotfiles** (branch `imgui-webassembly-template-line`): the
  maintainer's choices, in one item of `.ai-coding-conventions.personal.template.md`.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-23)

1. The guide goes in the two sandbox repositories; the maintainer's choices go in the
   dotfiles template.
2. The tracked template in dotfiles is the one to update. The maintainer syncs the
   host's copy.

## Left alone

hanoi's `make serve` offers port 8000 to the whole network. Its document says so and
gives the fix; the Makefile was not changed.
