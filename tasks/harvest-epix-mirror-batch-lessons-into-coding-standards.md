# Harvest the epix-mirror review-follow-ups batch into the C++, C and Python reference docs

**Status:** proposed — open questions below block the edits
**Priority:** 5 (no deadline; the lessons are fresh and the evidence is one branch)
**Difficulty:** 3 (prose additions to eight reference docs, then a byte-identical re-copy downstream)
**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "if you learned anything along the way of refactoring the codebase … tell me about it, and we can update the C/C++/Python advice in runClaudeInContainer and runCrushInContainer", then "make a task in both")
**Next:** github.com/billsix/runCrushInContainer `tasks/harvest-epix-mirror-batch-lessons-into-coding-standards.md` (the re-copy of the edited docs)

## BLUF

A 64-commit batch on github.com/billsix/epix-mirror (branch `review-follow-ups-2`, 2026-11-30) fixed 20
library bugs, removed every `new` and `delete`, and added four gates. It taught about 25 things the
shared reference docs do not say. This task writes each one into the doc it belongs to, in this
repository's `tasks/reference/`, which is the canonical copy. Done = every item under "The lessons" is
in its doc or listed here as declined with the reason, and the Crush task named in `**Next:**` has
copied the edited files.

## Context

**Read first:** the doc you are about to edit, in full, so an addition joins the section that already
covers its subject instead of repeating it. The lessons below were checked against the docs on
2026-12-01 by keyword search, not by a full read; "not in the doc" means the search found nothing.

**Where the evidence is.** In github.com/billsix/epix-mirror, once the maintainer has merged
`review-follow-ups-2` into `master`: the sixteen done-records under `tasks/archive/2026/11/30/`, and the
commits themselves. This task cites commits by subject, because the branch may be squashed and a hash
would then dangle. Until the merge, read the branch.

**The copies.** Each doc edited here has a copy in github.com/billsix/runCrushInContainer
`tasks/reference/` and, for most, a second in that repository's
`client/entrypoint/dotfiles/.config/crush/reference/`. All six C++, C and Python docs were
byte-identical across the three places on 2026-12-01. Edit only here; the Crush task copies.

**Which docs** (all in `tasks/reference/`): `cpp-coding-standard.md`, `c-coding-standard.md`,
`cpp-ownership-migration.md`, `cpp-build-modernization.md`, `cpp-python-bindings.md`,
`python-coding-standard.md`, `shell-and-gate-scripts.md`, `codegen-conventions.md`, and (open question
5) `shell-exec-and-container-template.md`.

