#!/bin/zsh
# Packs the built program for a release, with the licences of what is in it, then unpacks it again and
# looks whether it works:   tools/pack.sh   makes out/pack/edit-VERSION-macos-arm64.tar.gz and its .sha256
set -e
cd "${0:A:h}/.."
version=$(sed -n 's/.*version: "\(.*\)".*/\1/p' package.blood | head -1)
pin=$(sed -n 's/.*toolchain: "\(.*\)".*/\1/p' workspace.blood)
for f in package.blood window/package.blood; do
    grep -qF "version: \"$version\"" $f || { print -u2 "$f has another version than $version"; exit 1; }
done
[[ "$(out/edit --version)" == "edit $version" ]] || { print -u2 "out/edit is not $version. Run tools/build.sh"; exit 1; }

# The licences lie beside the compiler.
from=${$(readlink -f ~/.blood/bin/blood):h}
[[ -f $from/LICENSE ]] || from=~/.blood/toolchains/v$pin
name=edit-$version-macos-arm64
rm -rf out/pack && mkdir -p out/pack/$name
cp out/edit out/edit-window README.md LICENSE out/pack/$name/
cp $from/LICENSE out/pack/$name/BLOOD-LICENSE
cp $from/THIRD-PARTY-NOTICES.md $from/UNICODE-LICENSE.txt out/pack/$name/
cd out/pack
# Without COPYFILE_DISABLE, tar of macOS adds a hidden file for each file that has attributes. The owner
# is left out, or the pack tells everyone the name of the account that made it.
COPYFILE_DISABLE=1 tar --uid 0 --gid 0 --uname '' --gname '' -czf $name.tar.gz $name && rm -r $name
shasum -a 256 $name.tar.gz > $name.tar.gz.sha256

try=$(mktemp -d)
shasum -a 256 --check --quiet $name.tar.gz.sha256
tar -xzf $name.tar.gz -C $try
got=$(cd $try/$name && ls | LC_ALL=C sort | tr '\n' ' ')
want="BLOOD-LICENSE LICENSE README.md THIRD-PARTY-NOTICES.md UNICODE-LICENSE.txt edit edit-window "
[[ "$got" == "$want" ]] || { print -u2 "the pack holds: $got"; exit 1; }
[[ "$($try/$name/edit --version)" == "edit $version" ]] || { print -u2 "the packed program does not run"; exit 1; }
for f in edit edit-window; do cmp $try/$name/$f ../$f; done
rm -r $try
print "packed: out/pack/$name.tar.gz, $(stat -f %z $name.tar.gz) bytes"
