"""Make a Makefile's shell-exec (and update-pins) check that the image exists instead of
building it.

Usage: ``python3 require_image.py MAKEFILE [MAKEFILE ...]``

For each Makefile: drops ``image`` from the prerequisites of ``shell-exec`` and
``update-pins``; defines, just above ``shell-exec``, the fleet's

    REQUIRE_IMAGE = @$(CONTAINER_CMD) image exists $(CONTAINER_NAME) || \\
    	{ echo "no '$(CONTAINER_NAME)' image: run 'make image' first"; exit 2; }

and makes ``$(REQUIRE_IMAGE)`` the recipe's line after the usage guard (``shell-exec``) or
its first line (``update-pins``). The rule and its reasons:
``tasks/reference/shell-exec-and-container-template.md``, "Prereq rule". Idempotent: a
Makefile that already has ``REQUIRE_IMAGE`` in a target is left as it is. Prints one line per
Makefile.
"""

import pathlib
import re
import sys

DEFINITION: str = (
    "# First line of a target that runs in the image and must not build it: say what to run\n"
    "# when the image is absent.\n"
    "REQUIRE_IMAGE = @$(CONTAINER_CMD) image exists $(CONTAINER_NAME) || \\\n"
    "\t{ echo \"no '$(CONTAINER_NAME)' image: run 'make image' first\"; exit 2; }\n"
    "\n"
)


def convert(text: str, target: str) -> tuple[str, bool]:
    """``text`` with ``target``'s ``image`` prerequisite dropped and the check added."""
    rule: re.Pattern[str] = re.compile(rf"^{target}:([^#\n]*?)(\s*##.*)?$", re.M)
    match: re.Match[str] | None = rule.search(text)
    if match is None:
        return text, False
    prerequisites: str = re.sub(r"(?<![\w-])image(?![\w-])", "", match.group(1))
    prerequisites = " ".join(prerequisites.split())
    line: str = f"{target}:" + (f" {prerequisites}" if prerequisites else "") + (match.group(2) or "")
    lines: list[str] = text[match.end() :].split("\n")
    recipe: list[str] = []
    rest_index: int = 1
    while rest_index < len(lines) and lines[rest_index].startswith("\t"):
        recipe.append(lines[rest_index])
        rest_index += 1
    if any("$(REQUIRE_IMAGE)" in r for r in recipe):
        return text, False
    guard: int = next((i for i, r in enumerate(recipe) if "usage" in r and "exit 2" in r), -1)
    recipe.insert(guard + 1, "\t$(REQUIRE_IMAGE)")
    tail: str = "\n".join(lines[rest_index:])
    return text[: match.start()] + line + "\n" + "\n".join(recipe) + "\n" + tail, True


def main() -> int:
    """Convert each Makefile named on the command line."""
    name: str
    for name in sys.argv[1:]:
        path: pathlib.Path = pathlib.Path(name)
        text: str = path.read_text()
        changed: list[str] = []
        target: str
        for target in ("shell-exec", "update-pins"):
            text, done = convert(text, target)
            if done:
                changed.append(target)
        if changed and not re.search(r"^REQUIRE_IMAGE\s*=", text, re.M):
            at: int = re.search(r"^shell-exec:", text, re.M).start()  # type: ignore[union-attr]
            text = text[:at] + DEFINITION + text[at:]
        path.write_text(text)
        print(f"{name}: {', '.join(changed) or 'nothing to do'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
