# Make every container build and run on an SELinux-enforcing host

**Status:** proposed — needs go-ahead (and answers to the Open questions)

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

- [ ] `[HOST]` Reproduce a build-mount denial, starting from the imps case above (and
  the maintainer's, question 1). Then add `z` and see whether it passes and whether the
  label on disk changes. Record the podman, buildah and runtime versions, `ls -Z`, and
  the `ausearch -m avc` denial.
- [ ] Read the primary documents: Containerfile(5), podman-build(1), podman-run(1),
  container_selinux(8), and Docker's Dockerfile reference for `RUN --mount`.
- [ ] Decide the build-mount rule. If `z` is needed under podman, a Dockerfile that
  Docker also builds (in CI) cannot carry it as written, so compare: a plain mount after
  relabelling the context, a build argument in the mount options,
  `--security-opt label=disable` on the build, and using podman in CI.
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
- [ ] Extend `tools/check_build_bind_mount.sh` (or add a sibling) to test the run
  mounts.
- [ ] Mirror to runCrushInContainer; update the template through the dotfiles task.
- [ ] Update the per-project tasks if the rule differs from what they assume, then do
  them.

`tasks/adhoc/selinux-support-across-containers/write_fan_out_tasks.py` surveyed the
mounts and wrote the per-project tasks. It never overwrites a task that exists.

## Verification

The sandbox runs with `label=disable`, so **nothing here can be verified nested**. The
deciding runs are `[HOST]`, with `getenforce` printing `Enforcing`.

## Open questions

1. Where did you see `z` make a Dockerfile `RUN` mount work: which project, and what was
   the error without it? Recommendation: name the project if you remember it; otherwise
   the first step starts from the imps case.
2. Must each Dockerfile keep building under Docker as well as podman? Recommendation:
   yes for the repos whose GitHub Actions use Docker, which rules out a literal `,z`
   there.
