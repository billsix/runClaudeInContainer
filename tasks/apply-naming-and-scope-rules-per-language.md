# Apply the naming and scope rules, per language (Python, bash)

**Completed:** 2026-12-23 (William Emerison Six <billsix@gmail.com>), by the agent in an
overnight batch, on branch `naming-and-scope-2026-12-23`. Created 2026-11-25.

**Source:** github.com/billsix/towersofhanoi
`tasks/apply-naming-and-scope-rules-per-language-across-repositories.md` (the fleet task
that wrote this one).

## The rules

Five naming and scope rules, written per language in the coding standards of
github.com/billsix/runClaudeInContainer `tasks/reference/`: inline a binding used once;
a binding used twice does not automatically earn a name; declare at the point of use;
nest a one-caller helper in its caller (in C, a `static` function directly above it; not
in bash); shadow deliberately where the language allows it.

## Decisions

1. **In scope:** `tasks/reference/*.py`, `tools/*.py`, and the shell scripts in
   `tools/`, `tasks/reference/` and the root. Out: `tasks/adhoc/` (one-shot scripts of
   their own tasks), `entrypoint/` (done in the 2026-11-26 fleet pass), Emacs Lisp (the
   rules are not written for it).
2. **The five tools that other projects hold copies of were left as they are**
   (`check_local_annotations.py`, `c_dispatch_check.py`, `c_designated_init_check.py`,
   `ci_local.py`, `update_dep_common.sh`). A readability edit would have put every copy
   listed in `CLAUDE.md` behind the canonical file, with no change in what the tool
   does.
3. **A helper nests only where its caller stays readable.** A named phase of a `main()`
   stays at module level.

## What changed

- `tasks/reference/add_trailing_commas.py`: `encoded` and `items` inlined.
- `tasks/reference/review_status.py`: the two task lists inlined into the loop over
  them.
- `tasks/reference/source_coverage.py`: the same two lists, `entered`, `number` and
  `files` inlined; `product_files` nested in `tags`.
- `tools/convert_install_copy_to_bind_mount.py`: `text` (in `is_install_copy`) and
  `rest` inlined.
- `tools/survey_dockerfile_copies.py`: `in_run` inlined; `named_outside` nested in
  `classify`; `tracked`, `committed` and `joined_instructions` nested in `survey`.
- `tools/verify_history_copy.py`: `listing` inlined.

The first three and the last are mirrored in github.com/billsix/runCrushInContainer and
were copied there the same day, byte-identical (`cmp`). No other project holds a copy of
any changed file.

## Left alone

- **`nest_one_caller.py`:** its one lead (`own`) wraps when inlined, and
  `tasks/nest-one-caller-tool-gaps.md` is due to edit the file.
- **`survey_names_and_scope.py`:** `suffixes` and `binding_pattern` are the per-language
  tables a reader edits; nested, they would bury `survey`. `pattern` and `exclude` are
  computed once for a loop.
- **Phases of a `main()` or a long caller:** `latest_record`, `table`, `problems`,
  `instructions`, `with_mounts`, `tree_entries`, `commit_facts`, `commit_message`,
  `is_left_out`.
- **Names that explain a condition or a pair:** `hanging` and `packed`; `old_target` and
  `new_target`; `tier_match` and `bullet_match`, each with a comment on its regular
  expression.
- **`wanted` in `review_status.py`:** it turns an iterable into a list that an inner
  loop reads repeatedly.
- **bash:** every lead is a kept case: named positional parameters, `here` (the `cd`
  must be able to stop the script), a value read before its source changes (`third`),
  and `output`, whose command takes a full line.

## Verification

Checked directly in the sandbox; this repository's image was not built, by decision,
since no file that goes into it changed behavior. `ruff format` clean and `ty check`
clean on the six files; `ruff check` reports the same two findings as before the change
(ISC004 in `source_coverage.py`, EXE002 on `verify_history_copy.py`); 19 doctests pass;
`check_local_annotations.py` reports nothing.

The old and the new version of each tool printed identical output: `review_status.py`
and `source_coverage.py` in four repositories, `survey_dockerfile_copies.py` over seven,
`convert_install_copy_to_bind_mount.py` on 64 historical Dockerfiles (21 rewritten),
`add_trailing_commas.py`'s positions over about 250 source files, and
`verify_history_copy.py` on a 124-commit copy, both passing and failing.
