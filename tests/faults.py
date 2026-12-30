#!/usr/bin/env python3
"""Tests the tests: puts one small fault at a time into a copy of the code and sees whether a code test notices.

    python3 -I tests/faults.py [how many] [seed] [part of a path]

A fault that no test notices is printed with its line: either a test is missing there, or the change
makes no difference. Your files are never touched. Each fault takes a few seconds.
"""
import glob, os, random, re, shutil, signal, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANY = int(sys.argv[1]) if len(sys.argv) > 1 else 40
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1
ONLY = sys.argv[3] if len(sys.argv) > 3 else ""
WORKERS = 3
MOST_TIME, MOST_MB = 60, 2000
# These talk to a real terminal or start programs, so tests/real.py looks after them.
OUTSIDE = {"shell/tty.blood", "shell/main.blood", "shell/draw.blood", "shell/clip.blood", "shell/saving.blood", "shell/file.blood",
           # These draw or speed-test, which tests/window.py looks after.
           "window/host.blood", "window/paint.blood", "window/leaf.blood", "window/grid.blood", "window/chrome.blood", "window/sheet.blood",
           "window/bench.blood", "window/bench_page.blood"}
# The window builds on a Mac only, so its faults are asked for by name: window/ as the part of a path.
PARTS = ["window"] if ONLY.startswith("window") else ["text", "editor", "shell"]
SWAPS = [(r" == ", " != "), (r" != ", " == "), (r" < ", " <= "), (r" <= ", " < "), (r" > ", " >= "), (r" >= ", " > "),
         (r" \+ 1\b", ""), (r" - 1\b", ""), (r" && ", " || "), (r" \|\| ", " && "), (r"\btrue\b", "false"), (r"\bfalse\b", "true"),
         (r"\bif !", "if "), (r"=> a\.\w+\([^()]*\),$", "=> (),"), (r" \+= 1\b", " += 2"), (r"\bmin\(", "max("), (r"\bmax\(", "min(")]
ENV = {**os.environ, "PATH": os.path.expanduser("~/.blood/bin") + ":" + os.environ["PATH"], "BLOOD_TOOLCHAIN_AUTO": "0"}

def places():
    """Every place where a fault can go: the file, the line and the changed line."""
    out = []
    for path in sorted(p for part in PARTS for p in glob.glob(f"{TOP}/{part}/*.blood")):
        name = os.path.relpath(path, TOP)
        if name.endswith("_tests.blood") or name in OUTSIDE or ONLY not in name: continue
        for n, line in enumerate(open(path).read().split("\n")):
            if line.strip().startswith("//") or not line.strip(): continue
            for old, new in SWAPS:
                for m in re.finditer(old, line): out.append((name, n, line[:m.start()] + new + line[m.end():]))
    return out

def size_of(group):
    r = subprocess.run(["ps", "-axo", "pgid=,rss="], capture_output=True, text=True).stdout
    return sum(int(l.split()[1]) for l in r.split("\n") if l.split() and int(l.split()[0]) == group) / 1024

def tests(folder, most=MOST_TIME):
    """Runs the code tests of a copy. Gives `good`, `caught` or `no code`."""
    p = subprocess.Popen(["nice", "-n", "10", "blood", "test", *(f"./{part}" for part in PARTS), "--fail-fast", "--timeout", "10"], cwd=folder,
                         env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
    out = []; reader = threading.Thread(target=lambda: out.append(p.stdout.read())); reader.start()
    until = time.time() + most; over = False
    while p.poll() is None:
        if time.time() > until or size_of(p.pid) > MOST_MB: over = True; os.killpg(p.pid, signal.SIGKILL); break
        time.sleep(0.3)
    p.wait(); reader.join()
    if over: return "caught"
    if p.returncode == 0: return "good"
    return "caught" if "picked=" in out[0] else "no code"

def main():
    root = tempfile.mkdtemp(prefix="edit-faults-")
    try:
        free = []
        for i in range(WORKERS):
            to = os.path.join(root, str(i))
            shutil.copytree(TOP, to, ignore=shutil.ignore_patterns("reference", "out", ".git", "images"))
            free.append(to)
        with ThreadPoolExecutor(WORKERS) as pool: first = list(pool.map(lambda f: tests(f, 300), free))  # All is built here once.
        if first != ["good"] * WORKERS: sys.exit(f"the tests do not pass without a fault: {first}")
        all_places = places(); random.Random(SEED).shuffle(all_places)
        lock = threading.Lock(); caught = []; lived = []
        def one(place):
            name, n, changed = place
            with lock:
                if len(caught) + len(lived) >= MANY: return
                folder = free.pop()
            path = os.path.join(folder, name); was = open(path).read(); lines = was.split("\n"); lines[n] = changed
            open(path, "w").write("\n".join(lines)); got = tests(folder); open(path, "w").write(was)
            with lock:
                free.append(folder)
                if got == "good": lived.append(place); print(f"not noticed  {name}:{n + 1}\n    {changed.strip()}", flush=True)
                elif got == "caught": caught.append(place)
        with ThreadPoolExecutor(WORKERS) as pool: list(pool.map(one, all_places))
        n = len(caught) + len(lived)
        print(f"{len(caught)} of {n} faults noticed ({100 * len(caught) // max(n, 1)}%), of {len(all_places)} possible ones, seed {SEED}")
    finally: shutil.rmtree(root)

main()
