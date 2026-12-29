#!/bin/zsh
# Fetches the compiler for the checks on GitHub into ~/.blood. The version is the pin in
# workspace.blood, and the checksums are those in the SHA256SUMS.txt of its release.
set -e
[[ $CI == true ]] || { print -u2 "compiler: this is for GitHub only"; exit 1; }
version=0.0.25
typeset -A sums=(
    macos-arm64  d480f13c805a11a829297fd5dcc9cb0cef71fbcbbacae87725dd3edaabdbe566
    linux-x86_64 0c5e90877eda2a174500dbe02f37b35b0c5e771a7e60919b3eb42cb517fd7e84
    linux-arm64  68a0dd09f4386ee8a39c4120857e015fc94afa1830ca98341bb7a0fb294b2249
)
grep -q "toolchain: \"$version\"" "${0:A:h}/../workspace.blood"
case "$(uname) $(uname -m)" in
    "Darwin arm64") for=macos-arm64 ;;
    "Linux x86_64") for=linux-x86_64 ;;
    "Linux aarch64") for=linux-arm64 ;;
    *) print -u2 "compiler: there is none for this machine"; exit 1 ;;
esac
to=$HOME/.blood/toolchains/v$version
mkdir -p $to $HOME/.blood/bin && cd $to
curl --fail --silent --show-error --location --retry 3 --output blood.tar.gz \
    "https://github.com/anomalyco/blood/releases/download/v$version/blood-$version-$for.tar.gz"
print "${sums[$for]}  blood.tar.gz" | shasum -a 256 --check
tar -xzf blood.tar.gz && rm blood.tar.gz
program=$(find $to -type f -name blood | head -1)
ln -s $program $HOME/.blood/bin/blood
$HOME/.blood/bin/blood --version
