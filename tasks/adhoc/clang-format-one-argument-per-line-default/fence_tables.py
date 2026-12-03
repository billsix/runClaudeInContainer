"""Fence numeric tables in C/C++ files from clang-format.

The fleet .clang-format sets ``BinPackArguments: false``, which also puts
every element of a braced initializer that does not fit on one line on its
own line. A numeric table (a matrix, vertex triples with a comment per row, a
bitmap whose byte rows draw the picture) reads better packed, so it is wrapped
in a reason comment and ``/* clang-format off */`` ... ``/* clang-format on */``,
the way github.com/billsix/spimulator fences its CRC tables.

Two modes, both idempotent (a table already preceded by the off marker is left
alone):

- default: fence every *flat* braced initializer (no nested braces) that spans
  more than one line and holds at least ``MIN_ELEMENTS`` numeric literals and
  nothing else, at any indentation.
- ``--whole``: fence every top-level array definition (``type name[...] = {``
  at column 0, through the line that ends with ``};``). For files that are
  exported data, such as a modeller's vertex tables.

Usage (from anywhere; pass the files):

    python3 fence_tables.py [--whole] FILE...
"""

import bisect
import itertools
import pathlib
import re
import sys

MIN_ELEMENTS: int = 9
TOP_LEVEL_ARRAY: re.Pattern[str] = re.compile(r"^[A-Za-z_][\w \t*]*\[[^\]]*\].*=\s*\{")
NUMBER: re.Pattern[str] = re.compile(
    r"^([-+]?(0[xX][0-9a-fA-F]+|[0-9]*\.?[0-9]+([eE][-+]?[0-9]+)?)[fFlLuU]*|'\\?.')$"
)
LINE_COMMENT: re.Pattern[str] = re.compile(r"//[^\n]*")
BLOCK_COMMENT: re.Pattern[str] = re.compile(r"/\*.*?\*/", re.DOTALL)
# A comment or a one-line quoted literal, matched left to right so that an
# apostrophe inside a comment does not open a character literal.
NOT_CODE: re.Pattern[str] = re.compile(
    r"/\*.*?\*/|//[^\n]*|'(\\.|[^'\\\n])*'|\"(\\.|[^\"\\\n])*\"", re.DOTALL
)
BRACE: re.Pattern[str] = re.compile(r"[{}]")
REASON: list[str] = [
    "/* A numeric table reads better packed in rows than one element per line",
    "   (.clang-format sets BinPackArguments: false), so it is left as is. */",
]
OFF: str = "/* clang-format off */"
ON: str = "/* clang-format on */"


def split_elements(body: str) -> list[str]:
    r"""Split a brace list's inside at the commas outside quotes and parentheses.

    Args:
        body: The text between the braces, comments already removed.

    Returns:
        The stripped elements, without an empty one after a trailing comma.

    >>> split_elements("',', '\\'', f(1, 2), 3,")
    ["','", "'\\''", 'f(1, 2)', '3']
    """
    elements: list[str] = []
    current: str = ""
    depth: int = 0
    quote: str = ""
    escaped: bool = False
    for character in body:
        match (quote, character):
            case ("", ",") if depth == 0:
                elements.append(current.strip())
                current = ""
                continue
            case ("", "'" | '"'):
                quote = character
            case ("", "("):
                depth += 1
            case ("", ")"):
                depth -= 1
            case (_, "\\") if quote and not escaped:
                escaped = True
                current += character
                continue
            case (_, _) if quote and character == quote and not escaped:
                quote = ""
            case _:
                pass
        escaped = False
        current += character
    if current.strip():
        elements.append(current.strip())
    return elements


def is_numeric_table(body: str) -> bool:
    """Say whether a brace list's inside is a table of numbers.

    Args:
        body: The text between the braces, comments included.

    Returns:
        True for at least ``MIN_ELEMENTS`` elements, no string literal among
        them, and at least four in five of them numeric or character literals.

    >>> is_numeric_table("1.0f, 0.0f, 0.0f, // row\\n 0, 1, 0, 0, 0, 1")
    True
    >>> is_numeric_table('"a", "b", "c", "d", "e", "f", "g", "h", "i"')
    False
    >>> is_numeric_table("1, 2, 3")
    False
    >>> is_numeric_table("'J', 'a', 'n', 'F', 'e', 'b', 'M', 'a', 'r'")
    True
    >>> is_numeric_table("' ', ',', '-', '.', '/', 0, 1, 2, 3")
    True
    >>> is_numeric_table("0, -1, 0, -1, 1, -1, 1, -1, 2, sizeof (long) == 4 ? 2 : 3")
    True
    >>> is_numeric_table("a, b, c, d, e, f, g, h, i")
    False
    """
    stripped: str = LINE_COMMENT.sub("", BLOCK_COMMENT.sub("", body))
    elements: list[str] = split_elements(stripped)
    literals: int = sum(1 for element in elements if NUMBER.match(element))
    has_string: bool = any(re.match(r'^(u8|[uUL])?"', element) for element in elements)
    return len(elements) >= MIN_ELEMENTS and not has_string and 5 * literals >= 4 * len(elements)


def _blank(literal: re.Match[str]) -> str:
    """Return a run of spaces as long as the matched literal, keeping offsets."""
    return " " * len(literal.group(0))


