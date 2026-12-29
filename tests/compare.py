#!/usr/bin/env python3
"""Compares small terminal editors on the same files: python3 -I tests/compare.py out/edit [--quick] [--million]

With --million it takes only the text of 1,000,000 lines, in less than a minute.

Each editor has its default settings and an empty home folder. The runs take turns, so other work on
the computer meets all of them alike. An editor that is not installed is left out, and named."""
import fcntl, os, pty, re, select, shutil, signal, statistics, struct, subprocess, sys, tempfile, termios, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from term import Term

# How each one is started, goes to the end of the text, gets ready to type, and looks for a word.
EDITORS = {
    "edit -t": ([os.path.abspath(sys.argv[1]), "-t"], b"\x1b[1;5F", b"", b"\x06needle\r"),
    "vim, colours on": (["/usr/bin/vim", "--cmd", "syntax on"], b"G", b"A", b"/needle\r"),
    "vim": (["/usr/bin/vim"], b"G", b"A", b"/needle\r"),
    "nano (pico)": (["/usr/bin/pico"], b"\x17\x16", b"", b"\x17needle\r"),
    "mg": (["/usr/bin/mg"], b"\x1b>", b"", b"\x13needle"),
    "micro": (["micro"], b"\x1b[1;5F", b"", b"\x06needle\r"),
}
LIMIT = 30
ESCAPES = re.compile(rb"\x1b\[[0-9;:?<>=]*[ !\"$%']*[@-~]|\x1b[\]P_^X].*?(?:\x07|\x1b\\)|\x1b[()][0-9A-Za-z]|\x1b[=>78DEHMc]", re.S)

class Run:
    def __init__(self, command, name):
        r, w = os.pipe()
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
            env = {"HOME": HOME, "PATH": os.environ["PATH"], "TERM": "xterm-256color", "LANG": "en_US.UTF-8"}
            os.write(w, struct.pack("d", time.perf_counter()))
            os.execvpe(command[0], [*command, name], env)
        self.began = struct.unpack("d", os.read(r, 8))[0]
        os.close(r); os.close(w)
        self.sent = 0; self.seen = b""; self.all = b""
    def until(self, mark, since):
        """Milliseconds from `since` until `mark` is among the letters on their way to the screen."""
        got = b""; self.seen = b""
        while time.perf_counter() - since < LIMIT:
            if select.select([self.fd], [], [], 0.5)[0]:
                try: more = os.read(self.fd, 1 << 16); got += more
                except OSError: return None
                self.seen = got; self.all += got[-len(more):]
                if mark in ESCAPES.sub(b"", got): return (time.perf_counter() - since) * 1000
        return None
    def quiet(self, seconds=0.15):
        while select.select([self.fd], [], [], seconds)[0]:
            try: more = os.read(self.fd, 1 << 16)
            except OSError: return
            self.sent += len(more); self.seen += more; self.all += more
    def down(self):
        """The down key, as a terminal sends it: in other bytes once the program has asked for that."""
        if not hasattr(self, "arrow"): self.arrow = b"\x1bOB" if b"\x1b[?1h" in self.seen else b"\x1b[B"
        os.write(self.fd, self.arrow)
    def key(self, keys, mark):
        since = time.perf_counter(); os.write(self.fd, keys)
        return self.until(mark, since)
    def screen(self):
        """What stands on the screen after all that the program sent."""
        t = Term.__new__(Term)
        t.cols, t.rows, t.x, t.y, t.sgr, t.buf, t.cur = 120, 40, 0, 0, "", "", True
        t.g = [[" "] * 120 for _ in range(40)]; t.st = [[""] * 120 for _ in range(40)]
        t.feed(self.all.decode("utf8", "ignore"))
        return t.show()
    def ask(self, what): return subprocess.run(["ps", "-o", what + "=", "-p", str(self.pid)], capture_output=True, text=True).stdout.strip()
    def memory(self): return int(self.ask("rss") or 0) / 1024
    def processor(self):
        minutes, seconds = self.ask("cputime").split(":")[-2:]
        return (int(minutes) * 60 + float(seconds)) * 1000
    def end(self):
        os.kill(self.pid, signal.SIGKILL); os.waitpid(self.pid, 0); os.close(self.fd)
        # What a killed editor leaves would make the next one ask about it.
        for left in os.listdir(HERE):
            if left not in ("home", "small.py", "big.log", "million.txt"): os.remove(os.path.join(HERE, left))

def start(e):
    r = Run(EDITORS[e][0], "small.py"); ms = r.until(b"FIRSTLINE", r.began); r.end()
    return ms

def typing(e):
    """The middle time from a key to its letter in a code file, and the memory of the program."""
    r = Run(EDITORS[e][0], "small.py"); r.until(b"FIRSTLINE", r.began); r.quiet()
    if EDITORS[e][2]: os.write(r.fd, EDITORS[e][2])
    else: r.down()
    r.quiet()
    times = []
    for c in b"qzwvkj" * 6: times.append(r.key(bytes([c]), bytes([c]))); r.quiet(0.02)
    m = r.memory(); r.end()
    coloured = re.search(rb"\x1b\[(?:[0-9;]*;)?(?:3[1-7]|9[1-7]|38[;:][0-9;:]+)m", r.all) is not None
    return statistics.median(times[1:]), m, coloured

