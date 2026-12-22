"""Check every project in a folder of checkouts against the container template.

Read-only. For each git checkout under ROOT whose remotes are the maintainer's (a
``github.com/billsix`` URL or a private-range IP), find each container (a directory
holding a ``Dockerfile`` and a ``Makefile``) and report the mechanical checks of
``tasks/fleet-template-conformance-check.md``. Prints one JSON object per container,
which ``table.py`` turns into the review record's table.

Usage (from the runClaudeInContainer root)::

    python3 tasks/adhoc/fleet-template-conformance-check/check.py ROOT > data/checks.jsonl
"""

import json
import pathlib
import re
import subprocess
import sys

CANONICAL_ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
MDFORMAT_FILES: tuple[tuple[str, str], ...] = (
    ("entrypoint/install-mdformat.sh", "install-mdformat.sh"),
    ("entrypoint/mdformat-requirements.txt", "mdformat-requirements.txt"),
    ("entrypoint/format-markdown.sh", "format-markdown.sh"),
    (".mdformat.toml", ".mdformat.toml"),
)
MINE_RE: re.Pattern[str] = re.compile(
    r"github\.com[:/]billsix/|@?(192\.168\.|10\.|172\.(1[6-9]|2\d|3[01])\.)",
)
BATCH_TARGETS: frozenset[str] = frozenset(
    {
        "format",
        "check-format",
        "lint",
        "test",
        "type-check",
        "check",
        "docs",
        "html",
        "pdf",
        "epub",
        "dist",
        "generate",
        "book",
    },
)
SKIP_DIRS: frozenset[str] = frozenset(
    {"elpa", "node_modules", "upstream", "third_party"}
)


def git(repo: pathlib.Path, *args: str) -> str:
    """Return the stdout of a git command run in ``repo`` (empty on failure).

    Args:
        repo: The checkout.
        *args: The git arguments.

    Returns:
        The command's standard output.
    """
    result: subprocess.CompletedProcess[str] = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout


def is_mine(repo: pathlib.Path) -> bool:
    """Whether any remote of ``repo`` is the maintainer's.

    Args:
        repo: The checkout.

    Returns:
        True when a remote points at github.com/billsix or a private-range IP.
    """
    return MINE_RE.search(git(repo, "remote", "-v")) is not None


def containers(repo: pathlib.Path) -> list[pathlib.Path]:
    """Directories in ``repo`` that hold both a tracked Dockerfile and a Makefile.

    Args:
        repo: The checkout.

    Returns:
        The container directories, repo root first.
    """
    tracked: set[str] = set(git(repo, "ls-files").splitlines())
    dockerfiles: list[str] = sorted(
        path
        for path in tracked
        if pathlib.PurePosixPath(path).name == "Dockerfile"
        and not SKIP_DIRS.intersection(pathlib.PurePosixPath(path).parts)
    )
    found: list[pathlib.Path] = []
    for dockerfile in dockerfiles:
        folder: pathlib.PurePosixPath = pathlib.PurePosixPath(dockerfile).parent
        makefile: str = str(folder / "Makefile") if str(folder) != "." else "Makefile"
        if makefile in tracked:
            found.append(repo / folder)
    return found


def read(path: pathlib.Path) -> str:
    """Return a file's text, or an empty string when it is missing.

    Args:
        path: The file.

    Returns:
        Its contents.
    """
    return path.read_text(errors="replace") if path.is_file() else ""


def settings(path: pathlib.Path) -> bytes:
    """The bytes that must match the canonical copy.

    The scripts and the requirements file must be byte-identical. ``.mdformat.toml``
    copies differ in their comment (downstream ones cite runClaudeInContainer by URL),
    so for it only the non-comment, non-blank lines count.

    Args:
        path: A copy of one of the shared mdformat files.

    Returns:
        The content to compare.
    """
    data: bytes = path.read_bytes()
    if path.name != ".mdformat.toml":
        return data
    return b"\n".join(
        line.strip()
        for line in data.splitlines()
        if line.strip() and not line.lstrip().startswith(b"#")
    )


