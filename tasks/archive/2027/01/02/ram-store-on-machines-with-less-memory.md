# The nested image store's limit suits the machine's memory

**Status:** done 2027-01-02, but for a launch on a 32 GB machine (below)

**Mirror:** the task of the same name in github.com/billsix/runCrushInContainer.

The example launches kept the nested podman's images in RAM with a fixed limit of 40 GB,
which suited the maintainer's 64 GB machine and not his machines with 32. The limit is
now two thirds of the machine's memory, computed at launch: 40 GB and 20 GB. The disk
version stays beside it, commented out. The rule is in
`tasks/reference/nested-run-and-gates.md`.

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

## The options considered

|  | 64 GB machine | 32 GB machine | Drawback |
| -- | -- | -- | -- |
| **A.** Size from the memory: 60% | RAM, about 37 GB | RAM, about 19 GB | the full geometricalgebra image may not fit, and about 12 GB is left for everything else |
| **B.** RAM on a big machine, disk on a smaller one | RAM, 40 GB | disk | slower on the small machine, as slow as its disk |
| **C.** Decide by the memory free at launch | RAM, unless it is busy | usually disk | the same command behaves differently from day to day |
| **D.** A setting saved on each machine | what its file says | what its file says | to be set up on each machine; a new one gets the wrong default until then |
| **E.** One smaller limit everywhere, 16g | RAM, 16 GB | RAM, 16 GB | too small for the 64 GB machine's work |
| **F.** Two thirds of the memory `free -g` reports | RAM, 40 GB | RAM, 20 GB | a very large image may not fit in 20 GB; a full store leaves about 11 GB for everything else |

B was recommended first, with the line between RAM and disk at 48 GiB. The maintainer
proposed F.

## Decisions (William Emerison Six <billsix@gmail.com>, 2027-01-02)

- **F was chosen.** It is A with another fraction: no cutoff to choose, the 64 GB
  machine kept its 40 GB, and a smaller one still gets the speed of RAM.
- **A 32 GB machine uses RAM by default,** and the disk line for a session that builds a
  very large image.

Made in the work:

- **The total is read from `/proc/meminfo`,** where `free` gets it, because the label
  `free` prints can follow the system's language. It is rounded down to whole GiB first,
  as `free -g` does.
- **A size given by the user wins.**

## Milestones

1. The example launch computes the limit; with a stand-in for `/proc/meminfo`, 61 GiB
   gave `size=40g` and 31 GiB `size=20g`. Commit: `4ae2e440`.
2. The documents.

## Left, for the maintainer

- `[HOST]` One launch on a 32 GB machine: `df -h /var/lib/containers` shows `tmpfs`,
  20G.
