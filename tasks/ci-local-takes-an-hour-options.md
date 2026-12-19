# `make ci-local` takes over an hour in geometricalgebra: where the time goes, and options

**Status:** parked — option L was chosen and done (2026-12-19); the other options wait
for a decision

**Priority:** 3

**Difficulty:** 4

**Created:** 2026-12-19 (William Emerison Six <billsix@gmail.com>)

## BLUF

The rule "run `make ci-local` before asking to merge" costs about 75 minutes in
github.com/billsix/geometricalgebra, for a change of any size. Two thirds of that is not
checking the change: the same image is built from nothing six times (about 30 minutes),
and the test suite runs on one of the machine's 16 cores (32 minutes). This task lists
ten options, in this repo's shared tool and rule, in geometricalgebra's Makefile and
tests, and in how the agent works. Done means the maintainer has chosen, the chosen
options are tasks of their own (or done here), and the rule's text in
`tasks/reference/git-workflow-conventions.md` says what the gate now is.

## Context

- The rule: `tasks/reference/git-workflow-conventions.md`, "Run every CI job locally
  before asking to merge: `make ci-local`" (2026-12-01); it says "It is slow by design".
  The always-read copy is in `entrypoint/dotfiles/.claude/CLAUDE.md`.
- The tool: `tasks/reference/ci_local.py`, vendored into each project's `tools/`. It
  runs each `make` line of the CI files one after another (`run_job`), with
  `BUILDAH_LAYERS=false` so every `podman build` skips the layer cache. It has
  `--only FILE:JOB`, `--skip` and `--cached`.
- geometricalgebra's CI: `.github/workflows/checks.yml` (four jobs, five `make` lines)
  and `lean.yml` (one line, on `v*` tags only). Every target those lines name has
  `image` as a prerequisite. Its `ci-local` runs the Lean job too, by a decision
  recorded in its `tasks/archive/2026/12/01/add-ci-local-target.md`.
- A related open question, whether `act` should replace the tool:
  `tasks/evaluate-act-for-ci-local.md`.

## Where the time goes

Measured in the sandbox, nested, no layer cache. The 2026-12-19 run shared the machine
with a spimulator test run for part of it.

| job | `make` line | 2026-12-01 | 2026-12-19 | of which image build |
| -- | -- | -- | -- | -- |
| `format` | `check-format MINIMAL_IMAGE=1` | 4.2 min | 4.9 min | about 4 min |
| `test` | `test-full MINIMAL_IMAGE=1` | 32.7 min | 38.0 min | about 6 min; pytest itself 31.7 min |
| `generated` | `check-generated MINIMAL_IMAGE=1` | 4.7 min | 9.1 min | all but about 1 min |
|  | `check-regions MINIMAL_IMAGE=1` | 7.1 min | running when this was written | all but under 1 min |
| `notebooks` | `check-notebooks MINIMAL_IMAGE=1` | 8.7 min | not yet run | all but about 3 min |
| `lean` | `lean MINIMAL_IMAGE=1 USE_LEAN=1` | 14.9 min | not yet run | most of it (Mathlib is fetched into the image) |
| total |  | about 72 min |  | about 30 min of builds |

Three causes, largest first:

1. **pytest uses one core.** `pytest.ini` has no parallel runner and the image has no
   `pytest-xdist`; the machine has 16 cores. 1,508 tests took 1,903 s.
   geometricalgebra's `CLAUDE.md` says nearly all of that is the 3D symbolic frame tests
   marked `slow` (16 `slow` marks in four test files).
2. **The same lean image is built five times, plus the Lean image once.** Each `make`
   line's target depends on `image`, and with no layer cache each build repeats the dnf
   and pip installs: 4 to 6 minutes each for an image whose inputs did not change
   between the five builds.
3. **The Lean job runs on every merge request**, though CI runs it on tags only and most
   changes touch nothing under `proofs/`.

A fourth cost is not in the table: **the run was started three times on 2026-12-19.**
The tool runs in the working tree, which the containers mount. The agent stopped two
runs because more work was asked for on the same branch and the maintainer merged while
one was running, either of which changes the files under a running job.

## Options

Savings are estimates from the table, for geometricalgebra; none has been tried.

