# Nested runs keep cgroups where the cgroup tree is writable

**Completed:** 2026-12-22 (William Emerison Six <billsix@gmail.com>: go-ahead in an away
batch, "yes to all, go with your recommendations").

**Follows:** `tasks/archive/2026/12/21/nested-cgroups-why-off-and-how-to-restore.md`

## What was done

The convention line every converted Makefile carries changed from
`PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),--cgroups=disabled)` to

```make
# Only where the cgroup tree is read-only (an older host stack); elsewhere a nested run keeps
# its cgroup, so --memory, --cpus, --pids-limit and podman stats work.
PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),$(if $(shell test -w /sys/fs/cgroup/cgroup.subtree_control || echo ro),--cgroups=disabled))
```

The `NESTED_PODMAN` condition stays because on a host a non-root `test -w` on the
root-owned tree fails, which would otherwise add the flag there. Why and the
measurements: `tasks/reference/nested-podman-design.md`, "What `--cgroups=disabled`
costs, and turning cgroups back on".

- **This repository:** the `Makefile` (keyed on `/run/.containerenv`, not
  `NESTED_PODMAN`, so it got the same inner probe), `CLAUDE.md`, the shared
  `entrypoint/dotfiles/.claude/CLAUDE.md`, and `tasks/reference/`
  `nested-podman-design.md`, `nested-run-and-gates.md` and `sandbox-capability-map.md`.

- **The fleet:** `tasks/adhoc/nested-cgroups-probe-instead-of-flag/apply_probe.py` (run
  from a repository's root; idempotent, proven by a second run that changed nothing in
  every repository) rewrote each convention line and qualified the Markdown that said
  nested runs always add the flag. One commit per repository, each on branch
  `cgroups-probe-2026-12-22`, made in its own worktree so no checkout was switched:

  | Repository | Files |
  | -- | -- |
  | CodeTheClassics, Craft, OpenGLSuperBibleV4Code, Programming3DComputerGraphics, apue, duckgamevst, essentialsOfProgrammingLanguages2ndEdition, geometricalgebra, gltron, graphicalcontainer, methodfinder, multivariate-math, programmingFromTheGroundUp, smc | 1 Makefile each |
  | billsEmacsConfigs | 20 Makefiles, `CLAUDE.md` |
  | hanoi | 5 Makefiles |
  | impo | 51 Makefiles, 94 per-book and template `CLAUDE.md`/`README.md` |
  | imps | 11 Makefiles |
  | smalltalk | Makefile, `CLAUDE.md`, `README.md`, `tasks/roadmap.md` |
  | spimulator | 2 Makefiles (`Makefile`, `pgu/Makefile`) |
  | texExpToPng, epix-mirror | 1 Makefile, 1 Markdown |
  | runCrushInContainer | `client/Makefile`; a second commit for its reference docs, their baked copies and `.extrabashrc` |
  | github.com/billsix/dotfiles | `.ai-coding-conventions.personal.template.md` (the template spec) |

- **Not changed:** McNopperOpenGL, openglredbook4.5 and sb7code (upstream code the
  maintainer never sweeps); whitakers-words (a rebase in progress) and buildLineageOS
  (the maintainer's uncommitted work), which still carry the old line; impo's
  osbooks-anatomy-physiology keeps its hardcoded always-on flag (the deliberate
  exception the template spec records). Command examples such as
  `make shell PODMAN_RUN_FLAGS='--cgroups=disabled --network=host'` stay valid and were
  left as they are.

## Verification

- In this sandbox (cgroup tree writable) the new line expands to nothing, in a project
  Makefile and in this repository's own (`make --eval` probe).
- Nested runs with no flag: CodeTheClassics `make shell-exec` ran with its own cgroup
  namespace (`/proc/self/cgroup` reads `0::/`), and a full gltron Debug build (86 of 86
  steps) completed in its image.
- The old-stack case (tree read-only, flag added) was not reproduced here: no sandbox on
  an older stack was available. The probe is `test -w` on the same file whose read-only
  error the flag was introduced for.

## Follow-up

- whitakers-words and buildLineageOS get the same one-line change when the maintainer's
  work there is committed: run `apply_probe.py` from each root.
