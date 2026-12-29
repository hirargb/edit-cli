#!/bin/zsh
# The standard of the code, in a few seconds: it compiles, the lint finds nothing (advice counts
# too), no line is longer than 120 characters, no file longer than 300 lines, and the code tests pass.
cd "${0:A:h}/.."
export PATH=$HOME/.blood/bin:$PATH BLOOD_TOOLCHAIN_AUTO=0
bad=0
blood check || exit 1
lint=$(blood lint 2>&1) || bad=1
[[ $lint == *lint\[* ]] && bad=1
(( bad )) && print -r -- "$lint"
files=(*.blood */*.blood)
files=(${files:#reference/*})
# Characters, not bytes: a sign such as the bar of a table counts once.
LC_ALL=en_US.UTF-8 awk 'length > 120 { print FILENAME ":" FNR ": " length " characters"; bad = 1 }
     FNR == 301 { print FILENAME ": more than 300 lines"; bad = 1 } END { exit bad }' $files || bad=1
blood test 2>&1 | tail -1; (( pipestatus[1] )) && bad=1
(( bad )) && print "check: not good" || print "check: good"
exit $bad
