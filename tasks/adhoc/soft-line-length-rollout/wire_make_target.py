"""Wire mdformat into a project's Dockerfile and Makefile as a ``format-markdown`` target.

For projects whose ``format.sh`` does not run from the repo root, or whose ``format``
target mounts only part of the tree. Edits, in the given repo:

* ``Dockerfile``: appends the bind-mounted ``RUN`` of ``install-mdformat.sh`` (a new last
  layer, so a rebuild reuses every existing layer);
* ``Makefile``: adds a ``format-markdown`` target that mounts the whole repo and runs
  ``entrypoint/format-markdown.sh`` in the image, and makes ``format`` run it as its last
  step (so ``check-format``, which runs ``format``, covers Markdown too), or adds a
  ``format`` target that runs it when the Makefile has none.

Each edit is skipped when its marker text is already there, so a second run changes
nothing.

Usage::

    python3 wire_make_target.py REPO [ENTRYPOINT_DIR]
"""

import pathlib
import re
import sys

DOCKER_BLOCK: str = """
# mdformat, the Markdown formatter `make format-markdown` runs (entrypoint/format-markdown.sh),
# in its own pinned venv: github.com/billsix/runClaudeInContainer
# tasks/reference/soft-line-length.md.
RUN --mount=type=bind,source={entry}/install-mdformat.sh,target=/usr/local/bin/install-mdformat.sh \\
    --mount=type=bind,source={entry}/mdformat-requirements.txt,target=/usr/local/bin/mdformat-requirements.txt \\
    /usr/local/bin/install-mdformat.sh
"""

MAKE_TARGET: str = """
.PHONY: format-markdown
format-markdown: image ## Rewrap the repo's Markdown to 88 columns (mdformat in the image; .mdformat.toml)
\t$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm --entrypoint /bin/bash \\
\t\t-v $(CURDIR):/markdown:z -w /markdown $(CONTAINER_NAME) \\
\t\t{entry}/format-markdown.sh
"""

NEW_FORMAT_RULE: str = """
.PHONY: format
format: format-markdown ## Format the repo (its Markdown, with mdformat)
"""

FORMAT_RULE_RE: re.Pattern[str] = re.compile(r"^format:.*\n(?:\t.*\n)*", re.MULTILINE)


def wire_makefile(text: str, entry: str) -> str:
    """Return the Makefile with the target added and ``format`` calling it.

    Args:
        text: The Makefile.
        entry: The directory holding ``format-markdown.sh``, relative to the repo.

    Returns:
        The edited Makefile (unchanged if it already has the target).

    >>> out = wire_makefile("format: image ## f\\n\\tdo-it\\n\\nx:\\n", "entrypoint")
    >>> out.splitlines()[:3]
    ['format: image ## f', '\\tdo-it', '\\t$(MAKE) format-markdown']
    >>> "format-markdown: image" in out
    True
    >>> wire_makefile(out, "entrypoint") == out
    True
    >>> "format: format-markdown" in wire_makefile("image:\\n\\tbuild\\n", "entrypoint")
    True
    """
    if "format-markdown:" in text:
        return text
    match: re.Match[str] | None = FORMAT_RULE_RE.search(text)
    if match is None:
        return (
            text.rstrip("\n") + "\n" + NEW_FORMAT_RULE + MAKE_TARGET.format(entry=entry)
        )
    rule: str = match.group(0) + "\t$(MAKE) format-markdown\n"
    edited: str = text[: match.start()] + rule + text[match.end() :]
    return edited.rstrip("\n") + "\n" + MAKE_TARGET.format(entry=entry)


def main(arguments: list[str]) -> int:
    """Edit the repo's Dockerfile and Makefile in place.

    Args:
        arguments: The repo path, then optionally the entrypoint directory.

    Returns:
        The process exit status (always 0).
    """
    repo: pathlib.Path = pathlib.Path(arguments[0])
    entry: str = arguments[1] if len(arguments) > 1 else "entrypoint"
    dockerfile: pathlib.Path = repo / "Dockerfile"
    docker_text: str = dockerfile.read_text(encoding="utf-8")
    if "install-mdformat.sh" not in docker_text:
        dockerfile.write_text(
            docker_text.rstrip("\n") + "\n" + DOCKER_BLOCK.format(entry=entry),
            encoding="utf-8",
        )
    makefile: pathlib.Path = repo / "Makefile"
    makefile.write_text(
        wire_makefile(makefile.read_text(encoding="utf-8"), entry),
        encoding="utf-8",
    )
    print(f"wired {repo}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
