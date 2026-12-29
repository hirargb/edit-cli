#!/usr/bin/env python3
"""Measures how smoothly the window scrolls: python3 -I tests/scroll_speed.py <program>
A long code file, a table of 1,000,000 rows, sorted, and the preview of a long Markdown text. Each one
gets 150 turns of the wheel, all three side by side. Reads the time from the turn to its frame, processor time and memory.
macOS refreshes a covered window once a second at times. Frames that waited for that are counted apart."""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); PROGRAM = os.path.abspath(sys.argv[1]); TURNS = 150
D = tempfile.mkdtemp(prefix="edit-scroll-"); HANDS = D + "/hands.dylib"
subprocess.run(["clang", "-fobjc-arc", "-dynamiclib", "-framework", "AppKit", "-framework", "QuartzCore", "-framework", "Metal",
                HERE + "/hands.m", "-o", HANDS], check=True, stderr=subprocess.DEVNULL)
with open(D + "/code.rs", "w") as f:
    f.writelines(f'fn work_{i}(a: u64) -> u64 {{ let x = a * {i}; say("line {i}"); x }} // note\n' for i in range(100_000))
with open(D + "/table.csv", "w") as f:
    f.write("id,name,city,amount\n"); f.writelines(f"{i},Person {i * 31 % 9973},Town {i % 977},{i * 7919 % 1000003}\n" for i in range(1, 1_000_001))
with open(D + "/page.md", "w") as f:
    f.writelines(f"## Part {i}\n\nSome **strong** words, `code_{i}` and a [link](https://a.b) that go on for a while, so that a row has to end "
                 f"somewhere.\n\n- one\n- two\n\n```rust\nfn f_{i}() -> u64 {{ {i} }}\n```\n\n" for i in range(20_000))

def usage(pid):
    t, rss = subprocess.run(["ps", "-o", "time=,rss=", "-p", str(pid)], capture_output=True, text=True).stdout.split()
    m, s = t.split(":"); return int(m) * 60 + float(s), int(rss) / 1024

def run(job):
    name, first = job
    steps = f"{D}/{name}.steps"
    open(steps, "w").write(f"wait 900\n{first}wait 700\nmark start\n" + "mark t\nwheel 0 45\nwait 24\n" * TURNS + "mark end\nwait 1200\nkey 0 c w\nwait 200\n")
    env = {**os.environ, "DYLD_INSERT_LIBRARIES": HANDS, "EDIT_HANDS": steps, "EDIT_FRAMES": "1"}
    p = subprocess.Popen([PROGRAM, "-w", f"{D}/{name}"], env=env, stdout=subprocess.PIPE, text=True)
    waits, turn, at = [], None, {}
    for l in p.stdout:
        x = l.split()
        if x[0] == "mark" and x[1] in ("start", "end"): at[x[1]] = usage(p.pid)
        elif x[0] == "mark": turn = turn or float(x[2])
        elif x[0] == "frame" and turn: waits.append(float(x[1]) - turn); turn = None
    p.wait(); late = [w for w in waits if 900 < w < 1100]; waits = sorted(w for w in waits if not 900 < w < 1100)
    pick = lambda part: waits[min(len(waits) - 1, int(len(waits) * part))]
    return (f"{name:10} {len(waits):4} frames and {len(late)} on the slow clock, turn to frame: half under {pick(.5):5.1f} ms, 95 of 100 under {pick(.95):5.1f} ms; "
          f"processor {(at['end'][0] - at['start'][0]) * 1000 / TURNS:4.2f} ms a turn, memory {at['end'][1]:.0f} MB")

JOBS = (("code.rs", ""), ("table.csv", "down 260 39\nup 260 39\n"), ("page.md", "key 0 c t\n"))
with ThreadPoolExecutor(3) as pool:
    for told in pool.map(run, JOBS): print(told, flush=True)
shutil.rmtree(D)
