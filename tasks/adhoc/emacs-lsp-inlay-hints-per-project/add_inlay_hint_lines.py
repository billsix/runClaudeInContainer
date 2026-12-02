#!/usr/bin/env python3
"""Insert the Emacs contract's inlay-hint lines into lsp-mode configs.

The Emacs container contract (tasks/reference/emacs-container-contract.md,
the language block) requires every lsp-mode config to set
``lsp-inlay-hint-enable`` and ``lsp-rust-analyzer-display-parameter-hints``.
This inserts that block after the config's ``prog-mode-hook`` lsp hook, or
else after its first ``(require 'lsp-mode)``, or else after its first line
that hooks a mode to ``lsp``. A file that already sets
``lsp-inlay-hint-enable`` is left alone, so a second run changes nothing.

Usage::

    python3 add_inlay_hint_lines.py FILE.el [FILE.el ...]

Prints one line per file (inserted, already present, or no anchor) and exits
1 if any file had no anchor line.
"""

import pathlib
import re
import sys

BLOCK: str = (
    "\n"
    ";; Show parameter names (and other inlay hints) at call sites.\n"
    "(setq lsp-inlay-hint-enable t)\n"
    ";; rust-analyzer: lsp-mode sends parameterHints false unless this is set.\n"
    "(setq lsp-rust-analyzer-display-parameter-hints t)\n"
)
"""The lines the contract requires, preceded by a blank line."""

ANCHORS: list[re.Pattern[str]] = [
    re.compile(r"^\(add-hook 'prog-mode-hook #?'lsp(-deferred)?\)$", re.MULTILINE),
    re.compile(r"^\(require 'lsp-mode\)$", re.MULTILINE),
    re.compile(r"^\(add-hook '[a-z+-]+-mode-hook #?'lsp(-deferred)?\)$", re.MULTILINE),
]
"""Lines to insert after, in order of preference."""


def add_block(text: str) -> str | None:
    """Return ``text`` with the inlay-hint block inserted, or None.

    Args:
        text: The contents of an Emacs Lisp config file.

    Returns:
        The new contents; ``text`` unchanged when it already sets
        ``lsp-inlay-hint-enable``; None when no anchor line was found.

    >>> add_block("(require 'lsp-mode)\\n(foo)\\n").splitlines()[3]
    '(setq lsp-inlay-hint-enable t)'
    >>> once: str | None = add_block("(require 'lsp-mode)\\n")
    >>> add_block(once) == once
    True
    >>> add_block("(foo)\\n") is None
    True
    """
    if "lsp-inlay-hint-enable" in text:
        return text
    for anchor in ANCHORS:
        match: re.Match[str] | None = anchor.search(text)
        if match is not None:
            return text[: match.end()] + "\n" + BLOCK.rstrip("\n") + text[match.end() :]
    return None


if __name__ == "__main__":
    status: int = 0
    for argument in sys.argv[1:]:
        path: pathlib.Path = pathlib.Path(argument)
        old: str = path.read_text()
        new: str | None = add_block(old)
        match new:
            case None:
                print(f"no anchor: {path}")
                status = 1
            case _ if new == old:
                print(f"already present: {path}")
            case _:
                path.write_text(new)
                print(f"inserted: {path}")
    sys.exit(status)