### In the shared tool (`tasks/reference/ci_local.py`, then every vendored copy)

- **A. Build fresh once, then reuse.** The first `podman build` of a run skips the layer
  cache, as now; later builds in the same run reuse the layers that first build made.
  Five builds become one fresh build and four that finish in seconds. Saves about 20
  minutes. What is lost: CI builds per job, so a download that fails one time in twenty
  is exercised once, not five times. What is kept: the one fresh build still installs
  today's version of every unpinned tool, which is what the rule's fresh build is for.
  The Lean image has a different build argument; its Lean layers must still be built
  fresh, which needs care (a layer cached days ago must not be reused).
- **B. Run on a snapshot, not the working tree.** The tool makes a clean copy of `HEAD`
  (`git worktree add` or `git clone` into a scratch directory), runs every job there and
  removes it. The maintainer can merge and the agent can keep working during a run, a
  finished run names the exact commit it checked, and `check-format`'s final `git diff`
  no longer depends on what is staged. It would have saved two restarts on 2026-12-19,
  over an hour. Cost: the generated `g*.py` are regenerated in the copy (each job
  already does that), and a gitignored input a job needs must be copied or rebuilt.
- **C. Run jobs side by side.** With B giving each job its own copy and A making the
  image builds cheap, the jobs can run at once, as they do on GitHub. The run then takes
  as long as its longest job. It needs one image build before the jobs start, since two
  builds at once corrupt the shared dnf cache mount
  (`tasks/reference/nested-run-and-gates.md`).
- **D. Honor the workflow's trigger.** The tool could leave out a workflow that runs
  only on tags (`on: push: tags:`) unless asked (`--tags`), reporting it as NOT RUN. For
  geometricalgebra that is the Lean job, about 15 minutes. It reverses the 2026-12-01
  decision to run it, so pair it with F.

### In geometricalgebra

- **E. Parallel tests.** Add `pytest-xdist` to the `dev` extra and `constraints.txt`,
  and `-n auto` to `test` and `test-full`. On 16 cores the 31.7 minutes should drop to a
  few (bounded by the longest single test, which is not measured yet); GitHub's runners
  have fewer cores and gain less. Risks to check: doctests and the symbolic tests share
  no state between tests, but sympy's cache is per process, so a test that was fast
  after a slow one may get slower; the `slow` threshold in `CLAUDE.md` is timed in a
  serial run.
- **F. Path-scoped Lean job.** `ci-local` runs the Lean job only when the branch changes
  `proofs/`, `Dockerfile`, `entrypoint/install-lean.sh` or the Lean pins (a Makefile
  test on `git diff --name-only master...HEAD`, passed to the tool as `--skip`); else
  the summary says SKIPPED with that reason. Saves about 15 minutes on most branches.
- **G. Make the slow tests cheaper or rarer.** The 3D symbolic frame tests are most of
  the suite's time. Either look at why they are slow (they compute with `Gn`, which
  simplifies every coefficient as it goes) or run them only when `src/gacalc/frame.py`,
  `base.py` or `gn.py` changed. The second changes what CI checks on a push, so it is a
  CI decision, not only a local one.
- **H. One image target for all five lines.** Not needed if A is done. Without A: a
  `CI_IMAGE_BUILT` guard so the second and later lines of a `ci-local` run skip the
  `image` prerequisite.

### In the rule and in how the agent works

- **I. Size the gate to the change** (the rule's text, and geometricalgebra's
  `CLAUDE.md`). Today every merge request pays the full run. A tiered rule: a change to
  docs and task files only runs the `format` job; a change that touches no image input
  (`Dockerfile`, `entrypoint/`, `constraints.txt`, `pyproject.toml`) may use `CACHED=1`
  if the local image is under some age; the full fresh run is for image changes and once
  a week. Whatever is not run is named in the merge request, as now. Risk: this is the
  gap the rule was written to close (an older image passed what CI failed, three pushes,
  2026-12-01); geometricalgebra has since pinned `ruff`, `ty` and `basedpyright`, which
  were the tools that drifted.
- **J. One run per sitting, started last.** No tool change. The agent gathers the
  branch's work, asks whether more is coming, and starts the run only then; several
  small tasks share one branch and one run. On 2026-12-19 three tasks each wanted their
  own run. B makes this matter less.
