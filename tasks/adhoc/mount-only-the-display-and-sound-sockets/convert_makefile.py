#!/usr/bin/env python3
"""Make a project's Makefile mount the display sockets, not all of XDG_RUNTIME_DIR.

Replaces the ``WAYLAND_FLAGS_FOR_CONTAINER`` assignment with the block in
``tasks/reference/shell-exec-and-container-template.md``, "Display and sound
sockets", and keeps the project's other flags in it.  A second run changes
nothing.

    python3 convert_makefile.py [--sound] MAKEFILE...
"""

import argparse
import pathlib
import re

DISPLAY_COMMENT: str = """\
# The host's Wayland socket, by itself, in a runtime directory of the container's own.  Never
# the host's whole XDG_RUNTIME_DIR: it also holds the ssh and gpg agents' sockets.  realpath
# follows WSL's link into /mnt/wslg, and is empty when there is no socket; programs then use X11.
"""

SOUND_COMMENT: str = """\
# The host's Wayland, PulseAudio and PipeWire sockets, one by one, in a runtime directory of
# the container's own.  Never the host's whole XDG_RUNTIME_DIR: it also holds the ssh and gpg
# agents' sockets.  realpath follows WSL's links into /mnt/wslg, and is empty for a socket
# that is not there; without a Wayland socket, programs use X11.
"""

#: Flags that are right only when the program really uses Wayland.
WAYLAND_ONLY: tuple[str, ...] = ("XDG_SESSION_TYPE=", "PYOPENGL_PLATFORM=")

#: Flags that the new block replaces.
REPLACED: tuple[str, ...] = ("WAYLAND_DISPLAY=", "XDG_RUNTIME_DIR=")


def converted(text: str, sound: bool) -> str:
    """Return the Makefile's text with the new block, or unchanged if it has it.

    Args:
        text: The Makefile.
        sound: Whether the project's programs play sound.

    Raises:
        ValueError: The Makefile has no assignment to replace.
    """
    if "host_socket = " in text:
        return text
    # The assignment: its first line and each line continued from it by a backslash.
    found: re.Match[str] | None = re.search(
        r"^WAYLAND_FLAGS_FOR_CONTAINER = (?:.*\\\n)*.*\n", text, re.MULTILINE
    )
    if found is None:
        raise ValueError("no WAYLAND_FLAGS_FOR_CONTAINER assignment")
    # Each `-e NAME=value`, quoted or not; the closing parenthesis is make's.
    environment: list[str] = re.findall(r'-e "?([A-Z_]+=[^"\s]*)"?', found[0])
    wayland_only: list[str] = [
        flag for flag in environment if flag.startswith(WAYLAND_ONLY)
    ]
    always: list[str] = [
        flag for flag in environment if not flag.startswith(WAYLAND_ONLY + REPLACED)
    ]
    display: str = "".join(f"-e {flag} " for flag in wayland_only)
    lines: list[str] = [
        "-e XDG_RUNTIME_DIR=$(CONTAINER_RUNTIME_DIR)",
        "--tmpfs $(CONTAINER_RUNTIME_DIR):rw,mode=0700",
        *(f"-e {flag}" for flag in always),
        (
            f"$(if $(WAYLAND_SOCKET),{display}-e WAYLAND_DISPLAY=wayland-0"
            " -v $(WAYLAND_SOCKET):$(CONTAINER_RUNTIME_DIR)/wayland-0)"
        ),
    ]
    names: list[tuple[str, str]] = [("WAYLAND_SOCKET", "$(WAYLAND_DISPLAY)")]
    if sound:
        names += [("PULSE_SOCKET", "pulse/native"), ("PIPEWIRE_SOCKET", "pipewire-0")]
        lines += [
            f"$(if $({name}),-v $({name}):$(CONTAINER_RUNTIME_DIR)/{path})"
            for name, path in names[1:]
        ]
    if "$(DRI_DEVICE)" in found[0]:
        lines.append("$(DRI_DEVICE)")
    block: str = (
        (SOUND_COMMENT if sound else DISPLAY_COMMENT)
        + "CONTAINER_RUNTIME_DIR := /run/user/0\n"
        + "host_socket = $(if $(and $(XDG_RUNTIME_DIR),$(1)),"
        + "$(realpath $(XDG_RUNTIME_DIR)/$(1)))\n"
        + "".join(f"{name} := $(call host_socket,{path})\n" for name, path in names)
        + "WAYLAND_FLAGS_FOR_CONTAINER = "
        + " \\\n\t".join(lines)
        + "\n"
    )
    before: str = text[: found.start()]
    # A comment that belongs to the assignment stays above the block, set apart.
    if before.endswith("\n") and before.splitlines()[-1].startswith("#"):
        before += "#\n"
    return before + block + text[found.end() :]


def main() -> None:
    """Convert the Makefiles named on the command line."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sound", action="store_true")
    parser.add_argument("makefiles", nargs="+", type=pathlib.Path)
    arguments: argparse.Namespace = parser.parse_args()
    makefile: pathlib.Path
    for makefile in arguments.makefiles:
        old: str = makefile.read_text()
        new: str = converted(old, arguments.sound)
        makefile.write_text(new)
        print(f"{makefile}: {'unchanged' if new == old else 'converted'}")


if __name__ == "__main__":
    main()
