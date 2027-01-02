#!/usr/bin/env bash
# Format this repo in place: shell scripts with shfmt, Markdown with mdformat.
#
# shfmt is scoped to entrypoint/*.sh ONLY. The vendored entrypoint/dotfiles/.emacs.d/
# tree is off-limits (see CLAUDE.md) and must never be reformatted, so it is not matched
# here. Indent: 4 spaces (`-i 4`), the dominant style already in these scripts.
#
# Markdown: entrypoint/format-markdown.sh, configured by the root .mdformat.toml.
#
# Portable: run from the repo root -- in-container via `make format` (which cd's to the
# mounted repo so fixes land on the host), or on the host directly. Relative paths only.
# Every step runs, and the script fails if any step failed.
status=0
shfmt -w -i 4 entrypoint/*.sh || status=1
bash entrypoint/format-markdown.sh || status=1
python3 tools/check_shared_tools.py || status=1
exit $status
