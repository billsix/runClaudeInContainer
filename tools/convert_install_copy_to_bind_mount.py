"""Convert a Dockerfile's install-script COPYs to build-time bind mounts.

Rewrites the Dockerfile named on the command line: every ``COPY`` whose sources
are all ``entrypoint/*.sh`` install scripts and whose destination is
``/usr/local/bin/`` (or ``/usr/local/bin``, or the script's own path there) is
removed, and each ``RUN`` that names an install or build script
(``0N-install-*.sh``, ``install-*.sh``, ``0N-build-*.sh``) under
``/usr/local/bin/`` gains one
``--mount=type=bind,source=entrypoint/<script>,target=/usr/local/bin/<script>``
line per script it invokes. The ``RUN`` bodies are left as they are.

Idempotent: a second run finds no such ``COPY`` and no unmounted script use.
Read the diff afterwards: comments that described a removed ``COPY`` are left
for a person to reword. The rule and its measurements are in
``tasks/reference/build-time-bind-mounts-for-install-scripts.md``.

Usage: python3 convert_install_copy_to_bind_mount.py <path/to/Dockerfile>
"""

import pathlib
import re
import sys

# A Dockerfile COPY of a script from entrypoint/, e.g.
# "COPY entrypoint/01-install-base.sh /usr/local/bin/".
COPY_START: re.Pattern[str] = re.compile(r"^COPY\s+entrypoint/[\w.-]+\.sh\b")
# An install or build script's file name, with an optional order prefix,
# e.g. "01b-install-binary-tools.sh" or "build-book.sh".
SCRIPT_NAME: str = r"(?:\d+\w?-)?(?:install|build)-[\w.-]+\.sh"
# A RUN line's use of such a script by its installed path: group 1 is the
# name, e.g. "/usr/local/bin/01-install-base.sh".
SCRIPT_USE: re.Pattern[str] = re.compile(rf"/usr/local/bin/({SCRIPT_NAME})")


def instructions(lines: list[str]) -> list[list[str]]:
    """Group lines into instructions, joining backslash continuations."""
    groups: list[list[str]] = []
    continuing: bool = False
    for line in lines:
        if continuing:
            groups[-1].append(line)
        else:
            groups.append([line])
        continuing = line.rstrip().endswith("\\") and not line.lstrip().startswith("#")
    return groups


def is_install_copy(group: list[str]) -> bool:
    """Say whether an instruction is a COPY of install scripts into /usr/local/bin/.

    Every source must be named like an install or build script; a COPY that also
    carries a script the image runs later (``build.sh``, ``run.sh``) is kept.

    >>> is_install_copy(["COPY entrypoint/01-install-base.sh /usr/local/bin/\\n"])
    True
    >>> is_install_copy(["COPY entrypoint/build.sh entrypoint/run.sh /usr/local/bin/\\n"])
    False

    The destination may also be written without the trailing slash, or, for one
    script, as its own path there:

    >>> is_install_copy(["COPY entrypoint/02-install-emacs.sh /usr/local/bin\\n"])
    True
    >>> is_install_copy(["COPY entrypoint/03-install-repo.sh /usr/local/bin/03-install-repo.sh\\n"])
    True
    >>> is_install_copy(["COPY entrypoint/03-install-repo.sh /usr/local/bin/other.sh\\n"])
    False
    """
    words: list[str] = " ".join(line.rstrip("\\\n ") for line in group).split()
    return (
        bool(COPY_START.match(group[0]))
        and (
            words[-1] in ("/usr/local/bin", "/usr/local/bin/")
            or (
                len(words) == 3
                and words[-1]
                == "/usr/local/bin/" + words[1].removeprefix("entrypoint/")
            )
        )
        and all(
            word.startswith("entrypoint/")
            # The whole word, minus its folder, is an install or build script name.
            and re.fullmatch(SCRIPT_NAME, word.removeprefix("entrypoint/"))
            for word in words[1:-1]
        )
    )


def with_mounts(group: list[str]) -> list[str]:
    """Add one bind mount per install script a RUN instruction invokes."""
    if not group[0].startswith("RUN"):
        return group
    text: str = "".join(group)
    scripts: list[str] = [
        name
        for name in dict.fromkeys(SCRIPT_USE.findall(text))
        if f"source=entrypoint/{name}," not in text
    ]
    if not scripts:
        return group
    mounts: list[str] = [
        f"--mount=type=bind,source=entrypoint/{name},target=/usr/local/bin/{name} \\\n"
        for name in scripts
    ]
    return [
        "RUN " + mounts[0],
        *("    " + mount for mount in mounts[1:]),
        # What followed RUN on its own line.
        "    " + group[0][len("RUN") :].lstrip(),
        *group[1:],
    ]


def main() -> None:
    """Rewrite the Dockerfile in place and report the counts."""
    path: pathlib.Path = pathlib.Path(sys.argv[1])
    groups: list[list[str]] = instructions(path.read_text().splitlines(keepends=True))
    kept: list[list[str]] = [group for group in groups if not is_install_copy(group)]
    converted: list[list[str]] = [with_mounts(group) for group in kept]
    path.write_text("".join(line for group in converted for line in group))
    print(
        f"removed {len(groups) - len(kept)} COPY instructions, "
        f"added mounts to {sum(a != b for a, b in zip(kept, converted, strict=True))} RUN instructions"
    )


if __name__ == "__main__":
    main()
