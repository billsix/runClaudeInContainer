# Fleet conformance with the container template — 2026-12-21

**Frozen record.** A snapshot of one day's state, never edited afterwards (decision 1 in
`tasks/fleet-template-conformance-check.md`). Act on it through tasks that cite its
sections; a later check makes a new record.

**Scope.** Every git checkout of the maintainer's on the work disk: 37 checkouts, two of
them upstream-only (baldwin, galgebra) and skipped by rule. A *container* is a directory
holding a tracked `Dockerfile` next to a `Makefile`; 65 were found in 29 of the 35. Out of scope: the
three upstream projects with `billsix` remotes (McNopperOpenGL, openglredbook4.5,
sb7code; never formatted or swept) and the two sandboxes (runners, not projects). That
leaves **60 containers in 24 repositories**.

**Spec.** The container template (github.com/billsix/dotfiles
`.ai-coding-conventions.personal.template.md`, its "Quick conformance check" included),
`tasks/reference/shell-exec-and-container-template.md` and
`tasks/reference/soft-line-length.md`.

**Method.** `tasks/adhoc/fleet-template-conformance-check/check.py` read each container's
files (read-only) and wrote `data/checks.jsonl`; `table.py` rendered the table below.
The flags were then read by hand: the false positives and the deliberate variations are
in "Reading the table". `dnf_names.py` and `resolve.sh` checked, in a `fedora:45`
container, that every package the `--skip-unavailable` installs name resolves.

## The table

`ok` passes, `**no**` is a drift as the checker saw it, `–` does not apply. Columns:
Fedora 45 base; dnf cache mounts; no `--skip-unavailable`; `CONTAINER_CMD` detection;
`PODMAN_RUN_FLAGS` defined and on every `run`; the whole repo mounted; a `REPO_MOUNT`
variable; `shell-exec` sharing `SHELL_RUN_FLAGS`; `REQUIRE_IMAGE`; `shell.sh` with
`set -e` and `exec bash "$@"`; no `-it` on a batch target; a `help` target; the shared
mdformat files current (scripts byte-identical, toml settings equal); `format.sh` fails
when any step does (a single command passes by shape); Markdown formatted by
`format.sh` or a `format-markdown` target; a `.dockerignore` where the Dockerfile copies
a directory.

