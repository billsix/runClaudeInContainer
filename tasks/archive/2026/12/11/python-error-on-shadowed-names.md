# Python projects error when a name shadows a builtin

**Created and completed:** 2026-12-11 (William Emerison Six <billsix@gmail.com> asked
for it and answered its questions; the agent did the work in the overnight batch on this
repo's `shadowing-and-ifdef-rules` branch). **Siblings:**
github.com/billsix/runCrushInContainer
`tasks/archive/2026/12/11/python-error-on-shadowed-names.md` (the Crush client's baked
copy of the standard) and github.com/billsix/dotfiles
`tasks/archive/2026/12/11/python-error-on-shadowed-names.md` (the personal overlay).

## What was asked, and what ruff can do

The maintainer asked for Python projects to "error if a local variable shadows a
variable from an outer scope", citing ruff's `A001`/`A002`. Checked with ruff 0.17.6:
the `A` rules flag a name that shadows a **Python builtin** only; `PLR1704`, `PLW2901`
and `F402` cover a local rebinding an argument, a loop variable rebound in its body, and
a loop variable shadowing an import. No ruff rule flags a name hiding an enclosing
function's local or a module global (pylint's `W0621` is not implemented). That fitted
the existing "When nesting, shadow deliberately" rule, which the maintainer kept.

## What was done

- **`tasks/reference/coding-standards/python-coding-standard.md`** gained "Shadowing a
  builtin is an error (`A001`, `A002`, `A005`, `PLR1704`, `PLW2901`, `F402`)": the ruff
  configuration (`select` or `extend-select`), renaming the local as the fix, a narrow
  `noqa` with the reason only for a public parameter, a name dictated from outside, or
  an existing public module, and why nested-helper shadowing stays unchecked and
  `A003`/`A004` stay off. The shared `CLAUDE.md`'s Python trigger line names the rule.
- **The sweep**, one task per project, each archived in its own repo on 2026-12-11 with
  its findings and gate result (`tasks/archive/2026/12/11/ruff-shadowing-rules.md`), on
  a branch named `ruff-shadowing-rules` (spimulator: its batch branch
  `software-alu-followups`):

| Project | Findings and fix |
| -- | -- |
| CodeTheClassics | 13 builtin names in six games (`dir`, `type`, `id`), renamed inside their function by an AST-scoped script |
| OpenGLSuperBibleV4Code, billsEmacsConfigs, hanoi, methodfinder | none |
| Programming3DComputerGraphics, geometricalgebra | `copyright` in the Sphinx `conf.py`, kept with a `noqa` (Sphinx reads it); geometricalgebra also renamed a local `sentinel` |
| epix-mirror | two `type` parameters in the generated extension stub, which the gate already excludes |
| impo | a rebound loop variable in `cnxml2tex/convert.py`, restructured |
| mathnotebooks | none; no gate runs ruff there yet |
| multivariate-math | `__exit__`'s `type` parameter, renamed `exc_type` |
| spimulator | a loop variable `breakpoint` in the Python port, renamed |

The configurations were edited by an idempotent script that added the rules to a
multiline `select`, a one-line `select`, a lint table without `select` (as
`extend-select`) or a file with no ruff table; it was in
`tasks/adhoc/python-error-on-shadowed-names/`, removed at archive (git history keeps
it).

## Found along the way (predating this work)

- billsEmacsConfigs `python/entrypoint/format.sh` runs `ruff check` without propagating
  its status, so a lint failure there exits 0; it hid a `PLW1510` finding, fixed in that
  repo's branch.
- mathnotebooks reports 19 findings from ruff's default rules (`UP006`, `I001`, …) that
  no gate checks.
