"""Verify editor integration using a real zsh and a disposable home directory."""
import os
from pathlib import Path
import pty
import re
import select
import signal
import sys
import tempfile
import termios
import time

share = Path(sys.argv[1]) / "share/alexfetch"
ready = b"\x1b[?2004h"
accept = b"\x1b[?2004l"
probe = b"af-homebrew-test"


def read(fd, seconds=5, until=None):
    data = bytearray()
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if not select.select([fd], [], [], max(0, end - time.monotonic()))[0]:
            break
        chunk = os.read(fd, 65536)
        if not chunk:
            break
        data.extend(chunk)
        if until and until in data:
            return bytes(data)
    if until:
        raise AssertionError(f"Timeout waiting for {until!r}, got {len(data)} bytes")
    return bytes(data)


def check(home, mode):
    startup = mode == "autostart"
    profile = home / ".zshrc"
    profile.write_text(f'unset HISTFILE\nPROMPT="tap> "\nsource "{share / (mode + ".zsh")}"\n')
    env = dict(HOME=str(home), ZDOTDIR=str(home), XDG_CONFIG_HOME=str(home / ".config"),
               SHELL="/bin/zsh", SHELL_SESSIONS_DISABLE="1", TERM="xterm-256color",
               PATH=os.environ["PATH"], LANG="en_US.UTF-8", TERM_PROGRAM="Apple_Terminal")
    pid, fd = pty.fork()
    if pid == 0:
        termios.tcsetwinsize(0, (34, 120))
        os.chdir("/")
        os.execve("/bin/zsh", ["zsh", "-i"], env)
    try:
        boot = read(fd, until=ready)
        assert boot.count(probe) == int(startup), f"Unexpected startup for {mode}"
        if startup:
            assert b"\x1b7" in read(fd, .5), "No automatic animation"
            os.write(fd, b'source "$ZDOTDIR/.zshrc"\r')
            assert probe not in read(fd, until=ready), "Duplicate report"
        os.write(fd, b"alexfetch\r")
        assert read(fd, until=ready).count(probe) == 1, "Manual launch failed"
        os.write(fd, "print Привет".encode())
        frames = read(fd, .6)
        # A Terminal.app update may use multiple short cursor round trips.
        trips = re.findall(rb"\x1b7.*?\x1b8", frames, re.DOTALL)
        assert frames.count(b"\r\x1b8") > 1 and trips, "No animation during input"
        assert max(map(len, trips)) <= 512, "Cursor left the prompt for a large update"
        assert b"\x1b[?25" not in frames, "Cursor visibility changed"
        os.write(fd, b"\r")
        output = read(fd, until=ready).split(accept, 1)[1]
        assert "\r\nПривет\r\n".encode() in output, "Typed text lost"
        assert b"\x1b7" not in output + read(fd, .35), "Animation continued after Enter"
        print(f"{mode}: startup, manual invocation, motion, typing and Enter OK", flush=True)
    finally:
        os.close(fd)
        for _ in range(50):
            if os.waitpid(pid, os.WNOHANG)[0]:
                break
            time.sleep(.02)
        else:
            os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
            raise AssertionError("zsh did not stop")


with tempfile.TemporaryDirectory() as folder:
    home = Path(folder)
    config = home / ".config/fastfetch"
    config.mkdir(parents=True)
    (config / "config.jsonc").write_text('{"modules":[{"type":"custom","format":"af-homebrew-test"},"kernel"]}')
    check(home, "init")
    check(home, "autostart")
