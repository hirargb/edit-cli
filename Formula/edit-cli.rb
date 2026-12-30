class EditCli < Formula
  desc "Small, fast text editor for the terminal, with a window on macOS"
  homepage "https://github.com/hirargb/edit-cli"
  version "0.5.1"
  license "MIT"

  on_macos do
    depends_on arch: :arm64
    depends_on macos: :sequoia
    url "https://github.com/hirargb/edit-cli/releases/download/v0.5.1/edit-0.5.1-macos-arm64.tar.gz"
    sha256 "a8b3e34409a53fb5f514fe388a10c7f52a7ba2256ca60c1282cadedb2fce26f3"
  end

  on_linux do
    on_intel do
      url "https://github.com/hirargb/edit-cli/releases/download/v0.5.1/edit-0.5.1-linux-x64.tar.gz"
      sha256 "f81665a5e2455ef539b842d09e6a482978863aa151131ead3a3ffabb0f2ac5ec"
    end
    on_arm do
      url "https://github.com/hirargb/edit-cli/releases/download/v0.5.1/edit-0.5.1-linux-arm64.tar.gz"
      sha256 "6625ad06dc8794807c0ab43391cf21c653de9696727d8fd40c31f55b93f5772d"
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
