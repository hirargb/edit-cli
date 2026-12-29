# Benchmarks

`python3 -I tests/compare.py out/edit` makes this table. It needs about three minutes, and `--quick` gives a rough one in less than one.

Measured on 30 Dec 2026 with `edit` 0.4.0, vim 9.1, pico 5.09 and the `mg` of macOS 26.2, on an Apple M1.

| | colours | start, middle | start, best | key to letter | memory | a line of scroll, processor | bytes | 200 MB: first text | to the last line | memory |
|---|---|---|---|---|---|---|---|---|---|---|
| edit -t | yes | 6.6 ms | 3.7 ms | 0.28 ms | 3 MB | 0.23 ms | 99 | 88 ms | 0.6 ms | 199 MB |
| vim, colours on | yes | 51.7 ms | 31.3 ms | 0.67 ms | 9 MB | 0.57 ms | 124 | 810 ms | 1.2 ms | 221 MB |
| vim | no | 32.4 ms | 17.8 ms | 0.60 ms | 8 MB | 0.50 ms | 98 | 583 ms | 1.0 ms | 220 MB |
| nano (pico) | no | 16.1 ms | 9.4 ms | 0.16 ms | 4 MB | 0.05 ms | 25 | 10,605 ms | 1.2 ms | 554 MB |
| mg | no | 9.6 ms | 4.6 ms | 0.13 ms | 2 MB | 0.05 ms | 71 | 5,844 ms | 0.3 ms | 301 MB |

`edit` 0.3.0 started in 12.8 ms in the middle and took 8 MB, in a run of its own on the same day.

## A text of 1,000,000 lines

`python3 -I tests/compare.py out/edit --million`, 68 MB, 3 runs each, middle values.

| | first text | find a word in line 900,000 | to the last line | memory |
|---|---|---|---|---|
| edit -t | 31 ms | 67 ms | 0.7 ms | 70 MB |
| vim, colours on | 225 ms | 380 ms | 0.8 ms | 81 MB |
| vim | 208 ms | 380 ms | 0.7 ms | 80 MB |
| nano (pico) | 3,617 ms | 260 ms | 1.3 ms | 377 MB |
| mg | 2,019 ms | 283 ms | 0.3 ms | 109 MB |

## A table of 1,000,000 rows

`python3 -I tests/table_speed.py out/edit`, a CSV file of 53 MB with five columns, from the key to the sorted or filtered rows on the screen. Two runs of three, one on a quieter Mac and one on a busier one. The other editors show no tables, so there is nothing to compare it with.

| | quieter | busier |
|---|---|---|
| Open | 30 ms | 55 ms |
| Sort by numbers | 98 ms | 178 ms |
| Sort by words | 84 ms | 182 ms |
| Back to the order of the file | 3 ms | 4 ms |
| Filter, the first letter | 7 ms | 12 ms |
| Filter, a whole word | 13 ms | 15 ms |
| Memory after all of that | 307 MB | 313 MB |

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
- `edit` reads and searches files over 1 MB with all cores. The other four use one.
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

`python3 -I tests/scroll_speed.py out/edit` turns the wheel 150 times in three windows side by side:

| | turn to frame, half under | 95 of 100 under | processor time for a turn |
|---|---|---|---|
| Code, 100,000 lines | 15.6 ms | 20.0 ms | 3.5 ms |
| Table, 1,000,000 rows, sorted | 15.3 ms | 19.0 ms | 3.0 ms |
| Preview of Markdown, 260,000 lines | 15.4 ms | 20.1 ms | 2.7 ms |

About 10 turns of each 150 met the slow clock that macOS gives a covered window, once a second. The script counts those apart.
