"""List the packages a container's dnf installs name, for a resolve-only check.

Reads the Dockerfile and ``entrypoint/*install*.sh`` of the container directory given,
joins backslash-continued lines, and prints every word that follows ``dnf install``
(or ``dnf -y install``) up to the end of that command: flags and shell variables are
dropped. The caller runs ``dnf install --assumeno`` on the list in a fedora:45
container, so a name Fedora 45 lacks shows as "No match for argument".

Usage::

    python3 dnf_names.py CONTAINER_DIR
"""

import pathlib
import re
import sys

COMMAND_END_RE: re.Pattern[str] = re.compile(r"&&|;|\|\||\||\bfi\b|\bthen\b|\)")


def names(text: str) -> list[str]:
    """Return the package names that ``dnf install`` commands in ``text`` name.

    Args:
        text: A Dockerfile or shell script.

    Returns:
        The names, in order, without duplicates.
    """
    uncommented: str = "\n".join(
        line for line in text.splitlines() if not line.lstrip().startswith("#")
    )
    code: str = re.sub(r"\\\n", " ", uncommented)
    found: list[str] = []
    for command in COMMAND_END_RE.split(code):
        match: re.Match[str] | None = re.search(
            r"\bdnf\b(?:\s+-\S+)*\s+install\b(.*)", command
        )
        if match is None:
            continue
        for word in match.group(1).split():
            if word.startswith(("-", "$", '"')) or "=" in word:
                continue
            if word not in found:
                found.append(word)
    return found


def main() -> None:
    """Print the package names of the container directory named on the command line."""
    folder: pathlib.Path = pathlib.Path(sys.argv[1])
    sources: list[pathlib.Path] = [
        folder / "Dockerfile",
        *sorted((folder / "entrypoint").glob("*install*.sh")),
    ]
    collected: list[str] = []
    for source in sources:
        if source.is_file():
            collected.extend(
                name for name in names(source.read_text()) if name not in collected
            )
    print(" ".join(collected))


if __name__ == "__main__":
    main()
