# OpenGL screenshots from inside the program: `glReadPixels`, with or without ImGui

**Status:** in progress (2026-12-31), on branch `opengl-screenshots-with-readpixels`

**Priority:** 3

**Difficulty:** 4

**Created:** 2026-12-31 (William Emerison Six <billsix@gmail.com>)

**Repos:** runClaudeInContainer (canonical reference document and examples);
runCrushInContainer (mirror: its own task
`tasks/opengl-screenshots-with-readpixels.md`); the read-on-demand trigger goes in both
sandboxes' shared conventions files.

## BLUF

Write down, and prove with small working programs, how an OpenGL program takes a
screenshot of itself with `glReadPixels`: one mode that includes the Dear ImGui windows
and one that leaves them out. It is wanted twice over (William Emerison Six
<billsix@gmail.com>, 2026-12-31): as a feature of the maintainer's graphics programs,
and as a diagnostic for a coding agent, which can then look at what its program drew
instead of guessing. Done means a reference document in both sandboxes, examples that
were run headless in this sandbox with their output checked, and a trigger that makes an
agent read the document before it builds or debugs a graphics program.

## Context

Read first:

- `tasks/reference/nested-run-and-gates.md`: "GUI apps CAN be run and screenshotted
  headlessly" (Xvfb, sharing `/tmp/.X11-unix` into a nested container) and "Headless GUI
  runs in the sandbox — process hygiene".
- `tasks/reference/sandbox-capability-map.md`, "Headless GUI verification needs no
  project changes" (Xvfb, Mesa software GL, ImageMagick `import`).
- `tasks/reference/imgui-native-and-webassembly.md`: the headless checks at its end.
- github.com/billsix/geometricalgebra `tools/grapher3d_render_probe.py` and
  `tools/double_integral_render_probe.py`: two working precedents. Each runs the real
  program under Xvfb, patches the frame's last step to call `glReadPixels` on a chosen
  frame, writes a PNG and counts non-dark pixels.
- github.com/billsix/geometricalgebra `tasks/double-integral-grapher.md`, "Bug found and
  fixed": a blank pane found only because a probe read pixels after each draw call.

What the documents say today, and where they fall short:

- The recipes capture the window **from outside**, with ImageMagick's `import` on the
  Xvfb display. `nested-run-and-gates.md` also records that "under Xvfb + llvmpipe a GL
  window's contents are not capturable (screenshots are black)". Reading the framebuffer
  from **inside** the program does not have that problem: both geometricalgebra probes
  get real pixels under the same Xvfb. Nothing in the reference documents says so, and
  the two statements read as a contradiction until one knows which capture is meant.
- No document explains the ImGui question. Dear ImGui draws when the backend renders its
  draw data, late in the frame; where the read happens relative to that call decides
  whether its windows are in the picture.
- No program in the fleet has a screenshot key. Each probe was written from scratch.

## What the document must cover

Each item below is a claim to **verify by running it** in this sandbox, not to copy from
memory. Where a claim turns out wrong, the document says what was observed.

### The read itself

- `glReadPixels(0, 0, width, height, GL_RGB, GL_UNSIGNED_BYTE, …)` reads the
  **framebuffer** size (`glfw.get_framebuffer_size`), not the window size; they differ
  on a HiDPI display.
- Set `glPixelStorei(GL_PACK_ALIGNMENT, 1)` first: the default of 4 pads each row when
  `3 * width` is not a multiple of 4, and the image comes out sheared.
- Row 0 is the **bottom** row. Flip vertically before writing a PNG.
- Read the **back buffer before the swap** (`glReadBuffer(GL_BACK)`, the default for a
  double-buffered window). After `swap_buffers` the back buffer's contents are
  undefined.
- Read `GL_RGB`, not `GL_RGBA`, unless the alpha is wanted: a cleared alpha of 0 makes a
  viewer show a transparent image.
- A multisampled default framebuffer can be read directly. A multisampled **FBO**
  cannot: blit it to a single-sample FBO first (`glBlitFramebuffer`).
