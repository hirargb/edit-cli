# Context of `edit`

Written 29 Dec 2026, when the project moved here from `~/sustain/edit`. It was built in a Claude Code session of the video editor project.

## What the user asked, in their words (all 29 Dec 2026)

1. "build me a tiny edit cli in blood lang which when I call edit it opens an ultra fast text editor, supports, code, json, text, md, csv, doc etc"
2. "yes": to the download of the Blood 0.0.25 compiler, and to building `edit` with it. It covers only that.
3. "save it in bash global or zsh": `edit` must work in every new shell.
4. "how to exit edit editor, also it should be an UI not cli based but UI opens using cli": hence the window, since 0.2.0.
5. "move the edit lightweight context and code in ~/sustain/lightweight-edit/"

6. "make it more fast and edit/draw and render must be efficient" (branch `faster`)

## Decisions

- **A window by default, the terminal with `-t`.** The command starts the window as a process of its own (`--inside`), so the terminal is free at once. `-w` waits until it closes.
- **Leaving:** Cmd W, Cmd Q or the red button; unsaved text brings a question (Save, Do not save, Cancel). In the terminal Ctrl Q.
- **Libraries only from Blood's own repo:** `terminal`, `syntax`, `ui`, `ui.app`, `ui.tokens`. Blood is made by Anomaly (the OpenCode team), MIT, early pre-alpha, so the version is pinned. Ask before a newer compiler is downloaded.
- **DOC, DOCX, RTF, ODT** give their words through macOS `textutil`. A save goes to a new `.txt`, because a save into the document would lose its layout.
- **Saves** write a new file and put it in the place of the old one. If the terminal closes, unsaved text stays in a file beside the original.
- **No native dialogs:** the questions, the find bar and the keys sheet are our own.
- **The command only glances at a file** (its first 64 KB) before it starts the window, so a file is read once. A fault that the window finds later is told in the window, over an empty text without a path.
- **The user's rules:** no emoji, no em or en dashes in text, contrast 4.5:1 at least, no package without asking, tests pass before anything is called done, no push without asking.

## On this Mac

- Program: `~/.local/bin/edit`. Compiler: `~/.blood` (not on PATH; `tools/*.sh` set it). Cache: `~/.cache/blood`.
- `~/.zshrc`, `~/.bash_profile` and `~/.bashrc` have one added line at the end that puts `~/.local/bin` on PATH. `~/.zshrc` also holds sign-in values: never print that file.
- `~/.local/bin/blood-browser` is another program of the user. Leave it alone.

## What we learned about Blood and its window library

- `is` is a keyword; `$$` writes a dollar sign in a string; arguments may not use the place that is lent `mut`; a `const` of another package cannot be a `match` pattern; names are shared by all files of the package, tests included.
- Keys reach only the node with the focus. Text comes through the input method, so `set_ime_cursor` must be active, or no letter arrives.
- A sheet over the content must be a later child of a stack with `overlay: true`, and `blocks_input: false`; otherwise the keys right after it opens are lost.
- The content lies under the title bar: the 28 pt strip at the top is drawn by us.
- By default the system menu takes Cmd W and its message is not in order with the keys after it. `tabbed: true` in the window's kind gives Cmd W to the program as a normal key.
- macOS refreshes a covered window about once a second, so test pictures come from the last drawn frame.
- Every message makes the library run our whole draw, and so does every event on its way in. A move of the pointer is therefore passed on only while a button is down.
- The library puts each painted text on a layer by comparing it with others, so the count of pieces is what a frame of code costs now (0.3 ms). One piece per change of colour is the least.
- `blood bench` counts instructions, which stay the same on a busy Mac; wall times do not. Compare programs in turns, by processor time.
- A sampler that is attached while the window starts stops it in the loader. Attach it after the first frame.
- A live window in a test takes the keyboard from the user. `tests/hands.m` keeps it behind all others and gives it a clipboard of its own.

## State on 29 Dec 2026, version 0.2.0

- Branches: `first-editor` (34b9001, the terminal version) and `window` (the current one). No remote and no `main`.
- Tests on the installed program: 30 code tests, 37 terminal checks, 24 window cases. The two checks of `w.docx` and `w.doc` failed at times on a busy Mac, because they gave the macOS converter only 0.25 s; now they wait for the words, 10 s at most.
- Speed on a busy M1. Window: about 0.4 s for a small file and 0.5 to 0.7 s for 200 MB; a key to its frame about 18 ms; memory about 70 and 260 MB. Terminal: 3 to 5 ms for a small file, about 0.1 s for 200 MB.

## Speed work of 29 Dec 2026 (branch `faster`, installed the same day)

What was slow: `Doc.line` counted line ends from the start of a chunk of 1,024 lines at every call, hundreds of times a frame; the colours read up to 127 lines above the view twice a frame; the command read the whole file and then the window read it again; every move of the pointer drew a frame.

What is kept now: the start of every 16th line of a piece, the state of the colours at the first line that is seen, and the matches of a search until the text or the search changes.

| Instructions, thousands | before | after |
|---|---|---|
| frame of code | 8,303 | 3,047 |
| frame of plain text that wraps | 9,405 | 803 |
| a letter typed and taken back, code | 2,292 | 12 |
| the same in a line of 60,000 bytes | 18,139 | 512 |
| wheel down and up, code | 4,133 | 552 |

Processor time in the live window: 200 keys 860 to 510 ms, 200 turns of the wheel 2,100 to 370 ms, 300 moves of the pointer 1,150 to 220 ms (311 frames to 13). `edit FILE` with 200 MB: the terminal is free after 30 ms, not 272, and the window is there after 827 ms, not 1,185. A key still reaches its frame in about 17 ms, because the screen shows 60 a second. The rest of a start is macOS: the program, the graphics device, the window.

Tests: 35 of the code, 37 of the terminal, 26 of the window. `tools/bench.sh` and `tests/start_speed.py` are new.

Soak of 29 Dec 2026, `tests/soak.py`: 1,000 cycles (2,000 frames) in each of four windows. Memory went from about 102 to 80 MB and did not grow; 58 MB after 25 s at rest. Processor time for a frame, before and after: scroll 6.3 and 3.4 ms, travel through 20,000 lines 11.9 and 3.5, cursor 5.9 and 4.0, typing 5.5 and 4.0. No frame is drawn once the cursor has stopped its blink. `leaks` finds one block of 1,792 bytes in the old and the new program alike. In a covered window macOS holds back a picture for about a second at times; that is not our work.

## Not tested

The window in front of the user as in normal use (trackpad, own keyboard), the real clipboard, composing with a real input method, VoiceOver, and a log-out with unsaved text.

## Open questions to the user

1. A private GitHub repo for it?
2. `edit` as the default editor for `git` and other tools (`EDITOR="edit -w"`)?
