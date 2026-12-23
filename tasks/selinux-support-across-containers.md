# Make every container build and run on an SELinux-enforcing host

**Status:** in progress; the check script is ready, and the rollout waits for the
maintainer to run it on the enforcing host

**Blocked on:** `[HOST]` from this repo's root: `bash tools/check_build_bind_mount.sh`,
then `sudo bash tools/check_build_bind_mount.sh docker`. The maintainer will run them
later (2026-12-23); the per-project tasks wait until then.

**Priority:** 3

**Difficulty:** 5

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

**Spans:** this repo, github.com/billsix/runCrushInContainer (its
`tasks/selinux-support-across-containers.md` mirrors this one),
github.com/billsix/dotfiles (its task of the same name: the personal template), and one
task of the same name in each project that builds a container.

## BLUF

Settle one SELinux rule for each kind of mount (a `RUN --mount` in a Dockerfile, a `-v`
in a Makefile, a socket or device), write it down in one reference doc, and check it on
an enforcing host. Done means the doc exists, the personal template and both sandboxes
agree with it, a `[HOST]` check script proves each rule, and the per-project tasks can
be executed by following it.

## Context (read first)

1. `tasks/reference/build-time-bind-mounts-for-install-scripts.md`, "SELinux": what was
   measured on the maintainer's enforcing host on 2026-11-26. **It conflicts with this
   task's starting point.** The maintainer's report: adding a `z` flag to the mounts of
   a Dockerfile `RUN` makes them work under SELinux. The measurement: with podman 6.2.0
   a plain mount, `,z` and `,Z` all passed; Docker 29.9.3 **rejected** `z` and `Z`
   (`invalid field 'z' must be a key=value pair`). The contract therefore forbids the
   flag. **A real denial is on record too:** the comments in github.com/billsix/imps
   `n64/SuperMario64/Dockerfile` and `n64/MajorasMask/Dockerfile` say a host build was
   refused a bind-mounted file whose label held another container's private categories
   (`c1022,c1023`, left by a `:Z` mount in the sandbox), and use `COPY` instead. A
   shared label would remove those categories, which fits the maintainer's report. Why
   the 2026-11-26 measurement passed with private categories on the file is not
   explained.
2. github.com/billsix/dotfiles `.ai-coding-conventions.personal.template.md`:
   "Dockerfile contract" (no `z`/`Z`/`relabel` on a build mount), the bind-mount rule
   (`:Z` on every run mount) and "Gate targets that mount the repo must carry its
   SELinux treatment".
3. `CLAUDE.md`, "Never `:Z` on a host tree", and
   `tasks/reference/nested-run-and-gates.md`.
4. `tools/check_build_bind_mount.sh` (`[HOST]`), the existing build-mount check.

### Where `z` was needed, and the likely cause

The maintainer needed it in runCrushInContainer (William Emerison Six
<billsix@gmail.com>, 2026-12-22), on the `RUN` that mounts
`entrypoint/00-install-minimal.sh`. That is the first bind mount in `client/Dockerfile`,
so it is where a build would stop. The flag was never committed: no revision of any
repo's Dockerfile has it.

**Likely cause: the file's SELinux type, which the 2026-11-26 measurement never
varied.** `/mnt/sda1` is a data disk whose root is `unlabeled_t`, and new files inherit
that. A confined container is normally refused such files. Read on 2026-12-22 from each
repo's Dockerfiles and `entrypoint/*.sh`:

| Label | Repos |
| -- | -- |
| `unlabeled_t` | runCrushInContainer, epix-mirror, essentialsOfProgrammingLanguages2ndEdition, gltron, graphicalcontainer, methodfinder, openglredbook4.5, programmingFromTheGroundUp, sb7code, smalltalk, texExpToPng |
| `container_file_t` | the other 17 surveyed |

A `:z` or `:Z` run mount gives a repo the second type as a side effect.
runCrushInContainer runs with `label=disable` and never relabels, so its files stay
`unlabeled_t`. `tools/check_build_bind_mount.sh` relabels its test directory with `:Z`
before every case, and geometricalgebra, the full build that passed, already had
`container_file_t`. So "a plain mount passes" was shown only for relabelled files. This
fits every observation except the imps denial, which was about categories; it is **not
yet proven**, since the sandbox cannot enforce SELinux.

### What each way out costs

| Way out | podman | Docker | Note |
| -- | -- | -- | -- |
| `,z` on the `RUN --mount` | builds | **does not parse** | the whole Dockerfile fails under Docker |
| **`z` passed as a build argument, for podman only (chosen)** | builds | parses; full build untested | one `ARG` per stage and one Makefile variable |
| `--security-opt label=disable` on the `build` line of the Makefile | builds | builds | the Dockerfile stays as it is |
| `COPY` instead of the mount | builds | builds | leaves the script in the image |
| relabel the checkout on the host | expected to build | expected to build | must be repeated for new files |

The literal, `label=disable` and `COPY` rows were measured on the host on 2026-11-26,
but only on `container_file_t` files; the chosen row was tested nested on 2026-12-23.
The full comparison is in
`tasks/reference/build-time-bind-mounts-for-install-scripts.md`, "SELinux".

### What the fleet does today (surveyed 2026-12-22)

