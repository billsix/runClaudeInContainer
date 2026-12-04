# Re-copy the fixed shared checkers into the downstream projects that vendor them

**Created:** 2026-11-15 (William Emerison Six <billsix@gmail.com>)

**Done:** 2026-12-04, in the overnight batch (go-ahead: William Emerison Six
<billsix@gmail.com>, 2026-12-04). Found already done.

**Source:** tasks/review/2026/11/15/repo-review.md §5.1, §5.2, §5.3 F3

## What was found

`tasks/archive/2026/11/15/shared-checker-gate-fixes.md` had fixed the canonical
`check_local_annotations.py`, `c_dispatch_check.py` and `c_designated_init_check.py`
here (they exit 2 instead of 0 when nothing matches or the check cannot run). This task
was to re-copy them into the projects that vendor them. On 2026-12-04 every copy in a
mounted checkout was already byte-identical to the canonical file in `tasks/reference/`;
the maintainer's "update vendored tools" commits of 2026-11-15 had re-copied them:

| Project | Copy | Commit |
| -- | -- | -- |
| github.com/billsix/spimulator | `tools/check_local_annotations.py`, `tools/c_dispatch_check.py`, `tools/c_designated_init_check.py` | b16a86f7 |
| github.com/billsix/methodfinder | `tools/check_local_annotations.py` | 9012770 |
| impo | `openstax/tooling/tools/check_local_annotations.py` (identical now, no longer a fork) | dddf830d |

Nothing was changed. **Not checked:** github.com/billsix/modelviewprojection
(`modelviewprojection/tools/check_local_annotations.py`, the canonical minus its
banner), which was not mounted in the sandbox.
