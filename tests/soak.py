#!/usr/bin/env python3
"""Plays 1,000 cycles in live windows and reads memory and processor time every 100 cycles, so that
a leak or a slow growth shows.   python3 -I tests/soak.py <program> [more programs]"""
import os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); D = tempfile.mkdtemp(prefix="edit-soak-"); N = 1000
subprocess.run(["clang", "-fobjc-arc", "-dynamiclib", "-framework", "AppKit", "-framework", "QuartzCore", "-framework", "Metal", HERE + "/hands.m", "-o", D + "/hands.dylib"], check=True, stderr=subprocess.DEVNULL)
TEXT = "".join(f'fn work_{i}(a: u64, b: &str) -> Option<u64> {{ let x = a * {i}; println!("line {{}}", b); Some(x) }} // note {i}\n' for i in range(20000))
CASES = {  # one cycle is two events, and each event draws a frame
    "scroll down and up": lambda i: "wheel 0 120\nwheel 0 -120\n",
    "travel through the file and back": lambda i: "wheel 0 300\nwheel 0 300\n" if i < N // 2 else "wheel 0 -300\nwheel 0 -300\n",
    "redraw, cursor right and left": lambda i: "key 0 - right\nkey 0 - left\n",
    "type a letter and take it back": lambda i: "type a\nkey 0 - back\n",
}
def cpu(pid):
    m, s = subprocess.run(["ps", "-o", "cputime=", "-p", str(pid)], capture_output=True, text=True).stdout.strip().split(":")[-2:]
    return (int(m) * 60 + float(s)) * 1000
def memory(pid):
    n, unit = re.search(r"Footprint: ([\d.]+) (KB|MB|GB)", subprocess.run(["footprint", "-p", str(pid)], capture_output=True, text=True).stdout).groups()
    return float(n) * {"KB": 1 / 1024, "MB": 1, "GB": 1024}[unit]
def play(p, name, steps):
    k = re.sub(r"\W", "", os.path.basename(p) + name); f = f"{D}/{k}.rs"; open(f, "w").write(TEXT); open(f"{D}/{k}", "w").write(steps + "key 0 c w\nwait 100\ntype y\n")
    e = {**os.environ, "DYLD_INSERT_LIBRARIES": D + "/hands.dylib", "EDIT_HANDS": f"{D}/{k}", "EDIT_FRAMES": "1"}
    q = subprocess.Popen([p, "-w", "+100", f], env=e, stdout=subprocess.PIPE, text=True); out = []; frames = 0
    for l in q.stdout:
        if l.startswith("frame"): frames += 1
        elif l.startswith("mark"): out.append((time.time(), cpu(q.pid), memory(q.pid), frames))
    return q.wait(), out
def case(job):
    p, name = job; s = "wait 1500\nmark 0\n"
    for i in range(N): s += CASES[name](i) + (f"mark {i + 1}\n" if (i + 1) % 100 == 0 else "")
    return job, play(p, name, s + "wait 1500\nmark end\nwait 800\n")
def idle(p):  # the cursor blinks for 21 s after the last key; then nothing may wake the program
    return p, play(p, "idle", "wait 1500\ntype a\nwait 500\nmark a\nwait 5000\nmark b\nwait 19000\nmark c\nwait 8000\nmark d\nwait 800\n")
progs = [os.path.abspath(p) for p in sys.argv[1:]]
with ThreadPoolExecutor(20) as pool:
    rest = [pool.submit(idle, p) for p in progs]; done = list(pool.map(case, [(p, n) for n in CASES for p in progs])); rest = [r.result() for r in rest]
for (p, name), (code, m) in done:
    a, b = m[0], m[-2]; n = b[3] - a[3]
    print(f"{name} | {os.path.basename(p)} | exit {code} | {n} frames in {b[0]-a[0]:.0f} s | CPU {(b[1]-a[1])/max(n,1):.2f} ms a frame, {(b[1]-a[1])/(b[0]-a[0])/10:.0f}% of a core")
    print("   MB every 100 cycles: " + " ".join(f"{x[2]:.0f}" for x in m[:-1]) + f", at rest {m[-1][2]:.0f}")
    print("   CPU ms per 100 cycles: " + " ".join(f"{y[1]-x[1]:.0f}" for x, y in zip(m, m[1:-1])))
for p, (code, m) in rest:
    print(f"idle | {os.path.basename(p)} | while the cursor blinks {(m[1][1]-m[0][1])/(m[1][0]-m[0][0])/10:.1f}% of a core, {m[1][3]-m[0][3]} frames in 5 s; after that {(m[3][1]-m[2][1])/(m[3][0]-m[2][0])/10:.2f}%, {m[3][3]-m[2][3]} frames in 8 s; {m[3][2]:.0f} MB")
shutil.rmtree(D)
