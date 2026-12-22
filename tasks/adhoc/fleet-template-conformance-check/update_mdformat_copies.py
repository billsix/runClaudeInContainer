"""Bring a repository's shared mdformat files up to the current canonical copies.

Copies ``install-mdformat.sh``, ``mdformat-requirements.txt`` and
``format-markdown.sh`` from this repository's ``entrypoint/`` over the repository's
own copies (wherever they live: ``entrypoint/`` or ``tools/``), replaces its
``.mdformat.toml`` with the downstream variant (``data/mdformat.toml.downstream``: the
canonical settings, a comment that cites runClaudeInContainer by URL), and moves the
old toml's ``exclude`` patterns into a root ``.mdformat-exclude``. Idempotent.

Usage (from the runClaudeInContainer root)::

    python3 tasks/adhoc/fleet-template-conformance-check/update_mdformat_copies.py REPO
"""

import pathlib
import sys
import tomllib

HERE: pathlib.Path = pathlib.Path(__file__).resolve().parent
CANONICAL_ROOT: pathlib.Path = HERE.parents[2]
SCRIPTS: tuple[str, ...] = (
    "install-mdformat.sh",
    "mdformat-requirements.txt",
    "format-markdown.sh",
)
EXCLUDE_HEADER: str = (
    "# Tracked Markdown that entrypoint/format-markdown.sh leaves alone: one git glob\n"
    "# pathspec per line (`**` crosses directories). Frozen review records and vendored\n"
    "# Emacs packages.\n"
)


def main() -> None:
    """Update the repository named on the command line and print what changed."""
    repo: pathlib.Path = pathlib.Path(sys.argv[1])
    for name in SCRIPTS:
        copies: list[pathlib.Path] = [
            path
            for path in (repo / "entrypoint" / name, repo / "tools" / name)
            if path.is_file()
        ]
        if not copies:
            sys.exit(f"{repo}: no copy of {name}")
        for copy in copies:
            canonical: bytes = (CANONICAL_ROOT / "entrypoint" / name).read_bytes()
            if copy.read_bytes() != canonical:
                copy.write_bytes(canonical)
                print(f"updated {copy}")
    toml_path: pathlib.Path = repo / ".mdformat.toml"
    old: dict[str, object] = tomllib.loads(toml_path.read_text())
    patterns: list[str] = [str(pattern) for pattern in old.get("exclude", [])]
    downstream: str = (HERE / "data" / "mdformat.toml.downstream").read_text()
    if toml_path.read_text() != downstream:
        toml_path.write_text(downstream)
        print(f"updated {toml_path}")
    exclude_path: pathlib.Path = repo / ".mdformat-exclude"
    if not exclude_path.is_file():
        exclude_path.write_text(EXCLUDE_HEADER + "".join(f"{p}\n" for p in patterns))
        print(f"wrote {exclude_path} ({len(patterns)} patterns)")


if __name__ == "__main__":
    main()
