"""Move a module's ``__all__`` to just after its docstring and future imports.

Usage: ``python3 move_all.py FILE...``. For each file, the module-level
``__all__`` assignment (with any comment lines directly above it) is cut and
pasted after the module docstring and any ``from __future__ import``, or after
the leading comment block when the module has neither. A file already in that
shape is left as it is, so a second run changes nothing.
"""

import ast
import pathlib
import sys


def is_header(statement: ast.stmt) -> bool:
    """Whether a statement belongs before ``__all__`` (docstring, future import)."""
    match statement:
        case ast.Expr(value=ast.Constant(value=str())):
            return True
        case ast.ImportFrom(module="__future__"):
            return True
        case _:
            return False


def is_all(statement: ast.stmt) -> bool:
    """Whether a statement assigns ``__all__``."""
    match statement:
        case ast.Assign(targets=[ast.Name(id="__all__")]):
            return True
        case ast.AnnAssign(target=ast.Name(id="__all__")):
            return True
        case _:
            return False


def move(path: pathlib.Path) -> bool:
    """Move ``__all__`` in one file; return whether the file changed."""
    text: str = path.read_text()
    lines: list[str] = text.splitlines(keepends=True)
    body: list[ast.stmt] = ast.parse(text).body
    headers: list[ast.stmt] = []
    for statement in body:
        if not is_header(statement):
            break
        headers.append(statement)
    targets: list[ast.stmt] = [s for s in body if is_all(s)]
    if len(targets) != 1:
        raise SystemExit(f"{path}: {len(targets)} __all__ assignments")
    target: ast.stmt = targets[0]
    if body[len(headers) : len(headers) + 1] == [target]:
        return False
    start: int = target.lineno - 1
    while start > 0 and lines[start - 1].lstrip().startswith("#"):
        start -= 1
    block: list[str] = lines[start : target.end_lineno]
    rest: list[str] = lines[:start] + lines[target.end_lineno :]
    if headers:
        insert_at: int = headers[-1].end_lineno
    else:
        insert_at = 0
        while insert_at < len(rest) and rest[insert_at].lstrip().startswith("#"):
            insert_at += 1
    # A blank line before the block unless it starts the file, and one after.
    lead: list[str] = ["\n"] if insert_at > 0 else []
    new_lines: list[str] = [*rest[:insert_at], *lead, *block, "\n", *rest[insert_at:]]
    path.write_text("".join(new_lines))
    return True


if __name__ == "__main__":
    changed: list[str] = [arg for arg in sys.argv[1:] if move(pathlib.Path(arg))]
    print(f"moved __all__ in {len(changed)} file(s)")
    for name in changed:
        print(f"  {name}")
