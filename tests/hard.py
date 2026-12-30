#!/usr/bin/env python3
"""Hard cases in the terminal: odd files, changes by other programs, signals, missing rights, hostile text.

    python3 -I tests/hard.py <program> [part of a name]

Each test has a folder of its own, which is also its home folder. What a test waits for may take a while on a
busy computer, so it waits for the result and never for a fixed time.
"""
import os, random, signal, stat, subprocess, sys, tempfile, shutil, time, fcntl, struct, termios

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from term import Term

PROGRAM = os.path.abspath(sys.argv[1])
ONLY = sys.argv[2] if len(sys.argv) > 2 else ""
ROOT = os.path.realpath(tempfile.mkdtemp(prefix="edit-hard-"))
AS_ROOT = os.geteuid() == 0
TESTS = []
FOCUS = "\x1b[I"
def test(f): TESTS.append(f); return f
def ctrl(c): return bytes([ord(c.upper()) - 64])
def same(got, want): assert got == want, f"got {got[:200]!r}, wanted {want[:200]!r}"

class Case:
    def __init__(self, name): self.dir = os.path.join(ROOT, name); os.mkdir(self.dir); self.open = []
    def path(self, name): return os.path.join(self.dir, name)
    def write(self, name, b):
        with open(self.path(name), "wb") as f: f.write(b)
    def read(self, name):
        with open(self.path(name), "rb") as f: return f.read()
    def files(self): return sorted(os.listdir(self.dir))
    def start(self, *args, cols=80, rows=24, env=None):
        t = Term([PROGRAM, "-t", *args], cols, rows, {"HOME": self.dir, **(env or {})}, self.dir)
        self.open.append(t)
        # The first picture hides the cursor, writes and shows it again.
        self.until(t, lambda: b"\x1b[?25h" in t.raw or b"\x1b[?2026l" in t.raw, "the first picture")
        t.read(0.05); return t
    def until(self, t, cond, what, most=8):
        end = time.time() + most
        while time.time() < end:
            try:
                if cond(): return
            except FileNotFoundError: pass  # not written yet
            t.read(0.02)
            if getattr(t, "dead", False): time.sleep(0.02)
        raise AssertionError(f"waited for {what}\n{t.show()}\n{self.files()}")
    def sees(self, t, text): self.until(t, lambda: text in t.show(), f"{text!r} on the screen")
    def holds(self, t, name, b): self.until(t, lambda: self.read(name) == b, f"{name} with {b[:80]!r}, not {self.read(name)[:80]!r}" if os.path.exists(self.path(name)) else name)
    def leave(self, t, *keys):
        for k in keys or (ctrl("q"),):
            try: t.send(k)
            except OSError: break  # it has left already
        code = t.end(8); self.open.remove(t); return code
    def run(self, *args, **more): return subprocess.run([PROGRAM, "-t", *args], cwd=self.dir, stdin=subprocess.DEVNULL, capture_output=True, timeout=10, env={**os.environ, "HOME": self.dir, **more})
    def close(self):
        for t in self.open:
            try: os.kill(t.pid, signal.SIGKILL); os.waitpid(t.pid, 0)
            except (ProcessLookupError, ChildProcessError): pass

# Files that must come back byte for byte.

KEPT = {
    "empty": b"", "one line end": b"\n", "no line end": b"abc", "blanks at the end": b"a  \t\n\n\n",
    "CRLF": b"a\r\nb\r\n", "CRLF without a last one": b"a\r\nb", "mixed line ends": b"a\r\nb\nc\r\n", "a lone CR": b"a\rb\n",
    "a byte order mark": b"\xef\xbb\xbfa\n", "a byte order mark and CRLF": b"\xef\xbb\xbfa\r\nb\r\n", "only a byte order mark": b"\xef\xbb\xbf",
    "control signs": b"a\x01\x02\x1b[31m\x7f\n", "other scripts": "नमस्ते 日本 👨‍👩‍👧 e\u0301 שלום\n".encode(),
    "a line of 2 MB": b"ab " * 700_000 + b"\n", "100,000 empty lines": b"\n" * 100_000, "line signs of Unicode": "a\u2028b\u0085c\n".encode(),
}