def scroll(e, n=1000):
    """Processor time and bytes to the terminal for one line of scroll, over `n` lines of code."""
    r = Run(EDITORS[e][0], "small.py"); r.until(b"FIRSTLINE", r.began); r.quiet()
    for _ in range(45): r.down(); r.quiet(0.01)
    r.quiet(); before = r.processor(); r.sent = 0; r.seen = b""
    for _ in range(n): r.down(); select.select([r.fd], [], [], 1); r.quiet(0.002)
    r.quiet(); used = r.processor() - before; sent = r.sent; r.end()
    # Two lines hold one function: the one at the cursor must be on the screen, or nothing scrolled.
    assert f"def f{(n + 44) // 2}(a)" in r.screen(), f"{e} did not scroll:\n{r.screen()}"
    return used / n, sent / n

def big(e):
    """A 200 MB log: the first text, then the way to its last line, and the memory."""
    r = Run(EDITORS[e][0], "big.log"); first = r.until(b"FIRSTLINE", r.began); r.quiet()
    end = r.key(EDITORS[e][1], b"LASTLINE"); m = r.memory(); r.end()
    return first, end, m

def million(e):
    """A text of 1,000,000 lines: the first text, a word in line 900,000, the last line, and the memory."""
    r = Run(EDITORS[e][0], "million.txt"); first = r.until(b"FIRSTLINE", r.began); r.quiet()
    found = r.key(EDITORS[e][3], b"GOAL"); r.quiet(); m = r.memory(); r.end()
    r = Run(EDITORS[e][0], "million.txt"); r.until(b"FIRSTLINE", r.began); r.quiet()
    last = r.key(EDITORS[e][1], b"LASTLINE"); r.end()
    return first, found, last, m

def take_million(here, times):
    with open("million.txt", "w") as f:
        f.write("FIRSTLINE\n")
        for i in range(2, 1_000_000):
            f.write("the needle lies here, GOAL\n" if i == 900_000 else f"line {i} of a long text, with words such as river, stone and {i * 7 % 900}\n")
        f.write("LASTLINE")
    rows = {e: [] for e in here}
    for _ in range(times):
        for e in here: rows[e].append(million(e))
    print(f"| 1,000,000 lines, {os.path.getsize('million.txt') / 1e6:.0f} MB | first text | find a word in line 900,000 | to the last line | memory |")
    print("|" + "---|" * 5)
    for e in here:
        a, b, c, d = middle(rows[e])
        print(f"| {e} | {told(a, 'ms', 0)} | {told(b, 'ms', 0)} | {told(c, 'ms', 1)} | {told(d, 'MB', 0)} |")

def middle(rows): return [None if None in c else statistics.median(c) for c in zip(*rows)]
def told(v, unit, digits=1): return "none in 30 s" if v is None else f"{v:,.{digits}f} {unit}"

HERE = tempfile.mkdtemp(prefix="edit-compare-"); HOME = os.path.join(HERE, "home"); os.mkdir(HOME); os.chdir(HERE)
try:
    with open("small.py", "w") as f:
        f.write("# FIRSTLINE\n" + "".join(f"def f{i}(a):\n    return a + {i}  # note\n" for i in range(1500)))
    here = [e for e in EDITORS if shutil.which(EDITORS[e][0][0])]
    print("left out, not installed:", ", ".join(e for e in EDITORS if e not in here) or "none")
    if "--million" not in sys.argv:
        with open("big.log", "w") as f:
            block = "".join(f"2026-12-29 01:00:{i % 60:02d} INFO worker {i} did its part of the work in {i * 7 % 900} ms\n" for i in range(20000))
            f.write("FIRSTLINE\n")
            while f.tell() < 200_000_000: f.write(block)
            f.write("LASTLINE\n")
    for e in here: start(e)  # The first start of a program reads it from the disk.
    if "--million" in sys.argv: take_million(here, 3); sys.exit()
    starts = {e: [] for e in here}
    for _ in range(20 if "--quick" not in sys.argv else 3):
        for e in here: starts[e].append(start(e))
    keys = {e: [] for e in here}; lines = {e: [] for e in here}; logs = {e: [] for e in here}
    for _ in range(3 if "--quick" not in sys.argv else 1):
        for e in here: keys[e].append(typing(e)); lines[e].append(scroll(e)); logs[e].append(big(e))
    print("| | colours | start, middle | start, best | key to letter | memory | a line of scroll, processor | bytes | 200 MB: first text | to the last line | memory |")
    print("|" + "---|" * 11)
    for e in here:
        k, l, b = middle(keys[e]), middle(lines[e]), middle(logs[e])
        print(f"| {e} | {'yes' if keys[e][0][2] else 'no'} | {told(statistics.median(starts[e]), 'ms')} | {told(min(starts[e]), 'ms')} | {told(k[0], 'ms', 2)} | {told(k[1], 'MB', 0)} | {told(l[0], 'ms', 2)} | {l[1]:.0f}"
              f" | {told(b[0], 'ms', 0)} | {told(b[1], 'ms', 1)} | {told(b[2], 'MB', 0)} |")
finally:
    shutil.rmtree(HERE)