- **K. Let GitHub run it.** The maintainer pushes the branch; GitHub runs the four jobs
  at once, about 35 minutes, at no cost to this machine, and the agent reads the result
  from `https://api.github.com/repos/billsix/<repo>/actions/runs` (readable without a
  login; the logs are not). It needs a push by the maintainer before the merge, and it
  never runs the Lean job, which is tags only.

### What the gate was made for (added after the maintainer's question, 2026-12-19)

- **L. Run the fast suite locally, the full suite on GitHub.** `ci-local` exists because
  geometricalgebra's CI `format` job failed on three pushes while the local image
  passed: `ty`, then unpinned, had renamed a rule, and only a fresh image had the new
  version (geometricalgebra
  `tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`). The remedy was a fresh
  image and every job's own command. Rerunning the slow tests was not the point, and
  they are where the time is: `make test` ran 1,494 tests in 106 s on 2026-12-19, and
  the 15 tests it leaves out are about 30 of `test-full`'s 31.7 minutes. So the local
  gate could run `make test` in place of `make test-full` (a `ci-local` option that maps
  the one line, or a rule in geometricalgebra's `CLAUDE.md`), with `test-full` run
  locally only when `src/gacalc/frame.py`, `base.py`, `gn.py` or a `slow` test changed.
  GitHub still runs the full suite on every push. Saves about 30 minutes. `ruff`, `ty`
  and `basedpyright` are pinned in `constraints.txt` now, so the original cause is also
  closed where it started.

## Recommendation (the agent's, revised 2026-12-19)

L and A first. They keep what the gate was made for (one fresh image, every job's own
command) and drop what it was not (five more builds of the same image, and 30 minutes of
slow tests that the change usually cannot affect): about 75 minutes becomes about 13
(one build, format, the fast suite, the two generator checks, the notebooks check), plus
the Lean job. Then F, so the Lean job runs only when `proofs/` or the image changed, and
B, so a run no longer has to be stopped when the branch moves. E (parallel tests) is
still worth doing for `test-full` and for GitHub, but it is no longer what the local
gate waits on. C, G and I are not needed after these.

## Decision (William Emerison Six <billsix@gmail.com>, 2026-12-19)

The maintainer chose option L, asked for the change to be made in geometricalgebra alone
where possible, and asked for the shared docs to point at it in case another project
needs the same.

- **Done in github.com/billsix/geometricalgebra**, branch
  `ci-local-runs-the-fast-suite`: its `ci-local` target runs `make test` in place of the
  `test` job unless `FULL=1` is given or the branch changes a file in its
  `CI_LOCAL_SLOW_PATHS`. Record: its
  `tasks/archive/2026/12/19/ci-local-runs-the-fast-suite.md`.
- **Pointed at from** `tasks/reference/git-workflow-conventions.md` ("A project may run
  a fast stand-in for one slow job"), the always-read conventions of this repo and of
  github.com/billsix/runCrushInContainer, and the personal overlay in
  github.com/billsix/dotfiles.
- **Not chosen then:** A to K (F was chosen later the same day, below). The agent read
  "just change something in geometricalgebra" as leaving the shared tool alone, so A, B,
  C and D (all changes to `ci_local.py`) were not started; that reading is the agent's.

## Second decision (William Emerison Six <billsix@gmail.com>, 2026-12-19)

"yes, skip the Lean job when proofs and the image are unchanged": option F, done in the
same geometricalgebra branch (`CI_LOCAL_LEAN_PATHS`). An ordinary branch there should
now take about 30 minutes against 75. Measured the same day: 26 minutes, against 97 for
a full run (the Lean job took 27.9 minutes in that run, not the 15 of 2026-12-01, and
`test-full` 38.0). About 20 of the 26 are five builds of the same image, which option A
or `tasks/prebuilt-project-images-from-a-registry.md` would remove.

## What is left

Nothing is open. A, B, C, D (changes to `ci_local.py`), E (parallel tests), G, H, I, J
and K were not chosen. Take one up as its own task if 30 minutes is still too long; E is
the next largest saving and is also local to geometricalgebra.
