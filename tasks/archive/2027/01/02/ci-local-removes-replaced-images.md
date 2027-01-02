# `make ci-local` removes each image it replaces

**Status:** done 2027-01-02

`shared-tools/ci_local.py` builds an image for each job without the layer cache, and
each build used to leave the image it replaced in the store without a name. After each
step the tool now removes the images the run built that have lost their name. The rule
is in `tasks/reference/git-workflow-conventions.md` ("Images it replaced").

## Why

On 2027-01-02 a sandbox's store held 82 GB of layers, 11 GB of them in named images.
geometricalgebra's run builds six images of about 4 GB or more, which would fill a 40 GB
store in RAM.

## Decisions

- **An image that was in the store before the run is never removed,** even when the
  run's first build takes its name. The plan said both "nothing it did not build" and
  "images that lost their name during the run", and the two disagree about that one
  image. It may be the user's full image, which is put back after a run that built a
  lean one.
- **Not `podman image prune`,** which would remove unnamed images of other sessions, and
  of the user when the tool runs on the host.
- **`--cached` removes nothing,** because that run wants the layers.
- **An image podman refuses to remove is reported,** and does not fail the run.

## Milestones

1. The tool and its test, `tools/check_ci_local_images.sh`: a project with three jobs,
   in an image store made for the test. Commit: `57557bcb`.

## Left

- Each project's copy is updated when that project next needs it, geometricalgebra's
  first.
