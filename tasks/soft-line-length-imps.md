# Roll the soft line-length limit (mdformat) out to imps

**Status:** done 2026-12-12

**Created:** 2026-12-03 (William Emerison Six <billsix@gmail.com>)

**Source:** `tasks/archive/2026/12/03/soft-line-length-rollout.md` (the rollout to every
other repo)

## What was done

github.com/billsix/imps got the Markdown step every other repo got on 2026-12-02 and
2026-12-03, committed unsigned on its branch `soft-line-length` for the maintainer to
merge. The task waited until imps's staged formatting batch was committed (`b3f16ec5`,
2026-12-12) and imps's rules let the agent commit on a branch (2026-12-11).

- **Wiring:** imps has no repo-level image or `format` target, so the shared files went
  into `tools/` for a manual run (`bash tools/format-markdown.sh` from the root), as in
  the other repos without a gate. imps's `CLAUDE.md` Rules now say so.
- **Excludes:** none beyond the two every repo has. imps tracks no upstream-authored
  Markdown: the upstream checkouts are gitignored and the patches are `.patch` files.
- **Scan:** `scan_line_structure.py` flagged one line, an archived Ocarina task quoting
  the debug label `"    L"`. Its four spaces would have been collapsed, so both labels
  went into code spans first.
- **Commits on `soft-line-length`:** the code-span fix; the tooling (`.mdformat.toml`
  and the three shared files); the header split (78 files); the rewrap (225 files, 26
  escaped `+`/`#`/`-`); `.git-blame-ignore-revs` gaining both; the `CLAUDE.md` rule.
  `rewrap_repo.sh` checked both the codemod and mdformat are idempotent.

## Decisions

- **2026-12-12, William Emerison Six <billsix@gmail.com>:** "make a branch, do that,
  commit it, archive it". imps's rule changed on 2026-12-11 (commits in imps follow the
  master conventions), so the rollout was committed on an imps branch with
  `rewrap_repo.sh` as written, not staged.
- The one-shot `tasks/adhoc/soft-line-length-rollout/` folder was removed with this
  task's archive move, as the task said; `tasks/reference/soft-line-length.md` cites its
  scripts at commit `6d09092`.
