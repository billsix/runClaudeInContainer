# Move checkable coding-standard rules from prose into Python checkers

**Status:** in progress; steps 1 to 3 done, waiting for the maintainer to choose which
checkers to build (Open questions)

**Priority:** 3

**Difficulty:** 7

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

**Spans:** this repo (canonical tools and docs) and
github.com/billsix/runCrushInContainer (its
`tasks/coding-standard-checkers-in-python.md` mirrors this one).

## BLUF

Read every language standard, find the rules a program can check, and write Python tools
that report violations, so the prose can name a tool instead of relying on a model to
read and interpret it. Detection is the goal; an automatic fix is a bonus, since fixes
are harder and less general. Done means each standard's rules are classified, the chosen
checkers exist with tests, and each covered rule names its checker.

## Context (read first)

**The checker that prompted this already exists.** The maintainer noticed struct
initializers in github.com/billsix/gltron without field names, and asked for a Python
tool using clang to find them. `tasks/reference/c_designated_init_check.py` does that:
it reads clang's JSON AST, is mirrored in runCrushInContainer, and backs the rule in
`tasks/reference/coding-standards/c-coding-standard.md`, "Structs, constants, and the
preprocessor". gltron's 447 sites were fixed on 2026-12-23 (gltron
`tasks/archive/2026/12/23/use-designated-initializers.md`).

**The other checkers that exist** (in `tasks/reference/`; `CLAUDE.md`, "The layered
Claude config", says which are vendored into projects):

| Tool | Checks | Fixes |
| -- | -- | -- |
| `c_dispatch_check.py` | C `switch` and `else if` rules | no |
| `c_designated_init_check.py` | C struct and union initializers | no |
| `check_local_annotations.py` | Python: an annotation on every binding | no |
| `nest_one_caller.py` | Python: a helper with one caller is nested in it | yes |
| `add_trailing_commas.py` | Python: a wrapped call ends in a comma | yes |
| `survey_names_and_scope.py` | naming and scope leads in six languages | no, leads only |

**Related tasks:** `tasks/tools-layout-commands-and-shared-sources.md` (where such tools
should live; decide it before adding many), `tasks/nest-one-caller-tool-gaps.md`,
`tasks/path-scoped-rules-for-coding-standards.md`, and
`tasks/archive/2026/12/23/check-generated-code.md`, which would run these tools.

## Plan

- [x] **1. Close the designated-initializer checker's gaps** (2026-12-23). An
  initializer written in a macro is now reported, at its `#define`. `{{0, 0, 1}}` stays
  two rows, because each of its two braces needs field names; the tool's docstring says
  so. spimulator's and gltron's copies were updated, and neither repo has a new site.
- [x] **2. Inventory** (2026-12-23): `tasks/reference/coding-standard-checks/`, one
  table per standard.
- [x] **3. Rank** (2026-12-23): the README there, "Ranked: what is worth doing".
  **Stopped here for the maintainer's choice.**
- [ ] **4. Build** the chosen ones, one per commit: C and C++ on clang's AST, Python on
  `ast`, other languages on their own parser or tree-sitter. Each has doctests, exits 2
  when it matches no file or cannot run, takes an in-code opt-out with a reason, and
  prints one tab-separated row per site.
- [ ] **5. Shorten the prose.** Each covered rule keeps its one-line statement and
  reason and names the checker; instructions for spotting violations by eye go.
- [ ] **6. Mirror** the tools and docs to runCrushInContainer, byte-identical.

## Verification

Each checker runs on at least two real repos, and its reports are read by hand to count
the false ones. The counts go in this task.

## Decisions

- Stop once after the inventory, with the ranked list; the maintainer chooses which
  checkers to build (William Emerison Six <billsix@gmail.com>, 2026-12-22).

## Open questions

Both refer to the ranked tables in `tasks/reference/coding-standard-checks/README.md`.

1. Which existing linter rules should be turned on, in the standard and the repos?
   Recommended: ruff's missing-signature-type rules (444 hits), clang-tidy's
   `modernize-use-nullptr` for C at `-std=c23` (about 1,000 text hits), and ruff
   `SIM115` for `open` without `with` (13). Not recommended: ruff `PTH` (`pathlib`,
   907).
2. Which checkers should be written? Recommended: the Python twin of
   `c_dispatch_check.py` (182 hits) and a check that a suppression names its rule and
   gives a reason, for any language.
