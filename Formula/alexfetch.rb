class Alexfetch < Formula
  desc "System summary with an animated Unicode sculpture for zsh"
  homepage "https://github.com/alekssmir044/homebrew-tap"
  # Ship the small macOS bundle with the tap. Private installs only need Git
  # access to this repository, with no second token for a release download.
  url "file://#{File.dirname(__dir__)}/Packages/alexfetch-1.0.0-rc.1_1-macos-arm64.tar.gz"
  version "1.0.0-rc.1"
  sha256 "b82195f9984a8682b39d4dbf62c0392fe2853dd1fe7064d0c2f38de95aa65db0"
  # The MIT grant excludes the artwork and its implementation.
  license all_of: ["MIT", :cannot_represent]
  revision 1

  depends_on arch: :arm64
  depends_on :macos
  depends_on "fastfetch"

  on_macos do
    depends_on macos: :ventura
  end

  def install
    libexec.install "runtime/stage5", "runtime/stage6"
    bin.write_exec_script libexec/"stage5/alexfetch"
    prefix.install "LICENSE", "FIGURE-LICENSE.md"

    # Let the user opt in to line editor integration without editing their
    # profile here. Zsh resolves these symlinks before looking for the binary.
    (share/"alexfetch").install_symlink libexec/"stage5/alexfetch.zsh" => "init.zsh",
                                       libexec/"stage6/autostart.zsh" => "autostart.zsh"
  end

  def caveats
    <<~EOS
      Run alexfetch for a static report.
      For animation in your current zsh session, run:
        source "#{opt_share}/alexfetch/init.zsh"

      To start automatically in new zsh tabs, add this line to ~/.zshrc:
        if [[ -r "#{opt_share}/alexfetch/autostart.zsh" ]]; then source "#{opt_share}/alexfetch/autostart.zsh"; fi

      The first Enter stops the animation. No shell profiles were changed.
    EOS
  end

  test do
    assert_equal "alexfetch #{version}", shell_output("#{bin}/alexfetch --version").strip
    (testpath/"probe.jsonc").write %q({"modules":[{"type":"custom","format":"alexfetch-ready"}]})
    assert_equal "alexfetch-ready", shell_output("#{bin}/alexfetch --config probe.jsonc").strip
    assert_predicate share/"alexfetch/init.zsh", :readable?
    assert_predicate share/"alexfetch/autostart.zsh", :readable?
    assert_predicate prefix/"FIGURE-LICENSE.md", :file?
  end
end
