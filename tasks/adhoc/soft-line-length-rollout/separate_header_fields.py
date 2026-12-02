"""Give each bold ``**Label:**`` field line its own paragraph, before mdformat runs.

A task doc's header is a run of field lines (``**Status:**``, ``**Priority:**``,
``**Source:**``...). Markdown reads consecutive lines as one paragraph, so mdformat's
rewrap would join the fields into one wrapped paragraph and break every tool that reads
a field from the start of a line (``review_status.py``, ``source_coverage.py``, the
``/recheck-blocked`` command). This codemod inserts a blank line before each field line
that continues a paragraph whose first line is a field line. Fenced code blocks are left
alone. Running it twice changes nothing.

Usage (from a repo root)::

    python3 separate_header_fields.py FILE.md [FILE.md ...]

Prints each file it changed and the number of blank lines it added.
"""

import pathlib
import re
import sys

FIELD_RE: re.Pattern[str] = re.compile(r"^\*\*[^*\n]+(:\*\*|\*\*:)")
FENCE_RE: re.Pattern[str] = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def separate(text: str) -> tuple[str, int]:
    """Return ``text`` with field lines split into paragraphs, and the count added.

    Args:
        text: The Markdown source.

    Returns:
        The new source and the number of blank lines inserted.

    >>> separate("# T\\n\\n**Status:** x\\n**Priority:** 5\\n")
    ('# T\\n\\n**Status:** x\\n\\n**Priority:** 5\\n', 1)
    >>> separate("**Source:** a\\nwrapped\\n**Mirrored:** b\\n")
    ('**Source:** a\\nwrapped\\n\\n**Mirrored:** b\\n', 1)
    >>> separate("Prose line\\n**Bold:** stays in its paragraph\\n")
    ('Prose line\\n**Bold:** stays in its paragraph\\n', 0)
    >>> separate("```\\n**A:** 1\\n**B:** 2\\n```\\n")
    ('```\\n**A:** 1\\n**B:** 2\\n```\\n', 0)
    """
    output: list[str] = []
    fence: str | None = None
    in_field_paragraph: bool = False
    added: int = 0
    for line in text.splitlines(keepends=True):
        fence_match: re.Match[str] | None = FENCE_RE.match(line)
        if fence is not None:
            if fence_match is not None and fence_match.group(1)[0] == fence[0]:
                fence = None
            output.append(line)
            continue
        if fence_match is not None:
            fence = fence_match.group(1)
            in_field_paragraph = False
            output.append(line)
            continue
        is_blank: bool = line.strip() == ""
        is_field: bool = FIELD_RE.match(line) is not None
        previous_blank: bool = not output or output[-1].strip() == ""
        match (is_blank, is_field, previous_blank, in_field_paragraph):
            case (True, _, _, _):
                in_field_paragraph = False
            case (False, True, True, _):
                in_field_paragraph = True
            case (False, True, False, True):
                output.append("\n")
                added += 1
            case _:
                pass
        output.append(line)
    return "".join(output), added


def main(paths: list[str]) -> int:
    """Rewrite each file in place; print what changed.

    Args:
        paths: Markdown files to rewrite.

    Returns:
        The process exit status (always 0).
    """
    for name in paths:
        path: pathlib.Path = pathlib.Path(name)
        new_text: str
        added: int
        new_text, added = separate(path.read_text(encoding="utf-8"))
        if added:
            path.write_text(new_text, encoding="utf-8")
            print(f"{name}: {added}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
