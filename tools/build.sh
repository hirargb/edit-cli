#!/bin/zsh
# Builds into out/. On a Mac two programs: `edit`, and `edit-window`, which `edit` starts. Both must
# lie in one folder. On Linux `edit` alone, as one static file that runs on each distribution and on
# old processors too. It does not touch the installed ones.
cd "${0:A:h}/.." && mkdir -p out
export PATH=$HOME/.blood/bin:$PATH BLOOD_TOOLCHAIN_AUTO=0
if [[ $(uname) == Linux ]]; then
    BLOOD_CPU=generic blood build edit.main --target $(uname -m)-unknown-linux-musl -o out/edit
else
    blood build edit.main -o out/edit && blood build edit.window.main -o out/edit-window
fi
