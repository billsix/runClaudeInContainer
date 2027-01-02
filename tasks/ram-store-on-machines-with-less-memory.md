# Choose the nested image store to suit the machine's memory

**Status:** in progress, go-ahead William Emerison Six <billsix@gmail.com>, 2027-01-02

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

The first recommendation was B, with the line between RAM and disk at 48 GiB. The
maintainer then proposed a sixth:

|  | 64 GB machine | 32 GB machine | Drawback |
| -- | -- | -- | -- |
| **F.** Two thirds of the memory `free -g` reports | RAM, 40 GB | RAM, 20 GB | a very large image may not fit in 20 GB; a full store leaves about 11 GB for everything else |

## Decisions (William Emerison Six <billsix@gmail.com>, 2027-01-02)

1. **F is chosen, in place of B.** It is A with another fraction: no cutoff to choose,
   the 64 GB machine keeps the 40 GB it had, and a smaller one still gets the speed of
   RAM.
2. **A 32 GB machine uses RAM by default,** with the disk version beside it, commented
   out, for a session that builds a very large image.

Settled in the discussion: the total is read from `/proc/meminfo`, where `free` gets it,
because the label `free` prints can follow the system's language. It is rounded down to
whole GiB first, as `free -g` does, so 61 gives 40. A size given by the user still wins.

## Milestones

1. The example launch, the launchers and the example of runCrush compute the limit.
   Check: with a stand-in for `/proc/meminfo`, 61 GiB gives `size=40g` and 31 GiB
   `size=20g`.
2. The documents say so. Check: no current document calls 40g the setting.

## Left, for the maintainer

- `[HOST]` one launch on a 32 GB machine: `df -h /var/lib/containers` shows `tmpfs`,
  20G.
