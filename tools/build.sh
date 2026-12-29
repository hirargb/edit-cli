#!/bin/zsh
# Builds the program into out/edit. It does not touch the installed one.
cd "${0:A:h}/.." && mkdir -p out
export PATH=$HOME/.blood/bin:$PATH BLOOD_TOOLCHAIN_AUTO=0
blood build -o out/edit