@test
def every_file_comes_back_byte_for_byte(c):
    for i, (what, b) in enumerate(KEPT.items()):
        name = f"{i}.txt"; c.write(name, b); t = c.start(name)
        t.send("x").send(ctrl("s"))
        mark = b"\xef\xbb\xbf" if b.startswith(b"\xef\xbb\xbf") else b""
        try: c.holds(t, name, mark + b"x" + b[len(mark):])
        except AssertionError as e: raise AssertionError(f"{what}: {str(e)[:300]}")
        # Undo and one more save give the first file back.
        t.send(ctrl("z")).send(ctrl("s")); c.holds(t, name, b)
        same(str(c.leave(t)), "0")

# A change by another program.

def read_again(c, first, second):
    """Another program writes the file, `edit` reads it again, and the person adds a letter and saves."""
    c.write("a.txt", first); t = c.start("a.txt"); time.sleep(0.02)
    c.write("a.txt", second); t.send(FOCUS); c.sees(t, "Read again")
    t.send("X").send(ctrl("s")); c.until(t, lambda: b"X" in c.read("a.txt"), "the save")
    got = c.read("a.txt"); c.leave(t); return got

@test
def a_file_read_again_keeps_its_own_line_ends(c):
    same(read_again(c, b"one\r\n", b"two\nthree\n"), b"Xtwo\nthree\n")
    same(read_again(c, b"one\n", b"two\r\nthree\r\n"), b"Xtwo\r\nthree\r\n")
    same(read_again(c, b"one\n", b"two\r\nthree\n"), b"Xtwo\r\nthree\n")

@test
def a_file_read_again_keeps_its_own_byte_order_mark(c):
    m = b"\xef\xbb\xbf"
    same(read_again(c, m + b"one\n", m + b"two\n"), m + b"Xtwo\n")
    same(read_again(c, m + b"one\n", b"two\n"), b"Xtwo\n")
    same(read_again(c, b"one\n", m + b"two\n"), m + b"Xtwo\n")

@test
def a_file_that_became_an_old_encoding_asks_for_a_name(c):
    c.write("a.txt", b"one\n"); t = c.start("a.txt"); time.sleep(0.02)
    c.write("a.txt", "café\n".encode("cp1252")); t.send(FOCUS); c.sees(t, "café")
    t.send("X").send(ctrl("s")); c.sees(t, "Save as")
    same(c.read("a.txt"), "café\n".encode("cp1252"))

@test
def a_file_that_became_no_text_is_not_overwritten(c):
    c.write("a.txt", b"one\n"); t = c.start("a.txt"); time.sleep(0.02)
    c.write("a.txt", b"ab\0cd"); t.send(FOCUS).send("X").send(ctrl("s")); c.sees(t, "changed on the disk")
    same(c.read("a.txt"), b"ab\0cd"); t.send("n"); c.leave(t, ctrl("q"), "y"); same(c.read("a.txt"), b"ab\0cd")

@test
def a_file_that_is_gone_is_told_and_written_again(c):
    c.write("a.txt", b"one\n"); t = c.start("a.txt"); os.remove(c.path("a.txt"))
    t.send(FOCUS); c.sees(t, "gone from the disk"); t.send("X").send(ctrl("s")); c.holds(t, "a.txt", b"Xone\n"); c.leave(t)

@test
def a_file_that_appears_meanwhile_is_not_overwritten(c):
    t = c.start("new.txt"); c.write("new.txt", b"by another\n"); t.send("mine").send(ctrl("s"))
    c.sees(t, "exists already"); same(c.read("new.txt"), b"by another\n"); t.send("n"); c.leave(t, ctrl("q"), "y")
    same(c.read("new.txt"), b"by another\n")

