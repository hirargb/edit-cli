#!/bin/zsh
# All tests on out/edit: the code, the terminal, the window. Build first.
cd "${0:A:h}/.."
export PATH=$HOME/.blood/bin:$PATH BLOOD_TOOLCHAIN_AUTO=0
bad=0
blood test 2>&1 | tail -3; (( pipestatus[1] )) && bad=1
python3 -I tests/real.py out/edit | tail -3; (( pipestatus[1] )) && bad=1
python3 -I tests/window.py out/edit | tail -3; (( pipestatus[1] )) && bad=1
exit $bad
