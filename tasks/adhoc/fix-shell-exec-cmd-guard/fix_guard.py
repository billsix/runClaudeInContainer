#!/usr/bin/env python3
"""Rewrite the ``shell-exec`` usage guard from a shell test to a make test.

The guard ``@[ -n "$(SCRIPT)$(CMD)" ] || { echo '<usage>'; exit 2; }`` pastes
``CMD`` into a shell ``[`` test, so a ``CMD`` holding ``|`` or ``"`` breaks it.
Each such recipe line, in every tracked file of each repo given (archived task
docs excepted), becomes ``$(if $(strip <vars>),,$(error <usage>))``, which make
evaluates without a shell.  Idempotent: a second run changes nothing.

Usage::

    python3 tasks/adhoc/fix-shell-exec-cmd-guard/fix_guard.py REPO [REPO ...]
"""

import pathlib
import re
import subprocess
import sys

GUARD: re.Pattern[str] = re.compile(
    r"""^(?P<indent>\s*)@\[ -n "(?P<vars>(?:\$\((?:SCRIPT|CMD)\))+)" \] \|\| """
    r"""\{ echo (?P<quote>['"])(?P<usage>.*?)(?P=quote)(?: >&2)?; exit 2; \}$""",
    re.MULTILINE,
)


def rewrite(text: str) -> str:
    """Return ``text`` with every shell-test guard line made a make test."""
    return GUARD.sub(
        lambda found: (
            f"{found['indent']}$(if $(strip {found['vars']}),,"
            f"$(error {found['usage'].strip()}))"
        ),
        text,
    )


if __name__ == "__main__":
    for repo in map(pathlib.Path, sys.argv[1:]):
        listed: str = subprocess.run(
            ["git", "-C", str(repo), "grep", "-l", "-F", '[ -n "$('],
            capture_output=True,
            text=True,
            check=False,
        ).stdout
        for name in listed.split():
            if name.startswith("tasks/archive/"):
                continue
            path: pathlib.Path = repo / name
            old: str = path.read_text()
            new: str = rewrite(old)
            if new != old:
                path.write_text(new)
                print(f"{repo.name}: rewrote {name} ({len(GUARD.findall(old))})")