@test
def text_that_is_back_to_what_was_saved_needs_no_question(c):
    c.write("a.txt", b"one\n"); t = c.start("a.txt"); t.send("ab").send(ctrl("z")); same(str(c.leave(t)), "0")
    t = c.start("a.txt"); t.send("ab").send(ctrl("s")).send("c").send(ctrl("z")); same(str(c.leave(t)), "0"); same(c.read("a.txt"), b"abone\n")
    # What was saved is taken back, so the text and the file differ.
    t = c.start("a.txt"); t.send("x").send(ctrl("s")).send(ctrl("z")).send(ctrl("q")); c.sees(t, "Not saved"); c.leave(t, "y")

# Signals.

def after(c, t, sig):
    os.kill(t.pid, sig); code = t.end(8); c.open.remove(t); return code

@test
def text_is_kept_when_the_program_is_told_to_end(c):
    for sig in (signal.SIGTERM, signal.SIGHUP):
        name = sig.name + ".txt"; c.write(name, b"one\n"); t = c.start(name); t.send("lost? ")
        code = after(c, t, sig); assert code != 0, code
        same(c.read(name), b"one\n"); same(c.read(name + ".unsaved"), b"lost? one\n")
        assert b"\x1b[?1049l" in t.raw, "the terminal is not as it was before"

@test
def a_large_text_is_kept_too(c):
    # Many threads have read this one, and a signal may reach any of them.
    b = b"words of a line\n" * 1_500_000
    for name, end in (("a.txt", lambda t: os.kill(t.pid, signal.SIGTERM)), ("b.txt", lambda t: os.close(t.fd))):
        c.write(name, b); t = c.start(name); c.sees(t, "words of a line"); t.send("X"); end(t)
        until = time.time() + 8; kept = c.path(name + ".unsaved")
        while time.time() < until and not (os.path.exists(kept) and os.path.getsize(kept) == len(b) + 1): time.sleep(0.02)
        assert os.path.exists(kept), f"{name} is lost"
        same(c.read(name + ".unsaved"), b"X" + b); os.waitpid(t.pid, 0); c.open.remove(t)

@test
def no_file_is_left_when_nothing_was_unsaved(c):
    c.write("a.txt", b"one\n"); t = c.start("a.txt"); after(c, t, signal.SIGTERM); same(c.files(), ["a.txt"])

@test
def unsaved_text_goes_home_when_its_folder_refuses_it(c):
    if AS_ROOT: return "root may write anywhere"
    os.mkdir(c.path("shut")); c.write("shut/a.txt", b"one\n"); os.chmod(c.path("shut"), 0o555)
    try:
        t = c.start("shut/a.txt"); t.send("X").send(ctrl("s")); c.sees(t, "Not saved: you may not write there")
        after(c, t, signal.SIGTERM); same(c.read("edit-unsaved.txt"), b"Xone\n"); same(c.read("shut/a.txt"), b"one\n")
    finally: os.chmod(c.path("shut"), 0o755)

# Rights and things that are no plain files.

@test
def a_file_that_may_only_be_read_is_not_overwritten(c):
    if AS_ROOT: return "root may write anywhere"
    c.write("a.txt", b"one\n"); os.chmod(c.path("a.txt"), 0o444)
    t = c.start("a.txt"); t.send("X").send(ctrl("s")); c.sees(t, "Not saved: the file is read-only")
    same(c.read("a.txt"), b"one\n"); same(c.files(), ["a.txt"])
    t.send(ctrl("o")).send(ctrl("a")).send("b.txt\r"); c.holds(t, "b.txt", b"Xone\n"); same(str(c.leave(t)), "0")

@test
def what_cannot_be_read_is_refused_with_a_reason(c):
    os.mkfifo(c.path("pipe")); os.symlink("round", c.path("round")); os.mkdir(c.path("dir")); c.write("zero.txt", b"a\0")
    cases = [("pipe", b"not a plain file"), ("/dev/null", b"not a plain file"), ("round", b""), ("dir", b"a folder"), ("zero.txt", b"not a text file")]
    if not AS_ROOT: c.write("shut.txt", b"x"); os.chmod(c.path("shut.txt"), 0); cases.append(("shut.txt", b"you may not read"))
    for name, why in cases:
        r = c.run(name); assert r.returncode == 1 and why in r.stderr and r.stderr.count(b"\n") == 1, (name, r)

