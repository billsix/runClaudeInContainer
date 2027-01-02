# The example launch keeps its nested image store in RAM

**Status:** decided, not started: it waits for the maintainer's word (William Emerison
Six <billsix@gmail.com>, 2027-01-02)

**Priority:** 3

**Difficulty:** 2

**Created:** 2027-01-02 (William Emerison Six <billsix@gmail.com>)

**Mirror:** `tasks/example-launch-uses-the-ram-store.md` in
github.com/billsix/runCrushInContainer, which has that repository's own steps.

## BLUF

In `exampleRunClaude.sh`, comment out the one active `make shell` line and put a copy of
it below, active, that keeps the nested podman's images in RAM
(`NESTED_PODMAN_STORE=tmpfs`) and still reuses the host's images. Done means the script
launches a sandbox whose store is a tmpfs, the disk line is still there to copy, and the
documents agree on the size.

## Context (read first)

- **The request:** copy the default option in each project, comment out the original,
  and paste it uncommented, configured for RAM in place of disk.
- `exampleRunClaude.sh`: one active line ("The main workflow"), which keeps the store on
  `/mnt/sda1/tmpContainerStorage`, and under it a commented RAM line of 16g.
- `Makefile`, `NESTED_PODMAN_STORE`: `dir` or `tmpfs`. The host's images are mounted
  read-only in both, so the reuse does not change, and they take no RAM.
- `tasks/verify-ram-store-toggle.md`: blocked on exactly this launch. It can be finished
  in the first sandbox started this way.
- `tasks/reference/nested-podman-design.md`: why the store moved from RAM to disk on
  2026-09-27 (large images ran out of room at the commit).

## Why, measured 2027-01-02 in a running sandbox

- **The disk is slow.** `/mnt/sda1` is a USB hard drive. While geometricalgebra's 4 GB
  lean image was being committed, the drive was 98% busy at about 6 MB/s and the CPU 95%
  idle. The install steps took about 4 minutes, the commit about 13.
- **16g is too small.** In the store: 11 GB of named images, 13 GB of temporary files
  and package caches, and 82 GB in all, because each rebuild leaves the old image
  behind. The largest image built in that sandbox was 15 GB, and a commit needs more
  room than the finished image.
- **The machine has 61 GB of RAM,** about 54 of it available while two builds waited. A
  tmpfs uses RAM only for what is in it, so the size is a limit and not a reservation.

## Plan

1. In `exampleRunClaude.sh`, comment out the main line, and put under it the same line
   with `NESTED_PODMAN_STORE=tmpfs` and `NESTED_PODMAN_TMPFS_SIZE=40g`, without
   `NESTED_PODMAN_STORE_BASE`, which the RAM store ignores. Every other setting stays.
   The older 16g line goes: the new line replaces it. The comment says the store is
   empty at each launch and what to do when it fills.
2. Give the same size in the RAM examples of `README.md` and `CLAUDE.md`, and say which
   line is active. The `Makefile`'s own default stays `dir` for other users.
3. Write in `tasks/reference/nested-run-and-gates.md` how to live within the limit:
   `podman image prune -f` between large builds, `podman system df`, and
   `mount -o remount,size=…` to grow it.
4. Check: `bash -n` and `shellcheck`; `make -n` with the new line's variables shows
   `--tmpfs /var/lib/containers:rw,size=…` and the read-only host store; exactly one
   line of the script is active.
5. `[HOST]`, at the maintainer's next launch: `tasks/verify-ram-store-toggle.md`, and
   the time geometricalgebra's 4 GB lean image takes to commit, against 13 minutes.

## Decisions (William Emerison Six <billsix@gmail.com>, 2027-01-02)

- **The RAM store may use `40g`,** which leaves about 20 GB for everything else.
  geometricalgebra's Lean image may still not fit, because it is the largest.
- **`make ci-local` removes each replaced image as it goes,** in a task of its own:
  `tasks/ci-local-removes-replaced-images.md`.
