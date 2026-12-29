#!/bin/zsh
# How much work a key, a scroll, a search and a frame are, without a window. Look at instr/iter:
# it stays the same on a busy Mac. `tools/bench.sh --save now` keeps the numbers, `--compare now` holds the next run against them.
cd "${0:A:h}/.."
export PATH=$HOME/.blood/bin:$PATH BLOOD_TOOLCHAIN_AUTO=0
blood bench --samples 10 --min-ms 40 --warmup-ms 40 "$@"
