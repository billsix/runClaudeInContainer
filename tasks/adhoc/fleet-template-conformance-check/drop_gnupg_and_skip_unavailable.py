"""Drop the ~/.gnupg mount and --skip-unavailable from one repository's container.

In ``Makefile``: removes the ``GNUPG_FILE``/``GNUPG_REAL_PATH``/``GNUPG_MOUNT``
definitions and the ``$(GNUPG_MOUNT)`` line of ``FILES_TO_MOUNT`` (moving the line
continuation so the variable still ends cleanly). In ``entrypoint/dotfiles/.extrabashrc``:
removes ``export GPG_TTY=...``. In ``Dockerfile`` and ``entrypoint/*install*.sh``: removes
``--skip-unavailable`` from each ``dnf install`` and a one-line comment that explains the
flag. Prints what it changed; a second run changes nothing.

Usage::

    python3 drop_gnupg_and_skip_unavailable.py REPO
"""

import pathlib
import re
import sys

# A whole Makefile line defining one of the three GNUPG variables, e.g.
# "GNUPG_MOUNT := $(shell if [ -d ... ]; then echo ...; fi)".
GNUPG_DEFINITION_RE: re.Pattern[str] = re.compile(
    r"^GNUPG_(FILE|REAL_PATH|MOUNT)\s*:?=.*\n",
    re.MULTILINE,
)
# The FILES_TO_MOUNT line that adds the mount, with the continuation on the line before
# it: "    $(GITCONFIG_MOUNT) \\\n                 $(GNUPG_MOUNT)\n".
GNUPG_USE_RE: re.Pattern[str] = re.compile(r"\s*\\\n\s*\$\(GNUPG_MOUNT\)[ \t]*(?=\n)")
# A shell line exporting GPG_TTY, e.g. "export GPG_TTY=$(tty)".
GPG_TTY_RE: re.Pattern[str] = re.compile(r"^export GPG_TTY=.*\n", re.MULTILINE)
# A comment line that is only about the flag, e.g.
# "# --skip-unavailable: skip a package missing from the enabled repos ...".
SKIP_COMMENT_RE: re.Pattern[str] = re.compile(
    r"^[ \t]*#[ \t]*--skip-unavailable:.*\n",
    re.MULTILINE,
)
# The flag itself where a dnf command passes it: " --skip-unavailable".
SKIP_FLAG_RE: re.Pattern[str] = re.compile(r"[ \t]+--skip-unavailable\b")


def rewrite(path: pathlib.Path, edits: list[tuple[re.Pattern[str], str]]) -> None:
    """Apply regex substitutions to a file and report a change.

    Args:
        path: The file (skipped when missing).
        edits: Pattern and replacement pairs, applied in order.
    """
    if not path.is_file():
        return
    text: str = path.read_text()
    new: str = text
    for pattern, replacement in edits:
        new = pattern.sub(replacement, new)
    if new != text:
        path.write_text(new)
        print(f"updated {path}")


def main() -> None:
    """Fix the repository named on the command line."""
    repo: pathlib.Path = pathlib.Path(sys.argv[1])
    rewrite(repo / "Makefile", [(GNUPG_DEFINITION_RE, ""), (GNUPG_USE_RE, "")])
    rewrite(repo / "entrypoint" / "dotfiles" / ".extrabashrc", [(GPG_TTY_RE, "")])
    for path in [
        repo / "Dockerfile",
        *sorted((repo / "entrypoint").glob("*install*.sh")),
    ]:
        rewrite(path, [(SKIP_COMMENT_RE, ""), (SKIP_FLAG_RE, "")])


if __name__ == "__main__":
    main()
