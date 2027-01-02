# Apply the superfluous-keyword rule to every Python project

**Status:** parked — **do not start until the maintainer says so explicitly** (William
Emerison Six <billsix@gmail.com>, 2027-01-02)

**Priority:** 9

**Difficulty:** 6

**Created:** 2027-01-02 (William Emerison Six <billsix@gmail.com>)

**Depends on:** `tasks/python-standard-superfluous-keyword-arguments.md` (the rule must
be in the standard first). Finishing that task is **not** the go-ahead for this one, and
neither is a general "do the open tasks".

## BLUF

Bring the maintainer's Python projects in `/mnt/sda1` to the new rule: a keyword
argument that only repeats the variable's name is left out, and our own definitions lose
a bare `*` that has no reason. Done means each listed project is converted on its own
branch with its gates passing, or has a recorded reason to be left alone.

## Context

**Read first:** the rule and its limits in
`tasks/reference/coding-standards/python-coding-standard.md`, and the research and
decisions in the task above.

**The count (2027-01-02)**, tracked `.py` files, without vendored code, `tasks/` and the
copies of the shared tools:

| Project | `name=name` arguments | In calls |
| -- | -- | -- |
| geometricalgebra | 2279 | 1281 |
| Programming3DComputerGraphics | 157 | 95 |
| hanoi | 52 | 30 |
| CodeTheClassics | 51 | 35 |
| spimulator | 43 | 26 |
| multivariate-math | 41 | 18 |
| epix-mirror | 38 | 24 |
| impo | 24 | 13 |
| runCrushInContainer | 11 | 7 |
| OpenGLSuperBibleV4Code | 8 | 5 |
| runClaudeInContainer | 6 | 4 |
| Craft, gltron, imps | 1 each | 1 each |

Many stay: some follow another keyword, some are record constructors or ePiX calls.
Count again before starting.

**In geometricalgebra**, 158 of our own functions have a bare `*` that forces
`name=name` on a caller. Most are in `src/gacalc/everything/` and were written on
2027-01-02.

**Left out:**

- McNopperOpenGL, openglredbook4.5 and sb7code: upstream code the maintainer does not
  sweep. McNopperOpenGL also has the opposite rule, by his decision of 2026-10-14
  (`tasks/reference/python-port/c-to-python-rules.md`, "Keyword arguments at every call
  site that can take them").
- Vendored code (Craft's `deps/`), checkouts with only an upstream remote, and the
  copies of shared tools: those change in runClaudeInContainer `shared-tools/` and are
  copied out.

## Plan (only after an explicit go-ahead)

1. **A tool**, `shared-tools/drop_repeated_keywords.py`, run in place. It finds the
   definition of each call, and rewrites only the leading `name=name` arguments that
   land on the same parameter by position. It leaves a keyword that says the argument's
   role (`onto`, `away_from`; a list, extended while reading each project). It lists
   what it cannot resolve (a name defined twice, a library call, `*args`) and never
   guesses. A second run changes nothing. **Check:** a test with a swapped pair, a bare
   `*`, a skipped default, a record and a decorated function.
2. **Definitions first**, read one at a time: remove a bare `*` that has no reason. In a
   package that others use this only widens what a call may be, so it breaks nobody; say
   so in the `CHANGELOG`.
3. **geometricalgebra**, the largest. Compare its notebooks before and after with
   `shared-tools/record_notebook_outputs.py`: no output may differ.
   `tools/check_epix_keywords.py` stays or changes as the rule's task decided.
4. **The other projects**, one branch each, in the table's order. Each runs its own
   format gate and tests.
5. Report the exceptions, and ask for the merges.

## Open questions

None. It waits for the go-ahead.
