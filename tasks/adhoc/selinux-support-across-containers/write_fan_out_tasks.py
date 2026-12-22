#!/usr/bin/env python3
# ruff: noqa: E501 -- the task template's prose is rewrapped by mdformat after writing
"""Write one SELinux task doc into each repository that builds a container.

For every repository named on the command line, survey its tracked Dockerfiles, Makefiles and
shell scripts for container mounts, and write ``tasks/selinux-support-across-containers.md``
holding what was found. An existing task doc is never overwritten, so a second run writes nothing.

The survey is a text search: it gives leads to read, not proof that a mount fails.

Usage, from anywhere::

    python3 write_fan_out_tasks.py REPO [REPO ...]
"""

import argparse
import pathlib
import re
import subprocess

TASK_PATH: str = "tasks/selinux-support-across-containers.md"

# Trees that hold somebody else's build files.
VENDORED: tuple[str, ...] = (
    "elpa/",
    "deps/",
    "third_party/",
    "genny_src/",
    "musl/",
    "tasks/",
)

# The most file names or mounts to list in a task doc before saying "and N more".
LIST_LIMIT: int = 12

# A file name podman or docker builds from: Dockerfile, Containerfile, Dockerfile.markdown.
BUILD_FILE: re.Pattern[str] = re.compile(r"^(Dockerfile|Containerfile)(\..+)?$")

# A run mount, `-v SOURCE:TARGET[:OPTIONS]`. Groups: the source, the target, the options.
# Source and target may hold make variables or calls, `$(CURDIR)` or `$(shell pwd)`; the
# target starts with a slash or with a variable.
RUN_MOUNT: re.Pattern[str] = re.compile(
    r"""(?:-v|--volume)[ =]["']?((?:\$\([^)]*\)|[^\s"',:$])+)["']?:"""
    r"""(?=/|\$\()((?:\$\([^)\s]*\)|[^\s"':;)])+)(?::([A-Za-z,]+))?"""
)

# A bind mount on a Dockerfile RUN, up to the next space.
BUILD_MOUNT: re.Pattern[str] = re.compile(r"--mount=(\S*type=bind\S*)")

# A relabel option inside a build mount: `,z`, `,Z` or `,relabel=shared`.
BUILD_RELABEL: re.Pattern[str] = re.compile(r",(z|Z|relabel=\w+)(,|$)")


