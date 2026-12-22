"""Add --cgroups=disabled to nested runs only where the cgroup tree is read-only.

Run from the root of a project repository:
``python3 <path-to-this-script> [PATH ...]``. With no PATH it rewrites every tracked
Makefile and the tracked Markdown that says nested runs always add the flag. Each
Makefile line of the convention

    PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),--cgroups=disabled)

gains a comment and an inner probe, so the flag is added only when the sandbox's
``/sys/fs/cgroup/cgroup.subtree_control`` is not writable. Idempotent: a second run
changes nothing. Prints each changed file.
"""

import pathlib
import re
import subprocess
import sys

# The convention line, any spacing before `?=`, with nothing after the flag.
OLD_LINE: re.Pattern[str] = re.compile(
    r"^(?P<lhs>PODMAN_RUN_FLAGS\s*\?=\s*)"
    r"\$\(if \$\(filter 1,\$\(NESTED_PODMAN\)\),--cgroups=disabled\)$",
    re.MULTILINE,
)

NEW_COMMENT: str = (
    "# Only where the cgroup tree is read-only (an older host stack); elsewhere a"
    " nested run keeps\n# its cgroup, so --memory, --cpus, --pids-limit and"
    " podman stats work.\n"
)
NEW_RHS: str = (
    "$(if $(filter 1,$(NESTED_PODMAN)),$(if $(shell test -w"
    " /sys/fs/cgroup/cgroup.subtree_control || echo ro),--cgroups=disabled))"
)

# Markdown that says nested runs always add the flag: the backticked flag after
# "auto-apply"/"auto-applies", or after "under a `NESTED_PODMAN=1` sandbox". The
# words may be split across a line break, so whitespace runs match newlines.
DOC_AUTO_APPLY: re.Pattern[str] = re.compile(
    r"(auto-appl(?:y|ies)\s+`--cgroups=disabled`)(?!\s+where)",
)
DOC_UNDER_SANDBOX: re.Pattern[str] = re.compile(
    r"(`--cgroups=disabled`\s+under\s+a\s+`NESTED_PODMAN=1`\s+sandbox)(?!\s+whose)",
)


def rewrite_makefile(text: str) -> str:
    """Return the Makefile text with each convention line probed.

    Args:
        text: The Makefile's contents.

    Returns:
        The rewritten contents (unchanged when already probed).

    >>> rewrite_makefile("PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),--cgroups=disabled)\\n").count("test -w")
    1
    >>> once = rewrite_makefile("PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),--cgroups=disabled)\\n")
    >>> rewrite_makefile(once) == once
    True
    """
    return OLD_LINE.sub(
        lambda match: NEW_COMMENT + match.group("lhs") + NEW_RHS,
        text,
    )


def rewrite_markdown(text: str) -> str:
    """Return the Markdown text with the always-on claims qualified.

    Args:
        text: The Markdown file's contents.

    Returns:
        The rewritten contents (unchanged when already qualified).

    >>> rewrite_markdown("runs auto-apply `--cgroups=disabled` via X")
    'runs auto-apply `--cgroups=disabled` where the cgroup tree is read-only via X'
    """
    qualified: str = DOC_AUTO_APPLY.sub(
        r"\1 where the cgroup tree is read-only",
        text,
    )
    return DOC_UNDER_SANDBOX.sub(r"\1 whose cgroup tree is read-only", qualified)


def tracked(patterns: list[str]) -> list[pathlib.Path]:
    """List the tracked files matching git pathspecs.

    Args:
        patterns: Git pathspecs.

    Returns:
        The matching tracked paths.
    """
    listing: str = subprocess.run(
        ["git", "ls-files", "-z", "--", *patterns],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return [pathlib.Path(name) for name in listing.split("\0") if name]


def main(argv: list[str]) -> int:
    """Rewrite the given (or all tracked) Makefiles and Markdown.

    Args:
        argv: Paths to rewrite; empty means every tracked candidate.

    Returns:
        The process exit status.
    """
    paths: list[pathlib.Path] = (
        [pathlib.Path(argument) for argument in argv]
        if argv
        else tracked(
            [
                "Makefile",
                "**/Makefile",
                "*.md",
                "**/*.md",
                ":!tasks/archive/**",
                ":!tasks/review/**",
            ],
        )
    )
    for path in paths:
        before: str = path.read_text()
        after: str = (
            rewrite_markdown(before)
            if path.suffix == ".md"
            else rewrite_makefile(before)
        )
        if after != before:
            path.write_text(after)
            print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