@test
def without_a_terminal_it_says_so(c):
    c.write("a.txt", b"one\n"); r = c.run("a.txt"); assert r.returncode == 1 and b"needs a terminal" in r.stderr, r
    same(c.read("a.txt"), b"one\n")

@test
def a_link_to_a_file_that_is_not_there_yet_stays_a_link(c):
    os.symlink("real.txt", c.path("link")); t = c.start("link"); t.send("hi").send(ctrl("s")); c.holds(t, "real.txt", b"hi")
    assert os.path.islink(c.path("link")); c.leave(t)

@test
def a_save_onto_a_folder_fails_and_keeps_the_text(c):
    os.mkdir(c.path("dir")); t = c.start(); t.send("hi").send(ctrl("s")).send("dir\r")
    c.until(t, lambda: "Not saved" in t.show() or "exists already" in t.show(), "a refusal")
    if "exists already" in t.show(): t.send("y"); c.sees(t, "Not saved")
    assert os.path.isdir(c.path("dir")) and os.listdir(c.path("dir")) == []; assert "hi" in t.show()

@test
def rights_and_names_of_files_are_kept(c):
    for name, mode in (("a b.txt", 0o600), ("日本 é.txt", 0o755), ("+12", 0o640), ("it's $HOME `x`.txt", 0o664)):
        c.write(name, b"one\n"); os.chmod(c.path(name), mode); t = c.start("--", name); t.send("X").send(ctrl("s")); c.holds(t, name, b"Xone\n")
        same(oct(stat.S_IMODE(os.stat(c.path(name)).st_mode)), oct(mode)); c.leave(t)

@test
def a_name_from_the_home_folder(c):
    t = c.start(); t.send("hi").send(ctrl("s")).send("~/in home.txt\r"); c.holds(t, "in home.txt", b"hi"); c.leave(t)

# Text that tries to give orders to the terminal.

EVIL = "\x1b]0;EVIL\x07\x1b[2J\x9b31m"

@test
def signs_in_a_file_never_reach_the_terminal_as_orders(c):
    c.write("a.txt", f"A{EVIL}B\n".encode()); t = c.start("a.txt"); c.sees(t, "EVIL")
    t.send(ctrl("a")).send(ctrl("f")).send("evil").send("\x1b").send(ctrl("r")).send(f"\x1b[200~{EVIL}\x1b[201~").send("\r")
    assert b"\x1b]0;" not in t.raw and b"\x1b[2J" not in t.raw[200:] and b"\xc2\x9b" not in t.raw, t.raw[-300:]

@test
def signs_in_a_name_never_reach_the_terminal_as_orders(c):
    name = "a\x1b]0;EVIL\x07b.txt"; c.write(name, b"one\n"); t = c.start(name); t.send("X").send(ctrl("s")).send(ctrl("q"))
    assert b"\x1b]0;" not in t.raw, t.raw[-300:]
    for a in (name + "/x", "--" + EVIL, "/no/" + EVIL):
        r = c.run(a); assert r.returncode in (1, 2) and b"EVIL" in r.stderr and b"\x1b" not in r.stderr and b"\x07" not in r.stderr and b"\x9b" not in r.stderr, r

@test
def a_paste_never_runs_as_keys(c):
    # Ctrl Q, Ctrl S and Return inside a paste are text.
    c.write("a.txt", b""); t = c.start("a.txt"); t.send("\x1b[200~a\x11\x13\rb\0c\x1b[201~").send(ctrl("s"))
    c.holds(t, "a.txt", b"a\x11\x13\nbc"); c.leave(t)

# The terminal itself.

