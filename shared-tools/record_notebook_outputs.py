#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# SHARED TOOL -- keep every copy byte-identical.
# Canonical: record_notebook_outputs.py in github.com/billsix/runClaudeInContainer, mirrored in
#   github.com/billsix/runCrushInContainer. Edit it there, then copy it out.
# Use: copied into projects' tools/ (projects with notebooks): it runs inside the
#   project's container.
# When and why to use it: porting-with-an-output-oracle.md, "A notebook's displayed
#   output".
# ---------------------------------------------------------------------------
r"""Show that rewriting a notebook's code changed nothing a reader sees.

It runs every code cell of a notebook and writes down each output in order, one per
line: formulas, text and HTML as they are, a figure as a hash.  Two equal records mean
equal pages.  The prose cells are not compared.

Usage, from the project's root, inside the project's container (it needs IPython):

    python3 tools/record_notebook_outputs.py check NOTEBOOK [--against COMMIT]
    python3 tools/record_notebook_outputs.py record NOTEBOOK RECORD

``check`` runs the notebook as it is at COMMIT (default ``HEAD``) and as it is in the
working tree, and prints the outputs that differ.  Both run with the working tree's
library: when the library changes in a way the old notebook cannot run with, ``record``
before the change and after it, and ``diff`` the two files.  ``check`` runs the working
tree's notebook twice, because one that shows a random number or the time differs from
itself, and then a comparison means nothing.

Exit status: 0 the outputs are the same; 1 they differ; 2 a cell failed, the notebook
does not repeat itself, or the command was wrong.

NOTEBOOK is a jupytext percent file (``.py``) or an ``.ipynb`` file.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Mapping
from typing import Any

SAME: int = 0
DIFFERENT: int = 1
UNUSABLE: int = 2

SHOWN_WIDTH: int = 300


def code_cells(source: str, suffix: str) -> list[str]:
    r"""The code of a notebook's cells, in order, without the prose cells.

    >>> code_cells("# %% [markdown]\n# Hi\n# %%\n1 + 1\n# %% tags=[]\n2\n", ".py")
    ['\n1 + 1\n', '\n2\n']
    >>> code_cells('{"cells": [{"cell_type": "code", "source": ["a", "b"]}]}', ".ipynb")
    ['ab']
    """
    if suffix == ".ipynb":
        return [
            "".join(cell["source"])
            for cell in json.loads(source)["cells"]
            if cell["cell_type"] == "code"
        ]
    # A cell's first line: "# %%", then (group 1) its title, type or metadata, such as
    # " [markdown]". The split alternates those groups with the cells' bodies.
    parts: list[str] = re.split(r"^# %%(.*)$", source, flags=re.MULTILINE)[1:]
    return [
        body
        for head, body in zip(parts[::2], parts[1::2], strict=True)
        # a prose or raw cell: "[markdown]", "[md]" or "[raw]"
        if not re.search(r"\[(markdown|md|raw)\]", head)
    ]


def digest(content: bytes | str) -> str:
    """A short name for a picture's content; equal content has an equal name."""
    raw: bytes = content if isinstance(content, bytes) else content.encode()
    return hashlib.sha256(raw).hexdigest()


def output_lines(data: Mapping[str, object]) -> list[str]:
    """One output's forms, each as one line.

    A page shows an output's plain text only when it has no better form. A memory
    address in it differs from run to run, so it is written "0x".

    >>> output_lines({"text/latex": "$x$", "text/plain": "<Math object>"})
    ['text/latex "$x$"']
    >>> output_lines({"text/plain": "[<Line2D at 0x7f3a>]"})
    ['text/plain "[<Line2D at 0x>]"']
    """
    lines: list[str] = []
    for mime, content in sorted(data.items()):
        if mime.startswith("image/"):
            picture: bytes | str = (
                content if isinstance(content, bytes) else str(content)
            )
            lines.append(f"{mime} {digest(picture)}")
        elif mime != "text/plain":
            lines.append(f"{mime} {json.dumps(content)}")
        elif len(data) == 1:
            # a memory address, such as the 0x7f3a of "<Line2D at 0x7f3a>"
            plain: str = re.sub(r"\b0x[0-9a-f]+", "0x", str(content))
            lines.append(f"{mime} {json.dumps(plain)}")
    return lines


def figure_line(shown: object) -> str | None:
    """The line for a figure that knows how it was drawn, or None for anything else.

    An ePiX figure holds its drawing commands (``eepic``), and its PNG file differs from
    run to run. A matplotlib figure is drawn to pixels in memory.
    """
    commands: str | None = getattr(shown, "eepic", None)
    if commands:
        # Comment lines are left out: they may hold a date.
        return f"figure {digest(re.sub(r'(?m)^%.*$', '', commands))}"
    canvas: Any = getattr(shown, "canvas", None)
    if hasattr(canvas, "buffer_rgba"):
        canvas.draw()
        return f"figure {digest(bytes(canvas.buffer_rgba()))}"
    return None


def value_lines(value: object, formats: Callable[[object], list[Any]]) -> list[str]:
    """The lines for a cell's value; `formats` gives the forms IPython has for it."""
    if value is None:
        return []
    figure: str | None = figure_line(value)
    return [figure] if figure else output_lines(formats(value)[0])