| Container | F45 | dnf cache | no skip-unavail. | CONTAINER_CMD | PODMAN_RUN_FLAGS | whole mount | REPO_MOUNT | shell-exec | REQUIRE_IMAGE | shell.sh | no batch -it | help | mdformat files | format.sh status | Markdown in format | .dockerignore |
| -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| CodeTheClassics | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | ok | **no** | ok | ok | ok |
| Craft | ok | ok | **no** | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| OpenGLSuperBibleV4Code | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | ok | **no** | ok | ok | ok |
| Programming3DComputerGraphics | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| apue | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | **no** | ok | **no** |
| billsEmacsConfigs/bash | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | – |
| billsEmacsConfigs/c | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | **no** |
| billsEmacsConfigs/cpp | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | **no** |
| billsEmacsConfigs/csharp | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | – |
| billsEmacsConfigs/go | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | – |
| billsEmacsConfigs/haskell | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | **no** | **no** | **no** |
| billsEmacsConfigs/java | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | **no** | **no** | **no** |
| billsEmacsConfigs/kotlin | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | **no** |
| billsEmacsConfigs/ksh | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | – |
| billsEmacsConfigs/nushell | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | – |
| billsEmacsConfigs/ocaml | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | **no** |
| billsEmacsConfigs/python | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | **no** | **no** | **no** |
| billsEmacsConfigs/racket | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | **no** |
| billsEmacsConfigs/ruby | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | – |
| billsEmacsConfigs/rust | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | **no** |
| billsEmacsConfigs/scala | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | **no** | **no** | **no** |
| billsEmacsConfigs/swift | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | **no** |
| billsEmacsConfigs/typescript | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | **no** |
| billsEmacsConfigs/zig | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | **no** |
| billsEmacsConfigs/zsh | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | **no** | – |
| buildLineageOS | **no** | **no** | ok | **no** | ok | ok | **no** | **no** | ok | ok | ok | ok | **no** | – | – | – |
| duckgamevst | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | **no** | **no** | ok | – |
| epix-mirror | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| essentialsOfProgrammingLanguages2ndEdition | ok | ok | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | **no** | – | – | – |
| geometricalgebra | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| gltron | ok | ok | **no** | ok | ok | ok | **no** | ok | ok | **no** | ok | ok | ok | ok | ok | ok |
| graphicalcontainer | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | **no** | – | – | – |
| hanoi | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | – |
| hanoi/android | ok | ok | ok | ok | ok | ok | ok | ok | **no** | ok | ok | ok | ok | – | – | ok |
| hanoi/cpp | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| hanoi/python | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| hanoi/rust | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| impo/openstax/tooling | ok | ok | ok | ok | ok | **no** | **no** | ok | **no** | ok | ok | ok | ok | **no** | ok | **no** |
| impo/study | **no** | **no** | ok | ok | ok | **no** | **no** | **no** | **no** | **no** | ok | ok | **no** | – | – | – |
| impo/study/quiz | ok | ok | ok | ok | ok | **no** | **no** | **no** | **no** | **no** | ok | ok | **no** | – | – | – |
| imps/android/fossify | ok | ok | ok | **no** | **no** | ok | **no** | ok | **no** | **no** | ok | ok | ok | – | – | – |
| imps/games/gzdoom | ok | ok | ok | **no** | ok | **no** | **no** | ok | **no** | **no** | ok | ok | ok | – | – | – |
| imps/games/gzdoom/book | ok | ok | ok | **no** | ok | **no** | **no** | ok | **no** | ok | ok | ok | ok | – | – | – |
| imps/games/mineclonia | ok | ok | ok | **no** | ok | **no** | **no** | ok | **no** | **no** | ok | ok | ok | – | – | – |
| imps/n64/BanjoKazooie | **no** | **no** | ok | **no** | ok | **no** | **no** | **no** | **no** | **no** | ok | ok | ok | – | – | – |
| imps/n64/MajorasMask | **no** | **no** | ok | **no** | ok | **no** | **no** | **no** | **no** | **no** | ok | ok | ok | – | – | – |
| imps/n64/OcarinaOfTime | **no** | **no** | ok | **no** | ok | **no** | **no** | **no** | **no** | **no** | ok | ok | ok | – | – | – |
| imps/n64/SuperMario64 | **no** | **no** | ok | **no** | ok | **no** | **no** | **no** | **no** | **no** | ok | ok | ok | – | – | – |
| imps/n64/SuperMario64/book | ok | ok | ok | **no** | ok | **no** | **no** | ok | **no** | ok | ok | ok | ok | – | – | – |
| imps/unixutils/dash | ok | ok | ok | **no** | **no** | **no** | **no** | ok | **no** | **no** | ok | ok | ok | – | – | – |
| imps/unixutils/ripgrep | ok | ok | ok | **no** | ok | ok | ok | ok | **no** | **no** | ok | ok | ok | – | – | – |
| methodfinder | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| multivariate-math | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | **no** | ok | ok | ok |
| programmingFromTheGroundUp | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| smalltalk | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| smc | ok | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| spimulator | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| spimulator/pgu | ok | ok | **no** | ok | ok | **no** | **no** | **no** | **no** | **no** | ok | ok | ok | ok | **no** | – |
| texExpToPng | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | **no** |
| whitakers-words | ok | ok | **no** | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | – |

No container (no tracked Dockerfile next to a Makefile): billsNotes, differentialEquationsTrench, dotfiles, hearnBakerCarithers4thEdition, mathnotebooks, osbooks-algebra-1.

Out of scope: McNopperOpenGL (upstream project (never formatted or swept)); openglredbook4.5 (upstream project (never formatted or swept)); sb7code (upstream project (never formatted or swept)); runClaudeInContainer (a sandbox (runner), not a project); runCrushInContainer (a sandbox (runner), not a project).