**How to write an entry.** The docs state what is true now. Give the rule, then one line of evidence
naming the epix-mirror file or class and the date, as the existing entries do ("smc, 273 first-party
sites made explicit, 2026-10-18"). Stamp a new dated decision with the full identity.

## The lessons

Each item: the rule, the evidence, and where the search found the doc silent.

### `tasks/reference/cpp-coding-standard.md`

1. **Unsigned wrap has four recurring shapes, and the sanitizers do not report them.** The section
   "Enums, casts, integers" says "signed by default" and names none of them.
   - `size() - 1` as a loop bound on an empty container (epix-mirror `path_data`, `spline`,
     `arrow_data`: each threw from `at(0)`).
   - A signed difference passed to an unsigned count parameter (`axis`: a log axis holding no integer
     asked for 4294967295 labels).
   - `int * unsigned` in a comparison and `int /= unsigned` (`frac`: `-1/2 < 1/2` was false, and
     `reduce()` turned -2/4 into 2147483647/2).
   - A 1-based index checked only at its upper bound (`data_file`: column 0 wrapped).

   Unsigned wrap is defined behaviour, so UBSan in trap mode and ASan passed all 108 figures while these
   were present; every one was found by reading. **To do while writing this entry:** build a scratch
   file holding the four shapes under `-Wsign-compare -Wsign-conversion` with g++ and with clang, record
   which flag reports which shape, and say so in the entry. Do not claim a flag catches a shape without
   that run.
2. **A library's singleton is a function-local static value.** `static T x; return x;` in the accessor,
   where the code had `static auto* x(new T); return *x;` (twenty of them in epix-mirror). The section
   "Stored borrows and 'manager' classes" says process-wide singletons are owned by one application
   object, which a library does not have (open question 3). Two conditions: no singleton's destructor
   reaches another singleton, and the exit path is checked with a real process exit, including a Python
   interpreter with the extension loaded. The never-freed `new` is the usual defence against
   destruction order and is still right when a destructor does reach another global.
3. **`clone()` returns `std::unique_ptr<Base>`.** A virtual function cannot return covariant smart
   pointers, so every override returns the base's pointer type. Where a member needs the derived type,
   copy-construct it: `std::make_unique<Derived>(*other)`. The "Classes" section names `clone()` without
   a return type.
4. **Three bug shapes, one line each.**
   - An accessor that rebuilds a container and returns it by value, called in a loop's condition and
     again in its body (`eepic` hatch fill: about 2n rebuilds for n lines). Bind the result once.
   - Using an iterator after `erase()`; take the iterator `erase()` returns (`data_file` `prune`).
   - A setter that stores a member nothing reads, hidden by a default argument on the function that
     should have read it (`scenery::cull()` and `draw(int cull = 0)`). When reviewing a class, search
     for a read of each member a setter writes.
5. **Header rules need a check.** The section "Headers, includes, and translation units" already says
   every header is self-sufficient and guarded. In epix-mirror 11 of 87 headers did not compile alone
   and two had no guard, because the generated umbrella header supplied the order. The check is a loop
   that compiles each header as its own translation unit (epix-mirror `tools/check_headers.sh`), run by
   the test gate.
6. **Find declared-only functions with `nm`.** Compare each header declaration's qualified name and
   parameter count with `nm -C --defined-only lib.a`. In epix-mirror this found seven; one was an
   undefined overload of a defined name, which a search by name misses. Limit: two overloads with the
   same parameter count look alike. `cpp-python-bindings.md` has the `nm` check for the binding case
   only.
7. **The doctest rule has an exception for a fork that tracks upstream** (open question 4). The
   section "Tests — doctests by default, beside the code" puts a `TEST_CASE` in the source file. In a
   fork that merges from upstream, that is drift in every file it touches. epix-mirror keeps one
   `tests/regressions.cc`, one case per fixed bug, compiled against the library and run under both
   sanitizers.
8. **A regression case is written first and watched failing.** Of the 20 cases, three failed by not
   compiling or by crashing, which counts. One could not be run before its fix because it did not
   terminate; the record says so instead of claiming it failed.

### `tasks/reference/c-coding-standard.md`

9. **The four unsigned shapes of item 1, in C terms** (open question 1). The doc already says unsigned
   arithmetic wraps and that mixing converts the signed operand; it does not name `n - 1` on a zero
   count or a signed difference passed as a `size_t`. There is no C incident to cite: the evidence is
   C++.

### `tasks/reference/cpp-ownership-migration.md`

10. **Fix the leaks first, gate them, then change the types.** The order that worked: measure with
    LeakSanitizer (109 of 109 programs leaked, 53.6 MB), fix each leak with a plain `delete` in its own
    commit, turn leak detection on in the gate, then migrate to `unique_ptr`, which removes the
    `delete`s just added. Each migration commit then ran against a gate that reports both a leak and a
    double free. The doc's method (recon, codemod, compiler, runtime) has no leak step and does not
    mention LeakSanitizer.
11. **A container of pointers to a concrete class becomes a container of values.** `std::list<facet*>`
    became `std::list<facet>`; 21 allocations, their `delete`s, the copy operations and the destructor
    went. The doc's second-pass section covers a `unique_ptr` *member* that should be a value, not
    container elements. Note for the entry: since C++17 `std::list`, `std::vector` and
    `std::forward_list` accept an incomplete element type in the header, provided the owner's special
    members are defined where the type is complete.
12. **Two more shapes for "The double-free trap that compiles fine".**
    - A constructor copying a raw pointer member out of a by-value temporary (`Color::Color()` took
      `Neutral().m_color`; the temporary freed it, then the new object freed it again).
    - A function returning a reference to a clone it never frees (`Neutral_Color::filter()`).
13. **A hand-written copy operation suppresses the moves, and that can stay.** Classes that deep-copy
    through a `unique_ptr` member keep their copy constructor and assignment; a move request then
    copies, as before the migration. Adding moves is an optimisation, a separate change.
14. **A sort comparator written for pointers keeps its order when the elements become values** only if
    it compares the same fields; check the output, do not assume (`by_distance`, verified by identical
    figure output).

### `tasks/reference/cpp-build-modernization.md`

15. **`-Werror` belongs to the gate's invocation, not to the build file.** The container builds with
    `-Dwerror=true`; `meson.build` does not set it. A script another repository runs from a pinned
    commit takes it from an environment variable (`EPIX_WERROR`), so a different compiler there only
    warns. The doc's one `-Werror` line is about autotools feature probes.
16. **A sanitizer gate over the programs the project already has.** The corpus is every sample and
    manual figure, each a small executable linking the library; no new tests were written for it.
    UBSan runs in trap mode as the pass/fail signal (it needs no runtime library). Leak detection
    starts off and turns on when the leaks are fixed. Check that the library itself is instrumented by
    reading the scratch build's `compile_commands.json`.

### `tasks/reference/shell-and-gate-scripts.md`

17. **Every new gate gets a negative control** (open question 2). Break the thing the gate guards,
    watch the gate fail and name it, restore. The batch did this five times: two deliberately broken
    figures for the sanitizer gate, an unused variable in `src/` and one in the binding for `-Werror`, a
    type error for the type check, an edited library for the port harness. No shared doc states the
    rule.
18. **A check that only reports does not sit behind a target that rewrites files.** The type check is
    its own `make` target and a step of `make test`, not part of `make format`.
19. **Run the formatter before the type check, and both before every commit.** One batch commit failed
    the type check because the formatter had reordered imports after the check last ran (item 23).
20. **A tool whose exit status does not report failure is checked by its output.** `elaps` exits 0
    whether or not it wrote an image; the caller tests for the image and raises with the toolchain's
    last lines.
21. **A utility target does not depend on the image-build target** (open question 5). `shell-exec` and
    `update-pins` had `image` as a prerequisite, so every use ran `podman build`, which copies the
    working tree into the image. During a proof that copied a deliberately broken library into the
    image's installed copy. They now test that the image exists and name `make image` when it does
    not. Also from the same commit: a token-less JupyterLab is published on `127.0.0.1` only.

### `tasks/reference/codegen-conventions.md`

22. **Three rules for a generator in a build.**
    - The generator script is an input of its output. Meson did not regenerate `epix.h` when only
      `build-aux/make_header` changed.
    - A missing input fails the generator. `make_header` wrote a shorter header and exited 0.
    - No date in a generated banner; run the generator twice and compare. The doc already lists
      timestamps under nondeterminism; this is the build-script case of it.

### `tasks/reference/python-coding-standard.md`

23. **A public function does not share a name with a sibling submodule.** `epix.render` was a function
    defined in `figure.py`, and the package also has `render.py`. Any `from .render import X` binds
    the package attribute `render` to the module, so which one `epix.render` means depends on import
    order, and the formatter sorts imports. Rule for new code: pick different names. For an existing
    public name: bind it by assignment after the imports, with a comment saying why it is not an
    import.
24. **`ty`, not `pyright`, in an image that builds or runs offline.** The pip `pyright` package is a
    launcher that downloads Node on first run. The doc mentions both checkers and does not say this.
25. **Defer an expensive artefact to first use.** `Animation.gif` is assembled on first display or
    `save()`, as `Figure.png` already was; the gate went from 10 minutes to 5.5. A lazy object that
    fails keeps the reason, warns, and stays usable; the eager call raises.

### `tasks/reference/cpp-python-bindings.md`

26. **The binding never invents a default.** Take the default from C++ or require the argument. Five
    plot functions had `n = 200` that C++ does not have. This rule is in epix-mirror's `CLAUDE.md` and
    not in the shared doc.
27. **The binding validates a size that C++ trusts.** `fractal` read past a seed list shorter than its
    own header claimed; the binding raises `ValueError`.
28. **A trial call is right when two forms differ in what the callable returns.** The doc's section
    "Dispatch 2-arg vs 3-arg callables by `inspect.signature`, never a trial call" is about arity.
    `plot(f, t_min, t_max, n)` takes an `f` returning a point or a number, which only a call can tell.
    Call it at the first argument the plot would evaluate, so an `f` that raises there raises the same
    exception either way.
29. **Sanitize the library through its example programs, not through the extension.** Preloading the
    ASan runtime into an uninstrumented `python3` reports CPython's own allocations and a trap there
    has no source line. The doc's ASan section recommends a smoke program that mirrors the bound
    surface; add the reason the extension itself is not the corpus.

### No home yet

30. **A review's predictions are checked by running.** The deep review said one fix "changes sample
    output" (no sample called the function) and marked another "reachability unknown" (`const Color
    unset;` reached it and segfaulted). Candidate home: `tasks/reference/repo-review-conventions.md`,
    in the part on acting on a record. Decide while editing; if it does not fit, record it here as
    declined.

## Plan

- [ ] Wait for the answers to the open questions; write them into this doc.
- [ ] Confirm `review-follow-ups-2` is merged in github.com/billsix/epix-mirror, so the cited archive
      paths resolve on `master`.
- [ ] Run the warning-flag experiment of item 1 in the sandbox (`g++` and `clang++` are both present;
      verify, do not assume) and keep the scratch file out of the repository.
- [ ] Per doc, in the order above: read it, add the items, keep each next to the passage it extends.
- [ ] Update the shared `CLAUDE.md` only if an answer asks for an inline rule (open question 2), and
      keep it to one sentence that points at the reference doc.
- [ ] Run this repository's format gate; stage the edited docs by path.
- [ ] Hand off to the Crush task named in `**Next:**`.

## Open questions

1. **C doc.** Should item 9 go into `tasks/reference/c-coding-standard.md` with C++ evidence only?
   Recommendation: yes, the four unsigned shapes only, marked as carried over from C++.
2. **Negative controls.** Item 17 as (a) a section in `tasks/reference/shell-and-gate-scripts.md`
   only, or (b) that plus one sentence in the shared `CLAUDE.md` under "Verification gates in nested
   containers"? Recommendation: (b), since the rule applies each time a gate is added and the
   reference doc is read on demand.
3. **Singletons.** Item 2 as (a) the rule for libraries only, leaving "owned by one application
   object" as the rule for applications, or (b) the rule everywhere? Recommendation: (a).
4. **Doctest exception.** Should item 7 become a general exception in the C++ standard ("a fork that
   merges from upstream keeps its tests in its own files")? Recommendation: yes.
5. **Container items.** Item 21 as (a) entries written in this task, in
   `tasks/reference/shell-exec-and-container-template.md`, or (b) left to
   `tasks/standardize-project-container-template.md`, which already covers the template?
   Recommendation: (a) for the doc entry; applying it to other projects' Makefiles is (b)'s work.
