# Check every project in the fleet against the container template

**Completed:** 2026-12-21, on branch `fleet-template-conformance-check` (William
Emerison Six <billsix@gmail.com>: "make a follow up task in runClaudeInContainer to do
the same test for all my repos in /mnt/sda1/", then "go ahead with the fleet conformance
check").

## What was done

- **The record:** `tasks/review/2026/12/21/fleet-template-conformance.md` (frozen): 65
  containers in 29 of 35 owned repositories, 60 in scope in 24, one row each against the
  ten checks of programmingFromTheGroundUp's 2026-12-21 pass, the deliberate variations
  read from each repository's `CLAUDE.md`, and nine findings.

- **The fixes,** each on a `template-conformance-2026-12-21` branch (spimulator:
  `pgu-container-conformance`; programmingFromTheGroundUp: `mdformat-toml-comment`),
  each with its own archived task citing the record:

  | Repository | Findings fixed |
  | -- | -- |
  | billsEmacsConfigs | 1 (`python/format.sh` status), 5 (13 `.dockerignore`s), `CLAUDE.md` Markdown note |
  | duckgamevst | 1 (`format.sh` status), 2 (mdformat) |
  | CodeTheClassics, OpenGLSuperBibleV4Code | 2, 3, and a `~/.gnupg` mount (below) |
  | graphicalcontainer, multivariate-math, essentialsOfProgrammingLanguages2ndEdition | 2 |
  | Craft, gltron | 3, 8 (Craft also: `CLAUDE.md` said Fedora 44) |
  | apue | 3, 5 |
  | spimulator `pgu/` | 4 (and its own image name; the appendix's `examples/` mount) |
  | texExpToPng, impo `openstax/tooling` | 5 |
  | smc, epix-mirror | 6 |
  | programmingFromTheGroundUp | the downstream `.mdformat.toml` comment |

- **Finding 9** (does imps' and impo's wrapper shape follow the template?) is a decision
  for the maintainer, filed as proposed tasks: imps
  `tasks/wrapper-containers-run-target-shape.md`, impo
  `tasks/study-containers-run-target-shape.md`.

- **Skipped:** buildLineageOS (the maintainer's staged, uncommitted work) and
  whitakers-words (a rebase in progress); both appear in the record's findings 2, 3 and
  6\.

## Findings the record got wrong, or missed

- **Finding 7 was a false positive:** essentialsOfProgrammingLanguages2ndEdition's
  `shell` and `shell-exec` already share one flag variable; it is named `RUN_FLAGS`.
- **Missed: a `~/.gnupg` mount.** CodeTheClassics and OpenGLSuperBibleV4Code mounted the
  host's `~/.gnupg` into `make shell`, which the template spec forbids (no signing key
  in a container). `check.py` has no check for it; the next fleet check should add one
  (any `.gnupg`, `.ssh` or `SSH_AUTH_SOCK` in a Makefile).
- **Missed: spimulator `pgu/` could not build its appendix** in its own container: the
  includes reach the repository's `examples/`, which was not mounted (65 warnings).

## Decisions

1. The record is frozen; the corrections above live here and in the per-repository
   done-records, not in it.
2. The scripts in `tasks/adhoc/fleet-template-conformance-check/` stay (not `git rm`):
   the record cites `check.py` as its method, and the next fleet check reruns them.
   `drop_gnupg_and_skip_unavailable.py` and `update_mdformat_copies.py` made the fixes;
   both are idempotent (a second run changes nothing).
3. Each image whose install list or build context changed was rebuilt nested, one at a
   time (CodeTheClassics, OpenGLSuperBibleV4Code, apue, gltron with its sanitizer gate,
   Craft, billsEmacsConfigs `python`, spimulator `pgu`, texExpToPng, impo tooling); all
   built. Repositories whose change was only mdformat or a Makefile variable were
   checked by `make -n` and the pinned mdformat instead.