## Reading the table

### False positives (the checker's, not drift)

- **format.sh status:** apue (an `if`/`elif` `cd` before one pipeline) and
  billsEmacsConfigs `haskell`, `java`, `scala` (one formatter call per branch) fail
  only when their one command fails. Real: billsEmacsConfigs `python` (`ruff check
  --fix` then `ruff format`; a lint failure exits 0) and duckgamevst (an `echo` after
  the clang-format pipeline hides its status). impo `openstax/tooling` uses `set -eu`:
  it fails, but stops at the first red step.
- **`ci-local` in a subfolder:** hanoi's `android`, `cpp`, `python`, `rust` and impo's
  subfolders sit under a repository root that has `ci-local`; programmingFromTheGroundUp
  has only `release.yml`, which `ci_local.py` leaves out. Not drift (so not a column).
- **`REPO_MOUNT` in Craft and gltron:** `SHELL_EXEC_ARGS` hard-codes `cd /craft` and
  `cd /gltron`, which is the mount; only the variable is missing.

### Deliberate variations

- **buildLineageOS:** Ubuntu 20.04, not Fedora (its `CLAUDE.md`, "Ubuntu 20.04, not
  Fedora"): no Fedora base or dnf cache by design.
- **billsEmacsConfigs:** one container per language, each mounting only its demo's
  source at `/root/texExpToPng` (the template names this selective mount as the
  documented exception). Markdown is formatted from the repository root by
  `tools/format-markdown.sh`, as imps does; its `CLAUDE.md` does not say so.
- **imps:** each container wraps a fetched upstream (`$(SRC)`, `$(WORK)` mounts), the
  N64 ports build on Ubuntu for their AppImages, and Markdown is formatted from the
  root by `tools/format-markdown.sh` (imps `CLAUDE.md`). The template's run-target
  shape (`CONTAINER_CMD`, `REPO_MOUNT`, `shell-exec`, `REQUIRE_IMAGE`, `shell.sh`) is
  mostly absent there; nothing records whether that is deliberate.
- **impo `study` and `study/quiz`:** build on the openstax tooling image (`ARG BASE`),
  so no Fedora `FROM` of their own; no `shell-exec`.

## Findings to act on

1. **`format.sh` hides a failure:** billsEmacsConfigs `python`, duckgamevst.
2. **Old mdformat copies** (from before `.mdformat-exclude`; the excludes are a toml
   `exclude` key that mdformat refuses below Python 3.13): CodeTheClassics,
   OpenGLSuperBibleV4Code, buildLineageOS, duckgamevst,
   essentialsOfProgrammingLanguages2ndEdition, graphicalcontainer, multivariate-math.
3. **`--skip-unavailable`:** CodeTheClassics, Craft, OpenGLSuperBibleV4Code, apue,
   gltron, whitakers-words, spimulator `pgu`. Every name they install resolves on
   Fedora 45 (`resolve.sh`, 2026-12-21), so dropping the flag hides nothing.
4. **spimulator `pgu`:** the drift programmingFromTheGroundUp had before its own pass
   (`tasks/archive/2026/12/21/template-conformance.md` there): no `shell-exec`, only
   `docs/` and `src/` mounted, `--skip-unavailable`, a multi-step `format.sh` without
   status, no `REQUIRE_IMAGE`.
5. **No `.dockerignore` where the Dockerfile copies a directory:** apue, texExpToPng,
   impo `openstax/tooling`, and 13 billsEmacsConfigs language containers.
6. **`CONTAINER_CMD` hard-coded to podman:** smc, epix-mirror, buildLineageOS.
7. **essentialsOfProgrammingLanguages2ndEdition:** `shell-exec` does not share
   `SHELL_RUN_FLAGS` with `shell`.
8. **Craft, gltron:** no `REPO_MOUNT` variable (cosmetic; see above).
9. **A decision, not a fix:** whether imps' wrapper containers and impo's `study`
   images should follow the template's run-target shape, or record why not.
