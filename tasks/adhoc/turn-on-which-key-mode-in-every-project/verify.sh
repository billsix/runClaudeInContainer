#!/usr/bin/env bash
# Build each project's image (unless --no-build) and check that its Emacs config turns
# which-key-mode on.
#
# usage: verify.sh [--no-build] <project-dir>...
#   A project dir is a folder with the container-template Makefile (a repo root, or
#   hanoi/cpp). Run from anywhere; paths are taken as given.
# Each build log goes to <project-dir>/.which-key-image.log, then is removed on
# success. Prints one RESULT line per project; exits 1 if any project failed.

build=1
if [ "${1:-}" = "--no-build" ]; then
	build=0
	shift
fi

status=0
for dir in "$@"; do
	log="$dir/.which-key-image.log"
	if [ "$build" = 1 ]; then
		start=$(date +%s)
		if ! make -C "$dir" image >"$log" 2>&1; then
			echo "RESULT $dir image=FAIL (see $log)"
			status=1
			continue
		fi
		echo "IMAGE $dir built in $(($(date +%s) - start))s"
		rm -f "$log"
	fi
	out=$(make -s -C "$dir" shell-exec \
		CMD='emacs --batch -l /root/.emacs.d/init.el --eval "(print which-key-mode)"' 2>&1)
	last=$(printf '%s\n' "$out" | grep -v '^$' | tail -n 1)
	if [ "$last" = "t" ]; then
		echo "RESULT $dir which-key-mode=t"
	else
		echo "RESULT $dir which-key-mode=FAIL; last output lines:"
		printf '%s\n' "$out" | tail -n 8
		status=1
	fi
done
exit $status
