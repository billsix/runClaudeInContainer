#!/usr/bin/env bash
# Run in fedora:45 with this folder mounted at /in:
#   podman run --rm -v tasks/adhoc/fleet-template-conformance-check:/in:Z \
#       registry.fedoraproject.org/fedora:45 bash /in/resolve.sh
# For each line "<container> <names...>" of /in/data/dnfnames.txt, try to resolve the names.
dnf -q makecache >/dev/null 2>&1
while read -r container names; do
    echo "== $container"
    # shellcheck disable=SC2086
    dnf install --assumeno $names 2>&1 | grep -E "No match for argument|Problem|conflicts" || echo "all resolve"
done < /in/data/dnfnames.txt
