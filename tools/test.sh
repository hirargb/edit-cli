#!/bin/zsh
# All tests on out/edit, side by side: the code, the terminal, its hard cases, the window. Build first.
cd "${0:A:h}/.."
out=$(mktemp -d)
tools/check.sh > $out/code 2>&1 & code=$!
python3 -I tests/real.py out/edit > $out/terminal 2>&1 & terminal=$!
python3 -I tests/hard.py out/edit > $out/hard 2>&1 & hard=$!
python3 -I tests/window.py out/edit > $out/window 2>&1 & window=$!
bad=0
for part in code terminal hard window; do
    wait ${(P)part} || bad=1
    print "== $part"
    grep -E "^FAIL|Error" -A3 $out/$part
    tail -2 $out/$part
done
rm -r $out
exit $bad
