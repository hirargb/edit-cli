#!/bin/zsh
# Homebrew installs `edit` from Formula/edit-cli.rb in this repository.
#   tools/brew.sh          after a release: takes its pack, checks it, and writes the formula for it
#   tools/brew.sh --try    on GitHub only: installs out/pack with Homebrew and runs it
set -e
cd "${0:A:h}/.."
stop() { print -u2 "brew: $1"; exit 1 }
version=$(sed -n 's/.*version: "\(.*\)".*/\1/p' package.blood | head -1)
pack=edit-$version-macos-arm64.tar.gz

# Both programs go into one folder, because `edit` starts the `edit-window` beside it.
formula() { # address, checksum
    cat <<RUBY
class EditCli < Formula
  desc "Small, fast text editor with a window and a terminal mode"
  homepage "https://github.com/hirargb/edit-cli"
  url "$1"
  version "$version"
  sha256 "$2"
  license "MIT"

  depends_on arch: :arm64
  depends_on macos: :sequoia

  def install
    bin.install "edit", "edit-window"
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
    formula "file://$PWD/out/pack/$pack" $(sum out/pack/$pack) > "$(brew --repository try/edit)/Formula/edit-cli.rb"
    # Homebrew 7 loads a formula from outside its own collection only when somebody trusts it.
    if brew trust --help > /dev/null 2>&1; then brew trust --formula try/edit/edit-cli; fi
    brew install --formula try/edit/edit-cli
    [[ "$($(brew --prefix)/bin/edit --version)" == "edit $version" ]] || stop "the installed program does not run"
    cmp "$(brew --prefix edit-cli)/bin/edit-window" out/edit-window
    print "brew: good"
    exit 0
fi
[[ $# == 0 ]] || stop "it takes no words but --try"

new=$(mktemp -d)
trap 'rm -r $new' EXIT
gh release download v$version -R hirargb/edit-cli -D $new -p $pack -p $pack.sha256 || stop "there is no release v$version"
(cd $new && shasum -a 256 --check --quiet $pack.sha256) || stop "the pack does not fit its checksum"
mkdir -p Formula
formula "https://github.com/hirargb/edit-cli/releases/download/v$version/$pack" $(sum $new/$pack) > Formula/edit-cli.rb
print "Formula/edit-cli.rb installs $version now. Merge it to main."
