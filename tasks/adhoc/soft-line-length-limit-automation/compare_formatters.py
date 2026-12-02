#!/usr/bin/env python3
"""Compare Markdown formatters at a line width on sample files.

For each sample and each formatter (mdformat, prettier, deno fmt), formats a
copy at the given width, then reports: lines longer than the width before and
after, whether the rendered HTML is unchanged (CommonMark + GFM tables via
markdown-it-py, whitespace collapsed, so only re-wrapping is allowed), and
whether a second run changes the output (idempotence). Writes the formatted
copies under OUTPUT/<formatter>/ for reading.

Usage::

    venv/bin/python compare_formatters.py TOOLS_DIR WIDTH OUTPUT SAMPLE.md [SAMPLE.md ...]

TOOLS_DIR holds ``venv/bin/mdformat``, ``deno`` and ``npm/node_modules/.bin/
prettier``. Run with the venv's Python, which has markdown-it-py (a mdformat
dependency).
"""

import pathlib
import re
import shutil
import subprocess
import sys

import markdown_it


def render(text: str) -> str:
    """Return the HTML for ``text`` with every whitespace run collapsed.

    Args:
        text: Markdown source.

    Returns:
        Rendered HTML, whitespace-normalised so that re-wrapping a paragraph
        does not change it.
    """
    parser: markdown_it.MarkdownIt = markdown_it.MarkdownIt("commonmark").enable("table")
    return re.sub(r"\s+", " ", parser.render(text)).strip()


def long_lines(text: str, width: int) -> int:
    """Return how many lines of ``text`` are longer than ``width`` characters."""
    return sum(1 for line in text.splitlines() if len(line) > width)


def format_with(tool: str, tools: pathlib.Path, width: int, path: pathlib.Path) -> None:
    """Format ``path`` in place with ``tool`` at ``width``.

    Args:
        tool: One of ``mdformat``, ``prettier``, ``deno``.
        tools: The directory holding the three tools.
        width: The line width.
        path: The Markdown file to rewrite.

    Raises:
        ValueError: For an unknown tool name.
    """
    command: list[str]
    match tool:
        case "mdformat":
            command = [str(tools / "venv/bin/mdformat"), f"--wrap={width}", str(path)]
        case "prettier":
            command = [
                str(tools / "npm/node_modules/.bin/prettier"),
                "--prose-wrap=always",
                f"--print-width={width}",
                "--write",
                str(path),
            ]
        case "deno":
            command = [
                str(tools / "deno"),
                "fmt",
                "--quiet",
                "--prose-wrap=always",
                f"--line-width={width}",
                str(path),
            ]
        case _:
            raise ValueError(f"unknown tool {tool}")
    subprocess.run(command, check=True, capture_output=True)


if __name__ == "__main__":
    tools_dir: pathlib.Path = pathlib.Path(sys.argv[1]).resolve()
    line_width: int = int(sys.argv[2])
    output: pathlib.Path = pathlib.Path(sys.argv[3])
    print(f"{'sample':38} {'tool':9} {'>W before':>9} {'>W after':>8} {'html same':>9} {'idempotent':>10}")
    for sample in sys.argv[4:]:
        source: pathlib.Path = pathlib.Path(sample)
        original: str = source.read_text()
        for name in ("mdformat", "prettier", "deno"):
            copy: pathlib.Path = output / name / source.name
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, copy)
            format_with(name, tools_dir, line_width, copy)
            once: str = copy.read_text()
            format_with(name, tools_dir, line_width, copy)
            twice: str = copy.read_text()
            print(
                f"{source.name[:38]:38} {name:9} {long_lines(original, line_width):9} "
                f"{long_lines(once, line_width):8} {str(render(original) == render(once)):>9} "
                f"{str(once == twice):>10}"
            )