def open_figure_lines(shown: object) -> list[str]:
    """The lines for the matplotlib figures a cell left open, other than `shown`.

    A notebook shows them after the cell. They are closed here, and drawn first, because
    closing a figure takes away what it is drawn on.
    """
    pyplot: Any = sys.modules.get("matplotlib.pyplot")
    if pyplot is None:
        return []
    figures: list[object] = [pyplot.figure(number) for number in pyplot.get_fignums()]
    lines: list[str | None] = [figure_line(f) for f in figures if f is not shown]
    pyplot.close("all")
    return [line for line in lines if line]


def record(notebook: pathlib.Path, destination: pathlib.Path) -> int:
    """Run the notebook's code and write its record; the number of cells that failed."""
    # Imported here so that `check` and the doctests do not need IPython.
    from IPython.core.displayhook import DisplayHook
    from IPython.core.interactiveshell import InteractiveShell
    from IPython.utils.capture import capture_output

    class QuietDisplayHook(DisplayHook):
        """Keeps a cell's value without printing "Out[1]: ..." among its output."""

        def write_output_prompt(self) -> None: ...

        def write_format_data(self, *args: object, **kwargs: object) -> None: ...

        def finish_displayhook(self) -> None: ...

    shell: Any = InteractiveShell.instance(displayhook_class=QuietDisplayHook)
    # Kept in memory and not in the user's history file. IPython looks in it for the
    # ";" that hides a cell's value.
    shell.history_manager.enabled = False
    lines: list[str] = []
    failures: int = 0
    for cell in code_cells(notebook.read_text(encoding="utf-8"), notebook.suffix):
        with capture_output() as captured:
            result: Any = shell.run_cell(cell, store_history=True)
        if not result.success:
            failures += 1
            error: BaseException = result.error_before_exec or result.error_in_exec
            print(f"FAILED: {cell.strip()[:SHOWN_WIDTH]}\n  {error!r}", file=sys.stderr)
        if captured.stdout:
            lines.append(f"stdout {json.dumps(captured.stdout)}")
        for output in captured.outputs:
            lines.extend(output_lines(output.data))
        lines.extend(value_lines(result.result, shell.display_formatter.format))
        lines.extend(open_figure_lines(result.result))
    destination.write_text("".join(line + "\n" for line in lines), encoding="utf-8")
    return failures


def differences(old: list[str], new: list[str]) -> list[str]:
    """The records' lines that differ, "-" from the old one and "+" from the new.

    >>> differences(["a", "b", "c"], ["a", "x", "c"])
    ['- b', '+ x']
    """
    return [
        line[:SHOWN_WIDTH]
        for line in difflib.ndiff(old, new)
        if line.startswith(("- ", "+ "))
    ]


def check(notebook: pathlib.Path, commit: str) -> int:
    """Compare the notebook's outputs at `commit` with the working tree's."""
    # "./" makes git read the path from the current directory, not from the repository's
    # root.
    shown: subprocess.CompletedProcess[bytes] = subprocess.run(
        ["git", "show", f"{commit}:./{os.path.relpath(notebook)}"],
        capture_output=True,
        check=False,
    )
    if shown.returncode:
        print(shown.stderr.decode(errors="replace").strip(), file=sys.stderr)
        return UNUSABLE
    with tempfile.TemporaryDirectory() as scratch:
        before: pathlib.Path = pathlib.Path(scratch) / f"before{notebook.suffix}"
        before.write_bytes(shown.stdout)
        records: list[pathlib.Path] = [
            pathlib.Path(scratch) / name for name in ("old", "new", "again")
        ]
        # Each in a process of its own, so that no run inherits another's state.
        runs: list[subprocess.Popen[bytes]] = [
            subprocess.Popen(
                [sys.executable, __file__, "record", str(source), str(target)]
            )
            for source, target in zip(
                (before, notebook, notebook), records, strict=True
            )
        ]
        if any([run.wait() for run in runs]):
            print(
                f"{notebook}: a cell failed, so nothing was compared", file=sys.stderr
            )
            return UNUSABLE
        old, new, again = (
            path.read_text(encoding="utf-8").splitlines() for path in records
        )
    unstable: list[str] = differences(new, again)
    if unstable:
        print(f"{notebook}: two runs of it differ, so make it repeatable first")
        print("\n".join(unstable))
        return UNUSABLE
    changed: list[str] = differences(old, new)
    print(
        "\n".join(
            [*changed, f"{notebook}: {len(new)} outputs, {len(changed)} lines differ"]
        )
    )
    return DIFFERENT if changed else SAME


def main(argv: list[str]) -> int:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands: Any = parser.add_subparsers(dest="command", required=True)
    checking: argparse.ArgumentParser = commands.add_parser("check")
    checking.add_argument("notebook", type=pathlib.Path)
    checking.add_argument("--against", default="HEAD", metavar="COMMIT")
    recording: argparse.ArgumentParser = commands.add_parser("record")
    recording.add_argument("notebook", type=pathlib.Path)
    recording.add_argument("record", type=pathlib.Path)
    options: argparse.Namespace = parser.parse_args(argv)
    match options.command:
        case "check":
            return check(options.notebook, options.against)
        case "record":
            return UNUSABLE if record(options.notebook, options.record) else SAME
        case other:
            raise AssertionError(other)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
