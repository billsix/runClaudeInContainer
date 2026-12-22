"""Render check.py's JSON lines as the review record's Markdown table.

Usage (from the runClaudeInContainer root)::

    python3 tasks/adhoc/fleet-template-conformance-check/table.py data/checks.jsonl

Prints the table: one row per container in scope, one column per check, ``ok`` for a
pass, ``**no**`` for a drift and ``–`` where the check does not apply.
"""

import json
import pathlib
import sys
from collections.abc import Callable

OUT_OF_SCOPE: dict[str, str] = {
    "McNopperOpenGL": "upstream project (never formatted or swept)",
    "openglredbook4.5": "upstream project (never formatted or swept)",
    "sb7code": "upstream project (never formatted or swept)",
    "runClaudeInContainer": "a sandbox (runner), not a project",
    "runCrushInContainer": "a sandbox (runner), not a project",
}

Row = dict[str, object]


def mark(value: bool | None) -> str:
    """Render one cell.

    Args:
        value: True for a pass, False for a drift, None when the check does not apply.

    Returns:
        The cell text.
    """
    match value:
        case True:
            return "ok"
        case False:
            return "**no**"
        case None:
            return "–"
        case _:
            raise ValueError(value)


def format_status(row: Row) -> bool | None:
    """Whether format.sh reports every step's failure (single commands pass by shape).

    Args:
        row: One container's checks.

    Returns:
        The check's result, None when there is no format.sh.
    """
    if not row["format_sh"]:
        return None
    return bool(row["format_sh_status"] or row["format_sh_single_command"])


COLUMNS: tuple[tuple[str, Callable[[Row], bool | None]], ...] = (
    ("F45", lambda r: bool(r["fedora45"])),
    ("dnf cache", lambda r: bool(r["dnf_cache"])),
    ("no skip-unavail.", lambda r: not r["skip_unavailable"]),
    ("CONTAINER_CMD", lambda r: bool(r["container_cmd"])),
    (
        "PODMAN_RUN_FLAGS",
        lambda r: (
            bool(r["podman_run_flags_defined"])
            and r["runs_without_podman_run_flags"] == 0
        ),
    ),
    ("whole mount", lambda r: r["whole_repo_mount"] is not None),
    ("REPO_MOUNT", lambda r: bool(r["repo_mount_var"])),
    ("shell-exec", lambda r: bool(r["shell_exec"] and r["shell_run_flags"])),
    ("REQUIRE_IMAGE", lambda r: bool(r["require_image"])),
    ("shell.sh", lambda r: bool(r["shell_sh_exec_args"] and r["shell_sh_set_e"])),
    ("no batch -it", lambda r: not r["batch_targets_with_tty"]),
    ("help", lambda r: bool(r["help_target"])),
    ("mdformat files", lambda r: all(v == "same" for v in r["mdformat"].values())),
    ("format.sh status", format_status),
    (
        "Markdown in format",
        lambda r: (
            None
            if not r["format_sh"]
            else bool(r["format_sh_runs_markdown"] or r["format_markdown_target"])
        ),
    ),
    (
        ".dockerignore",
        lambda r: None if not r["copies_directory"] else bool(r["dockerignore"]),
    ),
)


def main() -> None:
    """Print the table for the JSON lines file named on the command line."""
    rows: list[Row] = [
        json.loads(line) for line in pathlib.Path(sys.argv[1]).read_text().splitlines()
    ]
    in_scope: list[Row] = [
        row
        for row in rows
        if row["folder"] is not None and row["repo"] not in OUT_OF_SCOPE
    ]
    header: list[str] = ["Container", *(name for name, _ in COLUMNS)]
    print("| " + " | ".join(header) + " |")
    print("| " + " | ".join("--" for _ in header) + " |")
    for row in in_scope:
        name: str = str(row["repo"]) + (
            "" if row["folder"] == "." else f"/{row['folder']}"
        )
        cells: list[str] = [mark(check(row)) for _, check in COLUMNS]
        print(f"| {name} | " + " | ".join(cells) + " |")
    no_container: list[str] = sorted(
        str(row["repo"]) for row in rows if row["folder"] is None
    )
    print()
    print(
        "No container (no tracked Dockerfile next to a Makefile): "
        + ", ".join(no_container)
        + "."
    )
    print()
    print(
        "Out of scope: "
        + "; ".join(f"{k} ({v})" for k, v in OUT_OF_SCOPE.items())
        + "."
    )


if __name__ == "__main__":
    main()
