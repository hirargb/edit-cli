class EditCli < Formula
  desc "Small, fast text editor with a window and a terminal mode"
  homepage "https://github.com/hirargb/edit-cli"
  url "https://github.com/hirargb/edit-cli/releases/download/v0.4.0/edit-0.4.0-macos-arm64.tar.gz"
  version "0.4.0"
  sha256 "35c869f6ad95ae4a18235069634a60ed1cf6b6e60dc1a783e9e1ea013c7b5d3b"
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
