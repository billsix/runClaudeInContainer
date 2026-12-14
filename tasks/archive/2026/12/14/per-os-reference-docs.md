# One reference doc per operating system, and an index of them

**Created:** 2026-12-14 (William Emerison Six <billsix@gmail.com>). **Done:**
2026-12-14.

**Mirror:** github.com/billsix/runCrushInContainer
`tasks/archive/2026/12/14/per-os-reference-docs.md`.

The maintainer asked for a reference doc per OS release holding the knowledge that had
been scattered through task docs (the Python/OpenGL findings of 2026-12-14 the example),
plus an index of the releases, built from the history of every project checkout (William
Emerison Six <billsix@gmail.com>, 2026-12-14). Open question 1 (one doc per release, or
one per distribution with a section per release) was answered with the recommendation:
one doc per release.

## What was made

- `tasks/reference/operating-systems.md`: the index (which images are on which release,
  what a release doc covers, how to start the next one, the repo-name convention).
- `tasks/reference/fedora-45.md`: versions, what moved from 44, then Python, graphics
  and headless runs, toolchains, containers, dnf, editors and TeX, and package names.
- `tasks/reference/fedora-44.md`: only how 44 differs from 45, for the six images still
  on it.
- Pointers: a trigger in `entrypoint/dotfiles/.claude/CLAUDE.md`, the base line of
  `tasks/reference/sandbox-capability-map.md`, and the Context of
  `tasks/decide-system-packages-per-project.md`.

## How the facts were gathered

Four read-only readers went through the Fedora-based checkouts under the maintainer's
project directory, split by family (the sandboxes and editor configs; the Python
projects; the C and C++ graphics projects; the language and tool projects), reading
`tasks/`, `CLAUDE.md`, Dockerfiles, install scripts and the commits that bumped `FROM`
lines or package lists. Upstream-only clones and the Ubuntu-based buildLineage were
skipped. Every version and every "absent", "renamed" and "provided by" claim was then
checked with `dnf repoquery --releasever=44` and `=45`, and every cited path was checked
to exist.

## Judgment calls

- **Linked, not moved.** The plan had OS facts leave the general docs. They stayed: each
  sits in the context of its topic (the nested-podman design, the Python pinning rule,
  the capability map), and those docs are mirrored byte-identically into
  runCrushInContainer, so moving text would churn both repos for no reader gain. The OS
  docs cite them instead.
- **Facts the repository check corrected:** dnf's ty is 1.2.0 on F45 (records said
  0.0.107); `swift-lang` 6.3.2 is packaged on 44 and 45 (billsEmacsConfigs' Swift notes
  say Fedora has none); CEGUI is absent on 44 too (smc's
  `tasks/reference/building-2010-era-smc-today.md` says F44 had 0.8); no package
  provides `ninja` (OpenGL's dnf list asks for it); only `glx-utils` ships `glxinfo`.
- **Left out:** project-specific workarounds, ecosystem facts that do not depend on the
  OS (pyright's Node download, Python 3.15's `frozendict`), and Fedora 43, which only
  lldbassemblyhelper uses.
- Nine repos have no `github` remote, so the docs name them with a † instead of a URL.