- An sRGB framebuffer (`GL_FRAMEBUFFER_SRGB`) and what that does to the bytes read.
- Writing the file: Pillow in Python
  (`Image.frombytes(...).transpose(FLIP_TOP_BOTTOM)`); `stb_image_write.h` in C and C++
  (`stbi_flip_vertically_on_write`); the `image` or `png` crate in Rust. A PPM needs no
  library at all and ImageMagick converts it.

### With the ImGui windows, and without

Two modes, both required:

- **With ImGui:** read after the backend has rendered ImGui's draw data
  (`impl.render(imgui.get_draw_data())` in Python's `imgui_bundle`,
  `ImGui_ImplOpenGL3_RenderDrawData` in C++) and before the swap.
- **Without ImGui:** read after the scene is drawn and **before** that call. The ImGui
  frame may still be built that frame; it has not been drawn yet. Check that this holds
  with multi-viewport and docking enabled, where ImGui may own other windows.
- An alternative for "without": draw the scene into an FBO and read the FBO. Needed when
  the program wants a screenshot at a resolution other than the window's. Give the
  example and say when it is worth the extra code.
- GL state that makes a read return something unexpected: the scissor test (a read is
  not scissored, a clear is), the bound read framebuffer, a viewport that covers part of
  the window (a read ignores the viewport: it takes the rectangle it is given).

### How a screenshot is asked for

- **By the user:** a key (F12 is the usual one) or a menu item, writing
  `screenshot-<timestamp>.png` to a stated directory, with a second binding for the
  other mode.
- **By an agent or a test, with no input device:** environment variables or command-line
  flags read at startup, for example `SCREENSHOT_PATH`, `SCREENSHOT_FRAME` (which frame;
  the first few frames of an ImGui program are not settled) and `SCREENSHOT_IMGUI=0|1`,
  after which the program exits with status 0. Pick the names once so every project uses
  the same ones. This removes the monkey-patching both geometricalgebra probes do.
- The probe pattern, for a program that has no such option yet: wrap or patch the
  frame's last step from a separate script. Keep it in the document as the fallback.

### Headless, in this sandbox and nested

- Xvfb plus Mesa's llvmpipe, started and stopped by the script that needs it, with the
  process audit the hygiene section requires.
- **Hide the Wayland socket** (`XDG_RUNTIME_DIR` set to an empty directory, or
  `WAYLAND_DISPLAY` unset and GLFW told to use X11): otherwise the window opens on the
  maintainer's real desktop.
- Nested: the project's container gets the Xvfb socket through `/tmp/.X11-unix`; no Xvfb
  goes into the project's image.
- The GL version llvmpipe offers, and what a program that asks for more gets.
- State plainly: capture from outside (`import`, `xwd`) may be black for a GL window;
  capture from inside works. Correct the sentence in `nested-run-and-gates.md` so it
  names the capture it means.

### Using the picture as a diagnostic

- An agent that can read images opens the PNG and looks. Say what to look for first: is
  it all one color (nothing drew, or the clear came last), is the geometry there but
  black (lighting or a missing uniform), is it cut off (viewport or scissor).
- An agent that cannot (a local model in runCrushInContainer without vision): numbers
  instead. Count non-background pixels in the whole image and in named rectangles; the
  bounding box of what was drawn; the dominant colors; ImageMagick `compare -metric AE`
  against a reference image. Give a small script that prints these for any PNG.
- **Bisecting a frame:** read pixels after each draw call and report the count each
  time, as the geometricalgebra debug probe did, to find the call that draws nothing or
  the call that wipes what came before.
- A reference-image test: when it is worth committing a PNG, and the tolerance to use,
  since llvmpipe and a hardware driver do not produce identical bytes.

### Other targets

- WebGL through Emscripten: `gl.readPixels` works only in the same frame unless the
  context was made with `preserveDrawingBuffer`; the headless-Chromium screenshot in
  `imgui-native-and-webassembly.md` is the outside capture there.
- Legacy fixed-function programs (the SuperBible and red-book ports): the same read,
  with `glReadBuffer` named explicitly.

### What the geometricalgebra grapher work showed (2026-12-31)

A working example of most of this exists in github.com/billsix/geometricalgebra, built
while adding an integral-approximation layer to its 2D grapher (branch
`double-integral-grapher`, commits `f434bbed` to `f77c1205`; its
`tasks/reference/gl-toolkit.md` records the findings). Read
`tools/integral_approximation_render_probe.py` there before writing the examples; the
reference document should generalize it, not start over.

