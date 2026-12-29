#!/usr/bin/env python3
"""Measures a start as a person has it, `edit FILE`, with a 200 MB file: the time until the command
gives the terminal back, and until the window has drawn. Programs take turns, so a busy Mac is fair to all.

    python3 -I tests/start_speed.py <program> [more programs]"""
import os, shutil, statistics as st, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); D = tempfile.mkdtemp(prefix="edit-start-")
subprocess.run(["clang", "-fobjc-arc", "-dynamiclib", "-framework", "AppKit", "-framework", "QuartzCore", "-framework", "Metal", HERE + "/hands.m", "-o", D + "/hands.dylib"], check=True, stderr=subprocess.DEVNULL)
big = D + "/big.log"; part = "".join(f"2026-12-29 02:{i%60:02d}:11 INFO worker {i} did some job in {i*7%991} ms and went on\n" for i in range(20000))
with open(big, "w") as f:
    for _ in range(200_000_000 // len(part) + 1): f.write(part)
got = {p: ([], []) for p in sys.argv[1:]}
for turn in range(5):
    for p in got:
        # The first step is played 250 ms after the window is there; it leaves a picture as its mark.
        png = f"{D}/{turn}.png"; steps = D + "/steps"; open(steps, "w").write(f"shot {png}\nkey 0 c w\n")
        env = {**os.environ, "DYLD_INSERT_LIBRARIES": D + "/hands.dylib", "EDIT_HANDS": "/dev/null", "EDIT_HANDS_INSIDE": steps}
        a = time.time(); subprocess.run([os.path.abspath(p), big], env=env); b = time.time()
        while not os.path.exists(png) and time.time() - a < 12: time.sleep(0.002)
        got[p][0].append((b - a) * 1000); got[p][1].append((time.time() - a) * 1000 - 250)
        time.sleep(0.4); os.path.exists(png) and os.remove(png)
for p, (x, y) in got.items(): print(f"{p}: command back after {st.median(x):.0f} ms, window after {st.median(y):.0f} ms (middle of 5; best {min(x):.0f} and {min(y):.0f})")
shutil.rmtree(D)
