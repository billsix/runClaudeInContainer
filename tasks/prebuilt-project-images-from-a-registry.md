# Prebuilt project images: build on a tag, pull for development and CI

**Status:** proposed — not started; needs the maintainer's answers to the open questions

**Priority:** 5

**Difficulty:** 7

**Created:** 2026-12-19 (William Emerison Six <billsix@gmail.com>)

**Touches:** this repo (the rule, `tasks/reference/ci_local.py`, a new reference doc),
github.com/billsix/runCrushInContainer (mirrors of the same),
github.com/billsix/dotfiles (the personal overlay and the project template), and one
pilot project (github.com/billsix/geometricalgebra is proposed).

## BLUF

Every project today builds its own container image on the machine that uses it, and
`make ci-local` builds it again for every CI job. The maintainer wants the opposite
default: a project's image is built and pushed to the GitHub container registry when a
tag is pushed, and development and CI (local and on GitHub) pull that image instead of
building one. Building an image stays possible and becomes the exception. This needs a
way to notice that a change alters what the image is built from, and a convention for
giving such a change a new image version. Done means: a reference doc that states the
design, the template and shared tooling updated, one pilot project converted and
measured, and a rollout list for the others.

## The maintainer's request (2026-12-19, in his words)

> at some point, I think I want to have images not rebuilt by default for projects, but,
> for tags, have the projects build and push an image to a github container registry, on
> tag, and by default, have the cicd process for running locally, or all development
> (with the exception of making images), using that base container image for
> development. this would be good for teams, instead of for just myself, and would cut
> down on a lot of time. This however, would mean that we expect the dockerfile to not
> change much, so that the images are correct. This should not preclude our development
> from making changes to the dockerfile, it's just, we need to notice when we do, and
> make a new tag to the minor version like the z in (x.y.z).

And a clarification the same day:

> even though we copy files into the container during development, adding a new source
> file alone does not necessitate a new image built, given that we mount the source in
> for development.

He asked for the task to be written now and not started, and for a reference doc to be
part of the work.

## Context (read first)

### Why this came up

On 2026-12-19 three small geometricalgebra tasks each needed a `make ci-local` before a
merge request. One run was measured at about 97 minutes:

| job | `make` line | time | of which image build |
| -- | -- | -- | -- |
| `format` | `check-format MINIMAL_IMAGE=1` | 4.9 min | about 4 min |
| `test` | `test-full MINIMAL_IMAGE=1` | 38.0 min | about 6 min (pytest 31.7 min) |
| `generated` | `check-generated MINIMAL_IMAGE=1` | 9.1 min | about 8 min |
|  | `check-regions MINIMAL_IMAGE=1` | 8.4 min | about 8 min |
| `notebooks` | `check-notebooks MINIMAL_IMAGE=1` | 8.7 min | about 6 min |
| `lean` | `lean MINIMAL_IMAGE=1 USE_LEAN=1` | 27.9 min | most of it (Mathlib is fetched into the image) |

Roughly 55 of those minutes built images whose inputs had not changed. The same day two
cheaper cuts were made in geometricalgebra's own `ci-local` target (the fast suite
stands in for `test-full`; the Lean job runs only when `proofs/` or an image input
changed). Those are recorded in `tasks/ci-local-takes-an-hour-options.md` and in
geometricalgebra's `tasks/archive/2026/12/19/ci-local-runs-the-fast-suite.md` (or
`tasks/ci-local-runs-the-fast-suite.md` if not yet archived). This task is the larger
change behind them: stop building at all in the common case. With a pulled image the
five `checks.yml` lines above would cost about 4 minutes of image work in total (one
pull, if not already present) instead of about 32.

### How images are built and used today

- **The template.** Each project has a `Dockerfile`, a `Makefile` of `podman run --rm`
  targets and `entrypoint/` scripts. `make image` runs `podman build` on the developer's
  machine. Nearly every other target has `image` as a prerequisite or assumes the image
  exists. The tier-by-tier spec is the personal template, github.com/billsix/dotfiles
  `.ai-coding-conventions.personal.template.md`.
- **Source is mounted, not baked.** Run targets mount the checkout
  (`-v $(CURDIR):/<project>`), so the container sees the working tree.
  geometricalgebra's `Dockerfile` also does `COPY src`, `COPY tools` and an editable
  `pip install` near its end; at run time the mount shadows that copy.
