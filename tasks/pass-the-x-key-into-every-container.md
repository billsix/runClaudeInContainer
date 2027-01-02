# Pass the X server's key into every container that opens a window

**Status:** approved as a follow-up, not to be started until the maintainer says so
(William Emerison Six <billsix@gmail.com>, 2027-01-02)

**Priority:** 4

**Difficulty:** 2

**Source:** William Emerison Six <billsix@gmail.com>, 2027-01-02, after
geometricalgebra's `--separate-windows` stopped with "Authorization required". "Make a
task in runClaudeInContainer to fan that out to all projects in /mnt/sda1."

## BLUF

Fourteen projects mount the X11 socket into their container but not the key the X server
asks for, so an X11 program in them can stop with "Authorization required, but no
authorization protocol specified". Add the two lines from the contract to each. Done
means every project below passes the key, and `make -n shell` shows it.

## Context (read first)

- The rule and the two lines: github.com/billsix/dotfiles
  `.ai-coding-conventions.personal.template.md`, the "GUI" bullet.
- The worked example: github.com/billsix/geometricalgebra `Makefile`, `X_AUTH_FILE`.
- On a Wayland desktop most programs use Wayland and never meet this. It shows when a
  program asks for X11, which then runs through XWayland.

## Where (counted 2027-01-02, by `X11-unix` and `XAUTHORITY` in each Makefile)

- **Pass it already:** geometricalgebra and smc (the contract's form), CodeTheClassics
  and OpenGLSuperBibleV4Code (an older form that mounts only the file `$XAUTHORITY`
  names; move them to the contract's form).
- **Do not:** Craft, Programming3DComputerGraphics, apue, duckgamevst, gltron,
  graphicalcontainer, hanoi (`cpp/`, `python/`, `rust/`), multivariate-math,
  programmingFromTheGroundUp, smalltalk, spimulator (and its `pgu/`), and this sandbox.
- **Upstream projects, left alone unless the maintainer says so:** McNopperOpenGL,
  openglredbook4.5, sb7code.

## Plan

One commit in each project, on a branch. Check each with `make -n shell`, once with a
key file and once without. No image is rebuilt, since these are run flags.

## Decisions

- **All the projects listed under "Do not" get it, later.** Asked whether to add the key
  to the other projects, the maintainer said: as a follow-up task, "not to be done now"
  (William Emerison Six <billsix@gmail.com>, 2027-01-02).

## Open questions

1. Should the sandboxes pass it too? Recommended: yes for runClaudeInContainer, which
   already mounts the X socket.
