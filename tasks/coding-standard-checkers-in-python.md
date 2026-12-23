# Move checkable coding-standard rules from prose into Python checkers

**Status:** proposed — needs go-ahead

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
`tasks/reference/c-coding-standard.md`, "Structs, constants, and the preprocessor".
gltron had never been checked with it. A run on 2026-12-22 found 447 rows there, which
gltron's `tasks/use-designated-initializers.md` fixes. So there is no separate task to
create it; its known gaps are step 1 below.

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

- [ ] **1. Close the designated-initializer checker's gaps.** It misses positional
  initializers that come from a macro (`tasks/review/2026/11/15/repo-review.md`, the
  finding on `#define PINIT {1,2}`). On gltron it also printed two rows for one
  `{{0, 0, 1}}`: one for the union, one for its anonymous struct. Decide whether that is
  one site.
- [ ] **2. Inventory.** For each `tasks/reference/*-coding-standard.md`, list every rule
  and classify it: already enforced by a compiler or linter setting (name it), checkable
  by a tool we write, or judgment. Keep the table in a reference doc.
- [ ] **3. Rank** the checkable ones by how often the rule is broken in the maintainer's
  repos and how few false reports a check would give. Prefer turning on an existing
  linter rule to writing a tool. **Stop and bring the ranked list to the maintainer.**
- [ ] **4. Build** the chosen ones, one per commit: C and C++ on clang's AST, Python on
  `ast`, other languages on their own parser or tree-sitter. Each has doctests, exits 2
  when it matches no file or cannot run, takes an in-code opt-out with a reason, and
  prints one tab-separated row per site.
- [ ] **5. Shorten the prose.** Each covered rule keeps its one-line statement and
  reason and names the checker; instructions for spotting violations by eye go.
- [ ] **6. Mirror** the tools and docs to runCrushInContainer, byte-identical.

Candidates to start the inventory with (first impressions, not yet checked against the
standards): C, a local declared before it is first used, or a pointer parameter that
could be `const`; Python, a name used once; shell, a check script whose exit status
hides an earlier failure; any language, a conditional chain with no final `else`.

## Verification

Each checker runs on at least two real repos, and its reports are read by hand to count
the false ones. The counts go in this task.

## Decisions

- Stop once after the inventory, with the ranked list; the maintainer chooses which
  checkers to build (William Emerison Six <billsix@gmail.com>, 2026-12-22).

## Open questions

None.
