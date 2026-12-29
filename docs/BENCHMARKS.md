# Benchmarks

Version 0.4.0, 30 December 2026, on an Apple M1 with macOS 26.2, against vim 9.1, pico 5.09 and the `mg` that ships with macOS.

**In short:** `edit -t` starts faster than the others and opens big files much faster. pico and mg use less CPU per keystroke and per scrolled line, and mg uses less memory on small files.

The Mac was busy with other work. Every editor took turns, so the load hit them all alike, but treat small differences as noise.

## Terminal

`python3 -I tests/compare.py out/edit` makes this table in about 3 minutes. Add `--quick` for a rough one in under a minute.

| | Colors | Start, median | Start, best | Typed letter | Memory | CPU per scrolled line | Bytes per line | 200 MB: first text | Jump to the end | Memory |
|---|---|---|---|---|---|---|---|---|---|---|
| edit -t | yes | 6.6 ms | 3.7 ms | 0.28 ms | 3 MB | 0.23 ms | 99 | 88 ms | 0.6 ms | 199 MB |
| vim, colors on | yes | 51.7 ms | 31.3 ms | 0.67 ms | 9 MB | 0.57 ms | 124 | 810 ms | 1.2 ms | 221 MB |
| vim | no | 32.4 ms | 17.8 ms | 0.60 ms | 8 MB | 0.50 ms | 98 | 583 ms | 1.0 ms | 220 MB |
| nano (pico) | no | 16.1 ms | 9.4 ms | 0.16 ms | 4 MB | 0.05 ms | 25 | 10,605 ms | 1.2 ms | 554 MB |
| mg | no | 9.6 ms | 4.6 ms | 0.13 ms | 2 MB | 0.05 ms | 71 | 5,844 ms | 0.3 ms | 301 MB |

The small file is Python with 3,001 lines. The big one is a log with 2,780,002 lines.

## 1,000,000 lines

`python3 -I tests/compare.py out/edit --million` uses a text of 68 MB. Median of 3 runs.

| | First text | Find a word in line 900,000 | Jump to the end | Memory |
|---|---|---|---|---|
| edit -t | 31 ms | 67 ms | 0.7 ms | 70 MB |
| vim, colors on | 225 ms | 380 ms | 0.8 ms | 81 MB |
| vim | 208 ms | 380 ms | 0.7 ms | 80 MB |
| nano (pico) | 3,617 ms | 260 ms | 1.3 ms | 377 MB |
| mg | 2,019 ms | 283 ms | 0.3 ms | 109 MB |

## A CSV file with 1,000,000 rows

`python3 -I tests/table_speed.py out/edit` uses 53 MB with five columns, and times each step from the keystroke to the rows on screen. The other editors have no tables, so there's nothing to compare with.

| | Quiet Mac | Busy Mac |
|---|---|---|
| Open | 30 ms | 55 ms |
| Sort by numbers | 98 ms | 178 ms |
| Sort by text | 84 ms | 182 ms |
| Back to file order | 3 ms | 4 ms |
| Filter by one letter | 7 ms | 12 ms |
| Filter by a word | 13 ms | 15 ms |
| Memory at the end | 307 MB | 313 MB |

## The window

`python3 -I tests/window_speed.py out/edit`, three starts each.

| | Small file | 200 MB log |
|---|---|---|
| Command to window | 158 to 318 ms | 221 to 308 ms |
| Keystroke to frame, median | 16.2 ms | 15.5 ms |
| Memory | 67 to 77 MB | 272 MB |

A screen shows 60 frames per second, so a keystroke can't appear much sooner than after 16 ms.

## Scrolling in the window

`python3 -I tests/scroll_speed.py out/edit` turns the wheel 150 times in each of three windows.

| | Wheel to frame, median | 95th percentile | CPU per turn |
|---|---|---|---|
| Code, 100,000 lines | 15.6 ms | 20.0 ms | 3.5 ms |
| Table, 1,000,000 rows, sorted | 15.3 ms | 19.0 ms | 3.0 ms |
| Markdown preview, 260,000 lines | 15.4 ms | 20.1 ms | 2.7 ms |

macOS slows covered windows down to about one frame per second at times. That hit around 10 of every 150 turns, and the script counts them separately.

## How it's measured

- Each editor runs in a pseudo-terminal of 120 by 40 with an empty home folder, so nobody's settings count.
- **Start** is the time from launch to the first line on screen, 20 runs.
- **Typed letter** is the time from the keystroke to the letter on its way to the terminal, 36 keys, 3 runs.
- **Scrolling** is CPU time per press of the down key over 1,000 lines, 3 runs. The script checks that the editor really moved.
- **Memory** is resident memory as `ps` reports it.

## What to keep in mind

- Two full runs differed by up to 3x in the smallest numbers. Scrolling one line in `edit -t` took 0.08 ms in one and 0.22 ms in the other.
- `edit` reads and searches files over 1 MB on all cores. The others use one.
- pico jumps half a screen when the cursor leaves it, so most of its scroll steps draw almost nothing.
- pico and mg don't color code, and vim does far more than any of the others.
- The script knows `micro` too, but it wasn't installed on this Mac.
