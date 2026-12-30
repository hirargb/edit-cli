#!/bin/zsh
# Homebrew installs `edit` from Formula/edit-cli.rb in this repository.
#   tools/brew.sh          after a release: takes its pack, checks it, and writes the formula for it
#   tools/brew.sh --try    on GitHub only: installs out/pack with Homebrew and runs it
set -e
cd "${0:A:h}/.."
stop() { print -u2 "brew: $1"; exit 1 }
version=$(sed -n 's/.*version: "\(.*\)".*/\1/p' package.blood | head -1)
systems=(macos-arm64 linux-x64 linux-arm64)

# On a Mac both programs go into one folder, because `edit` starts the `edit-window` beside it.
formula() { # address of the packs, checksum of each system in the order above
    cat <<RUBY
class EditCli < Formula
  desc "Small, fast text editor for the terminal, with a window on macOS"
  homepage "https://github.com/hirargb/edit-cli"
  version "$version"
  license "MIT"

  on_macos do
    depends_on arch: :arm64
    depends_on macos: :sequoia
    url "$1/edit-$version-macos-arm64.tar.gz"
    sha256 "$2"
  end

  on_linux do
    on_intel do
      url "$1/edit-$version-linux-x64.tar.gz"
      sha256 "$3"
    end
    on_arm do
      url "$1/edit-$version-linux-arm64.tar.gz"
      sha256 "$4"
    end
  end

  def install
    bin.install "edit"
    bin.install "edit-window" if OS.mac?
    doc.install "BLOOD-LICENSE", "THIRD-PARTY-NOTICES.md", "UNICODE-LICENSE.txt"
  end

  test do
    assert_equal "edit #{version}", shell_output("#{bin}/edit --version").strip
  end
end
RUBY
}
sum() { shasum -a 256 $1 | cut -d ' ' -f 1 }

if [[ $1 == --try ]]; then
    [[ $CI == true ]] || stop "--try installs a program, so it runs on GitHub only"
    export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1
    brew tap-new --no-git try/edit > /dev/null
    # Only the pack of this machine is here; the other two sums are never looked at.
    sums=()
    for system in $systems; do
        pack=out/pack/edit-$version-$system.tar.gz
        if [[ -f $pack ]]; then sums+=$(sum $pack); else sums+=${(l:64::0:)}; fi
    done
    formula "file://$PWD/out/pack" $sums > "$(brew --repository try/edit)/Formula/edit-cli.rb"
    # Homebrew 7 loads a formula from outside its own collection only when somebody trusts it.
    if brew trust --help > /dev/null 2>&1; then brew trust --formula try/edit/edit-cli; fi
    brew install --formula try/edit/edit-cli
    [[ "$($(brew --prefix)/bin/edit --version)" == "edit $version" ]] || stop "the installed program does not run"
    for program in out/edit*; do cmp "$(brew --prefix edit-cli)/bin/${program:t}" $program; done
    print "brew: good"
    exit 0
fi
[[ $# == 0 ]] || stop "it takes no words but --try"

new=$(mktemp -d)
trap 'rm -r $new' EXIT
gh release download v$version -R hirargb/edit-cli -D $new -p '*.tar.gz' -p '*.sha256' || stop "there is no release v$version"
sums=()
for system in $systems; do
    pack=edit-$version-$system.tar.gz
    [[ -f $new/$pack ]] || stop "the release has no $pack"
    (cd $new && shasum -a 256 --check --quiet $pack.sha256) || stop "$pack does not fit its checksum"
    sums+=$(sum $new/$pack)
done
mkdir -p Formula
formula "https://github.com/hirargb/edit-cli/releases/download/v$version" $sums > Formula/edit-cli.rb
print "Formula/edit-cli.rb installs $version now. Merge it to main."