def tracked_files(repo: pathlib.Path) -> list[str]:
    """List the repository's own tracked files.

    Args:
        repo: the repository root.

    Returns:
        list[str]: root-relative paths, without vendored trees and task docs.
    """
    return [
        path
        for path in subprocess.run(
            ["git", "-C", str(repo), "ls-files"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.splitlines()
        if not any(f"/{tree}" in f"/{path}" for tree in VENDORED)
    ]


def code_lines(path: pathlib.Path) -> list[str]:
    """Read a file's lines, leaving out whole-line comments.

    Args:
        path: the file to read.

    Returns:
        list[str]: the remaining lines.
    """
    return [
        line
        for line in path.read_text(errors="replace").splitlines()
        if not line.lstrip().startswith("#")
    ]


def bullets(items: list[str]) -> str:
    """Format a list of code spans, shortened to LIST_LIMIT entries.

    Args:
        items: the strings to list.

    Returns:
        str: one indented Markdown bullet per line.
    """
    shown: list[str] = [f"  - `{item}`" for item in items[:LIST_LIMIT]]
    hidden: int = len(items) - LIST_LIMIT
    return "\n".join(shown + ([f"  - and {hidden} more"] if hidden > 0 else []))


def task_doc(repo: pathlib.Path) -> str | None:
    """Survey one repository and compose its task doc.

    Args:
        repo: the repository root.

    Returns:
        str | None: the Markdown text, or None when the repository builds no container.
    """
    files: list[str] = tracked_files(repo)
    build_files: list[str] = [
        path for path in files if BUILD_FILE.match(pathlib.PurePath(path).name)
    ]
    if not build_files:
        return None

    build_mounts: list[str] = [
        mount
        for path in build_files
        for line in code_lines(repo / path)
        for mount in BUILD_MOUNT.findall(line)
    ]
    run_files: dict[str, list[str]] = {
        path: code_lines(repo / path)
        for path in files
        if pathlib.PurePath(path).name == "Makefile" or path.endswith((".mk", ".sh"))
    }
    private: int = 0
    shared: int = 0
    unlabelled: list[str] = []
    path: str
    lines: list[str]
    for path, lines in run_files.items():
        line: str
        for line in lines:
            match: re.Match[str]
            for match in RUN_MOUNT.finditer(line):
                options: list[str] = (match.group(3) or "").split(",")
                if "Z" in options:
                    private += 1
                elif "z" in options:
                    shared += 1
                else:
                    unlabelled.append(f"{path}: {match.group(1)}:{match.group(2)}")
    label_flags: list[str] = sorted(
        {
            f"{path}: {flag}"
            for path, lines in run_files.items()
            for line in lines
            for flag in ("label=disable", "label=type:container_runtime_t")
            if flag in line
        }
    )

    return f"""# Make this project's containers build and run under SELinux

**Status:** proposed — needs go-ahead

**Priority:** 5

**Difficulty:** 3

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

**Depends on:** github.com/billsix/runClaudeInContainer `tasks/selinux-support-across-containers.md`,
which settles the rule for each kind of mount. Do not start before its reference doc,
`tasks/reference/selinux-and-containers.md`, exists.

## BLUF

Check every mount in this project against the shared SELinux rules and fix the ones that break
them. Done means the image builds, and each `make` target that runs a container works, on a host
where `getenforce` prints `Enforcing`.

## Context

- The rules, the online research and what was measured are in the runClaudeInContainer task. One
  question is still open there: whether a Dockerfile `RUN --mount` needs a `z` flag. Podman accepts
  the flag and Docker rejects it, so do not add it here before that is settled.
- `:z` labels files for every container, `:Z` for one container only, and
  `--security-opt label=disable` turns the confinement off for that container.

**This repo on 2026-12-22**, from a text search (leads, not proven failures):

- Files that build an image: {len(build_files)}
{bullets(build_files)}
- Bind mounts on a Dockerfile `RUN`: {len(build_mounts)}, of which
  {sum(1 for mount in build_mounts if BUILD_RELABEL.search(mount))} carry a relabel option.
- Run mounts in Makefiles and scripts: {private} with `:Z`, {shared} with `:z`, {len(unlabelled)} with neither.
{bullets(unlabelled)}
- SELinux flags on container runs: {len(label_flags)}
{bullets(label_flags)}

A mount with neither label is correct when its container runs with `label=disable`, and for a
socket, which must not be relabelled.

## Plan

- [ ] Read `tasks/reference/selinux-and-containers.md` in runClaudeInContainer.
- [ ] Check each mount above against it, and search for any that the survey missed.
- [ ] Fix the ones that differ. Where a mount differs on purpose, say why in a comment beside it.
- [ ] `[HOST]`, enforcing: `make image`, then each target that runs a container. For a denial, read
  `ausearch -m avc -ts recent`.

A sandbox run proves nothing here: it runs with `label=disable`.

## Open questions

None here; the shared ones are in the runClaudeInContainer task.
"""


def main() -> None:
    """Write the missing task docs and print what happened to each repository."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repos", nargs="+", type=pathlib.Path)
    repo: pathlib.Path
    for repo in parser.parse_args().repos:
        target: pathlib.Path = repo / TASK_PATH
        if target.exists():
            print(f"exists\t{repo.name}")
            continue
        text: str | None = task_doc(repo)
        if text is None:
            print(f"no container\t{repo.name}")
            continue
        target.parent.mkdir(exist_ok=True)
        target.write_text(text)
        print(f"written\t{repo.name}")


if __name__ == "__main__":
    main()
