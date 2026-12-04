"""Print the tracked Markdown files that mdformat formats in the current repo.

Lists ``git ls-files '*.md'`` minus the ``exclude`` globs of the root
``.mdformat.toml``, matched the way mdformat matches them (``PurePath.full_match``),
one path per line, so the header codemod and the line-structure scan see exactly the
files the rewrap touches.

Usage (from a repo root)::

    python3 md_files.py
"""

import pathlib
import subprocess
import sys
import tomllib
from typing import Any


def formatted_files(tracked: list[str], excludes: list[str]) -> list[str]:
    """Return the tracked paths that no exclude glob matches.

    Args:
        tracked: Repo-relative Markdown paths.
        excludes: The ``exclude`` globs from ``.mdformat.toml``.

    Returns:
        The paths mdformat formats, in input order.

    >>> formatted_files(
    ...     ["README.md", "tasks/review/2026/r.md", "a/elpa/x/b.md"],
    ...     ["tasks/review/**", "**/elpa/**"],
    ... )
    ['README.md']
    """
    return [
        path
        for path in tracked
        if not any(pathlib.PurePath(path).full_match(pattern) for pattern in excludes)
    ]


def main() -> int:
    """Print the formatted files of the repo in the current directory.

    Returns:
        The process exit status (always 0).
    """
    config: dict[str, Any] = tomllib.loads(
        pathlib.Path(".mdformat.toml").read_text(encoding="utf-8")
    )
    tracked: list[str] = subprocess.run(
        ["git", "ls-files", "*.md"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    print("\n".join(formatted_files(tracked, config.get("exclude", []))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
