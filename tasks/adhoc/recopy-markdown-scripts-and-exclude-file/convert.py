#!/usr/bin/env python3
"""Bring one repository's Markdown gate up to the canonical scripts.

Copies ``format-markdown.sh`` and ``install-mdformat.sh`` from this repository's
``entrypoint/`` into the target's script directory (mode 755), moves the
``exclude`` list of the target's ``.mdformat.toml`` into a root
``.mdformat-exclude`` (order and comments kept), and adds the canonical sentence
about that file to the toml's leading comment. Running it twice changes nothing.

Usage: ``convert.py REPO SCRIPT_DIR`` where ``SCRIPT_DIR`` is relative to REPO.
"""

import pathlib
import re
import shutil
import sys

CANONICAL: pathlib.Path = pathlib.Path(__file__).resolve().parents[3] / "entrypoint"
SCRIPTS: tuple[str, ...] = ("format-markdown.sh", "install-mdformat.sh")
REASON_LINE: str = "# tasks/reference/soft-line-length.md has the reasons."
NEW_REASON: str = (
    "# tasks/reference/soft-line-length.md has the reasons. The paths to leave alone"
    " are in\n"
    "# .mdformat-exclude, not an `exclude` key here: mdformat refuses that key below"
    " Python\n"
    "# 3.13, and the EL9 images have 3.11."
)


def exclude_lines(toml_text: str) -> tuple[str, list[str]]:
    """Split the ``exclude = [...]`` block out of a toml text.

    Args:
        toml_text: The whole ``.mdformat.toml``.

    Returns:
        The toml without the block, and the block's entries as
        ``.mdformat-exclude`` lines (patterns unquoted, comments kept).

    Raises:
        ValueError: An entry is neither a quoted string nor a comment.
    """
    block: re.Match[str] | None = re.search(
        r"^exclude = \[\n(.*?)^\]\n",
        toml_text,
        flags=re.MULTILINE | re.DOTALL,
    )
    if block is None:
        return toml_text, []

    def entry(line: str) -> str:
        """Turn one toml list line into one exclude-file line."""
        stripped: str = line.strip()
        match stripped:
            case _ if stripped.startswith("#"):
                return stripped
            case _ if re.fullmatch(r'"[^"]+",?', stripped):
                return stripped.rstrip(",").strip('"')
            case _:
                raise ValueError(f"unexpected exclude entry: {line!r}")

    entries: list[str] = [
        entry(line) for line in block.group(1).splitlines() if line.strip()
    ]
    return toml_text[: block.start()] + toml_text[block.end() :], entries


def main(repo: pathlib.Path, script_dir: str) -> None:
    """Convert one repository in place.

    Args:
        repo: The repository (or worktree) root.
        script_dir: Where the repository keeps the two scripts, relative to repo.
    """
    for name in SCRIPTS:
        target: pathlib.Path = repo / script_dir / name
        shutil.copyfile(CANONICAL / name, target)
        target.chmod(0o755)

    toml: pathlib.Path = repo / ".mdformat.toml"
    toml_text: str
    entries: list[str]
    toml_text, entries = exclude_lines(toml.read_text())
    toml_text = toml_text.replace(
        "read by entrypoint/format-markdown.sh",
        f"read by {script_dir}/format-markdown.sh",
    )
    if "not an `exclude` key here" not in toml_text:
        toml_text = toml_text.replace(REASON_LINE, NEW_REASON)
    toml.write_text(toml_text)

    if entries:
        header: str = (
            f"# Tracked Markdown that {script_dir}/format-markdown.sh leaves alone:"
            " one git glob\n"
            "# pathspec per line (`**` crosses directories).\n"
        )
        (repo / ".mdformat-exclude").write_text(header + "\n".join(entries) + "\n")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]), sys.argv[2])
