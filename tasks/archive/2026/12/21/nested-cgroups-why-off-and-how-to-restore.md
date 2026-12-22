# Why nested podman runs turn cgroups off, and how to turn them back on

**Completed:** 2026-12-21, on branch `cgroups-and-regex-comments` (William Emerison Six
<billsix@gmail.com>: "Figure out why cgroups stuff is turned off and how to turn it back
on, and what we would lose").

## What was found

The answer is in `tasks/reference/nested-podman-design.md`, "What `--cgroups=disabled`
costs, and turning cgroups back on (measured 2026-12-21)". In short:

- **Why it is off:** until 2026-08-29 the sandbox's `/sys/fs/cgroup` was read-only, so
  every inner run failed at `cgroup.subtree_control` without the flag. On the current
  host stack the tree is writable (`rw,nsdelegate`, `cpu io memory pids` delegated) and
  the flag is kept only for older stacks.
- **What it costs today:** every `--memory`/`--cpus`/`--pids-limit` is silently ignored
  (a 200 MB allocation under `--memory=32m` succeeds), `podman stats`/`top` fail,
  `--systemd` is out, and an inner container is accounted against the whole sandbox.
- **What turning it on would lose:** nothing any project uses (no limit, `stats`, `top`
  or `--systemd` anywhere in the fleet); only the protection on a host stack where the
  tree is read-only, which a writability probe keeps.
- **How:** add the flag only when nested AND the tree is not writable; the tested line
  is in the reference section. No `[HOST]` change is needed.

## Decisions

1. The answer went into the existing reference doc, not a new one.
2. Changing the Makefile line across the fleet is its own task,
   `tasks/archive/2026/12/22/nested-cgroups-probe-instead-of-flag.md`: it touches every
   converted project, and nothing uses limits today, so it waits for a go-ahead.

## Verification

Inner runs in a `NESTED_PODMAN=1` sandbox (podman 6.2.1, Fedora 45 image): with cgroups,
`--memory=32m` OOM-killed the allocation (exit 137), `pids.max` and `cpu.max` showed the
limits, `podman stats` worked; with `--cgroups=disabled` the allocation survived (exit
0\) and `podman stats` failed. The probe line expanded to nothing in the sandbox and to
nothing with `NESTED_PODMAN` unset.
