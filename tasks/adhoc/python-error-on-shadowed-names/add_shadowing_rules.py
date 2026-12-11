"""Add the shadowing rules to a project's ruff lint configuration.

Usage: ``python3 add_shadowing_rules.py CONFIG [CONFIG ...]`` where each CONFIG is a
``pyproject.toml`` or ``ruff.toml``. A multi-line ``select = [`` list in the lint table
gets the rules appended before its closing bracket; a one-line ``select`` list is
rewritten one rule per line with the rules added; a lint table without ``select`` gets
an ``extend-select``; a file without a lint table gets one appended. A file that already
names ``A001`` is left alone, so a second run changes nothing.
"""

import pathlib
import re
import sys

RULES: tuple[str, ...] = ("A001", "A002", "A005", "PLR1704", "PLW2901", "F402")
COMMENT: str = "# Shadowing a builtin is an error (the shared Python coding standard)."


def lint_header(path: pathlib.Path) -> str:
    """Return the lint table's header line for this kind of config file."""
    match path.name:
        case "ruff.toml" | ".ruff.toml":
            return "[lint]"
        case "pyproject.toml":
            return "[tool.ruff.lint]"
        case _:
            raise ValueError(f"{path}: not a ruff config file name")


def add_rules(text: str, header: str) -> str:
    """Return the config text with the shadowing rules added to its lint table."""
    if '"A001"' in text:
        return text
    quoted: str = ", ".join(f'"{rule}"' for rule in RULES)
    lines: list[str] = text.splitlines(keepends=True)
    if header + "\n" not in lines:
        return (
            text.rstrip("\n") + f"\n\n{header}\n{COMMENT}\nextend-select = [{quoted}]\n"
        )
    start: int = lines.index(header + "\n")
    end: int = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith("[")
        ),
        len(lines),
    )
    for index in range(start + 1, end):
        one_line: re.Match[str] | None = re.fullmatch(
            r"select = \[(.*)\]\n", lines[index]
        )
        if one_line is not None:
            items: list[str] = [
                item.strip() for item in one_line.group(1).split(",") if item.strip()
            ]
            body: str = "".join(f"    {item},\n" for item in items)
            lines[index] = f"select = [\n{body}    {COMMENT}\n    {quoted},\n]\n"
            return "".join(lines)
        if lines[index] == "select = [\n":
            close: int = next(
                i for i in range(index + 1, end) if lines[i].strip() == "]"
            )
            indent: str = lines[index + 1][
                : len(lines[index + 1]) - len(lines[index + 1].lstrip())
            ]
            last: int = max(
                i
                for i in range(index + 1, close)
                if lines[i].strip() and not lines[i].strip().startswith("#")
            )
            if not lines[last].rstrip().endswith(","):
                lines[last] = lines[last].rstrip("\n") + ",\n"
            lines[close:close] = [f"{indent}{COMMENT}\n", f"{indent}{quoted},\n"]
            return "".join(lines)
    lines[start + 1 : start + 1] = [f"{COMMENT}\n", f"extend-select = [{quoted}]\n"]
    return "".join(lines)


def main() -> None:
    """Add the rules to every config file named on the command line."""
    for argument in sys.argv[1:]:
        path: pathlib.Path = pathlib.Path(argument)
        before: str = path.read_text()
        after: str = add_rules(before, lint_header(path))
        path.write_text(after)
        print(f"{path}: {'changed' if after != before else 'unchanged'}")


if __name__ == "__main__":
    main()
