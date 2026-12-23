# exampleRunClaude.sh: a commented-out line for every common way to launch

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2026-12-23)

**Priority:** 3

**Difficulty:** 2

**Created:** 2026-12-23 (William Emerison Six <billsix@gmail.com>)

**Next:** runCrushInContainer `tasks/run-scripts-list-common-launches.md` (the same for
its run scripts)

## BLUF

`exampleRunClaude.sh` shows the maintainer's main launch command, ready to copy. Add the
other typical ones beside it, each a complete commented-out command with a line saying
when to use it. Done means every typical combination can be copied from the script, and
`CLAUDE.md` tells agents to keep it that way.

## Context

- **The request (William Emerison Six <billsix@gmail.com>, 2026-12-23):** "Take a look
  at the example run script in runClaude. I like that, it shows me how I can copy and
  paste for my main workflow. I also really like how we can configure everything with
  environment variables. Update it though, with having commented out other versions, for
  instance the ram temp file system. The idea is that I want a bunch of stuff that I can
  copy and paste easily depending on what I'm doing. But I want you to enumerate it for
  all such options that would be typical of use. [...] Then, somewhere in each of their
  reference docs, or ideally Claude.md, you should put in that these projects are
  configured via environment variables, and that the various permutations should be
  copied and pasted in comments either in an example run script, or at the top of each
  run script."
- **What is there now:** the header explains the `NESTED_PODMAN*` variables and
  `USE_CONTROLLER`; the script has two commands, the disk store (active) and the RAM
  store (commented out).
- **Related:** `tasks/document-run-flags-in-readmes-and-examples.md` puts every variable
  in the README, with a check. This task does the part of its step 3 that concerns
  `exampleRunClaude.sh`. `tasks/verify-ram-store-toggle.md` uses the RAM-store line, so
  keep that line.
- **Environment or command line:** a variable set with `?=` in the `Makefile` can be
  given either way (`KVM=1 make shell` or `make shell KVM=1`). One set with a plain `=`,
  such as `CONTAINER_NAME`, can be given only after `make`.

## The launches to list

Checked against the `Makefile` on 2026-12-23. Each becomes one complete line.

| When | What differs from the main command |
| -- | -- |
| the main workflow (stays active) | disk store on the big drive, host images reused, `/mnt/sda1` mounted |
| fast nested builds, enough RAM | `NESTED_PODMAN_STORE=tmpfs NESTED_PODMAN_TMPFS_SIZE=16g` |
| nested builds with nothing reused from the host | `NESTED_PODMAN_HOST_IMAGESTORE=` (empty) |
| no podman inside | no `NESTED_PODMAN*` at all |
| an emulator or virtual machine in a nested container | `KVM=1` (needs `NESTED_PODMAN=1`) |
| one project only, for less exposure | a single `-v` of that project |
| no game controllers | `USE_CONTROLLER=0` |
| an extra environment variable | `-e NAME=value` in `EXTRA_PODMAN_FLAGS` |
| a long-lived login | `CLAUDE_CODE_OAUTH_TOKEN` exported first (never written in the script) |
| one command, no terminal | `make shell-exec CMD='...'` in place of `make shell` |
| build the image first | `make image`, and `make image USE_EMACS_CONFIG=0` |

## Plan

1. Rewrite the script: a short header, the active command, then the table's launches as
   commented-out commands, most used first. One command per line and complete, so that
   copying one needs no editing.
2. Check each command with `make -n`, so a misspelt variable shows up. Run
   `bash -n exampleRunClaude.sh`, and keep its executable bit.
3. Add the rule to `CLAUDE.md`, "Conventions for changing this repo": the project is
   configured through environment variables, and a new or changed one gets its typical
   launches as commented-out commands in `exampleRunClaude.sh`, in the same change.
4. Update `README.md` ("Mounting extra directories" and the RAM-store paragraph), which
   describe the script.

## Answers (William Emerison Six <billsix@gmail.com>, 2026-12-23)

No questions were open.
