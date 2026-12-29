# Context of `edit`

## What the user asked, in their words (all 29 Dec 2026)

1. "build me a tiny edit cli in blood lang which when I call edit it opens an ultra fast text editor, supports, code, json, text, md, csv, doc etc"
2. "yes": to the download of the Blood 0.0.25 compiler, and to building `edit` with it. It covers only that.
3. "save it in bash global or zsh": `edit` must work in every new shell.
4. "how to exit edit editor, also it should be an UI not cli based but UI opens using cli": hence the window, since 0.2.0.
5. The context and the code move to a folder of their own.
6. "make it more fast and edit/draw and render must be efficient" (branch `faster`)
7. "test scroll and redraws across 1000+ cycles and see memory and cpu usage" (`tests/soak.py`)
8. "now let's add more features to it, did we add test cases etc" (branch `features`; the user named no feature, so the five below were our choice)
9. "need to improve the code quality to this level https://github.com/pingdotgg/t3code" (same branch)
10. "yes" (30 Dec 2026) to a GitHub repo with automatic checks, then "username is hirargb" "make it public" and "rename it edit-cli": `hirargb/edit-cli`. The command is still `edit`.
11. "write a readme by looking at other top repo's read me", then the repo of `context-dot-dev/blood-browser` as an example. From it: one claim under the picture, a line of links, a table of benchmarks with its small print, "Good to know" for the limits.
12. "add ruleset, protect the branch for force push to main": the ruleset "Protect main" refuses a force push and a deletion, for everyone.
13. "add ci/cd using another [...] session's help" (`insanely-fast-ci`). Its test runner is for Workers and does not fit. Its advice is in the decisions below.
14. "do benchmark testing with other editors", "similar capability editors not full fleged ones, that will be unfair": `tests/compare.py`, with vim, pico and mg, because they come with macOS. Nothing was installed for it.
15. "improve the numbers more, need native csv preview and markdown preview support" with https://github.com/gabrielpetersson/fast-grid as the example, "and we also need 1million lines of text benchmark or whatever" (30 Dec 2026, branch `views`).
16. "1&2 yes" (30 Dec 2026): install 0.4.0, and the MIT license. The license names the GitHub account, `hirargb`.
17. "and create a release flow as well", then "brew package deploy and github releases as well" (30 Dec 2026).
18. "our readme language is very sloppy check theirs" (`blood-browser`): the README is written anew in plain, short, usual English, with a picture of the table and one of the preview.
19. "Written in Blood tag add as well": a badge in the README.
20. "did we add --help etc or -h and other items": `-h` was there; `-v`, `--` and a refusal of unknown options are new.
21. "now build it for linux, use our ssh instances to test on linux etc" (30 Dec 2026, branch `linux`, version 0.5.0).

## Decisions

