class EditCli < Formula
  desc "Small, fast text editor for the terminal, with a window on macOS"
  homepage "https://github.com/hirargb/edit-cli"
  version "0.5.0"
  license "MIT"

  on_macos do
    depends_on arch: :arm64
    depends_on macos: :sequoia
    url "https://github.com/hirargb/edit-cli/releases/download/v0.5.0/edit-0.5.0-macos-arm64.tar.gz"
    sha256 "2f0e74fee980b4f17c0be205be6e55fb5d04e402a3d6bf13127aba53a07b78d6"
  end

  on_linux do
    on_intel do
      url "https://github.com/hirargb/edit-cli/releases/download/v0.5.0/edit-0.5.0-linux-x64.tar.gz"
      sha256 "e07e929c696e4b4425bff86b28e2e59794ce3a17354f8f0fbbdd3a717dc27f0a"
    end
    on_arm do
      url "https://github.com/hirargb/edit-cli/releases/download/v0.5.0/edit-0.5.0-linux-arm64.tar.gz"
      sha256 "1621a7910ab84eec9300e8901e142870b9224a34fad935f1302526ee509917e9"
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
