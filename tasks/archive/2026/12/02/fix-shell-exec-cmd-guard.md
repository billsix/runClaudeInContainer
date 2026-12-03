# Fan out: test the `shell-exec` usage guard in make, not the shell

**Done:** 2026-12-02 (decision: William Emerison Six <billsix@gmail.com>, 2026-12-02)

**Source:** `tasks/default-to-make-shell-exec-for-checks.md`, open question 3 and "Found
while switching to it"

The `shell-exec` usage guard every project copied,
`@[ -n "$(SCRIPT)$(CMD)" ] || { echo ...; exit 2; }`, pasted `CMD` into a shell test, so
`make shell-exec CMD='cargo test 2>&1 | grep "test result"'` failed with
`[: missing ']'` and ran the words after the `|`. The maintainer asked for the fix as a
fan-out (2026-12-02): "make a task for it, commit it, fix it, commit it, archive it" in
each repo.

**The fix.** Each guard became
`$(if $(strip $(SCRIPT)$(CMD)),,$(error <the same usage text>))`, which make evaluates
without a shell. A one-shot codemod, `tasks/adhoc/fix-shell-exec-cmd-guard/fix_guard.py`
(removed in the archive commit; it is in this repo's history), rewrote 51 Makefiles
across 23 repos from one regular expression over the recipe line; a second run changed
nothing. Each repo has its own done-record at
`tasks/archive/2026/12/02/fix-shell-exec-cmd-guard.md`, on branch
`overnight-2026-12-02`:

- github.com/billsix/CodeTheClassics: 1 Makefile
- github.com/billsix/Craft: 1 Makefile
- github.com/billsix/OpenGLSuperbibleV4Code: 1 Makefile
- github.com/billsix/Programming3DComputerGraphics: 1 Makefile
- github.com/billsix/apue: 1 Makefile
- billsEmacsConfigs (no `github` remote): 20 Makefiles
- buildLineageOS (no `github` remote): 1 Makefile (branch stacked on the unmerged
  `overnight-2026-12-01`, whose commit edits the same Makefile)
- duckgamevst (no `github` remote): 1 Makefile
- github.com/billsix/epix-mirror: 1 Makefile
- github.com/billsix/essentialsOfProgrammingLanguages2ndEdition: 1 Makefile
- github.com/billsix/geometricalgebra: 1 Makefile
- github.com/billsix/gltron-mirror: 1 Makefile
- graphicalcontainer (no `github` remote): 1 Makefile
- github.com/billsix/towersofhanoi: 4 Makefiles
- github.com/billsix/impo: 1 Makefile
- github.com/billsix/imps: 7 Makefiles (staged only; imps is the maintainer's to commit)
- github.com/billsix/methodfinder: 1 Makefile
- github.com/billsix/multivariate-math: 1 Makefile
- github.com/billsix/runClaudeInContainer: 1 Makefile
- github.com/billsix/runCrushInContainer: 1 Makefile
- github.com/billsix/smc: 1 Makefile
- github.com/billsix/spimulator: 1 Makefile
- github.com/billsix/tex-expression-to-png: 1 Makefile

The discovery: every tracked file holding `usage: make shell-exec`, in each repo whose
remotes include `github.com/billsix/` or a private-range host (upstream-only checkouts
skipped). Guards on other variables (`GAME`, `DEMO`, `*_REF`, `DEVICE`) were left alone:
their values never hold quotes or pipes.

**Docs.** `tasks/reference/shell-exec-and-container-template.md` names the make test in
its design list and its worked example, and its quoting paragraph now says what a `CMD`
may hold: `|` and `"` pass, a `'` cannot (the payload wraps `CMD` in single quotes), and
make expands `$var` (write `$$var`). The overlay template in github.com/billsix/dotfiles
(`.ai-coding-conventions.personal.template.md`, the `shell-exec` bullet) has its own
done-record there. runCrushInContainer has no copy of the template doc.

**Verified.** For each rewritten Makefile, `make -n -f <Makefile> shell-exec` stopped
with the usage line and `make -n shell-exec CMD='echo "a b" | tr a x'` expanded to the
`podman run` line (buildLineageOS with `AOSP_SRC=/tmp`, which it requires at parse
time). A real run in github.com/billsix/towersofhanoi `rust/`,
`make shell-exec CMD='echo "in a container" | tr a-z A-Z'`, printed `IN A CONTAINER`.