- **A window by default, the terminal with `-t`.** The command starts the window as a process of its own (`--inside`), so the terminal is free at once. `-w` waits until it closes.
- **Leaving:** Cmd W, Cmd Q or the red button; unsaved text brings a question (Save, Do not save, Cancel). In the terminal Ctrl Q.
- **Libraries only from Blood's own repo:** `terminal`, `syntax`, `ui`, `ui.app`, `ui.tokens`. Blood is made by Anomaly (the OpenCode team), MIT, early pre-alpha, so the version is pinned. Ask before a newer compiler is downloaded.
- **DOC, DOCX, RTF, ODT** give their words through macOS `textutil`. A save goes to a new `.txt`, because a save into the document would lose its layout.
- **Saves** write a new file and put it in the place of the old one. If the terminal closes, unsaved text stays in a file beside the original.
- **No native dialogs:** the questions, the find bar and the keys sheet are our own.
- **The command only glances at a file** (its first 64 KB) before it starts the window, so a file is read once. A fault that the window finds later is told in the window, over an empty text without a path.
- **What we took from `t3code`** (its rules and checks, no code): small files with one job, tests beside the code, a lint where every finding counts, one check command, flaky tests are mended and not run again, documents hold reasons and not lists of what the code shows. Left out: a commit hook.
- **Pairs only in code and JSON.** Text, Markdown and tables take each sign as typed. An end is passed over only when the editor put it there and the cursor has not left it (`owed`). A single quote brings no end, because in Rust and in words it stands alone.
- **Replace asks when Tab or "One at a time" is chosen;** Return still replaces all. The round starts at the cursor, goes round the end and meets each match once, also when the new text holds the old word.
- **Brackets are counted by their own kind and by the colours,** so those in quotes and remarks do not count.
- **One lint exception:** `large_copy_struct`, for `Ink` (72 bytes, the limit is 64). It is the state of the colours at a line and is copied on purpose.
- **The checks on GitHub** run on macOS, because the window and the clipboard need it. They run for a pull request and for `main`, with rights to read only. One job, because each more would load the compiler again and wait for a Mac of its own; that queue took over 15 minutes on 30 Dec 2026, and GitHub then gave the job up.
- **Two programs since 0.4.0.** The window library of Blood links ten macOS frameworks into every program whose package names it, used or not, and loading them cost each start of `edit -t` about 4 ms. So `edit` holds the text, the editor, the terminal and the command, and the package `edit.window` in `window/` holds the rest as `edit-window`. `edit` starts it from its own folder; with `-w` the window takes the place of the command. Both files are installed together.
- **What we took from `fast-grid`** (the idea, no code): only the rows that are seen are read and drawn, and sort and filter work on a list of row numbers and not on the rows. The file is never changed by them, so a save keeps its order.
- **In a sorted or filtered table the view counts rows and the cursor counts lines.** `App.line_at` and `App.row_at` go between them. A selection stays inside one row there, since rows side by side are not side by side in the file. Empty cells come last both ways, numbers come before words, and equal cells keep the order of the file.
- **A sort keeps the first 16 letters of each cell beside its line,** and reads the text only for longer words that begin alike. Without that a sort by name of 1,000,000 rows read each cell again at each comparison and took seconds. It costs 48 bytes a row while it runs.
- **All cores only from 1 MB on** (`WORTH_THREADS`): below that the start of the threads costs more than they save.
- **An own reader of Markdown.** Blood has a package `md`, about 10,900 lines with its tests, and it brings two more packages. We read blocks and words in about 600 lines and leave out what is rare: reference links show their words, HTML tags are dropped, footnotes stay as typed.
- **The preview is only to read, and it lays out only the blocks that are seen** and those near them, until the width or the text changes. Code and tables of more than 60 lines come in parts. The search and the keys that change a text go back to the text first or say so.
- **The preview loads no pictures and opens no links.** A picture on the web would tell a stranger that somebody reads the file. Open for the user to decide.
- **A release is made by a tag** (`release.yml`): the tag must be on `main` and name the version in the code; `ci.yml` builds and tests; the job that may write gets that same file, checks its SHA-256 and runs no code of the project. No cache, no machine of our own, since the repo takes pull requests from anyone. The program is not signed by an Apple developer, so a browser download meets a warning of macOS.
- **Each check packs the program and installs it with Homebrew on GitHub's Mac,** so a fault in the pack shows before a release. `tools/release.sh` looks whether `main` is ready and asks a person to type the version; `--rehearse` runs all of it and publishes nothing.
- **Homebrew takes the formula from this repo** (`Formula/`), not from a repo `homebrew-tap`. Another repo would need a key with the right to write there. The formula is written after the release, because it holds the checksum of the pack.
- **0.4.0 was built, tested and published from the user's Mac** ("build here in that case", 30 Dec 2026), because GitHub had no free Mac. The tag stands on a commit of the branch `release-flow`. `release.yml` refuses that tag, so its run is red. Later versions go through `tools/release.sh`.
- **Linux has the terminal version only.** The window library of Blood can open windows there, but it needs `wgpu-native`, which is not from Blood's repo, Clang 19 and the development packages of seven libraries. That is a decision for the user. So `edit FILE` opens in the terminal on Linux, with or without `-t`.
- **One static file for Linux** (musl, `BLOOD_CPU=generic`), built on GitHub for x64 and arm64. It needs nothing of the system and runs on processors without AVX2.
- **A copy on Linux** goes to `wl-copy` or `xclip`. Without a screen, as over ssh, the terminal gets it (OSC 52), since the clipboard that counts is on the other side. A paste from there comes with the paste key of the terminal; Ctrl V pastes what was copied in `edit`.
- **Documents on Linux** need `pandoc`, which reads DOCX, RTF and ODT and not DOC. Nothing is installed for it.
- **An unknown option is refused.** Before, `edit --nope` opened a window for a new file with that name.
- **The user's rules:** no emoji, no em or en dashes in text, contrast 4.5:1 at least, no package without asking, tests pass before anything is called done, changes go through a pull request once its checks pass.

