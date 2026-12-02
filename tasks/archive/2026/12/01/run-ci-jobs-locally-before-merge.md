# A `make ci-local` target in every project: run all CI jobs locally before merge

**Archived:** 2026-12-01

**Mirror:** github.com/billsix/runCrushInContainer
`tasks/archive/2026/12/01/run-ci-jobs-locally-before-merge.md`

Every project whose CI is a set of `make` targets got a local-only `make ci-local`
target. It runs every CI job's `make` lines with images built without the layer cache
and prints a PASS/FAIL line per job. The conventions now say: before asking to merge,
run `make ci-local` and put its summary in the request. The rule, the tool and its
behaviour are in `tasks/reference/git-workflow-conventions.md`, "Run every CI job
locally before asking to merge".

## Why

On 2026-12-01, CI's `generated` and `notebooks` jobs failed on a
github.com/billsix/geometricalgebra merge. That batch had run `make test` and CI's
format command locally, and nothing else. The failure turned out to be transient
(geometricalgebra
`tasks/archive/2026/12/01/ci-run-6693940e-generated-and-notebooks-failed.md`), but no
local run had covered those jobs.

## Decisions

- The maintainer, William Emerison Six <billsix@gmail.com>, proposed the target (as
  `cicd-tests`), with a check on every workflow change that its prerequisites still
  matched CI. On 2026-12-01 he answered the open questions: name it `ci-local`; roll it
  out in one batch, each repo on its own branch with its own task; and "just run it
  yourself", leaving the rest to the agent.
- **The tool reads the CI files instead of a Makefile list checked against them** (the
  agent's call). `tasks/reference/ci_local.py` parses `.github/workflows/*.yml` and
  `.gitlab-ci.yml` each run and runs every step that is all `make` lines. A new CI job
  is picked up with no edit, so the planned drift check (`check_cicd_tests.py`) was not
  written. The Makefile keeps only the per-repo `--skip` entries, each with a reason.
- **Fresh images through `BUILDAH_LAYERS=false`**, which was checked to make
  `podman build` skip the layer cache. It works through every project's own `image`
  target with no Makefile change.
- Running the workflows with `act` (nektos/act) was dropped: it would need Docker inside
  the nested podman to reach `make` lines the tool runs directly.
- **Left out:** McNopperOpenGL and whitakers-words. Their CI was written by their
  upstream authors (Norbert Nopper; Martin Keegan) and is not make-target wrappers (a
  three-OS CMake matrix; apt-get then `make`). No mounted repo uses GitLab CI; galgebra
  is upstream-only.

## What was done

- This repo: `tasks/reference/ci_local.py` (shared, vendored, with doctests; ruff and ty
  clean), the rule in `entrypoint/dotfiles/.claude/CLAUDE.md` (it replaces "once per
  batch, run CI's exact format command"), the reference section, and the tool in
  `CLAUDE.md`'s vendored-tool list and "Where the vendored copies are".
- runCrushInContainer: the same rule and two byte-identical copies of the tool (its
  mirror task).
- github.com/billsix/dotfiles: a `ci-local` target bullet and a conformance-checklist
  question in `.ai-coding-conventions.personal.template.md`.
- Five projects, each on branch `ci-local` with its own task doc, now archived:
  geometricalgebra, Programming3DComputerGraphics, hanoi
  (github.com/billsix/towersofhanoi), impo and spimulator.

## First runs (2026-12-01, nested, no layer cache)

| repo | jobs | result | time |
| -- | -- | -- | -- |
| geometricalgebra | 5 | all PASS | ~72 min |
| Programming3DComputerGraphics | 2 + `release.yml` not run (secrets) | PASS | ~11 min |
| hanoi | 13 | all PASS after a fix | ~50 min |
| impo | 1 + `release.yml` skipped | PASS after a fix | \<1 min |
| spimulator | 2 | all PASS | ~6 min |

Two real problems surfaced, both now in the reference section:

- **impo:** Fedora's unpinned `ty` 0.0.107 renamed the rule for
  `from lxml import etree`, so `make type-check` failed in a fresh image, and CI would
  have failed on its next push. The suppressions were renamed; pinning `ty` there is
  proposed to the maintainer, not done.
- **hanoi:** GitHub's release-asset CDN sometimes answers HTTP 618, which failed the
  Deno download in the rust image twice. Its downloads now use
  `curl --retry 5 --retry-all-errors`.

Per-repo tables are in each repo's archived `add-ci-local-target.md`.