def flat_table_spans(lines: list[str]) -> list[tuple[int, int]]:
    """Find the line spans of the multi-line flat numeric tables.

    Args:
        lines: The file's lines, without line endings.

    Returns:
        ``(first, last)`` line indexes of each table, the first holding ``= {``
        and the last holding the closing brace.

    >>> flat_table_spans(["int m[9] = {1, 2, 3,", "  4, 5, 6, 7, 8, 9};", "int x;"])
    [(0, 1)]
    >>> flat_table_spans(["int m[2][2] = {{1, 2},", "  {3, 4}};"])
    []
    >>> flat_table_spans(["char c[9] = {'{', '}', 1, 2,", "  3, 4, 5, 6, 7};  // don't"])
    [(0, 1)]
    >>> flat_table_spans(["/* x = {1, 2, 3, 4, 5, 6, 7, 8, 9,", "   10} */"])
    []
    """
    text: str = "\n".join(lines)
    blanked: str = NOT_CODE.sub(_blank, text)
    offsets: list[int] = [0, *itertools.accumulate(len(line) + 1 for line in lines)]
    spans: list[tuple[int, int]] = []
    for match in re.finditer(r"=\s*\{", blanked):
        open_at: int = match.end() - 1
        # The first brace outside a comment or quoted literal: a '}' or '{'
        # character literal is an element, not the end of the list or a
        # nested list.
        brace: re.Match[str] | None = BRACE.search(blanked, open_at + 1)
        if brace is None or brace.group(0) == "{":
            continue
        close_at: int = brace.start()
        body: str = text[open_at + 1 : close_at]
        if "\n" not in body or not is_numeric_table(body):
            continue
        first: int = bisect.bisect_right(offsets, match.start()) - 1
        last: int = bisect.bisect_right(offsets, close_at) - 1
        spans.append((first, last))
    return spans


def top_level_spans(lines: list[str]) -> list[tuple[int, int]]:
    """Find the line spans of the top-level array definitions.

    Args:
        lines: The file's lines, without line endings.

    Returns:
        ``(first, last)`` line indexes of each definition.

    >>> top_level_spans(["int t[2][1] = {", "    {1}, {2}};", "int x;"])
    [(0, 1)]
    """
    spans: list[tuple[int, int]] = []
    index: int = 0
    while index < len(lines):
        if not TOP_LEVEL_ARRAY.match(lines[index]):
            index += 1
            continue
        end: int = index
        while not lines[end].rstrip().endswith("};"):
            end += 1
        spans.append((index, end))
        index = end + 1
    return spans


def fence(lines: list[str], spans: list[tuple[int, int]]) -> list[str]:
    """Return ``lines`` with each unfenced span wrapped in the markers.

    The markers take the indentation of the span's first line. A span inside a
    ``#define`` (a line ending in a backslash) or already inside a
    ``clang-format off`` region is left alone.

    Args:
        lines: The file's lines, without line endings.
        spans: ``(first, last)`` line indexes to fence, in order.

    Returns:
        The fenced lines.

    >>> fence(["  int t[9] = {1,", "  2};"], [(0, 1)])[2:]
    ['  /* clang-format off */', '  int t[9] = {1,', '  2};', '  /* clang-format on */']
    >>> again: list[str] = fence(["int t = {1,", "2};"], [(0, 1)])
    >>> fence(again, [(3, 4)]) == again
    True
    >>> fence(["/* clang-format off */", "int t = {1,", "2};"], [(1, 2)])[1]
    'int t = {1,'
    """
    disabled: list[bool] = []
    off: bool = False
    for line in lines:
        disabled.append(off)
        if "clang-format off" in line:
            off = True
        elif "clang-format on" in line:
            off = False
    out: list[str] = []
    previous_end: int = 0
    for first, last in spans:
        in_macro: bool = any(line.rstrip().endswith("\\") for line in lines[first : last + 1])
        if disabled[first] or in_macro:
            continue
        out.extend(lines[previous_end:first])
        indent: str = re.match(r"\s*", lines[first]).group(0)
        if out and out[-1].strip() == OFF:
            out.extend(lines[first : last + 1])
        else:
            markers: list[str] = [indent + line for line in [*REASON, OFF]]
            out.extend([*markers, *lines[first : last + 1], indent + ON])
        previous_end = last + 1
    out.extend(lines[previous_end:])
    return out


def main() -> None:
    """Fence the tables in every file named on the command line."""
    whole: bool = "--whole" in sys.argv[1:]
    for name in [arg for arg in sys.argv[1:] if arg != "--whole"]:
        path: pathlib.Path = pathlib.Path(name)
        text: str = path.read_bytes().decode("latin-1")
        # Split on the file's own newline only: str.splitlines() also breaks at
        # a form feed, which GNU sources use as a page break.
        newline: str = "\r\n" if "\r\n" in text else "\n"
        lines: list[str] = text.split(newline)
        spans: list[tuple[int, int]] = top_level_spans(lines) if whole else flat_table_spans(lines)
        new_text: str = newline.join(fence(lines, spans))
        if new_text != text:
            path.write_bytes(new_text.encode("latin-1"))
            print(f"fenced {name}")


if __name__ == "__main__":
    main()
