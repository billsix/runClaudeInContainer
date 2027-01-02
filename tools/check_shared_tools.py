#!/usr/bin/env python3
"""Check that the shared tools are where they belong, and list their copies.

    python3 tools/check_shared_tools.py [--mirror CHECKOUT] [--copies DIRECTORY]

With no option it checks this repository, as `make format` does:

- no program is in ``tasks/reference/``, which is for documents (the folders in
  ``EXAMPLE_FOLDERS`` hold examples that a document explains);
- every file in ``shared-tools/`` but its README has a banner with a ``# Canonical:``
  line that names it and a ``# Use:`` line that names one of the two kinds.

``--mirror`` also compares ``shared-tools/`` with the other sandbox repository's.
``--copies`` also prints where the tools are in the repositories under DIRECTORY, one
line for each copy.  An old copy there is information, not a failure: a project's copy
is replaced when its tool next changes.

Exits 1 when a check fails.  The layout is described in shared-tools/README.md.
"""

import argparse
import pathlib
import re
import subprocess
import sys

EXAMPLE_FOLDERS: tuple[str, ...] = ("tasks/reference/opengl-screenshots/",)
KINDS: tuple[str, ...] = ("copied into projects' tools/", "run in place")
PROGRAM_SUFFIXES: frozenset[str] = frozenset(
    {".bash", ".cpp", ".c", ".el", ".js", ".lua", ".mjs", ".pl", ".py", ".rs", ".sh"}
)
# The comment lines that open a file, e.g. "#!/usr/bin/env python3\n# SHARED TOOL\n".
OPENING_COMMENT: re.Pattern[str] = re.compile(r"\A(?:#[^\n]*\n)*")


def banner_faults(name: str, text: str) -> list[str]:
    r"""What is wrong with the banner of the shared tool ``name``.

    >>> good = "#!/bin/sh\n# Canonical: a.sh in X\n# Use: run in place, from a root\n"
    >>> banner_faults("a.sh", good)
    []
    >>> banner_faults("b.sh", good)
    ['its banner has no "# Canonical: b.sh in" line']
    >>> banner_faults("a.sh", "# Canonical: a.sh in X\n# Use: sometimes\n")
    ['its banner has no "# Use:" line with "copied into projects\' tools/" or "run in place"']
    """
    opening: re.Match[str] | None = OPENING_COMMENT.match(text)
    lines: list[str] = opening.group().splitlines() if opening else []
    faults: list[str] = []
    if not any(line.startswith(f"# Canonical: {name} in") for line in lines):
        faults.append(f'its banner has no "# Canonical: {name} in" line')
    if not any(line.startswith(f"# Use: {kind}") for line in lines for kind in KINDS):
        faults.append(
            'its banner has no "# Use:" line with '
            + " or ".join(f'"{kind}"' for kind in KINDS)
        )
    return faults


def state_of_copy(canonical: str, copy: str) -> str:
    r"""How a project's copy compares with the canonical file.

    >>> state_of_copy("# new\nx = 1\n", "# new\nx = 1\n")
    'identical'
    >>> state_of_copy("# new\nx = 1\n", "# old\n# older\nx = 1\n")
    'same code, other banner'
    >>> state_of_copy("# new\nx = 1\n", "# new\nx = 2\n")
    'DIFFERENT CODE'
    """
    if copy == canonical:
        return "identical"
    elif OPENING_COMMENT.sub("", copy) == OPENING_COMMENT.sub("", canonical):
        return "same code, other banner"
    else:
        return "DIFFERENT CODE"


def files_of(repository: pathlib.Path, *paths: str) -> list[str]:
    """The tracked files under ``paths``, and the new ones git does not ignore."""
    listed: str = subprocess.run(
        ["git", "-c", "safe.directory=*", "ls-files", "-z", "--cached", "--others"]
        + ["--exclude-standard", "--", *paths],
        cwd=repository,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return [
        name
        for name in sorted(set(filter(None, listed.split("\0"))))
        if (repository / name).is_file()
    ]


def is_program(file: pathlib.Path) -> bool:
    """Whether ``file`` is a program: by its suffix, or by a ``#!`` first line."""
    if file.suffix in PROGRAM_SUFFIXES:
        return True
    with file.open("rb") as stream:
        return stream.read(2) == b"#!"


def main() -> int:
    """Run the checks the command line asks for; 1 when one fails."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Check where the shared tools are, and list their copies."
    )
    parser.add_argument("--mirror", type=pathlib.Path, metavar="CHECKOUT")
    parser.add_argument("--copies", type=pathlib.Path, metavar="DIRECTORY")
    options: argparse.Namespace = parser.parse_args()
    root: pathlib.Path = pathlib.Path(__file__).resolve().parents[1]
    tools: dict[str, str] = {
        pathlib.Path(name).name: (root / name).read_text()
        for name in files_of(root, "shared-tools")
        if name != "shared-tools/README.md"
    }

    faults: list[str] = [
        f"{name}: a program among the documents; a shared one goes in shared-tools/,"
        " this repository's own in tools/"
        for name in files_of(root, "tasks/reference")
        if not name.startswith(EXAMPLE_FOLDERS) and is_program(root / name)
    ]
    name: str
    text: str
    for name, text in tools.items():
        faults += [
            f"shared-tools/{name}: {fault}" for fault in banner_faults(name, text)
        ]
    if not tools:
        faults.append("shared-tools/ holds no tool")

    if options.mirror is not None:
        mirror: dict[str, str] = {
            pathlib.Path(name).name: (options.mirror / name).read_text()
            for name in files_of(options.mirror, "shared-tools")
            if name != "shared-tools/README.md"
        }
        faults += [
            f"shared-tools/{name}: not the same in {options.mirror}"
            for name in sorted(tools.keys() | mirror.keys())
            if tools.get(name) != mirror.get(name)
        ]

    if options.copies is not None:
        rows: list[tuple[str, str, str]] = [
            (tool, state_of_copy(tools[tool], (git.parent / copy).read_text()), where)
            for git in sorted(options.copies.resolve().glob("*/.git"))
            for copy in files_of(git.parent, *(f":(glob)**/{tool}" for tool in tools))
            for tool in [pathlib.Path(copy).name]
            for where in [f"{git.parent.name}/{copy}"]
            if "/shared-tools/" not in where and "/archive/" not in where
        ]
        row: tuple[str, str, str]
        for row in sorted(rows):
            sys.stdout.write(f"{row[0]:<28} {row[1]:<24} {row[2]}\n")

    fault: str
    for fault in faults:
        sys.stderr.write(f"check_shared_tools.py: {fault}\n")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
