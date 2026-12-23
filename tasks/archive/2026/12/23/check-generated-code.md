# Convention: check script-generated code against the coding standard, then fix it

**Done:** 2026-12-23. Requested by William Emerison Six <billsix@gmail.com>, 2026-12-22:
"whenever generating code using an ad-hoc script or whatever. After you do that, analyze
the coding standard and apply the updates. It's fine to do that across multiple
commits."

The rule: after a codemod, a port or a generator writes code, compare the result with
that language's standard and apply the corrections. It was prompted by
github.com/billsix/gltron, whose Lua data was ported to C by script and came out with
447 positional struct initializers that nothing flagged, because the port worked.

## Where it is written

- `entrypoint/dotfiles/.claude/CLAUDE.md`, "Ad-hoc scripts" and "Generating source
  code": the rule in a few lines.
- `tasks/reference/codegen-conventions.md`, "After a script writes code": the full rule,
  how to check (the tools first, then one example of each kind of construct), and the
  two cases. A one-shot script's output is committed as it came and corrected later; a
  generator that runs again is itself corrected, and its output regenerated.
- `tasks/reference/task-doc-conventions.md` and
  `tasks/reference/git-workflow-conventions.md`: pointers, and the commit order for a
  squash.

github.com/billsix/runCrushInContainer carries the rule in its client's conventions
file.

It was applied for the first time the same day: gltron's
`tasks/archive/2026/12/23/use-designated-initializers.md` commits the codemod's output
and its corrections separately.