- **With and without Dear ImGui is one line's position.** The probe replaces the
  program's end-of-frame function: reading before `imgui.render()` and the backend's
  draw gives the scene alone; reading after them and before `glfw.swap_buffers` gives
  the scene with every window and the menu bar. The two pictures of one frame differed
  only where ImGui drew, which is itself a check that the read is in the right place.
- **Check a change by where its pixels are, not by looking.** The probe's `diff`
  subcommand prints the count of differing pixels and the box that holds them. A picture
  with the new layer against one without it differed in columns 959..1095 and rows
  417..540 of 1920x1080, which at 67.5 pixels per unit is exactly the interval `[0, 2]`
  and the tallest rectangle. An agent with no vision can make that check, and it catches
  drawing in the wrong place, which a pixel count does not.
- **`imgui.ini` makes a picture depend on the run before it.** Dear ImGui saves window
  positions in the working directory and reads them at the next start, overriding a
  first-use position; the first with-ImGui picture showed the window where an earlier
  run had left it. A capture runs in an empty working directory, or turns the file off
  (`io.set_ini_filename("")` in imgui_bundle). The document needs this in "With the
  ImGui windows".
- **Wait for a settled frame.** The probe reads frame 6: ImGui windows take their first
  size on their second frame.
- **A program built as layers or passes is easier to photograph.** With the layer turned
  off the same program gives the reference picture, so no reference image is committed.
- **State stands in for input.** No check clicked the window; the probe set the state a
  click sets (`select=2`) and photographed the result. Say in the document what that
  does not cover (the hit test itself), and whether injected input (`xdotool` under
  Xvfb, or ImGui's `io.add_mouse_button_event`) is worth an example.
- **Headless runs must not reach the desktop.** With a Wayland socket mounted the window
  opens on the user's screen; the runs unset `WAYLAND_DISPLAY`, pointed
  `XDG_RUNTIME_DIR` at an empty directory and used a private Xvfb display.
- **A ready helper to lift:** the probe's `read_framebuffer(window)` (pack alignment 1,
  `GL_RGB`, rows flipped to top-first) is 20 lines and has no dependency on that
  project.

## Plan

Each step is a working state, committed by itself when committing is authorized.

01. **A blank window that photographs itself.** Python, GLFW, `imgui_bundle`: clear to a
    known color, one dummy ImGui window, the three environment variables, a PNG written,
    exit. Run under Xvfb here; check the image's size and its background color.
02. **Both modes.** Draw one triangle. Produce the picture with the ImGui window and the
    picture without; check by pixel that the window's rectangle differs between them and
    the triangle's does not.
03. **The same in C++** (GLFW, Dear ImGui, `stb_image_write.h`), and note what differs.
04. **The traps, each reproduced once** and then fixed: pack alignment with an odd
    width, the unflipped image, a read after the swap, a read with a partial viewport,
    an MSAA FBO.
05. **The FBO route**, at twice the window's size.
06. **The numbers script** for an agent without vision, and the draw-call bisection
    helper.
07. **The reference document**, `tasks/reference/opengl-screenshots-with-readpixels.md`,
    with the examples under `tasks/reference/opengl-screenshots/` (whole small files, so
    a project can copy one). Decide in the task whether one of them becomes a shared,
    vendored tool with the `SHARED, VENDORED TOOL` banner, like `ci_local.py`.
08. **The trigger and the corrections:** a read-on-demand entry in
    `entrypoint/dotfiles/.claude/CLAUDE.md` ("read before building, changing or
    debugging an OpenGL program, and before saying a graphics change works"); the
    sentence in `nested-run-and-gates.md`; a line in `sandbox-capability-map.md`; a
    cross-reference from `imgui-native-and-webassembly.md` and `print-debugging.md`.
09. **Mirror** the document, the examples and the trigger into runCrushInContainer (its
    task lists what differs there).
10. **Follow-on tasks, proposed only:** a screenshot option in each of the maintainer's
    OpenGL programs (geometricalgebra's graphers first, replacing the patching in its
    two probes).

## Not in this task

- Video capture.
- Adding the option to any project (step 10 proposes it).
- Vulkan and Metal.