def make_targets(makefile: str) -> dict[str, list[str]]:
    """Split a Makefile into its rules' recipe lines, by target name.

    Args:
        makefile: The Makefile's text.

    Returns:
        Each target with the recipe lines (tab-indented) that follow it.
    """
    rules: dict[str, list[str]] = {}
    current: list[str] | None = None
    for line in makefile.splitlines():
        rule: re.Match[str] | None = re.match(r"^([A-Za-z0-9_.-]+)\s*:(?!=)", line)
        if rule is not None and not line.startswith("\t"):
            current = rules.setdefault(rule.group(1), [])
            continue
        if line.startswith("\t") and current is not None:
            current.append(line)
            continue
        if line.strip() and not line.startswith(("#", " ")):
            current = None
    return rules


def recipe_runs(lines: list[str]) -> list[str]:
    """Join a recipe's backslash-continued lines and keep the container ``run``s.

    Args:
        lines: The recipe lines of one target.

    Returns:
        Each joined command that runs a container.
    """
    joined: list[str] = []
    buffer: str = ""
    for line in lines:
        buffer += line.strip().rstrip("\\") + " "
        if not line.rstrip().endswith("\\"):
            joined.append(buffer)
            buffer = ""
    return [
        command
        for command in joined
        if re.search(
            r"\b(podman|docker|\$\(CONTAINER_CMD\)|\$\(PODMAN\))\s+run\b", command
        )
    ]


