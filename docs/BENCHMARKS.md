# Benchmarks

`python3 -I tests/compare.py out/edit` makes this table. It needs about three minutes, and `--quick` gives a rough one in less than one.

Measured on 30 Dec 2026 with `edit` 0.3.0, vim 9.1, pico 5.09 and the `mg` of macOS 26.2, on an Apple M1.

| | colours | start, middle | start, best | key to letter | memory | a line of scroll, processor | bytes | 200 MB: first text | to the last line | memory |
|---|---|---|---|---|---|---|---|---|---|---|
| edit -t | yes | 12.8 ms | 6.5 ms | 0.15 ms | 8 MB | 0.08 ms | 99 | 127 ms | 0.6 ms | 203 MB |
| vim, colours on | yes | 43.1 ms | 23.4 ms | 0.30 ms | 9 MB | 0.34 ms | 124 | 421 ms | 0.5 ms | 221 MB |
| vim | no | 26.8 ms | 15.4 ms | 0.48 ms | 8 MB | 0.36 ms | 98 | 414 ms | 0.9 ms | 220 MB |
| nano (pico) | no | 11.0 ms | 6.8 ms | 0.12 ms | 4 MB | 0.05 ms | 25 | 7,190 ms | 0.7 ms | 315 MB |
| mg | no | 8.9 ms | 3.4 ms | 0.15 ms | 2 MB | 0.04 ms | 71 | 4,276 ms | 0.2 ms | 200 MB |

## How

- Each editor runs in a pseudo-terminal of 120 by 40, with an empty home folder, so nobody's settings count.
- The runs take turns. Other work on the computer meets all editors alike.
- **Start** is the time from the launch to the first line of a 3,001 line Python file, 20 times.
- **Key to letter** is the time from a key to its letter on the way to the terminal, 36 keys, 3 times.
- **Scroll** is the processor time for one press of the down key at the foot of the screen, over 1,000 lines, 3 times. The test rebuilds the screen and stops if an editor did not move.
- **200 MB** is a log with 2,780,002 lines, 3 times.
- The numbers are middle values. Memory is what `ps` calls resident size.

## What to keep in mind

- The Mac had other work to do. Two runs of the whole table differed by up to a factor of three in the smallest numbers, such as the scroll of `edit -t` (0.08 and 0.22 ms). The order of the editors in the 200 MB column was the same in each.
- `pico` jumps half a screen when the cursor leaves it, so most of its scroll steps draw almost nothing.
- `pico` and `mg` have no colours, and vim has far more functions than any of the others.
- `micro` is a close relative of `edit -t` and is in the script, but it was not installed here.
- Only `edit -t` takes part. The window version has no small counterpart that a script can measure without taking over the screen.

## The window

`python3 -I tests/window_speed.py out/edit`, three starts each:

| | small file | 200 MB log |
|---|---|---|
| Launch to the window | 158 to 318 ms | 221 to 308 ms |
| Key to frame, middle | 16.2 ms | 15.5 ms |
| Memory | 67 to 77 MB | 272 MB |

The screen shows 60 frames in a second, so a key cannot be on it much sooner than after 16 ms.
