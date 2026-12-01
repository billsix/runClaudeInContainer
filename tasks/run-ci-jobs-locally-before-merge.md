# A `make cicd-tests` target in every project: run all CI jobs locally before merge

**Status:** in progress (go-ahead and answers 2026-12-01)
**Priority:** 3
**Difficulty:** 4
**Mirror:** github.com/billsix/runCrushInContainer `tasks/run-ci-jobs-locally-before-merge.md`

## BLUF

Each project whose CI is a set of `make` targets gets a local-only `make cicd-tests` target that
runs every one of them, in a freshly built image, and prints a pass/fail summary per job. It
starts by running a shared drift check that fails if a workflow names a `make` target that
`cicd-tests` does not run, so the target can't silently fall behind the CI files. The
conventions then say: before asking to merge, run `make cicd-tests` and report its summary.
Done means the tool, the rule in both sandboxes, and the target in every project that has CI.

## Context

- **What prompted it (2026-12-01):** in github.com/billsix/geometricalgebra, a batch ran
  `make test` and CI's `make check-format MINIMAL_IMAGE=1` before the merge request. CI's
  `generated` and `notebooks` jobs then failed on the merge. The cause looks transient (that
  repo's `tasks/ci-run-6693940e-generated-and-notebooks-failed.md`), but nothing local had run
  those two targets.
- **The current rule:** this repo's `entrypoint/dotfiles/.claude/CLAUDE.md`, "Run the repo's
  format gate before every commit", and "Once per batch … run CI's exact format command … in a
  freshly built image". Detail is in `tasks/reference/git-workflow-conventions.md`. It covers
  only the format job.
- **CI across the mounted repos (2026-12-01):** GitHub Actions only, no `.gitlab-ci.yml`
  anywhere. Repos with `.github/workflows/`: McNopperOpenGL, Programming3DComputerGraphics,
  geometricalgebra, hanoi, impo, spimulator and whitakers-words. galgebra has workflows too, but
  it is upstream-only and read-only. The container template says CI is a thin wrapper over the
  Makefile: each job is `checkout` then `run: make <target>`.
- **This task spans three repos**, per this repo's `CLAUDE.md` ("A task here may span three
  repos"):
  - this one;
  - runCrushInContainer, with its own mirror task;
  - the personal overlay in github.com/billsix/dotfiles, only if a personal exception comes up.

## Design (decided with the maintainer, William Emerison Six <billsix@gmail.com>, 2026-12-01)

The maintainer proposed the target. The agent added the drift check, the keep-going summary and
the fresh build. Reading the workflow files with a parser tool, or running them with `act`
(nektos/act), was considered and dropped. `act` would need Docker inside the nested podman to
reach `make` lines the agent can run directly.

1. **`make cicd-tests`, local only.** No workflow calls it. Its recipe:
   1. Runs the drift check (item 2).
   2. Builds the image fresh: `podman build --no-cache` through the project's own `image`
      target, with CI's flags (e.g. `MINIMAL_IMAGE=1`). CI always builds from scratch, and an
      older local image hid a renamed `ty` rule once
      (geometricalgebra `tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`).
   3. Runs each CI target with the same flags CI passes.
2. **The drift check: `tasks/reference/check_cicd_tests.py`.** A shared, vendored tool, with
   the `SHARED, VENDORED TOOL` banner, copied into each project's `tools/`.
   - It collects every `make <target> [VAR=val …]` from the `run:` lines in
     `.github/workflows/*.yml` and compares them with what `cicd-tests` runs. It reads the
     Makefile, or a variable such as `CICD_TESTS_TARGETS`; choose one in step 1 of the plan.
   - It fails and names each target or flag that is missing.
   - It also handles `.gitlab-ci.yml` `script:` lists, so a GitLab project works the same way.
   - Exclusions are a short list at the top of the script, each with a reason: jobs that must
     never run locally, such as a tag-triggered publish (impo's `release.yml`) or a job that
     needs `secrets.`.
   - Because `cicd-tests` runs it first, a hand edit to a workflow outside any session still
     turns the next `make cicd-tests` red.
3. **Keep going, then fail.** Plain make prerequisites stop at the first red job. The recipe uses
   the `status=0; cmd || status=1; … exit $status` shape instead: it runs every target, prints
   one line per job (`PASS check-format`, `FAIL check-notebooks`), and exits non-zero if any
   failed. This is the existing "A multi-step check script must propagate every step's failure"
   rule.
4. **The rule change.** "Before asking to merge, run `make cicd-tests` and report its summary."
   This replaces the "CI's exact format command" sentence. The format gate before every commit
   stays.
   - A job the drift check excludes is named in the merge request as unverified locally.
   - Cost: geometricalgebra's `test-full` takes about 35 minutes on a runner. That is acceptable
     once per batch.

## Plan

1. **Write `tasks/reference/check_cicd_tests.py`.** First read `tasks/reference/python-coding-standard.md`.
   Decide how it reads the target list: a `CICD_TESTS_TARGETS` variable is easier to parse than
   a recipe. Give it doctests covering a missing target, a flag mismatch and an excluded job.
2. **Add the target to geometricalgebra first** as the worked example. Its CI targets are
   `check-format`, `test-full`, `check-generated`, `check-regions` (from `checks.yml`) and
   `lean USE_LEAN=1` (from `lean.yml`, a different flag set). Run it there and record the timing.
3. **Write the rule.**
   - The container-template spec gets the target: the personal overlay's template, in dotfiles.
   - This repo's `entrypoint/dotfiles/.claude/CLAUDE.md` and
     `tasks/reference/git-workflow-conventions.md` get the merge rule.
   - The runCrush mirror task covers its copy.
4. **Roll out** to the other six repos with CI, one task per repo or one batch, as the
   maintainer prefers. Record where each vendored copy lives in this repo's `CLAUDE.md` list
   ("Where the vendored copies are").

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-01)

1. The target is named `ci-local`.
2. One batch: every repo with template-style CI gets it now, each on its own branch with its own task.
3. "Just run it yourself": the agent decides the rest unattended.

**Design change made during the work (the agent's call, under answer 3):** the tool reads the CI files and runs their
`make` lines itself, instead of the Makefile listing the targets and a check comparing that list with the workflows.
Both give the maintainer's `make ci-local`; this one has no list to fall out of step, so the drift check is not needed.
The Makefile still carries the per-repo part: the `--skip` entries with their reasons.

**Repos left out:** McNopperOpenGL and whitakers-words. Their workflows were written by their upstream authors
(Norbert Nopper; Martin Keegan) and are not make-target wrappers (a three-OS CMake matrix; apt-get then `make`). A
`ci-local` target there would edit upstream-owned build files for a gate that runs almost nothing.

## Open questions

1. **Name:** keep `cicd-tests`, or use `ci-local`? The target also runs format and generator
   checks, not only tests. (Recommended: either works; the drift check doesn't care.)
2. **Rollout:** add the target to all seven repos with CI in one batch after geometricalgebra,
   or one repo at a time as each is next worked on? (Recommended: one batch, so the rule is true
   everywhere at once.)
