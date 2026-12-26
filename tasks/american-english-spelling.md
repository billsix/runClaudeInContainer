# Write American English spelling, with an always-read reference document

**Completed:** 2026-12-26

**Source:** conversation, 2026-12-26

## What was done

The agent wrote British spellings ("colour", "behaviour") and the maintainer writes
American English. The maintainer asked for this task, mirrored to
github.com/billsix/runCrushInContainer, and then approved it with "go with your
recommendations" (William Emerison Six <billsix@gmail.com>, 2026-12-26).

- **The rule and the list:** `tasks/reference/american-english-spelling.md`, 45 lines:
  the scope of the rule, eleven patterns and the single words.
- **Always read:** `entrypoint/dotfiles/.claude/CLAUDE.md` has a short section, "Write
  American English spelling", and imports the list as its third `@`-import. The section
  on which documents are imported says three and gives the reason for the exception.
- **Background and sources:** `tasks/reference/american-english-spelling-background.md`,
  read on demand.
- **The sweep:** 58 files of this repository's own prose, 143 lines.
- **The other sandbox:** runCrushInContainer holds the same two documents, byte for
  byte, the same section and import, and its own sweep; its task has the same name.
- **The project repositories** were not swept;
  `tasks/sweep-british-spellings-in-the-project-repositories.md` proposes it.

## Decisions

1. The always-read document holds the patterns and the irregular words only.
2. The project repositories are swept later, as their own task, one at a time.
3. Every word takes its American form: "catalog", "analog", "judgment", "math". One
   refinement was made while writing the list: "dialog" for a window and "dialogue" for
   a conversation, which is American usage.

## What the research found

The published studies say models default to American spelling, the opposite of what was
seen here, and none of them tests Claude. The likely cause is that the shared documents
every session reads held about 145 British spellings, which earlier sessions wrote and
later ones continued. That was not tested. The detail and the links are in the
background document.

## The sweep

`tasks/adhoc/american-english-spelling/discover.sh` listed each candidate word with its
count (`data/words.txt`), and `fix.py` rewrote 28 British stems in the tracked files
outside archived tasks, review records, the vendored Emacs packages, patches and license
texts. A second run changed nothing.

- **Kept on purpose:** the `licence = "…"` field of a source outline (other
  repositories' data files use it), the name HarbourMasters, the link to
  `towardsai.net`, and `labelling_for_round_trip`, a function in another project.
- **A mistake caught in review of the diff:** the first run turned `towardsai.net` into
  `towardai.net` and renamed that function. Both lines were added to the kept list and
  the rewrite was redone from clean files.
- **Left as they are:** "analyses" (the plural noun), "archaeological", and the -ise
  words that are the same in both varieties.
- **Changed in code:** a local variable `unlabelled` in
  `tasks/adhoc/selinux-support-across-containers/write_fan_out_tasks.py`, and comments
  in `Makefile`, `entrypoint/shell.sh`, `tasks/reference/update_dep_common.sh` and
  `tools/check_build_bind_mount.sh`. The last two are mirrored in runCrushInContainer,
  where the same change was made.

## Checks

- The format gate (`entrypoint/format.sh`) passed.
- `discover.sh` run again lists only the kept `licence` line among the 28 stems.
- **Not done:** the check that a new session writes "color". A second session could not
  be started from inside the sandbox (its login had expired). The maintainer can check
  after merging: start a new session and ask for a sentence about the color of a wall
  and the behavior of paint.
- The import resolves only where `tasks/reference/` is mounted at
  `~/.claude/reference/`, which `make shell` does; a container started another way reads
  the short section in `CLAUDE.md` and no list.