@test
def every_size_of_a_terminal_works(c):
    c.write("a.csv", b"name,n\n" + b"abc,1\n" * 50); c.write("a.md", ("# Title 日本\n\n" + "word " * 60 + "\n").encode() * 9)
    for name in ("a.csv", "a.md"):
        for cols, rows in ((1, 1), (2, 2), (3, 50), (7, 3), (24, 4), (300, 90)):
            t = c.start(name, cols=cols, rows=rows)
            for k in ("\x1b[6~", "\x1b[F", "a", ctrl("f"), "b", "\x1b", ctrl("e"), ctrl("t"), "\x1bOP", "\x1b", "\x1b[1;5F", ctrl("z"), "\x1b[1;5H"): t.send(k, 0.02)
            same(str(c.leave(t, ctrl("q"), "y")), "0")

@test
def a_terminal_that_shrinks_and_grows_in_each_mode(c):
    c.write("a.txt", b"some words in a line\n" * 200); t = c.start("a.txt"); t.send("\x1b[1;5F")
    for k in ("", ctrl("f"), ctrl("r"), ctrl("l"), "\x1bOP"):
        t.send(k or "x")
        for rows, cols in ((2, 3), (60, 200), (1, 1), (24, 80)):
            t.rows, t.cols = rows, cols; t.g = [[" "] * cols for _ in range(rows)]; t.st = [[""] * cols for _ in range(rows)]; t.x = t.y = 0
            fcntl.ioctl(t.fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0)); os.kill(t.pid, signal.SIGWINCH); t.read(0.05)
        t.send("\x1b", 0.1)
    c.sees(t, "a.txt"); same(str(c.leave(t, ctrl("q"), "y")), "0")

@test
def old_terminals_work(c):
    for term in ("dumb", "vt100", "xterm", "screen", ""):
        c.write("a.txt", b"one\n"); t = c.start("a.txt", env={"TERM": term, "COLORTERM": "", "NO_COLOR": "1"}); t.send("X").send(ctrl("s")); c.holds(t, "a.txt", b"Xone\n"); same(str(c.leave(t)), "0")

@test
def any_bytes_from_the_terminal_do_no_harm(c):
    for seed in range(6):
        r = random.Random(seed); c.write("a.rs", b"fn x() { \"a\" }\n" * 30); t = c.start("a.rs", cols=50, rows=12)
        for _ in range(60):
            part = bytes(r.choice(b"\x1b[;<0123456789ABCDHFMmuIO~?R\xe6\x97\xa5\xff\x00\t\r {}\"xyz") for _ in range(r.randint(1, 60)))
            t.send(part, 0.0)
        t.read(0.1); assert os.waitpid(t.pid, os.WNOHANG) == (0, 0), f"seed {seed}: the program has ended"
        os.kill(t.pid, signal.SIGKILL); os.waitpid(t.pid, 0); c.open.remove(t)

@test
def a_million_lines_open_change_and_save(c):
    b = b"".join(b"line %d\n" % i for i in range(1_000_000)); c.write("big.txt", b); t = c.start("big.txt", "+500000"); c.sees(t, "line 499999")
    t.send("X").send("\x1b[1;5F").send("end").send(ctrl("s")); c.until(t, lambda: "Saved" in t.show(), "the save", 20)
    same(c.read("big.txt"), b.replace(b"\nline 499999\n", b"\nXline 499999\n") + b"end"); c.leave(t)

bad = 0; todo = [f for f in TESTS if ONLY in f.__name__]
try:
    for f in todo:
        c = Case(f.__name__); began = time.time(); note = why = None
        try: note = f(c)
        except Exception as e: why = f"{type(e).__name__}: {e}"
        finally: c.close()
        bad += why is not None
        print("FAIL" if why else "ok  ", f.__name__.replace("_", " "), f"({time.time() - began:.1f} s)", why or note or "", flush=True)
finally: shutil.rmtree(ROOT)
print(f"{len(todo) - bad} of {len(todo)} hard cases pass"); sys.exit(bad > 0)
