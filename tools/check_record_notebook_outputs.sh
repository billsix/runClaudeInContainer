#!/bin/bash
# Test tasks/reference/record_notebook_outputs.py on small notebooks in a scratch
# repository: a rewrite that changes no output, one changed formula, one changed plot
# value, a notebook that does not repeat itself, and one that fails.
#
#   bash tools/check_record_notebook_outputs.sh
#
# Needs python3 with IPython and matplotlib, and git. Exit 0 when every case gives the
# exit status, and the number of differing lines, it should.
set -u
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)" || exit 1
tool="$PWD/tasks/reference/record_notebook_outputs.py"
scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT
cd "$scratch" || exit 1
export MPLBACKEND=Agg
status=0

cat >original.py <<'NOTEBOOK'
# ---
# jupyter: {}
# ---
# %% [markdown]
# A page.
# %%
from IPython.display import Math
import matplotlib.pyplot as plt
# %%
print("before the value")
Math(r"a + b = c")
# %%
plt.plot([1, 2, 3]);
# %%
figure, axes = plt.subplots()
axes.plot([3, 1])
figure
# %%
6 * 7
NOTEBOOK
cp original.py notebook.py
git init -q . && git add notebook.py &&
    git -c user.name=test -c user.email=test@example.com commit -q --no-gpg-sign -m start

# expect NAME STATUS LINES: run the check and compare its exit status and the number of
# lines it prints that start with "- " or "+ ".
expect() {
    local output found lines
    output="$(python3 "$tool" check notebook.py 2>&1)"
    found=$?
    lines="$(grep -c '^[-+] ' <<<"$output")"
    if [ "$found" -eq "$2" ] && [ "$lines" -eq "$3" ]; then
        echo "PASS  $1"
    else
        echo "FAIL  $1: exit $found (wanted $2), $lines lines (wanted $3)"
        printf '%s\n' "$output"
        status=1
    fi
}

expect 'the same notebook' 0 0
sed -i 's/^6 \* 7$/def answer():\n    return 42\nanswer()/' notebook.py
expect 'other code, same output' 0 0
sed 's/a + b = c/a + b = d/' original.py >notebook.py
expect 'one letter of a formula' 1 2
sed 's/\[1, 2, 3\]/[1, 2, 4]/' original.py >notebook.py
expect 'one value of a plot' 1 2
sed 's/\[3, 1\]/[3, 2]/' original.py >notebook.py
expect 'one value of a figure that is the cell value' 1 2
sed 's/before the value/before it/' original.py >notebook.py
expect 'text printed before a value' 1 2
sed 's/^6 \* 7$/import time; time.time_ns()/' original.py >notebook.py
expect 'a notebook that does not repeat itself' 2 2
sed 's/^6 \* 7$/1 \/ 0/' original.py >notebook.py
expect 'a cell that fails' 2 0
exit $status