def check_container(repo: pathlib.Path, folder: pathlib.Path) -> dict[str, object]:
    """Run the mechanical checks on one container directory.

    Args:
        repo: The checkout.
        folder: The directory holding the Dockerfile and Makefile.

    Returns:
        One result per check, keyed by check name.
    """
    dockerfile: str = read(folder / "Dockerfile")
    makefile: str = read(folder / "Makefile")
    install_scripts: str = "\n".join(
        read(path) for path in sorted((folder / "entrypoint").glob("*install*.sh"))
    )
    rules: dict[str, list[str]] = make_targets(makefile)
    froms: list[str] = re.findall(r"^FROM\s+(\S+)", dockerfile, flags=re.MULTILINE)
    runs: dict[str, list[str]] = {
        name: recipe_runs(lines) for name, lines in rules.items()
    }
    run_lines: list[str] = [
        command for commands in runs.values() for command in commands
    ]
    shell_sh: str = read(folder / "entrypoint" / "shell.sh")
    format_sh: str = read(folder / "entrypoint" / "format.sh")
    dockerignore: str = read(folder / ".dockerignore")
    mdformat_state: dict[str, str] = {}
    for local, canonical in MDFORMAT_FILES:
        mine: pathlib.Path = folder / local
        if not mine.is_file():
            mine = repo / local
        if not mine.is_file():
            mine = folder / "tools" / canonical
        if not mine.is_file():
            mine = repo / "tools" / canonical
        reference: pathlib.Path = CANONICAL_ROOT / local
        match mine.is_file(), mine.is_file() and settings(mine) == settings(reference):
            case (False, _):
                mdformat_state[canonical] = "missing"
            case (True, True):
                mdformat_state[canonical] = "same"
            case (True, False):
                mdformat_state[canonical] = "differs"
            case _:
                mdformat_state[canonical] = "unknown"
    mount: re.Match[str] | None = re.search(
        r"-v\s+(\$\(shell pwd\)|\$\(CURDIR\)|\$\(PWD\)|\.|\./?|`pwd`)/?:((?:/|\$\()[^\s:]*)",
        makefile,
    )
    batch_with_tty: list[str] = sorted(
        name
        for name, commands in runs.items()
        if name in BATCH_TARGETS
        and any(re.search(r"\s-it\b|\s-ti\b", c) for c in commands)
    )
    return {
        "repo": repo.name,
        "folder": str(folder.relative_to(repo)) if folder != repo else ".",
        "from": froms,
        "fedora45": bool(froms) and all("fedora:45" in image for image in froms),
        "dnf_cache": "type=cache,target=/var/cache/libdnf5" in dockerfile,
        "skip_unavailable": "--skip-unavailable" in dockerfile + install_scripts,
        "container_cmd": "CONTAINER_CMD ?= $(shell command -v podman" in makefile,
        "podman_run_flags_defined": re.search(
            r"^PODMAN_RUN_FLAGS\s*\?=", makefile, re.MULTILINE
        )
        is not None,
        "runs_without_podman_run_flags": sum(
            "PODMAN_RUN_FLAGS" not in command for command in run_lines
        ),
        "runs": len(run_lines),
        "whole_repo_mount": mount.group(2) if mount else None,
        "repo_mount_var": re.search(r"^REPO_MOUNT\s*[:?]?=", makefile, re.MULTILINE)
        is not None,
        "shell_exec": "shell-exec" in rules,
        "shell_run_flags": "SHELL_RUN_FLAGS" in makefile,
        "require_image": "REQUIRE_IMAGE" in makefile,
        "shell_sh_exec_args": 'exec bash "$@"' in shell_sh,
        "shell_sh_set_e": re.search(r"^set -e", shell_sh, re.MULTILINE) is not None,
        "batch_targets_with_tty": batch_with_tty,
        "help_target": "help" in rules,
        "mdformat": mdformat_state,
        "format_sh": bool(format_sh),
        "format_sh_status": "status=1" in format_sh or "|| status" in format_sh,
        "format_sh_runs_markdown": "format-markdown" in format_sh,
        "format_markdown_target": "format-markdown" in rules
        or "format-markdown" in read(repo / "Makefile"),
        "format_sh_single_command": len(
            [
                line
                for line in format_sh.splitlines()
                if line.strip()
                and not line.lstrip().startswith(("#", "cd ", "[ ", "set ", "source "))
                and not line.rstrip().endswith("\\")
            ],
        )
        <= 1,
        "dockerignore": bool(dockerignore),
        "copies_directory": any(
            source == "." or (folder / source).is_dir()
            for line in re.findall(
                r"^COPY\s+(?:--\S+\s+)*(.+)$", dockerfile, re.MULTILINE
            )
            for source in line.split()[:-1]
        ),
        "dockerignore_git": re.search(r"^\.git/?$", dockerignore, re.MULTILINE)
        is not None,
        "copies_install_scripts": re.search(
            r"^COPY\s+\S*install[^\s]*\.sh", dockerfile, re.MULTILINE
        )
        is not None,
        "bind_mounted_installs": "--mount=type=bind" in dockerfile,
        "relabel_on_bind_mount": re.search(r"type=bind[^\n]*,(z|Z|relabel)", dockerfile)
        is not None,
        "ci_local": "ci-local" in rules,
        "has_ci": (repo / ".github" / "workflows").is_dir()
        or (repo / ".gitlab-ci.yml").is_file(),
        "release_workflow": (repo / ".github" / "workflows" / "release.yml").is_file(),
        "dist_dir": re.search(
            r"^DIST_DIR\s*\??=\s*(\S+)", makefile, re.MULTILINE
        ).group(1)
        if re.search(r"^DIST_DIR\s*\??=", makefile, re.MULTILINE)
        else None,
    }


def main() -> None:
    """Print one JSON line per container under the folder named on the command line."""
    root: pathlib.Path = pathlib.Path(sys.argv[1])
    repos: list[pathlib.Path] = sorted(
        path for path in root.iterdir() if (path / ".git").exists() and is_mine(path)
    )
    for repo in repos:
        folders: list[pathlib.Path] = containers(repo)
        if not folders:
            print(json.dumps({"repo": repo.name, "folder": None}))
            continue
        for folder in folders:
            print(json.dumps(check_container(repo, folder)))


if __name__ == "__main__":
    main()
