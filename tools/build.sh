#!/bin/zsh
# Builds the two programs into out/: `edit`, and `edit-window`, which `edit` starts. Both must lie
# in one folder. It does not touch the installed ones.
cd "${0:A:h}/.." && mkdir -p out
export PATH=$HOME/.blood/bin:$PATH BLOOD_TOOLCHAIN_AUTO=0
blood build edit.main -o out/edit && blood build edit.window.main -o out/edit-window
