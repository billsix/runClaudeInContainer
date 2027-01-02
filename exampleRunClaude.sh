#!/bin/sh
# Example launches: the main one runs, the others are commented out, ready to copy.
# EDIT THE PATHS to your own before using: /mnt/sda1 is the maintainer's drive (FORKING.md).
#
# This project is configured by variables, given after `make` or in the environment:
#   NESTED_PODMAN=1            run podman inside the sandbox (README.md)
#   NESTED_PODMAN_STORE        inner image store: dir (default, on disk) or tmpfs (RAM)
#   NESTED_PODMAN_STORE_BASE   disk directory for the throwaway inner store (dir only)
#   NESTED_PODMAN_TMPFS_SIZE   the RAM store's size (tmpfs only)
#   NESTED_PODMAN_HOST_IMAGESTORE
#                              the host's podman image store, mounted read-only so nested
#                              builds reuse images already built on the host. The value
#                              below is the default; empty turns reuse off.
#   KVM=1                      pass /dev/kvm in (needs NESTED_PODMAN=1)
#   USE_CONTROLLER=0           do not pass host gamepads through (default 1)
#   EXTRA_PODMAN_FLAGS         passed straight to `podman run`: bind mounts (":z", never
#                              ":Z"), environment (-e NAME=value), any other run flag
#
# -e BUILDAH_ISOLATION=chroot makes nested `podman build` RUN steps use the sandbox's own
# network. Without it, Fedora 45's buildah (1.45) takes the rootless pasta path inside the
# sandbox's user namespace and every networked RUN fails ("pasta failed ... Couldn't open
# network namespace"). See tasks/reference/nested-run-and-gates.md.

# The RAM store's limit: two thirds of this machine's memory, in whole GiB (40 on a 64 GB
# machine, 20 on one with 32).
# The pattern matches the line "MemTotal:       64036516 kB"; its second word is the number.
ram_gib=$(awk '/^MemTotal:/ { print int($2 / 1048576) }' /proc/meminfo)

# The main workflow: podman inside, its image store in RAM, the whole drive mounted. The
# host's images are still reused, read-only, and take no RAM. The store takes RAM only as it
# fills; a build that needs more than the limit fails with "no space left on device". Making
# room: tasks/reference/nested-run-and-gates.md.
make shell NESTED_PODMAN=1 NESTED_PODMAN_STORE=tmpfs NESTED_PODMAN_TMPFS_SIZE="$((ram_gib * 2 / 3))g" NESTED_PODMAN_HOST_IMAGESTORE="$HOME/.local/share/containers/storage" EXTRA_PODMAN_FLAGS="-v /mnt/sda1/:/mnt/sda1/:z -e BUILDAH_ISOLATION=chroot" USE_CONTROLLER=1

# The same with the nested store on disk: no limit but the disk's, and as slow as the disk.
# For a session that builds an image too large for the RAM store.
#make shell NESTED_PODMAN=1 NESTED_PODMAN_STORE=dir NESTED_PODMAN_STORE_BASE=/mnt/sda1/tmpContainerStorage NESTED_PODMAN_HOST_IMAGESTORE="$HOME/.local/share/containers/storage" EXTRA_PODMAN_FLAGS="-v /mnt/sda1/:/mnt/sda1/:z -e BUILDAH_ISOLATION=chroot" USE_CONTROLLER=1

# /dev/kvm passed in: an emulator or a virtual machine in a nested container.
#make shell NESTED_PODMAN=1 KVM=1 NESTED_PODMAN_STORE=dir NESTED_PODMAN_STORE_BASE=/mnt/sda1/tmpContainerStorage NESTED_PODMAN_HOST_IMAGESTORE="$HOME/.local/share/containers/storage" EXTRA_PODMAN_FLAGS="-v /mnt/sda1/:/mnt/sda1/:z -e BUILDAH_ISOLATION=chroot" USE_CONTROLLER=1

# Nothing reused from the host's images: a nested build starts from nothing, as on a new machine.
#make shell NESTED_PODMAN=1 NESTED_PODMAN_STORE=dir NESTED_PODMAN_STORE_BASE=/mnt/sda1/tmpContainerStorage NESTED_PODMAN_HOST_IMAGESTORE= EXTRA_PODMAN_FLAGS="-v /mnt/sda1/:/mnt/sda1/:z -e BUILDAH_ISOLATION=chroot" USE_CONTROLLER=1

# One project only, instead of the whole drive.
#make shell NESTED_PODMAN=1 NESTED_PODMAN_STORE=dir NESTED_PODMAN_STORE_BASE=/mnt/sda1/tmpContainerStorage NESTED_PODMAN_HOST_IMAGESTORE="$HOME/.local/share/containers/storage" EXTRA_PODMAN_FLAGS="-v /mnt/sda1/spimulator/:/spimulator/:z -e BUILDAH_ISOLATION=chroot" USE_CONTROLLER=1

# No game controllers.
#make shell NESTED_PODMAN=1 NESTED_PODMAN_STORE=dir NESTED_PODMAN_STORE_BASE=/mnt/sda1/tmpContainerStorage NESTED_PODMAN_HOST_IMAGESTORE="$HOME/.local/share/containers/storage" EXTRA_PODMAN_FLAGS="-v /mnt/sda1/:/mnt/sda1/:z -e BUILDAH_ISOLATION=chroot" USE_CONTROLLER=0

# An environment variable for the session (as many -e as you like).
#make shell NESTED_PODMAN=1 NESTED_PODMAN_STORE=dir NESTED_PODMAN_STORE_BASE=/mnt/sda1/tmpContainerStorage NESTED_PODMAN_HOST_IMAGESTORE="$HOME/.local/share/containers/storage" EXTRA_PODMAN_FLAGS="-v /mnt/sda1/:/mnt/sda1/:z -e BUILDAH_ISOLATION=chroot -e NAME=value" USE_CONTROLLER=1

# No podman inside: the plainest sandbox.
#make shell EXTRA_PODMAN_FLAGS="-v /mnt/sda1/:/mnt/sda1/:z" USE_CONTROLLER=1

# One command, no terminal, then exit (every variable above works here too).
#make shell-exec EXTRA_PODMAN_FLAGS="-v /mnt/sda1/:/mnt/sda1/:z" CMD='ls /mnt/sda1'

# Build the image first; the second one leaves out the vendored Emacs setup.
#make image
#make image USE_EMACS_CONFIG=0

# A login that does not expire for a year: run `claude setup-token` once, export the
# token in ~/.zshrc (never write it here), and any command in this file passes it in.
#export CLAUDE_CODE_OAUTH_TOKEN=...