- **Build flags change the image's content.** `USE_EMACS`, `BUILD_DOCS`, `USE_JUPYTER`,
  `USE_LEAN`, `USE_EPIX`, `USE_SPYDER`, `USE_TEX_LABELS` in geometricalgebra;
  `MINIMAL_IMAGE=1` turns the optional ones off. Its full image is 17.4 GB, a lean one
  15.2 GB with Lean. All variants share one name, `localhost/gacalc:latest`, so a lean
  build replaces a full one (`tasks/reference/minimal-nested-images.md`).
- **CI builds per job.** A GitHub job is `checkout` then one `make` line, and the
  target's `image` prerequisite builds the image on the runner (about 7 minutes for
  geometricalgebra). `tools/ci_local.py` (canonical: `tasks/reference/ci_local.py`)
  repeats those lines locally with `BUILDAH_LAYERS=false`, so each build skips the layer
  cache.
- **Why local CI builds fresh** (`tasks/reference/git-workflow-conventions.md`, "Run
  every CI job locally before asking to merge"): on 2026-12-01 geometricalgebra's CI
  `format` job failed on three pushes because Fedora's unpinned `ty` had renamed a rule;
  a four-day-old local image had the older `ty` and passed. The rule answers that by
  building what CI builds. geometricalgebra has since pinned `ruff`, `ty` and
  `basedpyright` in `constraints.txt`; the dnf packages are not pinned in any project.
- **Nested builds and the host store.** Inside the sandbox the host's image store is
  mounted read-only as an additional store, so a host image is reused without a pull or
  a build; the nested store itself is ephemeral
  (`tasks/reference/nested-run-and-gates.md`, `tasks/reference/nested-podman-design.md`,
  `tasks/reference/image-build-and-storage-pipeline.md`).
- **Offline use.** github.com/billsix/runCrushInContainer supports an airgapped rebuild
  from vendored sources, and projects have `image-export` / `image-import` targets
  (`podman save` / `podman load`).

### Prior art in the maintainer's own projects

github.com/billsix/Programming3DComputerGraphics already pushes its image to `ghcr.io`
on a `v*` tag: `.github/workflows/release.yml` logs in with the workflow's own
`GITHUB_TOKEN` (`permissions: packages: write`), then runs `make image-push`
(`IMAGE_REF ?= ghcr.io/billsix/$(CONTAINER_NAME)`). Its task,
`tasks/github-actions-release-ci.md`, was written 2026-09-17 and is still marked as
needing the maintainer's test on a real tag push. Nothing pulls that image yet. It is
the starting point for the push half; read it before designing.

### Which mounted projects have CI and a Dockerfile (surveyed 2026-12-19)

| project (GitHub) | Dockerfiles | `ci-local` | last tag | note |
| -- | -- | -- | -- | -- |
| billsix/geometricalgebra | 1 | yes | `v0.1.1` | largest image; proposed pilot |
| billsix/spimulator | 2 | yes | `v9.1.21` | image build compiles and tests the source |
| billsix/Programming3DComputerGraphics | 1 | yes | `v0.0.3` | already pushes on a tag |
| billsix/towersofhanoi | 5 | yes | none | several images (per language) |
| billsix/impo | 4 | yes | none |  |
| billsix/whitakers-words | 1 | yes | `v1.99.0` |  |
| billsix/OpenGL | 1 | no | `v3.2.9` | upstream project; out of scope |

### Standing rules this design must respect

- **No push credential enters a container.** The maintainer pushes from the host; an
  agent never pushes (`tasks/reference/git-workflow-conventions.md`, "Pushing is mine").
  Pushing an image is a push. In this design the only thing that pushes an image is a
  GitHub workflow, using the token GitHub gives that run; the maintainer triggers it by
  pushing a tag from the host.
- **CI is a thin wrapper over `make`.** Anything CI does is a `make` target that runs
  locally; only registry login and release creation live in YAML.
- **Never format or change third-party and upstream-only repos.**

## What "the image changed" means

The central definition, from the maintainer's clarification: **an image needs rebuilding
when one of its inputs changes, and source that is mounted at run time is not an
input.**

- **Inputs** (geometricalgebra as the example): `Dockerfile`, `.dockerignore`, every
  `entrypoint/` script a `RUN` executes, `constraints.txt`, the dependency tables of
  `pyproject.toml`, `proofs/lean-toolchain`, `proofs/lakefile.toml`,
  `proofs/lake-manifest.json`, the pinned commits in `ARG` lines, and the build
  arguments.
- **Not inputs:** `src/`, `tests/`, `tools/`, `notebooks/`, `book/`, task and doc files.
- **Files that are both.** `pyproject.toml`: a new dependency is an input change; a
  version bump or a new source file is not. `entrypoint/dotfiles/`: baked into the
  image, used only by an interactive shell. The check has to tell these apart or it
  fires on every release.
- **Baked source that the mount shadows.** The editable install records metadata at
  build time (entry points, the package's version). A new console script or a changed
  package layout can need a reinstall even though no dependency changed.
- **Things that change with no file changing:** the Fedora base image and every unpinned
  dnf package move underneath the same `Dockerfile`. A prebuilt image freezes them at
  build time. That removes the 2026-12-01 class of surprise (a tool changing between two
  builds) and adds a different one (an image that falls behind security updates).

## Design options

Each group is one decision. Options within a group are alternatives unless it says
otherwise. Nothing here has been tried.

### 1. What is published

- **1a. The existing image, as built.** Simplest; it is what
  Programming3DComputerGraphics pushes. The image then contains a copy of the source at
  the tagged commit, which the mount hides in development but which is wrong for any
  other commit if someone runs it without the mount.
- **1b. A base stage that stops before the source is copied.** The `Dockerfile` gets a
  named stage ending after the dependencies; `make image-base` builds it and that is
  what is pushed. Development runs it with the mount. A second, thin stage (`FROM base`,
  `COPY src`, install) remains for anyone who wants a self-contained image. The base
  cannot go stale against the source. Cost: the editable install has to happen at
  container start or be replaced by `PYTHONPATH` (each project's entrypoint already has
  a way; geometricalgebra's run targets re-run the generator each time).
- **1c. Per-project choice**, documented in the reference doc, with 1b as the default.

### 2. How an image is named, and how a checkout finds its image

- **2a. By version tag only.** `ghcr.io/billsix/<name>:1.2.3`, and a file in the repo
  (or a Makefile variable) names the version this commit wants. Matches the request most
  directly. A person must notice an input change and bump the version.
- **2b. By a hash of the inputs.** A tool hashes the input files and build arguments;
  the image is tagged `:in-<hash>`. Every checkout computes its own hash and asks for
  that tag: present locally, use it; in the registry, pull it; in neither, build it.
  Nobody has to notice anything: a branch that edits the `Dockerfile` gets a different
  hash and builds locally, and after the next tag its image exists for everyone. Version
  tags are added as aliases for people. Cost: a tool to write and vendor, and the input
  list must be right.
- **2c. Both: a hash to detect, a version to name.** The repo commits a small file (say
  `image.lock`) holding the image version and the input hash it was built from. A
  format-gate check recomputes the hash; a mismatch fails with "the image inputs
  changed: bump the image version". This is the request as stated (notice, then make a
  new version) with the noticing done by a gate. The lock can also hold the image's
  digest, so a pull is by digest and cannot be redirected.
- **2d. `:latest` only.** Not recommended: a checkout from last month would get today's
  image.

### 3. The version scheme for images

The request says a `Dockerfile` change gets a new last component, "the z in (x.y.z)".

- **3a. The project's own version.** An input change forces a patch release of the
  project. For a published library (geometricalgebra is `gacalc` on PyPI, 0.1.1) that
  means PyPI releases whose only change is the development image, or tags that are not
  PyPI releases.
- **3b. A separate image version**, e.g. tags `image-v1.0.3`, independent of the
  package's version. A project release tag does not rebuild the image unless the inputs
  changed. Cost: two version lines per project.
- **3c. Date-based image tags** (`2026.12.19`), for projects with no releases
  (towersofhanoi and impo have no tags).
- **3d. The package version plus a build suffix** (`0.1.1-img2`).

### 4. Which variants are published

The build flags multiply the images.

- **4a. One image, everything on** (the full 17.4 GB for geometricalgebra). One name,
  one pull, large.
- **4b. One lean image, for CI and gates only**; the editor and book toolchains stay a
  local build for whoever wants them.
- **4c. A small fixed set:** `-minimal` (what CI's `checks.yml` needs), `-lean`
  (`USE_LEAN=1`), `-full`. Tag suffixes, or separate package names.
- **4d. Layered images:** `minimal` is the base of `lean` and of `full`, so a machine
  with `full` already has the others' layers. Needs the `Dockerfile` reordered so the
  optional features come last, which mostly matches the "least volatile first" order
  already.

### 5. When an image is built and pushed

- **5a. On a version tag**, as requested (`on: push: tags`).
- **5b. On a schedule as well** (weekly), to pick up Fedora updates, producing a new
  image version with unchanged inputs. Without this, an image ages until someone edits
  the `Dockerfile`.
- **5c. On a merge to `master` that changes an input**, pushing `:in-<hash>` without a
  version tag (pairs with 2b), so the window in which everyone builds locally is short.
- **5d. Manually** (`workflow_dispatch`), for the first image and for rebuilds.

### 6. What development does

- **6a. `make image` pulls; `make image-build` builds.** The familiar command becomes
  the cheap one. Every target that depends on `image` keeps working.
- **6b. `make image` keeps building; a new `make image-pull` pulls**, and gate targets
  depend on a new `image-present` that pulls only when the image is absent. Less
  surprising for existing habits, one more name.
- **6c. Resolution order inside one target:** the right image is already in a local
  store (including the sandbox's read-only host store) → use it; else pull; else, when
  the registry has none (a branch with changed inputs, or offline) → build, saying so.
- **Offline and airgap:** `image-export` / `image-import` carry a pulled image across;
  the airgapped rebuild from vendored sources stays as it is. A pull must never be the
  only way to get an image.

### 7. What CI does

- **7a. GitHub jobs pull the image** instead of building it: each of geometricalgebra's
  four jobs saves about 7 minutes, and all jobs test in the same image.
- **7b. A branch that changes an input builds in CI**, from the branch, as today. With
  2b or 2c the workflow can tell (the hash has no image). The project needs both paths
  working.
- **7c. `tools/ci_local.py`** stops forcing `BUILDAH_LAYERS=false` when the image is a
  pulled one: there is nothing to build. Its "fresh images" promise becomes "the same
  image CI uses", which is a stronger statement than today's (today it is the same
  `Dockerfile` built on a different day).
- **7d. A periodic fresh build remains somewhere** (5b), so drift in the unpinned
  packages is found by a scheduled job and not by a release.

### 8. Who can pull

- **8a. Public packages** for public repos: anyone can `podman pull` with no login. This
  is what makes it useful to a team or a student.
- **8b. Private packages** need a read token on every machine. The sandbox must never
  hold a token that can push; a read-only token in the sandbox is a separate decision
  (`tasks/reference/claude-config-layering.md` for how secrets are passed today).

### 9. The sandboxes themselves

runClaudeInContainer's and runCrushInContainer's own images (about 460 packages each)
are built on the host by the maintainer.

- **9a. Out of scope**; projects only.
- **9b. In scope later:** a team adopting the sandbox would pull it. The image bakes
  `entrypoint/dotfiles/`; the personal overlay is mounted, not baked, so nothing
  personal would ship, but that must be checked file by file before any push.

## Recommendation (the agent's, to be argued with)

2c (a committed lock with version, input hash and digest, checked by the format gate),
1b (publish a base stage without source), 3b (a separate image version), 4d with two
published variants to start (`minimal` and `full`), 5a plus 5b and 5d, 6c, 7a to 7d, 8a,
9a. Pilot on geometricalgebra, where the saving is largest; spimulator second, because
it is the hard case (below).

## Known hard cases

- **spimulator's image build is its test gate.** The `Dockerfile` compiles the simulator
  and runs every meson suite and the sanitizer builds during `podman build`; CI's `test`
  job is `make image`. There the source is an image input. It needs a toolchain stage
  (published) and the build-and-test moved to a run against the mount, or it stays as it
  is and only its `format` job uses a pulled image.
- **towersofhanoi has five Dockerfiles** and impo four: one image per language or book.
  Each is its own package.
- **Large layers.** geometricalgebra's image is 15 to 17 GB with TeX, Lean/Mathlib and
  the editor. Registry limits on layer and package size, pull time on a home connection
  and a runner's disk all need measuring before choosing 4a.
- **Architecture.** Images are built on x86_64. A Mac (the maintainer has a Mac Studio;
  a team may have laptops) needs arm64 images or emulation.
- **The first image.** A project with no image yet must build locally; the lock file
  cannot name a digest until the first push. The bootstrap order needs writing down.
- **A branch that changes inputs before its tag exists.** Everyone on that branch builds
  locally (or CI pushes `:in-<hash>`, 5c). The merge request should say the image
  changed and that a new image version is owed, the way `CHANGELOG.md` entries are owed.
- **Redistribution.** Pushing an image publishes binaries of everything in it (Fedora
  packages, TeX, Mathlib, epix, fonts). Check each project's image for anything whose
  licence restricts redistribution before making a package public.
- **`podman` and `docker`.** Runners use docker (`CONTAINER_CMD` falls back to it);
  pulls and digests must work with both.

## Deliverables

1. **A reference doc**, `tasks/reference/prebuilt-project-images.md`: the definition of
   an image input, the naming and version scheme, the lock file, the resolution order,
   the CI and `ci-local` behaviour, the offline path, the bootstrap, and the hard cases.
   Mirrored to github.com/billsix/runCrushInContainer.
2. **A shared tool** (if 2b or 2c): computes the input hash and checks the lock;
   canonical in `tasks/reference/`, vendored into projects' `tools/` like `ci_local.py`.
3. **`tasks/reference/ci_local.py`** updated for pulled images (7c), then every vendored
   copy re-copied (the list is in this repo's `CLAUDE.md`).
4. **Rule text:** `tasks/reference/git-workflow-conventions.md` ("Run every CI job
   locally", "Fresh images"), `tasks/reference/nested-run-and-gates.md` (when a nested
   `make image` builds), `entrypoint/dotfiles/.claude/CLAUDE.md` and runCrush's
   equivalent.
5. **The template:** github.com/billsix/dotfiles
   `.ai-coding-conventions.personal.template.md` (the Makefile and Dockerfile tiers) and
   a sentence in `.ai-coding-conventions.personal.md`.
6. **The pilot project** converted, with before and after timings for `make ci-local`, a
   GitHub run, and a cold `make image` on a second machine.
7. **A rollout list** for the other projects, each its own task.

## Suggested phases (once the questions are answered)

1. Read Programming3DComputerGraphics' `release.yml`, `image-push` target and task; have
   the maintainer push a test tag there to learn what actually works on GitHub.
2. Verify the registry facts marked "to verify" below, with sources, in the reference
   doc.
3. Write the reference doc as a design, before any code.
4. Pilot: Dockerfile stage, lock and check tool, pull-or-build `make` logic, workflows.
5. `ci_local.py` and the rule text.
6. Template and overlay; rollout tasks.

## To verify (not checked; stated from memory, 2026-12-19)

- That packages in `ghcr.io` for a public repository are free to store and pull, and
  what the size limits on a layer and on a package are.
- That a workflow's `GITHUB_TOKEN` with `packages: write` can create a package on first
  push, and that the new package's visibility defaults to private (so 8a needs a manual
  step once per package).
- That an anonymous `podman pull` of a public `ghcr.io` package works with no login, and
  any rate limit on it.
- How to build an arm64 image on GitHub's runners, and the time it takes.
- Whether `podman pull` by digest works against an additional (read-only) image store,
  so the sandbox reuses a host-pulled image.
- The pull time of a 15 GB image on the maintainer's connection against the 7 to 28
  minute builds measured above.

## Open questions

01. Is the image version the project's own version (3a) or a separate image version
    (3b)? The agent recommends separate.
02. Should a gate detect an input change by hash and fail until the image version is
    bumped (2c), or should the hash select the image with no bump needed (2b)? The agent
    recommends 2c.
03. Should the published image contain the project's source (1a) or stop before it (1b)?
    The agent recommends 1b.
04. Which variants are published: one full image (4a), one lean (4b), or a set (4c/4d)?
05. Should `make image` become the pull and `make image-build` the build (6a), or should
    `make image` keep building (6b)?
06. Should a scheduled job rebuild the image to pick up Fedora updates (5b), and how
    often?
07. Are the packages public (8a)?
08. Is geometricalgebra the pilot?
09. Are the sandbox images in scope (9b) or projects only (9a)?
10. Do Macs (arm64) need to pull these images?
11. For spimulator, should the build-and-test move out of the image build?
12. Should the existing Programming3DComputerGraphics release workflow be tested on a
    real tag first, as phase 1 proposes?
