# Build-time bind mounts for install scripts (`RUN --mount=type=bind` instead of `COPY`)

**Reference document.** What is known about supplying a build-only script to the one
`RUN` that needs it with a bind mount, instead of copying it into the image first.
Measured 2026-11-26 with podman 6.2.0 / buildah 1.46.1 nested in the sandbox (William
Emerison Six <billsix@gmail.com>). The research task is
`tasks/archive/2026/11/27/install-scripts-bind-mount-at-build-instead-of-copy.md`.

## Verdict

**The `COPY` is not required: build-only scripts are bind-mounted.** A per-script bind
mount does everything the `COPY` did for a build-only script and leaves nothing behind
in the image. It works nested in the sandbox. On an SELinux-enforcing host it may need
the `z` option, depending on the files' label: see "SELinux" below, which also holds the
chosen way to pass it to podman only. The Dockerfile contract
(github.com/billsix/dotfiles `.ai-coding-conventions.personal.template.md`, "Dockerfile
contract") states the rule; this repo's `Dockerfile`,
github.com/billsix/runCrushInContainer `client/Dockerfile` and
github.com/billsix/geometricalgebra `Dockerfile` are converted; each other project has a
`tasks/install-scripts-bind-mount-at-build.md`.

**Docker builds the same form.** Some projects build their Dockerfile with Docker in
GitHub Actions (geometricalgebra's `checks.yml` and `lean.yml`). Measured on the
maintainer's host with Docker 29.9.3, SELinux enforcing: the plain mount builds, an
unchanged script reuses its layer, and an edited script re-runs it. Docker **rejects**
`z` and `Z` on the mount (`invalid field 'z' must be a key=value pair`), so neither may
be written into a Dockerfile literally.

## The shape

```dockerfile
RUN --mount=type=bind,source=entrypoint/01-install-base.sh,target=/usr/local/bin/01-install-base.sh \
    --mount=type=cache,target=/var/cache/libdnf5 \
    --mount=type=cache,target=/var/lib/dnf \
    /usr/local/bin/01-install-base.sh
```

- **One mount per script, on the `RUN` that invokes it.** `source` is relative to the
  build context.
- **Keep the target path the script had under `COPY`**, so the `RUN` body does not
  change.
- The mount is read-only by default, which is what an install script needs.

## What was measured (podman 6.2.0)

Throwaway two-script Dockerfile, then a full build of geometricalgebra.

| Question | Result |
| -- | -- |
| Edit the mounted script: does its `RUN` re-run? | Yes. The mounted file's content is part of the layer's cache key. |
| Edit script B: does script A's layer re-run? | No, with one mount per script. |
| Mount the whole `entrypoint/` directory into each `RUN`, edit script B | Script A's layer re-runs too. A directory mount keys every such layer on every file in it, so mount single files. |
| `touch` the script (modification time only) | Cache hit. |
| `chmod` the script (mode only) | Cache miss: the mode is part of the key. |
| Script is mode 644, invoked by path | Fails, `Permission denied`: a mount keeps the host mode (`COPY` does too). Committed install scripts stay executable; `bash <script>` also works. |
| Is the script left in the image? | No. `/usr/local/bin` holds no install scripts afterwards. |
| `.dockerignore` excludes `entrypoint/` | The mount still works. A `COPY` of the same file fails (`filtered out using .dockerignore`). So a context that excludes `entrypoint/` no longer needs `!` re-includes for mounted scripts. |
| Write through an `rw` mount | Succeeds inside the `RUN`, does not reach the host context. |
| `z`, `Z`, `relabel=shared`, `relabel=private`, `ro`, `rw` on the mount | All accepted by podman. |
| Mount with no `source` | Mounts the whole build context at the target. |

**Full-project trial, github.com/billsix/geometricalgebra.** Its 5 `COPY` instructions
for 12 install scripts became 12 mounts on 7 `RUN` instructions (conversion script:
`tools/convert_install_copy_to_bind_mount.py`). A default-flag `make image` built all 31
steps nested in 16 minutes, with Lean, ePiX and texExpToPng installed; the image has 7
`COPY` layers where the previous one had 12. `make test` against that image: 1412
passed, 3 skipped.

**The two sandbox images.** This repo's `Dockerfile` (3 scripts) and
github.com/billsix/runCrushInContainer `client/Dockerfile` (6 scripts) were converted
with the same tool and built nested with default flags: 42 and 18 minutes, both exit 0,
`make format` green against each, and neither image holds an install script in
`/usr/local/bin`.

**The fleet, 2026-12-04 (overnight batch).** 17 more repositories, each on its own
`overnight-2026-12-04` branch with a done-record in its archive; every image built
nested with its default flags (plus `USE_EMACS=1` in multivariate-math) and passed its
gate, except buildLineageOS, whose last step (mdformat on Ubuntu 20.04) had failed since
before the change; mdformat moved to a Fedora image of its own there (that repository's
`tasks/archive/2026/12/04/mdformat-step-breaks-the-ubuntu-20-04-image.md`). imps waits
(its N64 images, and a staged change of its own). What the run taught:

- **The conversion tool** removes a `COPY` only when every source has an install or
  build script's name (`0N-install-*.sh`, `install-*.sh`, `0N-build-*.sh`), with the
  destination `/usr/local/bin/`, `/usr/local/bin`, or the script's own path there. A
  `COPY` that also carries a script the container runs (`build.sh`, `run.sh`,
  `format.sh`) stays; until 2026-12-04 the tool removed it.
- **By hand:** a build-only script with another name (`buildDebug.sh` where only the
  image-build `RUN` calls it), a pip requirements file (drop the `rm` after the install:
  a mounted file cannot be removed and never reaches the layer), and a script that runs
  a sibling (multivariate-math's `02-install-emacs.sh` runs `install-basedpyright.sh`,
  which reads its requirements file: mount all three).
- **Flag-gated scripts** run only when their flag is on; build with it on once, or the
  mount of a gated script is unverified.

## SELinux: pass `z` to podman only, through a build argument

**Chosen** (William Emerison Six <billsix@gmail.com>, 2026-12-23): the Makefile gives
podman the `z` option through a build argument, and gives Docker nothing. Not rolled out
yet; the work is `tasks/selinux-support-across-containers.md`.

```dockerfile
# After FROM, once in each build stage that has such a mount. Empty unless the Makefile
# sets it: podman takes ",z" (the SELinux shared label), Docker rejects it.
ARG BIND_OPTS=""
RUN --mount=type=bind,source=entrypoint/a.sh,target=/usr/local/bin/a.sh${BIND_OPTS} \
    /usr/local/bin/a.sh
```

```make
ifneq ($(findstring podman,$(notdir $(CONTAINER_CMD))),)
BUILD_MOUNT_FLAGS ?= --build-arg BIND_OPTS=,z
endif

image:
	$(CONTAINER_CMD) build $(BUILD_MOUNT_FLAGS) -t $(CONTAINER_NAME) .
```

**Why it works.** podman expands the variable in the whole option string and then splits
it at the commas, so `,z` becomes an option of its own. BuildKit, Docker's builder,
splits at the commas first and then expands each value, so an empty variable at the end
of `target=` leaves the plain path.

**Rules that go with it:**

- **The variable goes at the end of `target=`,** the last option, with no comma before
  it.
- **Write the `ARG` after `FROM`.** Placed above `FROM`, podman ignored it without an
  error.
- **Use `ifneq`, not `$(if ...)`, in the Makefile.** Make takes the comma in `,z` as an
  argument separator, so the `$(if)` form passes an empty value to podman and a stray
  `z` to Docker.
- **Docker must not be given the value.** It would become part of the target path
  (`/usr/local/bin/a.sh,z`).
- The engine is recognised by its command name. Where `docker` is podman under another
  name, pass `BUILD_MOUNT_FLAGS='--build-arg BIND_OPTS=,z'`.

**Tested 2026-12-23, nested** (podman 6.2.1, BuildKit 0.35.2):

| Form | podman | BuildKit |
| -- | -- | -- |
| variable, empty | builds | accepted; the step itself could not run nested |
| variable, `,z` | builds | accepted, with the wrong target path |
| literal `,z` | builds (measured 2026-11-26) | rejected: `invalid field 'z'` |

Still to be shown on the enforcing host: that `z` cures the denial, and that Docker
builds the variable form to the end.

### The alternatives

| Alternative | Why not |
| -- | -- |
| Literal `,z` in the Dockerfile | Docker cannot build it, and GitHub's runners use Docker. |
| `--security-opt label=disable` on the Makefile's `build` line | Works with both engines and leaves the Dockerfile alone, but every `RUN` step loses its SELinux confinement. **The fallback if `z` does not cure the denial.** |
| `COPY` the script | Both engines read it unconfined, but the script stays in the image and costs a layer. |
| Relabel the checkout on the host (`chcon`, `restorecon`) | A manual step on every machine, repeated for new files. |
| No option at all | Enough only when the files already have a type containers may read. |
| A second Dockerfile for Docker | Two copies to keep the same. |

### What was measured without the option, 2026-11-26

**This covers relabelled files only.** Each test file had been given the type
`container_file_t` by a `:Z` run. Files on the maintainer's data disk that no container
has relabelled are `unlabeled_t`, which confined containers are normally refused; that
is the likely reason runCrushInContainer needed `z`.

The worry: every project Makefile mounts its repo with `:Z`, so after `make shell` or
`make test` the repo's files carry one container's private MCS categories
(geometricalgebra's install scripts were `container_file_t:s0:c273,c749` when surveyed),
and a `RUN` step is a confined process with different categories. imps
`n64/SuperMario64/Dockerfile` records a denial of exactly this kind as its reason for
using `COPY` (in the comment above `COPY libultraship/requirements.txt`).

**Measured on the maintainer's host, 2026-11-26 (podman 6.2.0, `getenforce` =
Enforcing):** a context directory was relabelled by a `podman run -v …:Z`, giving its
script `container_file_t:s0:c563,c592`, and then built five ways. All five passed:

The same script was then run with Docker 29.9.3 on that host (as root; the context got
`container_file_t:s0:c704,c819`).

| Build | podman 6.2.0 | Docker 29.9.3 |
| -- | -- | -- |
| plain bind mount | PASS | PASS |
| bind mount with `,z` | PASS | FAIL: `invalid field 'z' must be a key=value pair` |
| bind mount with `,Z` | PASS | FAIL: `invalid field 'Z' must be a key=value pair` |
| plain bind mount, build with `--security-opt label=disable` | PASS | PASS |
| `COPY` then `RUN` | PASS | PASS |
| unchanged script reuses the layer | PASS (sandbox) | PASS |
| edited script re-runs the layer | PASS (sandbox) | PASS |

So these files needed no relabel option. `z`/`Z` are podman-only (Containerfile(5) lists
them; Docker's Dockerfile reference lists only `target`, `source`, `from` and `rw` for a
bind mount, and Docker refuses the others). Under podman the mount options also left the
file's on-disk label as the `:Z` run had set it. Why the plain mount is readable was not
investigated; podman builds through an overlay mounted over the build context (visible
in its error messages as `buildah-context-…/overlay/…/merge`), which is the likely
reason. The imps denial was not reproduced; its Dockerfile's context is an upstream
checkout on a different filesystem path, so re-test there before converting it.

The check is `tools/check_build_bind_mount.sh` (`[HOST] bash check_build_bind_mount.sh`;
pass `docker` as its argument to test Docker where installed). Its context lives under
`/tmp`. For a real repo on the data disk, carrying the labels its own `:Z` mounts leave,
the maintainer's host `make image` of the converted geometricalgebra built all 31 steps
(2026-11-27, podman, SELinux enforcing).

## Which files are candidates

`tools/survey_dockerfile_copies.py` classifies every copied file in the repos named on
its command line (376 rows across the maintainer's repos on 2026-11-26). It is a list of
leads from a text match, to be read per project:

- **build-only (113 files, 24 repos):** a `RUN` names the copied path and nothing else
  in the repo does. Install and build scripts, plus build inputs such as
  `requirements.txt`, `constraints.txt` and `apt-deps.txt`. These are the candidates.
- **runtime (199) and directory copies (60):** dotfiles, baked source,
  `shell.sh`/`format.sh` fallbacks, entrypoints. They stay `COPY`.
- **build+runtime (4):** named by a `RUN` and by the Makefile or another script (Craft
  `buildDebug.sh`, smc `build.sh`, Programming3DComputerGraphics `jupyter.sh` and
  `requirements.txt`). They stay `COPY`.

A script whose path only appears inside a string the `RUN` writes (geometricalgebra
echoes `/usr/local/bin/jupyter.sh` into `~/.bash_history`) is a runtime file, not a
candidate.

## What a switch would cost and buy

- **Buys:** one fewer layer per `COPY` instruction; no build-only scripts in the image;
  an edit to one script re-runs only the layers that mount it (a multi-script `COPY`
  re-runs everything below it); `.dockerignore` no longer needs re-includes for them.
- **Costs:** the scripts are no longer inside an exported image, so a bare-host install
  from them needs the repo (which the conventions already assume travels with the
  image); a longer `RUN` header; and whatever the SELinux answer requires.
