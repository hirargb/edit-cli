#!/usr/bin/env python3
"""A CSV file with 1,000,000 rows in the terminal version: python3 -I tests/table_speed.py out/edit
Times from the key until the screen shows what it must, three times each."""
import codecs, fcntl, os, pty, select, signal, struct, subprocess, sys, tempfile, termios, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from term import Term

EDIT = os.path.abspath(sys.argv[1]); ROWS = 1_000_000
here = tempfile.TemporaryDirectory(prefix="edit-table-"); path = os.path.join(here.name, "a.csv")
amount = lambda i: i * 7919 % 1_000_003
with open(path, "w") as f:
    f.write("id,name,city,amount,note\n")
    f.writelines(f"{i},Person {i * 31 % 9973},Town {i % 977},{amount(i)},row {i} of many\n" for i in range(1, ROWS + 1))
least = min(range(1, ROWS + 1), key=amount); most = max(range(1, ROWS + 1), key=amount)

def run():
    pid, fd = pty.fork()
    if pid == 0:
        fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
        os.execve(EDIT, [EDIT, "-t", path], {**os.environ, "TERM": "xterm-256color"})
    began = time.perf_counter(); took = {}
    # The program sends only what differs, so the screen is built again from it.
    t = Term.__new__(Term); letters = codecs.getincrementaldecoder("utf8")()
    t.cols, t.rows, t.x, t.y, t.sgr, t.buf, t.cur = 120, 40, 0, 0, "", "", True
    t.g = [[" "] * 120 for _ in range(40)]; t.st = [[""] * 120 for _ in range(40)]
    def until(mark, since):
        while time.perf_counter() - since < 10:
            if select.select([fd], [], [], 0.5)[0]:
                now = time.perf_counter(); t.feed(letters.decode(os.read(fd, 1 << 16)))
                if mark in t.show(): return (now - since) * 1000
        os.kill(pid, signal.SIGKILL)
        raise SystemExit(f"{mark} did not come:\n{t.show()}")
    def key(name, keys, mark):
        while select.select([fd], [], [], 0.2)[0]: t.feed(letters.decode(os.read(fd, 1 << 16)))
        since = time.perf_counter(); os.write(fd, keys); took[name] = until(mark, since)
    took["open"] = until("row 30 of many", began)
    key("sort by amount", b"\t\t\t\x1bs", f"row {least} of many")
    key("sort the other way", b"\x1bs", f"row {most} of many")
    key("back to the order of the file", b"\x1bs", "In the order")
    key("sort by name", b"\x1b[Z\x1b[Z\x1bs", "Person 1 ")
    key("filter, one letter", b"\x15Z", " 0 of 1,000,000 rows")
    key("filter, whole word", b"\x7ftown 976,", "1,023 of 1,000,000 rows")
    took["memory, MB"] = int(subprocess.run(["ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True).stdout) / 1024
    os.kill(pid, signal.SIGKILL); os.waitpid(pid, 0); os.close(fd)
    return took

runs = [run() for _ in range(3)]
print(f"{ROWS:,} rows, {os.path.getsize(path) / 1e6:.0f} MB, three runs: middle and best")
for name in runs[0]:
    v = sorted(r[name] for r in runs)
    print(f"{name:32} {v[1]:8.0f} {v[0]:8.0f}")
