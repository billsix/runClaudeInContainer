"""Move the shared tools from tasks/reference/ to shared-tools/ and fix their paths.

    python3 tasks/adhoc/tools-layout-commands-and-shared-sources/move_shared_tools.py ROOT

ROOT is a checkout of runClaudeInContainer or runCrushInContainer.  A second run
changes nothing.
"""

import pathlib
import re
import subprocess
import sys

COPIED: str = "copied into projects' tools/"
IN_PLACE: str = "run in place"
# Each tool, its kind, and the lines of its banner that follow the "Use:" line.
TOOLS: dict[str, tuple[str, str]] = {
    "add_trailing_commas.py": (
        IN_PLACE,
        """from inside a Python project's repository, before its formatter
#   (ruff format):
#     python3 ~/.claude/shared-tools/add_trailing_commas.py [PATH ...]
#   (Crush: ~/.config/crush/shared-tools/). It implements the "A wrapped call stacks
#   its arguments one per line" rule of python-coding-standard.md.""",
    ),
    "c_designated_init_check.py": (
        COPIED,
        """(C projects), so that a project's own CI is
#   self-contained: a public repository cannot rely on a mounted ~/.claude.
# Checks the "Use designated initializers" rule of c-coding-standard.md.""",
    ),
    "c_dispatch_check.py": (
        COPIED,
        """(C projects), so that a project's own CI is
#   self-contained: a public repository cannot rely on a mounted ~/.claude.
# Checks the "Dispatch" rules of c-coding-standard.md.""",
    ),
    "check_local_annotations.py": (
        COPIED,
        """(Python projects), so that a project's own CI is
#   self-contained: a public repository cannot rely on a mounted ~/.claude.
# Enforces the "annotate every binding" rule of python-coding-standard.md (the
#   completeness check `ty` cannot do); `make type-check` runs it.""",
    ),
    "check_sphinx_regions.py": (
        COPIED,
        """(projects with a Sphinx book).
# The rule it checks: sphinx-book-conventions.md, "Include code by a named region,
#   never by line number".""",
    ),
    "ci_local.py": (
        COPIED,
        """, where the project's `make ci-local` runs it
#   from the repository root (on the host or nested in the sandbox):
#     python3 tools/ci_local.py [--list] [--cached] [--skip FILE[:JOB]=REASON]
# Convention: git-workflow-conventions.md, "Run every CI job locally before asking to
#   merge".""",
    ),
    "nest_one_caller.py": (
        IN_PLACE,
        """from inside a Python project's repository:
#     python3 ~/.claude/shared-tools/nest_one_caller.py [--dry-run] FILE [FILE ...]
#   (Crush: ~/.config/crush/shared-tools/). It implements the "A helper with one caller
#   is nested inside that caller" rule of python-coding-standard.md ("What earns an
#   extraction").""",
    ),
    "record_notebook_outputs.py": (
        COPIED,
        """(projects with notebooks): it runs inside the
#   project's container.
# When and why to use it: porting-with-an-output-oracle.md, "A notebook's displayed
#   output".""",
    ),
    "review_status.py": (
        IN_PLACE,
        """from a project's repository root:
#     python3 ~/.claude/shared-tools/review_status.py [tasks/review/YYYY/MM/DD/<slug>.md]
#   (Crush: ~/.config/crush/shared-tools/). Used by /review-status and by /audit-repo
#   deep's "Carried over" step; conventions in repo-review-conventions.md.""",
    ),
    "source_coverage.py": (
        IN_PLACE,
        """from a project's repository root:
#     python3 ~/.claude/shared-tools/source_coverage.py [KEY ...]
#   (Crush: ~/.config/crush/shared-tools/). Used by /source-coverage; conventions in
#   external-source-outlines.md.""",
    ),
    "survey_names_and_scope.py": (
        IN_PLACE,
        """from inside a project:
#     python3 ~/.claude/shared-tools/survey_names_and_scope.py [--language rust] [--exclude REGEX]
#   (Crush: ~/.config/crush/shared-tools/). Needs universal-ctags.
#   The rules it surveys for: each language standard's "Locals and helpers" section.""",
    ),
    "update_dep_common.sh": (
        COPIED,
        """(projects that vendor SEVERAL third-party
#   deps as committed SOURCE: the C/C++ norm, since no package manager pulls them: imgui,
#   sqlite, glfw, gl3w, lodepng, ...). Each dep gets its own tools/update-<dep>.sh
#   that sources this and runs its recipe, plus a `make update-<dep> <DEP>_REF=<ref>`
#   target. A project with ONE such dep can skip this helper and write a single
#   standalone script (e.g. hanoi's cpp/tools/update-imgui.sh).
# NOT for package-manager ecosystems (Cargo/Go modules/pip/npm) -- those pin via
#   a lockfile already; see the "Self-contained images + live source" convention.
# Full pattern + per-dep recipes: vendoring-third-party-source-deps.md""",
    ),
}
RULE: str = "# " + "-" * 75
# A path to one of the tools as a document writes it: one of the three spellings of the
# reference folder, then the tool's name (or its test's), e.g.
# "~/.claude/reference/ci_local.py".  Group 1 is the folder before "reference",
# group 2 the file name.
TOOL_PATH: re.Pattern[str] = re.compile(
    r"(tasks/|~/\.claude/|~/\.config/crush/)reference/((?:test_)?(?:"
    + "|".join(re.escape(name) for name in TOOLS)
    + r"))"
)
# The old banner: a rule of dashes after "#!", comment lines, and the next rule.  Two
# files have a bare "#" for the first rule and no second one; there the banner ends at
# the first line that is not a comment.
OLD_BANNER: re.Pattern[str] = re.compile(
    r"\A(#![^\n]*\n)(?:# -{70,}\n(?:#(?! -{70,})[^\n]*\n)+# -{70,}\n|#\n(?:#[^\n]*\n)+)"
)


