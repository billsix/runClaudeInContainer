"""List Markdown paragraph lines whose line breaks look meaningful, before mdformat runs.

mdformat joins and rewraps the lines of a paragraph. That keeps the rendered HTML (the
renderer collapses the breaks anyway) but destroys a layout that is only visible in the
source: an ASCII diagram or an aligned column written outside a code fence. This scanner
prints such lines so they can be fenced (or the file excluded) first. A line is
flagged when it is inside a paragraph (not a fence, an indented code block, a table row,
a heading, a list item or an HTML line) and holds a box-drawing character or two or
more spaces between words.

Usage (from a repo root)::

    python3 scan_line_structure.py FILE.md [FILE.md ...]

Prints ``path:line: text`` for each flagged line; the exit status is 0.
"""

import pathlib
import re
import sys

FENCE_RE: re.Pattern[str] = re.compile(r"^ {0,3}(`{3,}|~{3,})")
BOX_RE: re.Pattern[str] = re.compile(r"[│├└┌┐┘─═║┼┤┬┴╔╗╚╝]")
INNER_SPACES_RE: re.Pattern[str] = re.compile(r"\S {2,}\S")
SKIP_RE: re.Pattern[str] = re.compile(
    r"^( {4,}|\t|\s*\||\s*#|\s*[-*+] |\s*\d+[.)] |\s*<|\s*>)"
)


def flagged(text: str) -> list[tuple[int, str]]:
    """Return the 1-based line numbers and text of the suspicious lines.

    Args:
        text: The Markdown source.

    Returns:
        ``(line number, line)`` for each flagged paragraph line.

    >>> flagged("a  b\\n```\\nx  y\\n```\\n| t  u |\\n    code  here\\nc ─ d\\n")
    [(1, 'a  b'), (7, 'c ─ d')]
    """
    found: list[tuple[int, str]] = []
    fence: str | None = None
    number: int
    line: str
    for number, line in enumerate(text.splitlines(), start=1):
        fence_match: re.Match[str] | None = FENCE_RE.match(line)
        if fence is not None:
            if fence_match is not None and fence_match.group(1)[0] == fence[0]:
                fence = None
            continue
        if fence_match is not None:
            fence = fence_match.group(1)
            continue
        if SKIP_RE.match(line) is not None or not line.strip():
            continue
        if BOX_RE.search(line) is not None or INNER_SPACES_RE.search(line.rstrip()):
            found.append((number, line))
    return found


def main(paths: list[str]) -> int:
    """Print the flagged lines of each file.

    Args:
        paths: Markdown files to scan.

    Returns:
        The process exit status (always 0).
    """
    for name in paths:
        number: int
        line: str
        for number, line in flagged(pathlib.Path(name).read_text(encoding="utf-8")):
            print(f"{name}:{number}: {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
