# The example launch keeps its nested image store in RAM

**Status:** done 2027-01-02, but for a launch on the host:
`tasks/verify-ram-store-toggle.md`

**Mirror:** the task of the same name in github.com/billsix/runCrushInContainer.

The active line of `exampleRunClaude.sh` keeps the nested podman's images in RAM
(`NESTED_PODMAN_STORE=tmpfs`, 40g) and reuses the host's images read-only. The line that
keeps them on disk is under it, commented out.

## Why

Measured in a running sandbox on 2027-01-02, with the store on a USB hard drive: saving
a 4 GB image took about 13 minutes, with the drive 98% busy and the CPU 95% idle. The
measurements and how to make room are in `tasks/reference/nested-run-and-gates.md`
("Storage speed", "Make room in the RAM store").

## Decisions (William Emerison Six <billsix@gmail.com>, 2027-01-02)

- **The limit is 40g,** of the machine's 61 GB. geometricalgebra's Lean image may not
  fit, because a commit needs more room than the finished image and that image is the
  largest.
- **The `Makefile`'s default stays `dir`,** for users with less memory.
- **`make ci-local` removes the images it replaces:**
  `tasks/archive/2027/01/02/ci-local-removes-replaced-images.md`.

## Milestones

1. The active line mounts a 40g tmpfs, seen with `make -n`. Commit: `e0ff58a0`.
