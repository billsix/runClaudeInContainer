# Default to `make shell-exec` for running and checking a project's code

**Done:** 2026-12-02 (agent; request and decisions: William Emerison Six
<billsix@gmail.com>, 2026-12-02)

The conventions now make `make shell-exec CMD='...'` (or `SCRIPT=`) the default way the
agent runs a project's code, for trying things out as well as gates, with `make image`
first when the image is missing. The same text is in
github.com/billsix/runCrushInContainer.

Request (William Emerison Six <billsix@gmail.com>, 2026-12-02): "I would think by
default, you should be using make shell-exec to test stuff out, and if the image isn't
made, make image first. Please take a look at all the files in runClaudeInContainer and
runCrushInContainer to determine why you don't do that by default, and explain in a
task, with the task being that you should default to using make shell-exec, so that I
know stuff will run in container. Now, obviously, there could be exceptions, but I would
think you should default to make shell-exec."

## Why the agent did not (found 2026-12-02)

In the overnight batch of that day the agent ran checks in the sandbox (a standalone
meson build in github.com/billsix/spimulator, the sandbox's pytest and ruff in
github.com/billsix/towersofhanoi) or by hand-copying `podman run` lines out of
`make -n`. The docs steered it there:

1. The "Verification gates in nested containers" gotcha (a `: image` gate target can
   re-run the whole build when nested) ended "Run the gate's own `podman run` line
   against the existing image instead", and `tasks/reference/nested-run-and-gates.md`
   gave an example; read literally, a hand-copied `podman run` was the normal way to run
   anything.
2. Nothing named `make shell-exec` as the way to run things; its docs addressed whoever
   writes a Makefile. Since 2026-12-01 `shell-exec` has no `image` prerequisite, so the
   gotcha never applied to it, but no doc said so.
3. "A tool is an oracle" pre-authorizes `dnf install` in the sandbox, so a sandbox run
   was always at hand; "Verification gates" constrained only what counts as done.
4. Project docs (spimulator's meson recipe, hanoi's host venv) offer standalone paths
   written for a person on a host.
5. "Token & context economy" made a direct run look cheaper than a container start.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-02)

1. The exceptions are only (a) the project has no `shell-exec` target (use its gate
   target, or ask) and (b) the sandbox's own tools for work that is not running the
   project's code; a tool the image lacks goes into the image. Answer: "yes".
2. No standalone run for speed as a default exception. Answer: "no".
3. Fix the `shell-exec` usage guard, which broke on a `CMD` holding `|` or `"`: done as
   a fan-out to every project's Makefile, each repo with its own task
   (`tasks/archive/2026/12/02/fix-shell-exec-cmd-guard.md`). The guard is now tested by
   make; a `'` or a shell `$var` still needs `SCRIPT=`.

## What changed

- `entrypoint/dotfiles/.claude/CLAUDE.md`, "Verification gates in nested containers": a
  new paragraph with the rule and its two exceptions, and the gotcha now ends by sending
  a gate through `make shell-exec` instead of a hand-copied `podman run` line.
- `tasks/reference/nested-run-and-gates.md`: the example command is the
  `make shell-exec` form.
- `tasks/reference/shell-exec-and-container-template.md`: a "Using it (for the agent)"
  section.
- github.com/billsix/runCrushInContainer: the same paragraph in
  `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` and the same change to its
  `tasks/reference/nested-run-and-gates.md`.
