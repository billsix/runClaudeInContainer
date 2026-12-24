# exampleRunClaude.sh: a commented-out line for every common way to launch

**Status:** done 2026-12-23 (asked for by William Emerison Six <billsix@gmail.com>, the
same day)

**Priority:** 3

**Difficulty:** 2

## What was asked

The maintainer copies launch commands out of `exampleRunClaude.sh` and wanted the other
typical ones there too, commented out, and a rule in `CLAUDE.md` that the project is
configured by environment variables and that its combinations are shown this way.

## What was done

- `exampleRunClaude.sh` keeps the main command active and lists, each as one complete
  line under a line saying when to use it: the RAM store, KVM, nothing reused from the
  host's images, one project only, no controllers, an extra environment variable, no
  nested podman, `shell-exec`, building the image, and the long-lived login.
- `CLAUDE.md`, "Conventions for changing this repo", has the rule. `README.md` points at
  the script.
- The same for runCrushInContainer is recorded in its
  `tasks/archive/2026/12/23/run-scripts-list-common-launches.md`.

## Verification

Each `make` line, taken from the script and uncommented, passed `make -n`; `sh -n` and
shellcheck are clean. No sandbox was launched with the variants.
