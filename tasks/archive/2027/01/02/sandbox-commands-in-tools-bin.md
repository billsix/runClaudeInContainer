# Sandbox commands in `tools/bin/` (closed, not done)

**Status:** closed 2027-01-02, in favor of
`tasks/archive/2027/01/02/tools-layout-commands-and-shared-sources.md`

The plan (2026-11-09) was a `tools/bin/` directory baked into `/usr/local/bin` of both
sandboxes, with `review_status.py` as its first command, `review-status`. By 2027-01-02
five tools were run that way, and the shared tools got a directory of their own, mounted
at `~/.claude/shared-tools/`. William Emerison Six <billsix@gmail.com> chose that one
mechanism for all five, and no command on the `PATH`.

Still true, should commands on the `PATH` come back: never mount a directory over
`/usr/local/bin`, which would hide `shfmt` and, in runCrushInContainer, `crush`. Mount
file by file, or mount another directory and add it to the `PATH`.
