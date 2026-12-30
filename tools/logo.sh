#!/bin/zsh
# Makes the logo of the README from window/icon.m, the same drawing that the Dock shows.
# Browsers keep old pictures, so a new drawing gets a new number here and in the README.
set -e
cd "${0:A:h}/.."
new=$(mktemp -d)
trap 'rm -r $new' EXIT
clang -fobjc-arc -framework AppKit window/icon.m tools/logo.m -o $new/logo
$new/logo docs/images/logo-v1.png
print "docs/images/logo-v1.png"