def banner(name: str) -> str:
    """The comment block under the tool's ``#!`` line."""
    kind: str
    rest: str
    kind, rest = TOOLS[name]
    gap: str = "" if rest.startswith(",") else " "
    return (
        f"{RULE}\n"
        "# SHARED TOOL -- keep every copy byte-identical.\n"
        f"# Canonical: {name} in github.com/billsix/runClaudeInContainer, mirrored in\n"
        "#   github.com/billsix/runCrushInContainer. Edit it there, then copy it out.\n"
        f"# Use: {kind}{gap}{rest}\n"
        f"{RULE}\n"
    )


def main(root: pathlib.Path) -> int:
    """Move the files, write the banners and fix the paths; 0 always."""

    def git(*arguments: str) -> str:
        return subprocess.run(
            ["git", *arguments], cwd=root, check=True, capture_output=True, text=True
        ).stdout

    (root / "shared-tools").mkdir(exist_ok=True)
    name: str
    for name in TOOLS:
        new: pathlib.Path = root / "shared-tools" / name
        if (root / "tasks" / "reference" / name).exists():
            git("mv", f"tasks/reference/{name}", f"shared-tools/{name}")
        text: str = new.read_text()
        head: re.Match[str] | None = OLD_BANNER.match(text)
        assert head is not None, name
        new.write_text(head.group(1) + banner(name) + text[head.end() :])
    changed: int = 0
    for name in git(
        "ls-files",
        "--",
        ".",
        ":!tasks/archive",
        ":!tasks/review",
        ":!tasks/adhoc",
        ":!tasks/tools-layout-commands-and-shared-sources.md",
        ":!tasks/sandbox-commands-in-tools-bin.md",
    ).splitlines():
        file: pathlib.Path = root / name
        if file.is_symlink() or not file.is_file():
            continue
        try:
            before: str = file.read_text()
        except UnicodeDecodeError:
            continue
        after: str = TOOL_PATH.sub(
            lambda m: (
                ("" if m.group(1) == "tasks/" else m.group(1))
                + "shared-tools/"
                + m.group(2)
            ),
            before,
        )
        if after != before:
            file.write_text(after)
            changed += 1
    sys.stdout.write(f"{root.name}: paths changed in {changed} files\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(pathlib.Path(sys.argv[1]).resolve()))
