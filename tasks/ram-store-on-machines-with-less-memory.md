# Choose the nested image store to suit the machine's memory

**Status:** proposed, needs decisions (Open questions)

**Priority:** 3

**Difficulty:** 3

**Created:** 2027-01-02 (William Emerison Six <billsix@gmail.com>)

**Mirror:** the task of the same name in github.com/billsix/runCrushInContainer, which
points here. The work is done in both.

## BLUF

The example launches keep the nested podman's images in RAM, 40 GB at most. That suits
the maintainer's 64 GB machine. He also has machines with 32 GB, where the store must
not take 40 GB or push the host into swap. Done means the same launch line is right on
both.

## Context

- Read first: `exampleRunClaude.sh`, the `NESTED_PODMAN_STORE` block of the `Makefile`,
  and "Make room in the RAM store" in `tasks/reference/nested-run-and-gates.md`.
- In runCrush: `client/Makefile`, the two launchers and `client/exampleRunCrush.sh`.
- How the current default came about:
  `tasks/archive/2027/01/02/example-launch-uses-the-ram-store.md`.

## What a RAM store does to the host

Measured on 2027-01-02 in the sandbox, on the 64 GB machine (the kernel reports 61 GiB):

| Step | Available memory |
| -- | -- |
| before | 54.3 GiB |
| a 40 GB tmpfs mounted, empty | 54.3 GiB |
| 1 GiB written to it | 53.3 GiB |
| that file deleted | 54.3 GiB |

- **40g is a limit, not an allocation.** An empty store takes nothing.
- **What is written does stay in memory.** The kernel cannot drop it as it drops cached
  files; it can only swap it out. On a 32 GB machine a 40g limit is above the whole
  memory, so the limit protects nothing: a store that fills goes to swap, and then the
  kernel kills programs.
- **Swap cannot be turned off for the store.** The `noswap` mount option is refused to
  an unprivileged user ("Turning off swap in unprivileged tmpfs mounts unsupported"),
  and the sandbox is rootless. Only a limit well below the memory keeps it out of swap.
- **This machine's swap is zram** (8 GiB, Fedora's default): compressed memory, not
  disk. The 32 GB machines have not been looked at.
- **The size may be a percentage.** `mount` took `size=50%` and made a 31 GB store.
  Podman passing one through `--tmpfs` has not been tried.

How much is needed: one image of geometricalgebra is 4 GB lean and 15 GB in full, and
saving an image needs more room than its final size.

## Options

|  | 64 GB machine | 32 GB machine | Drawback |
| -- | -- | -- | -- |
| **A.** Size from the memory: 60% | RAM, about 37 GB | RAM, about 19 GB | the full geometricalgebra image may not fit, and about 12 GB is left for everything else |
| **B.** RAM on a big machine, disk on a smaller one | RAM, 40 GB | disk | slower on the small machine, as slow as its disk |
| **C.** Decide by the memory free at launch | RAM, unless it is busy | usually disk | the same command behaves differently from day to day |
| **D.** A setting saved on each machine | what its file says | what its file says | to be set up on each machine; a new one gets the wrong default until then |
| **E.** One smaller limit everywhere, 16g | RAM, 16 GB | RAM, 16 GB | too small for the 64 GB machine's work |

**Recommended: B**, as a third value, `NESTED_PODMAN_STORE=auto`, in both Makefiles:

- The recipe reads `MemTotal` from `/proc/meminfo`. At 48 GiB or more it uses RAM with
  `NESTED_PODMAN_TMPFS_SIZE`; below that it uses the disk, as `dir` does.
- It prints which it chose and why, so a slow build is not a surprise.
- The example lines and the runCrush launchers say `auto`. `tmpfs` and `dir` still force
  one or the other, and the Makefiles' own default stays `dir`.

B over A because a small machine with an SSD loses little by using it, and no build
there fails for lack of room or takes memory from the desktop.

## Plan

1. `auto` in both Makefiles, with the message. Check with `make -n` and a stand-in for
   `/proc/meminfo`: 61 GiB gives the tmpfs, 31 GiB the disk directory.
2. The example lines, the launchers, `tools/check_launchers.sh` and the documents.
3. `[HOST]` one launch on a 32 GB machine: `df -h /var/lib/containers` shows a disk.

## Open questions

1. Which option, A to E? Recommended: B.
2. Should the line between RAM and disk be 48 GiB? Recommended: yes. It separates 32
   from 64 with room on both sides.
3. On a 32 GB machine, should the store go in `~/.cache`, the Makefile's default?
   Recommended: yes if that is an SSD. `/mnt/sda1/tmpContainerStorage` is this
   machine's.
