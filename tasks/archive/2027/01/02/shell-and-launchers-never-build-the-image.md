# Only `make image` builds the image

**Done 2027-01-02**, for William Emerison Six <billsix@gmail.com>.

`make shell`, `make shell-exec`, `make format` and every launcher run `latest`, the last
image built. When there is none they stop, and print the command to type:

```
No image 'claudecontainer' on this machine. Build it first:
    make image
```

## Milestones

1. runClaude: `shell` and `format` take `$(REQUIRE_IMAGE)`, and `format` lost its
   `image` prerequisite. With `CONTAINER_NAME=no-such-image` each stops with the
   message, and `make -n` prints no `build`.
2. runCrush: the same for `shell`, `format` and `vendor`, and the launchers check the
   image (`make require-image`) where they ran `make image`. `tools/check_launchers.sh`
   has a case for it. The record is in that repository.
3. The contract (github.com/billsix/dotfiles) and
   `tasks/reference/shell-exec-and-container-template.md` give the rule.

## Decisions

1. Always `latest`; version tags are not looked at (William Emerison Six
   <billsix@gmail.com>).
2. Where a target or launcher would have built, it checks and says what to run (William
   Emerison Six <billsix@gmail.com>).
3. In the two sandboxes this covers every target but `image` and `all`. In the other
   projects `test`, `docs` and the rest keep building, because their CI starts with no
   image (William Emerison Six <billsix@gmail.com>). Those projects:
   `tasks/image-build-rules-fan-out.md`.
