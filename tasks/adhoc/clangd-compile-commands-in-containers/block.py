"""Print the clangd setup a project's entrypoint/shell.sh and .clangd get.

The rule is tasks/reference/emacs-container-contract.md ("clangd finds the
compile database through a committed `.clangd`..."). Each C/C++ project of the
fleet gets the same two pieces, filled in with its build system, mount path,
build directory and configure command:

    python3 block.py shell meson /root/texExpToPng builddir \\
        'CC=clang CXX=clang++ meson setup builddir --buildtype=debug'
    python3 block.py clangd meson /root/texExpToPng builddir
    python3 block.py insert <repo>/entrypoint/shell.sh 'cd /root/texExpToPng' \\
        meson /root/texExpToPng builddir '<configure command>'

Every shell.sh is shaped differently, so where the block goes (`insert`'s
anchor line) is a per-repo decision.
"""

import enum
import pathlib
import sys


class BuildSystem(enum.Enum):
    """The build systems whose build directory records the source path."""

    MESON = "meson"
    CMAKE = "cmake"


# How each build system's name is written in prose.
DISPLAY_NAMES: dict[BuildSystem, str] = {
    BuildSystem.MESON: "Meson",
    BuildSystem.CMAKE: "CMake",
}


def recorded_source(build_system: BuildSystem, build_dir: str) -> str:
    """Return the shell command that prints the source path a build dir records.

    Args:
        build_system: The build system that configured the directory.
        build_dir: The build directory, relative to the repo root.

    Returns:
        A command that prints the path, or nothing when the directory has none.
    """
    match build_system:
        case BuildSystem.MESON:
            return (
                'sed -n \'s/.*"source": *"\\([^"]*\\)".*/\\1/p\' \\\n'
                f"    {build_dir}/meson-info/meson-info.json 2>/dev/null || true"
            )
        case BuildSystem.CMAKE:
            return (
                "sed -n 's/^CMAKE_HOME_DIRECTORY:INTERNAL=//p' \\\n"
                f"    {build_dir}/CMakeCache.txt 2>/dev/null || true"
            )
        case _:
            raise ValueError(build_system)


def shell_block(
    build_system: BuildSystem, mount: str, build_dir: str, configure: str
) -> str:
    """Return the shell.sh lines that keep the compile database current.

    Args:
        build_system: The project's build system.
        mount: The repo's path in its container (the Makefile's REPO_MOUNT).
        build_dir: The build directory, relative to the repo root.
        configure: The command that configures `build_dir`, run from the root.

    Returns:
        The block, ending in a newline.
    """
    return f"""\
# clangd reads {build_dir}/compile_commands.json (named by the repo's .clangd).
# {DISPLAY_NAMES[build_system]} records absolute paths, so a build dir configured outside this
# container (another mount path) gives clangd paths that do not exist here.
# Configure one for this mount when it is missing, was set up elsewhere, or
# has no database; configuring writes compile_commands.json without compiling.
build_source=$({recorded_source(build_system, build_dir)})
if [ "$build_source" != "{mount}" ] ||
    [ ! -f {build_dir}/compile_commands.json ]; then
    if [ -n "$build_source" ] && [ "$build_source" != "{mount}" ]; then
        echo "shell.sh: {build_dir} was configured for $build_source;" \\
            "reconfiguring it for {mount}" >&2
        rm -rf {build_dir}
    fi
    {configure} >/dev/null ||
        echo "shell.sh: configuring {build_dir} failed; clangd has no compile database" >&2
fi
"""


def clangd_file(build_system: BuildSystem, mount: str, build_dir: str) -> str:
    """Return the repo-root .clangd that names the compile database.

    Args:
        build_system: The project's build system.
        mount: The repo's path in its container.
        build_dir: The build directory, relative to the repo root.

    Returns:
        The file's text.
    """
    return f"""\
# clangd: the compile database is in the {build_system.value} build directory,
# not the repo root. entrypoint/shell.sh configures {build_dir} for the
# container's {mount}.
CompileFlags:
  CompilationDatabase: {build_dir}
"""


def insert(
    shell_sh: pathlib.Path,
    anchor: str,
    build_system: BuildSystem,
    mount: str,
    build_dir: str,
    configure: str,
) -> None:
    """Insert the shell block after the line `anchor` in `shell_sh`, once.

    Writes the repo's .clangd and adds `.cache/` to its .gitignore too. A file
    that already holds the block is left alone, so a second run changes nothing.

    Args:
        shell_sh: The project's entrypoint/shell.sh.
        anchor: The exact line (no newline) the block goes after.
        build_system: The project's build system.
        mount: The repo's path in its container.
        build_dir: The build directory, relative to the repo root.
        configure: The command that configures `build_dir`.

    Raises:
        SystemExit: When `anchor` is not exactly one line of the file.
    """
    repo: pathlib.Path = shell_sh.parent.parent
    (repo / ".clangd").write_text(clangd_file(build_system, mount, build_dir))
    gitignore: pathlib.Path = repo / ".gitignore"
    ignored: str = gitignore.read_text() if gitignore.exists() else ""
    if ".cache/" not in ignored.splitlines():
        gitignore.write_text(
            ignored.rstrip("\n") + "\n# clangd's background index\n.cache/\n"
        )
    text: str = shell_sh.read_text()
    if "clangd reads" in text:
        return
    lines: list[str] = text.split("\n")
    if lines.count(anchor) != 1:
        raise SystemExit(f"{shell_sh}: anchor {anchor!r} is not one line")
    at: int = lines.index(anchor) + 1
    block: str = shell_block(build_system, mount, build_dir, configure)
    shell_sh.write_text("\n".join([*lines[:at], "", block.rstrip("\n"), *lines[at:]]))


def main(arguments: list[str]) -> None:
    """Print the requested piece.

    Args:
        arguments: `shell|clangd`, the build system, the mount, the build dir,
            and for `shell` the configure command.

    Raises:
        SystemExit: On a usage error.
    """
    match arguments:
        case ["shell", system, mount, build_dir, configure]:
            print(
                shell_block(BuildSystem(system), mount, build_dir, configure),
                end="",
            )
        case ["insert", shell_sh, anchor, system, mount, build_dir, configure]:
            insert(
                pathlib.Path(shell_sh),
                anchor,
                BuildSystem(system),
                mount,
                build_dir,
                configure,
            )
        case ["clangd", system, mount, build_dir]:
            print(clangd_file(BuildSystem(system), mount, build_dir), end="")
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