- No Dockerfile in any repo puts `z`, `Z` or `relabel` on a `RUN --mount`.
- Most Makefiles mount the repo with `:Z`; the vendored `elpa/` with `:U,z`.
- McNopperOpenGL, openglredbook4.5, sb7code and buildLineageOS use
  `--security-opt label=disable` and leave the mounts unlabelled on purpose.
- X11 targets use `--security-opt label=type:container_runtime_t`.
- Mounts with neither a label nor `label=disable`, so likely to be denied: the X
  authority file in CodeTheClassics, OpenGLSuperBibleV4Code and smc, and the WAD file in
  imps `games/gzdoom/Makefile`. Found by text search, not run on an enforcing host.

### What the online research found (2026-12-22; leads from search results, not all read in full)

- `:z` gives content a label every container shares; `:Z` gives it one container's
  private label. Red Hat's guidance is never to relabel system directories such as
  `/home` or `/etc`, and that relabelling a large tree is slow
  (<https://developers.redhat.com/articles/2025/04/11/my-advice-selinux-container-labeling>).
- `RUN --mount=type=bind,...,Z` built with crun and failed with runc ("bind mounts
  cannot have any filesystem-specific options applied"), because buildah passed the flag
  through (<https://issues.redhat.com/browse/RUN-3041>). openSUSE carries a buildah
  patch named "run: handle relabeling bind mounts ourselves". So the result of the flag
  may depend on the buildah version and the OCI runtime.
- BuildKit has its own SELinux build failures
  (<https://github.com/moby/buildkit/issues/2295>). No Docker document accepting `z` on
  a `RUN --mount` was found, which agrees with the measured rejection.

## Plan

- [x] Extend `tools/check_build_bind_mount.sh` (2026-12-23): it tries every form of the
  mount, the build argument included, from both starting labels (a private
  `container_file_t` and `unlabeled_t`), prints the label before and after each build,
  and lists the denials that `ausearch` recorded. Run nested, where SELinux is off,
  every case passes in about a minute, so its syntax is tested and nothing else is.
- [ ] `[HOST]` The maintainer runs it, from this repo's root, with podman and then with
  Docker: `bash tools/check_build_bind_mount.sh` and
  `sudo bash tools/check_build_bind_mount.sh docker`. Expected on `unlabeled_t`: the
  plain mount fails under podman, and the build argument with `,z` passes; under Docker
  the empty argument builds to the end. **Look at the label after the `z` build:** on
  2026-11-26 podman left it as it was, so check that `z` really does relabel an
  `unlabeled_t` file. If `z` does not cure the denial, stop and use the fallback,
  `label=disable` on the build.
- [ ] Do runCrushInContainer first, as the real case.
- [ ] Read the primary documents: Containerfile(5), podman-build(1), podman-run(1),
  container_selinux(8), and Docker's Dockerfile reference for `RUN --mount`.
- [ ] Roll out the chosen form: `ARG BIND_OPTS=""` in each stage, `${BIND_OPTS}` at the
  end of each bind mount's `target=`, and `BUILD_MOUNT_FLAGS` in the Makefile. The exact
  text and its pitfalls are in the reference doc. Convert with a script, and make
  `tools/convert_install_copy_to_bind_mount.py` write the new form.
- [ ] Update the template through the dotfiles task, and the "no relabel option"
  comments in the Dockerfiles.
- [ ] Decide the run-mount rule: `:Z`, `:z` or `label=disable`, per kind of mount. Test
  two containers of one project at once (`make shell` open while `make format` runs):
  each `:Z` relabels the repo for itself, which should lock the first one out.
- [ ] Cover what a relabel cannot: the X11 and Wayland sockets, `/dev/dri`, USB devices,
  files under the home directory (`~/.tmux.conf`, `~/.gitconfig`), cache mounts, named
  volumes, and nested podman (which runs with `label=disable`).
- [ ] Write `tasks/reference/selinux-and-containers.md`: a table from kind of mount to
  rule, the reason for each, and how to read a denial. Point to it from `CLAUDE.md`, the
  shared conventions and `build-time-bind-mounts-for-install-scripts.md`, and correct
  any of them it contradicts.
- [ ] Add a check of the run mounts beside `tools/check_build_bind_mount.sh`.
- [ ] Mirror to runCrushInContainer; update the template through the dotfiles task.
- [ ] Update the per-project tasks if the rule differs from what they assume, then do
  them.

`tasks/adhoc/selinux-support-across-containers/write_fan_out_tasks.py` surveyed the
mounts and wrote the per-project tasks. It never overwrites a task that exists.

## Verification

The sandbox does not enforce SELinux, so **no denial can be shown or cured nested**;
only the syntax can be tested there. The deciding runs are `[HOST]`, with `getenforce`
printing `Enforcing`.

## Decisions

- **Each Dockerfile keeps building under Docker as well as podman** (William Emerison
  Six <billsix@gmail.com>, 2026-12-22). This does rule out a literal `,z` on a
  `RUN --mount`: Docker stops with `invalid field 'z' must be a key=value pair`.
  GitHub's runners build with Docker in geometricalgebra, towersofhanoi and spimulator,
  and every Makefile falls back to Docker when podman is missing.

- **Podman gets `z` through a build argument that the Makefile sets; Docker gets
  nothing** (William Emerison Six <billsix@gmail.com>, 2026-12-23). This was preferred
  to `label=disable` on the build, which stays as the fallback.

## Open questions

None.
