# One reference doc per operating system, and an index of them

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 4

**Mirror:** github.com/billsix/runCrushInContainer `tasks/per-os-reference-docs.md` (the
client's copies)

**Created:** 2026-12-14 (William Emerison Six <billsix@gmail.com>)

## BLUF

What a project image must work around on its base operating system is written today in
whichever task or reference doc first hit it. Collect it into one reference doc per
operating system, starting with `tasks/reference/fedora-45.md`, and add an index doc
that lists every supported OS and points to its doc (one entry for now). Done means both
docs exist, the facts they hold are moved out of (or linked from) the docs that held
them, the always-read `CLAUDE.md` points at the index, and runCrushInContainer mirrors
the result.

## Context

- **The maintainer's request** (William Emerison Six <billsix@gmail.com>, 2026-12-14):
  "a reference doc section per OS, like fedora 45 in our case for now", with the
  Python/OpenGL knowledge gathered that day as the example, plus "another reference doc
  that points to all of the OSes". The work is done here and mirrored to
  runCrushInContainer.
- **Facts gathered on 2026-12-14** (each needs a check against the current image before
  it goes into the doc):
  - Fedora 45's `python3` was 3.15 in github.com/billsix/multivariate-math's image; PyPI
    has no `PyOpenGL-accelerate` 4.0.0 wheel for it.
  - Fedora's `python3-pyopengl` carries a patch that selects EGL when
    `XDG_SESSION_TYPE=wayland`; PyPI's PyOpenGL needs `PYOPENGL_PLATFORM=egl` instead.
    PyPI's PyOpenGL 4.0 next to Fedora's `OpenGL_accelerate` 3.1.10 (visible through
    `--system-site-packages`) turns accelerate off by itself
    (`OpenGL.acceleratesupport.ACCELERATE_AVAILABLE` is `False`). multivariate-math
    record: `tasks/archive/2026/12/14/pin-ruff-and-ty.md`.
  - PyPI's `glfw` wheel bundles its own libglfw;
    `PYGLFW_LIBRARY=/usr/lib64/libglfw.so.3` points it at Fedora's dual X11+Wayland
    `glfw` so a C extension and pyglfw share one GLFW, and one GL context
    (github.com/billsix/pyNuklear `tasks/archive/2026/12/14/first-ruff-format-pass.md`;
    multivariate-math's `Makefile`).
  - `ruff` and `ty` from dnf are unpinned; Fedora keeps only the current build, and a
    newer one reddened gates (geometricalgebra
    `tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`). Fedora 45's ruff 0.17
    enables several hundred rules under a minimal `[tool.ruff]` config.
  - Package names a headless check installs: `xorg-x11-server-Xvfb`, `mesa-dri-drivers`
    (llvmpipe), `mesa-vulkan-drivers` (lavapipe), `vulkan-validation-layers`, `xdotool`;
    `glslc` is its own package (shaderc).
  - From the shared Python standard and `tasks/decide-system-packages-per-project.md`: a
    distro console script runs as `#!/usr/bin/python3` and cannot import `/venv`; a venv
    `mpmath` broke the distro `sympy` (2026-11-12); pip, unlike uv, treats
    `--system-site-packages` packages as installed.
- **Docs that hold OS-specific facts now** (start the inventory here):
  `tasks/reference/sandbox-capability-map.md`, `nested-run-and-gates.md`,
  `python-coding-standard.md` ("Pin direct dependencies"), `minimal-nested-images.md`,
  `image-build-and-storage-pipeline.md`, and the personal template's tier spec.
- **Related:** `tasks/decide-system-packages-per-project.md` decides which Python
  packages come from Fedora; the OS doc records what Fedora ships and how it behaves,
  that task records each project's choice.

## Plan

1. Inventory: `git grep -n -i "fedora\|dnf\|python3-"` over `tasks/reference/`,
   `CLAUDE.md` and the personal template; list each OS-specific fact with its source.
2. Write `tasks/reference/fedora-45.md`: packages and their names, the Python version
   and its wheel gaps, graphics (Mesa, GLFW, PyOpenGL, Vulkan), what dnf leaves
   unpinned, each with the date checked and a one-line recheck command.
3. Write the index (`tasks/reference/operating-systems.md`): one row per OS, its doc,
   which images use it, and what a new OS doc must cover.
4. Move or link: OS-specific facts leave the general docs, which keep a pointer. Point
   the shared `CLAUDE.md` at the index in one line.
5. Mirror into runCrushInContainer (its task names the copies).

## Open questions

1. One doc per release (`fedora-45.md`, then `fedora-46.md`) or one per distribution
   with a section per release? Recommendation: one per release, as the request says;
   when a new release arrives, its doc starts as a copy and the old one stays while any
   image still uses it.