## Where it is

- Installed as `~/.local/bin/edit`. The compiler is in `~/.blood` (not on PATH; `tools/*.sh` set it), its cache in `~/.cache/blood`.
- This repo is public. Notes about the user's own computer do not belong in it.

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
- A colour that is only a guess, after a far jump, is put right by a timer that lives until the lines above are read (`Colours.behind`).
- A sampler that is attached while the window starts stops it in the loader. Attach it after the first frame.
- A live window in a test takes the keyboard from the user. `tests/hands.m` keeps it behind all others and gives it a clipboard of its own.

- A `str` parameter that is kept wants a `view str` and `.to_owned()`; a slice that is returned wants `.clone()`. An `assert` tells its values only in a `test` itself, not in a helper; `dbg(x)` with `--show-output` does.
- `blood bench` refuses a function that `needs` a service, so the scroll of the preview is measured in the real window.
- Two builds at the same time stop each other ("superseded by a newer owner"). Build one after the other.
- The window library has no face for slanted letters. `.AppleSystemUIFontItalic` gives them by name; the font file itself gives its thinnest weight.
- The library measures text by the face slot in the place of the weight, and keeps the widths of short texts itself.

## State on 30 Dec 2026, version 0.4.0 (branch `views`)

- New: two programs in the place of one, large files and searches on all cores, tables that sort and filter, the preview of Markdown, and the tests with a million lines.
- Tests: 82 of the code, 48 of the terminal, 33 of the window. Fourteen faults put into a copy are all caught, one of them only after a test was added for it.
- Installed on 30 Dec 2026 as `~/.local/bin/edit` and `~/.local/bin/edit-window`. An install needs both files.
- The numbers are in `docs/BENCHMARKS.md`. Against 0.3.0: a start takes about half, the memory of a small file went from 8 to 3 MB, and a search through 900,000 lines from 383 to 67 ms.

## State before that, 29 Dec 2026, version 0.3.0

- Branches: `first-editor`, `window`, `faster` and `features`. On GitHub: `main` and the branch of the open work. `main` takes changes by pull request, once the checks pass.
- Built and tested, not installed: `~/.local/bin/edit` is still 0.2.0 of the branch `faster`.
- Tests: 55 of the code, 43 of the terminal, 31 of the window. Nine faults put into copies of the code were all caught.
- A frame and a key cost what they did before the features (`tools/bench.sh`). The dearest new step is a bracket without a partner: 500 lines are read, about 0.7 ms, once for a place of the cursor.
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

Soak of 29 Dec 2026, `tests/soak.py`: 1,000 cycles (2,000 frames) in each of four windows. Memory went from about 102 to 80 MB and did not grow; 58 MB after 25 s at rest. Processor time for a frame, before and after: scroll 6.3 and 3.4 ms, travel through 20,000 lines 11.9 and 3.5, cursor 5.9 and 4.0, typing 5.5 and 4.0. No frame is drawn once the cursor has stopped its blink. `leaks` finds one block of 1,792 bytes in the old and the new program alike. In a covered window macOS holds back a picture for about a second at times; that is not our work.

## Not tested

The window in front of the user as in normal use (trackpad, own keyboard), the real clipboard, composing with a real input method, VoiceOver, and a log-out with unsaved text.

## Open questions to the user

1. `edit` as the default editor for `git` and other tools (`EDITOR="edit -w"`)?
2. Pictures and links in the preview: load and open them, or keep it closed as now?
